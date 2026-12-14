#!/usr/bin/env python3
"""Locate changes in two PPTX files without rendering, following external links or approving changes."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import sys
from urllib.parse import unquote
from xml.etree import ElementTree as ET
import zipfile
import zlib

# Load the sibling from this collection, never from the document's directory.
_spec = importlib.util.spec_from_file_location(
    'artifact_receipt', Path(__file__).resolve().parents[1] / 'export/artifact_receipt.py')
receipt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(receipt)

REL = {'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
       'http://purl.oclc.org/ooxml/officeDocument/relationships'}
OBJECTS = {'sp', 'graphicFrame', 'pic', 'grpSp', 'cxnSp', 'oleObj', 'chart', 'contentPart'}
MEDIA = {'audio', 'video', 'media', 'image'}
VIDEO = {'.mp4', '.mov', '.wmv', '.webm', '.avi', '.m4v', '.mpeg', '.mpg', '.3gp', '.3g2'}
AUDIO = {'.mp3', '.wav', '.m4a', '.wma', '.aac', '.flac', '.ogg'}


IMAGE = {'.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tiff', '.tif', '.svg', '.emf', '.wmf', '.heic'}
NAMESPACES = (
    ('http://schemas.openxmlformats.org/presentationml/2006/main',
     'http://schemas.openxmlformats.org/drawingml/2006/main'),
    ('http://purl.oclc.org/ooxml/presentationml/main', 'http://purl.oclc.org/ooxml/drawingml/main'),
)


def native_tables(root):
    """Only count DrawingML tables in a slide's shape tree, not coincidentally named tags."""
    branches = {'{http://schemas.openxmlformats.org/markup-compatibility/2006}' + tag
                for tag in ('AlternateContent', 'Choice', 'Fallback')}
    for pml, dml in NAMESPACES:
        ns = {'p': pml, 'a': dml}
        pending = list(root.findall('p:cSld/p:spTree', ns))
        while pending:
            container = pending.pop()
            for node in container:
                if node.tag == '{' + pml + '}grpSp' or node.tag in branches:
                    pending.append(node)
                elif node.tag == '{' + pml + '}graphicFrame':
                    yield from node.findall('a:graphic/a:graphicData/a:tbl', ns)


def table_signatures(table):
    """Compare text values independently, preserving the rest of the parsed XML."""
    clone = deepcopy(table)
    clone.tail = None  # Text following </a:tbl> belongs to the enclosing graphic.
    text_tags = {'{' + dml + '}t' for _, dml in NAMESPACES}
    paragraph_tags = {'{' + dml + '}p' for _, dml in NAMESPACES}
    paragraphs = [[]]
    for node in clone.iter():
        if node.tag in paragraph_tags:
            paragraphs.append([])
        if node.tag in text_tags:
            paragraphs[-1].append(node.text or '')
            node.text = None
        elif node.text and node.text.isspace():
            node.text = None
        if node.tail and node.tail.isspace():
            node.tail = None
    values = [''.join(parts) for parts in paragraphs]
    # Keep the run allocation too. A moved style boundary need not change the
    # paragraph text or the XML after the text nodes have been emptied.
    return (sha(json.dumps(values, ensure_ascii=False).encode()),
            sha(ET.tostring(clone)),
            sha(json.dumps(paragraphs, ensure_ascii=False).encode()))


def table_evidence(before, after):
    text = [x[0] for x in before] != [x[0] for x in after]
    other = [x[1] for x in before] != [x[1] for x in after]
    runs = [x[2] for x in before] != [x[2] for x in after]
    if other:
        note = '表格标记或数量有差异，需核对具体影响。'
    elif not text and runs:
        note = '段落文字不变，文字在片段间的分配有变化，核对样式和链接作用范围。'
    else:
        note = '仅表内文字节点的值有变化，未见其他表格标记变化。多种格式并存时核对各自范围。'
    return {'counts': [len(before), len(after)], 'textChanged': text,
            'otherXmlChanged': other, 'runValuesChanged': runs,
            'note': note + '可编辑性仍需实际试改。'}


def local(tag):
    return tag.rsplit('}', 1)[-1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stream_hash(stream):
    dig = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b''):
        dig.update(block)
    return dig.hexdigest()


def gif_kind(stream):
    """Count image descriptors, skipping extension, palette and image sub-blocks."""
    def take(n):
        chunk = stream.read(n)
        if len(chunk) != n:
            raise ValueError('truncated GIF')
        return chunk

    def palette(packed):
        if packed & 128:
            take(6 << (packed & 7))

    if take(6) not in (b'GIF87a', b'GIF89a'):
        raise ValueError('invalid GIF signature')
    palette(take(7)[4])
    frames = 0
    while True:
        marker = take(1)
        if marker == b';' and frames:
            return 'animatedGif' if frames > 1 else 'staticGif'
        if marker == b'!':
            take(1)
        elif marker == b',':
            frames += 1
            palette(take(9)[8])
            take(1)
        else:
            raise ValueError('invalid GIF block')
        while size := take(1)[0]:
            take(size)


def part_name(owner, value):
    """Resolve an internal relationship in the archive only."""
    value = unquote(value.split('#', 1)[0], errors='strict')
    if not value or '\\' in value or '\0' in value or ':' in value or value.startswith('//'):
        raise ValueError('invalid internal relationship')
    parts = [] if value.startswith('/') else list(PurePosixPath(owner).parent.parts)
    for segment in value.split('/'):
        if segment == '..':
            if not parts:
                raise ValueError('relationship leaves package')
            parts.pop()
        elif segment not in ('', '.'):
            parts.append(segment)
    return '/'.join(parts)


def references(element):
    for attr, value in element.attrib.items():
        if value and attr.startswith('{') and attr[1:].split('}', 1)[0] in REL:
            yield local(attr), value


def signature(root, tags):
    return tuple(sha(ET.tostring(e)) for e in root.iter() if local(e.tag) in tags)


def note_text(root):
    """Ignore slide thumbnails, page numbers, headers, footers and dates in notes placeholders."""
    disregarded = set()
    for shape in root.findall('.//{*}sp'):
        ph = shape.find('./{*}nvSpPr/{*}nvPr/{*}ph')
        if ph is not None and ph.get('type') in {'sldImg', 'sldNum', 'hdr', 'ftr', 'dt'}:
            disregarded.update(shape.findall('.//{*}t'))
    for field in root.findall('.//{*}fld'):
        if field.get('type', '').lower().startswith(('slidenum', 'datetime')):
            disregarded.update(field.findall('.//{*}t'))
    return any(t not in disregarded and (t.text or '').strip() for t in root.findall('.//{*}t'))


def one_link(rels, kind, required=False):
    found = [path for rel, path, external in rels.values() if rel == kind and not external]
    if len(found) > 1 or (required and not found):
        raise ValueError('expected one internal ' + kind + ' relationship')
    return found[0] if found else None


class Deck:
    def __init__(self, archive):
        self.zip = archive
        self.hashes = {}
        self.media = {}
        self.shared = {}
        self.links = {}
        self.layouts = set()
        self.masters = set()
        self.registered = {}
        self.pages = []
        self.positions = {}
        self.slide_parts = set(receipt.office_parts(archive))
        types = self.xml('[Content_Types].xml', 'Types')
        self.defaults, self.overrides = {}, {}
        for item in types:
            kind = item.get('ContentType', '').partition(';')[0].strip().lower()
            if local(item.tag) == 'Default' and item.get('Extension'):
                self.defaults['.' + item.get('Extension').lower()] = kind
            if local(item.tag) == 'Override' and item.get('PartName'):
                self.overrides[unquote(item.get('PartName')).lstrip('/')] = kind
        main = 'ppt/presentation.xml'
        root = self.xml(main, 'presentation')
        size = root.find('{*}sldSz')
        self.size = [int(size.get(k, '0')) for k in ('cx', 'cy')] if size is not None else None
        rels = self.relationships(main)
        self.show_links = [self.link(rels, rid) for group in root.findall('./{*}custShowLst')
                           for node in group.iter() for _, rid in references(node)]
        props = one_link(rels, 'presProps')
        self.show = (signature(root, {'custShowLst', 'showPr', 'sldSz', 'embeddedFontLst'}),
                     self.digest(props) if props else None)
        seen = set()
        ids = set()
        for row in root.findall('./{*}sldIdLst/{*}sldId'):
            rid = next((v for attr, v in references(row) if attr == 'id'), None)
            kind, slide, external = self.link(rels, rid)
            sid = row.get('id')
            if (external or kind != 'slide' or slide not in self.slide_parts or slide in seen
                    or not sid or sid in ids):
                raise ValueError('invalid or duplicate slide registration')
            seen.add(slide)
            self.positions[slide] = len(self.pages) + 1
            ids.add(sid)
            self.pages.append(self.page(slide, sid))
        if not self.pages:
            raise ValueError('no slides in presentation order')

    def xml(self, name, expected):
        root = receipt.read_office_xml(self.zip, name)
        if local(root.tag) != expected:
            raise ValueError('unexpected XML root for ' + expected)
        return root

    def digest(self, name):
        if name not in self.hashes:
            with self.zip.open(name) as stream:
                self.hashes[name] = stream_hash(stream)
        return self.hashes[name]

    def relationships(self, name):
        if name in self.links:
            return self.links[name]
        path = PurePosixPath(name)
        relfile = str(path.parent / '_rels' / (path.name + '.rels'))
        result = {}
        if relfile in self.zip.NameToInfo:
            for row in self.xml(relfile, 'Relationships'):
                key, value, typ = (row.get(k) for k in ('Id', 'Target', 'Type'))
                if not key or key in result or not value or not typ:
                    raise ValueError('invalid or duplicate relationship')
                external = row.get('TargetMode') == 'External'
                target = sha(value.encode()) if external else part_name(name, value)
                result[key] = (typ.rsplit('/', 1)[-1], target, external)
        self.links[name] = result
        return result

    def link(self, rels, rid):
        if rid not in rels:
            raise ValueError('missing referenced relationship')
        kind, target, external = rels[rid]
        if not external and target not in self.zip.NameToInfo:
            raise ValueError('missing referenced part')
        return kind, target, external

    def media_kind(self, name):
        # A single part can be referenced by both 'media' and 'video' relationships.
        ext = PurePosixPath(name).suffix.lower()
        mime = self.overrides.get(name, self.defaults.get(ext, ''))
        if ext == '.gif' or mime == 'image/gif':
            with self.zip.open(name) as stream:
                return gif_kind(stream)
        family = mime.partition('/')[0]
        if family in {'video', 'audio', 'image'}:
            return family
        if ext in VIDEO:
            return 'video'
        if ext in AUDIO:
            return 'audio'
        if ext in IMAGE:
            return 'image'
        return 'media'

    def assets(self, name, root):
        rels = self.relationships(name)
        used, links, targets, parts = set(), [], [], set()
        for e in root.iter():
            for attr, rid in references(e):
                kind, target, external = self.link(rels, rid)
                if external or kind in {'hyperlink', 'slide'}:
                    links.append((kind, external, target))
                elif kind in MEDIA:
                    if target not in self.media:
                        self.media[target] = (self.media_kind(target), self.digest(target))
                    parts.add(target)
                    used.add(self.media[target])
                    targets.append((local(e.tag), attr, kind, self.media[target]))
                else:
                    targets.append((kind, attr, self.digest(target)))
        return used, tuple(links), tuple(targets), parts

    def base(self, name, expected):
        if name not in self.shared:
            root = self.xml(name, expected)
            # A master's registry lists even unused layouts. Inspect the layout the page selected.
            if expected == 'sldMaster':
                rels = self.relationships(name)
                self.registered[name] = set()
                for registry in root.findall('./{*}sldLayoutIdLst'):
                    for item in registry.findall('./{*}sldLayoutId'):
                        for attr, rid in references(item):
                            kind, target, external = rels.get(rid, (None, None, None))
                            if attr == 'id' and kind == 'slideLayout' and not external:
                                self.registered[name].add(target)
                    root.remove(registry)
            self.shared[name] = (sha(ET.tostring(root)), *self.assets(name, root))
        return self.shared[name]

    def page(self, name, sid):
        root = self.xml(name, 'sld')
        rels = self.relationships(name)
        layout = one_link(rels, 'slideLayout', True)
        master = one_link(self.relationships(layout), 'slideMaster', True)
        theme = one_link(self.relationships(master), 'theme')
        note = one_link(rels, 'notesSlide')
        self.layouts.add(layout)
        self.masters.add(master)
        used, links, targets, parts = self.assets(name, root)
        bases = [self.base(layout, 'sldLayout'), self.base(master, 'sldMaster')]
        for _, resources, base_links, base_targets, base_parts in bases:
            parts.update(base_parts)
            used.update(resources)
            links += base_links
            targets += base_targets
        notes = self.xml(note, 'notes') if note else None
        _, note_links, note_assets, _ = self.assets(note, notes) if note else (None, (), (), None)
        overrides = (one_link(rels, 'themeOverride'), one_link(self.relationships(layout), 'themeOverride'))
        words = '\n'.join(e.text or '' for e in root.iter() if local(e.tag) == 't').strip()
        creations = [el.get('val') for el in root.findall('./{*}extLst/{*}ext/{*}creationId')]
        tables = list(native_tables(root))
        objects = [el for el in root.iter() if local(el.tag) in OBJECTS] + tables
        layers = [(local(e.tag), e.get('id'), e.get('name')) for e in root.iter()
                  if local(e.tag) == 'cNvPr']
        features = {
            'slideXml': self.digest(name), 'text': sha(words.encode()) if words else None,
            'layout': bases[0][0], 'master': bases[1][0], 'theme': self.digest(theme) if theme else None,
            'themeOverride': tuple(self.digest(key) if key else None for key in overrides),
            'layoutRegistered': layout in self.registered[master],
            'notes': self.digest(note) if note else None, 'noteLinks': note_links, 'noteObjects': note_assets,
            'links': links, 'media': sorted(used), 'objectReferences': targets,
            'nativeObjects': Counter(local(e.tag) for e in objects), 'stacking': layers,
            'tables': tuple(table_signatures(table) for table in tables),
            'crop': signature(root, {'srcRect', 'fillRect', 'stretch', 'tile'}),
            'position': signature(root, {'xfrm'}),
            'timing': signature(root, {'timing'}), 'transition': signature(root, {'transition'}),
            'playback': signature(root, {'videoFile', 'audioFile', 'media', 'snd', 'hlinkClick',
                                         'hlinkHover', 'hlinkMouseOver'}),
            'hidden': root.get('show', '1') in ('0', 'false'),
        }
        return {'id': sid, 'creation': creations[0] if len(creations) == 1 else None,
                'notesText': notes is not None and note_text(notes),
                'parts': parts, 'features': features}

    def media_pages(self):
        pages = defaultdict(list)
        for i, page in enumerate(self.pages, 1):
            for m in page['features']['media']:
                pages[m].append(i)
        return pages

    def overview(self):
        def where(key):
            return [i for i, page in enumerate(self.pages, 1) if page['features'][key]]

        # Byte-identical copies need not be the same relationship target.
        part_pages, external = defaultdict(list), defaultdict(list)
        for i, page in enumerate(self.pages, 1):
            for part in page['parts']:
                part_pages[part].append(i)
            for kind in {k for k, ext, _ in page['features']['links'] if ext and k in MEDIA}:
                external[kind].append(i)
        shared = [{'partKey': sha(part.encode()), 'kind': self.media[part][0], 'pages': pages}
                  for part, pages in sorted(part_pages.items()) if len(pages) > 1]
        media = self.media_pages()
        kinds = {k: {'unique': sum(1 for m in media if m[0] == k),
                     'pages': sorted({i for m, indices in media.items() if m[0] == k for i in indices})}
                 for k in sorted({m[0] for m in media})}
        return {
            'slides': len(self.pages), 'sizeEMU': self.size, 'unlistedSlideParts': len(self.slide_parts) - len(self.pages),
            'usedLayouts': len(self.layouts), 'usedMasters': len(self.masters), 'media': kinds,
            'sharedMediaParts': shared, 'externalMedia': dict(sorted(external.items())),
            'nativeTablePages': where('tables'),
            'unregisteredLayoutPages': [i for i, p in enumerate(self.pages, 1)
                                        if not p['features']['layoutRegistered']],
            'timingPages': where('timing'), 'transitionPages': where('transition'),
            'linkedPages': where('links'), 'hiddenPages': where('hidden'),
            'notePages': where('notes'), 'notesWithText': [i for i, p in enumerate(self.pages, 1) if p['notesText']],
        }


def compare_links(old, new, left, right, mapping):
    """An unchanged relationship path can point at a different slide after a rewrite."""
    uncertain = False

    def translated(links, deck, before):
        nonlocal uncertain
        result = []
        for kind, external, target in links:
            if not external and (kind == 'slide' or target in deck.slide_parts):
                page = deck.positions.get(target)
                target = mapping.get(page) if before else page
                if target is None or (not before and target not in mapping.values()):
                    uncertain = True
            result.append((kind, external, target))
        return result

    a, b = translated(old, left, True), translated(new, right, False)
    return a != b, uncertain


def pair_pages(left, right, manual):
    before = dict(enumerate(left.pages, 1))
    after = dict(enumerate(right.pages, 1))
    all_before, all_after = before.copy(), after.copy()
    selected = {}

    def describe(i, j, via):
        a, b = all_before[i]['features'], all_after[j]['features']
        diff = [k for k in a if k not in {'links', 'noteLinks'} and a[k] != b[k]]
        for key in ('links', 'noteLinks'):
            change, unknown = compare_links(a[key], b[key], left, right, mapping)
            if change:
                diff.append(key)
            if unknown and 'linkTargetsUnverified' not in diff:
                diff.append('linkTargetsUnverified')
        row = {'before': i, 'after': j, 'via': via, 'changes': diff}
        if 'media' in diff:
            row['removedUses'] = dict(Counter(k for k, _ in set(a['media']) - set(b['media'])))
            row['addedUses'] = dict(Counter(k for k, _ in set(b['media']) - set(a['media'])))
        if 'tables' in diff:
            row['tableEvidence'] = table_evidence(a['tables'], b['tables'])
        if 'nativeObjects' in diff:
            row['objectCounts'] = [a['nativeObjects'], b['nativeObjects']]
        return row

    def assign(i, j, via):
        if i not in before or j not in after:
            raise ValueError('mapping must be one-to-one and within the slide ranges')
        selected[i] = (j, via)
        del before[i], after[j]

    for value in manual:
        pieces = value.split(':')
        if len(pieces) != 2 or not all(x.isdecimal() for x in pieces):
            raise ValueError('expected --map BEFORE:AFTER')
        assign(int(pieces[0]), int(pieces[1]), 'manual')

    def unique_keys(pages, key):
        index = defaultdict(list)
        for number, page in pages.items():
            for anchor in key(page):
                if anchor:
                    index[anchor].append(number)
        return {k: v[0] for k, v in index.items() if len(v) == 1}

    for reason, key in [('slideXml', lambda p: [p['features']['slideXml']]),
                        ('creationId', lambda p: [p['creation']]),
                        ('text', lambda p: [p['features']['text']]),
                        ('media', lambda p: p['features']['media'])]:
        # A shared logo cannot become a unique slide identifier by elimination.
        old, new = unique_keys(all_before, key), unique_keys(all_after, key)
        edges = {(old[k], new[k]) for k in old.keys() & new.keys()
                 if old[k] in before and new[k] in after}
        outdegree = Counter(i for i, _ in edges)
        indegree = Counter(j for _, j in edges)
        for i, j in sorted(edges):
            if outdegree[i] == indegree[j] == 1:
                assign(i, j, reason)

    # A new deck often reuses 256, 257, ... for unrelated pages. Never consume those matches.
    mapping = {i: j for i, (j, _) in selected.items()}
    pairs = [describe(i, *selected[i]) for i in sorted(selected)]
    shows, unknown = compare_links(left.show_links, right.show_links, left, right, mapping)
    by_id = {p['id']: j for j, p in after.items()}
    hints = [describe(i, by_id[p['id']], 'idOnly') for i, p in before.items() if p['id'] in by_id]
    return {'pairs': pairs, 'sameIdHints': hints, 'showSettingsChanged': shows or left.show != right.show,
            'showTargetsUnverified': unknown,
            'unmatchedBefore': list(before), 'unmatchedAfter': list(after)}


def media_use_changes(old, new, pairs):
    """Compare use on matched pages only. Reordering and unmatched slides prove no removal."""
    forward = {p['before']: p['after'] for p in pairs}
    reverse = {v: k for k, v in forward.items()}
    changes = []
    for key in sorted(old.keys() & new.keys()):
        before, after = set(old[key]), set(new[key])
        lost = sorted(i for i in before if i in forward and forward[i] not in after)
        gained = sorted(j for j in after if j in reverse and reverse[j] not in before)
        if lost or gained:
            changes.append({'kind': key[0], 'sha256': key[1],
                            'beforePages': old[key], 'afterPages': new[key],
                            'lostBefore': lost, 'gainedAfter': gained})
    return changes


def identity(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('expected a regular file, not a symlink')
    st = path.stat()
    if not 0 < st.st_size <= receipt.PPTX_LIMIT:
        raise ValueError('PPTX exceeds file size limit or is empty')
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns


def compare(paths, manual):
    records = [identity(p) for p in paths]
    decks, summaries = [], []
    for path in paths:
        with path.open('rb') as stream, zipfile.ZipFile(stream) as archive:
            deck = Deck(archive)
            decks.append(deck)
            stream.seek(0)
            summaries.append({'sha256': stream_hash(stream), **deck.overview()})
    if records != [identity(p) for p in paths]:
        raise ValueError('input changed during comparison')
    left, right = decks
    old, new = left.media_pages(), right.media_pages()

    def absent(source, target):
        return [{'kind': k[0], 'sha256': k[1], 'pages': source[k]} for k in sorted(source.keys() - target.keys())]

    comparison = pair_pages(left, right, manual)
    return {'schema': 1, 'status': 'STRUCTURE_COMPARED',
            'authorization': 'NOT_PERFORMED', 'presentationAcceptance': 'NOT_PERFORMED',
            'before': summaries[0], 'after': summaries[1],
            'canvasChanged': left.size != right.size,
            'missingMedia': absent(old, new), 'newMedia': absent(new, old),
            'mediaUseChanges': media_use_changes(old, new, comparison['pairs']),
            **comparison,
            'limits': ['页面配对仅为线索，编号相同不代表同一页。未配对需核实增删、改序或重制。',
                       '媒体按在用引用与内容指纹比较，重编码或改用链接会改变结果。需对照原件和授权，实测呈现、播放与编辑。']}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--before', type=Path, required=True)
    parser.add_argument('--after', type=Path, required=True)
    parser.add_argument('--map', action='append', default=[], metavar='BEFORE:AFTER')
    args = parser.parse_args()
    try:
        result = compare([args.before, args.after], args.map)
    except (OSError, ValueError, KeyError, RuntimeError, EOFError, RecursionError,
            zipfile.BadZipFile, ET.ParseError, zlib.error) as exc:
        reason = str(exc) if type(exc) == ValueError else type(exc).__name__
        print(json.dumps({'status': 'INPUT_ERROR', 'error': reason}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())

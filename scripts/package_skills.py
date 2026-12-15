#!/usr/bin/env python3
"""Validate a skill collection and its single explicit shared library; never copy resources into skills."""
import argparse
import ctypes
from functools import cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
DISPOSITIONS = 'lib/catalog/registry/skill-dispositions.json'
ENTRY_DOCUMENTS = (
    'AGENTS.md',
    'README.md',
    'CONTRIBUTING.md',
    'SECURITY.md',
    'PRODUCT.md',
    'DESIGN.md',
    'GLOSSARY.md',
    'CHANGELOG.md',
    'PROGRESS.md',
    'skills/README.md',
    'lib/README.md',
    'doc/README.md',
    'spec/README.md',
    'spec/技能分层与共有资源.md',
    'scripts/codex-maintenance-hooks.md',
)
EXTERNAL_LINK_SCHEMES = {'http','https','mailto'}
MAINTAINED_DOCUMENT_ROOTS = (
    'doc/10-架构与运行',
    'doc/20-能力参考',
    'doc/30-独立审计',
    'doc/决策档案',
)
class PackageError(ValueError):
    pass

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def rename_new(source, destination):
    """Publish a complete directory while refusing any concurrent destination."""
    if os.name == 'nt':
        os.rename(source, destination)  # Windows rename refuses an existing destination.
        return
    libc = ctypes.CDLL(None, use_errno=True)
    if sys.platform == 'darwin':
        call = libc.renamex_np
        call.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        result = call(os.fsencode(source), os.fsencode(destination), 4)  # RENAME_EXCL
    elif sys.platform.startswith('linux') and hasattr(libc, 'renameat2'):
        call = libc.renameat2
        call.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        result = call(-100, os.fsencode(source), -100, os.fsencode(destination), 1)  # RENAME_NOREPLACE
    else:
        raise PackageError('Exclusive directory publication unavailable on this platform')
    if result:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), str(destination))


def pairs(items):
    result = {}
    for key,value in items:
        if key in result: raise PackageError('Duplicate JSON key: '+key)
        result[key]=value
    return result

def within(root, relative, require=False):
    if not isinstance(relative,str) or not relative or '\\' in relative:
        raise PackageError('Expected POSIX relative path')
    rel=PurePosixPath(relative)
    if rel.is_absolute() or '..' in rel.parts or relative=='.':
        raise PackageError('Unsafe relative path: '+relative)
    target=root
    for part in rel.parts:
        target/=part
        if target.is_symlink(): raise PackageError('Symlink not allowed: '+relative)
    if not target.resolve().is_relative_to(root.resolve()): raise PackageError('Path escapes root: '+relative)
    if require and not target.is_file(): raise PackageError('Missing file: '+relative)
    return target

def file_map(base):
    files={}
    for p in sorted(base.rglob('*')):
        if p.is_symlink(): raise PackageError('Symlink not allowed: '+str(p))
        if p.is_file(): files[p.relative_to(base).as_posix()]=p.read_bytes()
    return files

def metadata_scalar(raw):
    raw=raw.strip()
    if raw.startswith('"'):
        value=json.loads(raw)
        if not isinstance(value,str):raise PackageError('Metadata scalar must be text')
        return value
    if raw.startswith("'") and raw.endswith("'"):
        return raw[1:-1].replace("''", "'")
    return raw.split(' #',1)[0].strip()

def skill_names(entries):
    """Read identities once from the manifest, independently of the current count."""
    if not isinstance(entries, list) or not entries or not all(isinstance(e, dict) for e in entries):
        raise PackageError('Skill entries must be a nonempty list of objects')
    names = set()
    for entry in entries:
        name, role = entry.get('name'), entry.get('role')
        pattern = r'507-[a-z]+' if role == 'main' else r'507-[a-z]+-[a-z]+'
        if role not in ('main', 'secondary') or not isinstance(name, str) or not re.fullmatch(pattern, name):
            raise PackageError(f'Invalid skill role or name: {role!r} {name!r}')
        if name in names:
            raise PackageError('Duplicate skill identity: ' + name)
        names.add(name)
    return names


def load_manifest(root):
    config=json.loads(within(root,'packages.json',True).read_text(),object_pairs_hook=pairs)
    if not isinstance(config,dict):raise PackageError('Package manifest must be an object')
    if config.get('schema')!=3 or config.get('system')!='507-layered-capabilities' or config.get('sharedRoot')!='lib':
        raise PackageError('Expected collection schema 3 with per-skill RESOURCES.md declarations')
    entries=config.get('skills',[])
    names = skill_names(entries)
    shared=config.get('sharedFiles',[])
    if not isinstance(shared,list) or not all(isinstance(p,str) for p in shared) or len(shared)!=len(set(shared)):
        raise PackageError('Invalid shared file inventory')
    for path in shared:
        if not path.startswith('lib/'): raise PackageError('Shared resources must live only in lib')
        within(root,path,True)
    shared_base=within(root,'lib')
    actual_shared={p.relative_to(root).as_posix() for p in shared_base.rglob('*') if p.is_file()
                   and not {'node_modules','dist','tests','__pycache__'}&set(p.relative_to(shared_base).parts)}
    if set(shared)!=actual_shared:raise PackageError('Undeclared or missing shared library resource')
    skill_root=within(root,'skills')
    extras=[p.name for p in skill_root.iterdir() if p.is_symlink() or (p.is_file() and p.name!='README.md')]
    if extras:raise PackageError('Undeclared files/materials in skills root: '+str(sorted(extras)))
    observed={p.name for p in within(root,'skills').iterdir() if p.is_dir()}
    if observed!=names: raise PackageError('Undeclared or missing skill directory: '+str(sorted(observed ^ names)))
    entries=library_module(root).resource_entries(root, config)
    for entry in entries:
        name=entry['name']
        if entry.get('source')!='skills/'+name or entry.get('role') not in ['main','secondary']:
            raise PackageError('Invalid skill source or role: '+name)
        files=entry.get('files',[]);uses=entry.get('uses',[])
        if not isinstance(files,list) or len(files)!=len(set(files)) or not {'SKILL.md','RESOURCES.md','agents/openai.yaml'}<=set(files):
            raise PackageError('Missing or duplicate skill files: '+name)
        if not isinstance(uses,list) or len(uses)!=len(set(uses)) or not set(uses)<=set(shared):
            raise PackageError('Undeclared shared dependency: '+name+' '+str(sorted(set(uses)-set(shared))))
        validate_package(within(root,entry['source']),name,root,files,uses)
    return entries

def validate_package(base,name,collection_root=None,declared=None,uses=None):
    payload=file_map(base)
    if declared is not None and set(payload)!=set(declared):
        raise PackageError(name+': undeclared or missing skill files: extra='+str(sorted(set(payload)-set(declared)))+' missing='+str(sorted(set(declared)-set(payload))))
    for path,raw in payload.items():
        if path not in ['SKILL.md','RESOURCES.md','agents/openai.yaml'] and not (path.startswith('references/') and path.endswith('.md')):
            raise PackageError(name+': private executable/component/runtime is prohibited: '+path)
        if b'Generated by 507 package_skills; source=lib/' in raw:
            raise PackageError(name+': copied shared resource is prohibited: '+path)
        if path.endswith('/SKILL.md'): raise PackageError('Nested skill is prohibited')
    text=payload.get('SKILL.md',b'').decode()
    front=re.match(r'^---\n(.*?)\n---\n',text,re.S)
    if not front:raise PackageError('Invalid frontmatter: '+name)
    contract={}
    for key in ['name','description']:
        found=re.findall(r'^'+key+r':\s*(.+)$',front.group(1),re.M)
        if len(found)!=1:raise PackageError('Missing or duplicate contract field: '+key)
        contract[key]=metadata_scalar(found[0])
    if contract['name']!=name or not contract['description']:
        raise PackageError('Invalid skill contract: '+name)
    meta=payload.get('agents/openai.yaml',b'').decode()
    if not meta.startswith('interface:\n') or len(re.findall(r'^interface:',meta,re.M))!=1:
        raise PackageError('Missing or duplicate interface metadata')
    values={}
    for key in ['display_name','short_description','default_prompt']:
        found=re.findall(r'^  '+key+r':\s*(.+)$',meta,re.M)
        if len(found)!=1:raise PackageError('Missing or duplicate metadata: '+key)
        values[key]=metadata_scalar(found[0])
        if not values[key]:raise PackageError('Empty metadata: '+key)
    if not re.search(r'\$'+re.escape(name)+r'(?![a-zA-Z0-9_-])',values['default_prompt']):
        raise PackageError('Metadata identity differs from actual default_prompt')
    if collection_root is None:
        raise PackageError('Explicit shared library dependency is required; use the collection layout skills/ + lib/')
    # A host may expose the collection through a root alias. Compare canonical paths.
    base, collection_root = base.resolve(), collection_root.resolve()
    common_hashes={digest(p.read_bytes().strip()) for p in (collection_root/'lib').rglob('*.md')
                   if not {'node_modules','dist','tests','__pycache__'}&set(p.relative_to(collection_root/'lib').parts)}
    links = {}
    for rel,raw in payload.items():
        if rel.endswith('.md') and digest(raw.strip()) in common_hashes:
            raise PackageError(name+': verbatim shared text copy is prohibited: '+rel)
        if not rel.endswith('.md'):continue
        for link,line,readable in markdown_targets(raw.decode()):
            parsed=urlsplit(link)
            if parsed.scheme in EXTERNAL_LINK_SCHEMES:continue
            if parsed.scheme or parsed.netloc or parsed.path.startswith('/'):
                raise PackageError(f'Unsupported absolute reference: {rel}:{line} -> {link}')
            target=((base/rel).parent/unquote(parsed.path)).resolve() if parsed.path else base/rel
            if not target.is_relative_to(collection_root.resolve()):
                raise PackageError(f'Reference escapes collection: {rel}:{line} -> {link}')
            if not target.is_file():
                raise PackageError(f'Missing collection reference: {rel}:{line} -> {link}')
            check_section(target, parsed, f'{name}/{rel}', line)
            if not parsed.path:continue
            if readable and (rel == 'SKILL.md' or rel.startswith('references/')):
                links.setdefault(rel, set()).add(target)
            if uses is not None and target.is_relative_to(collection_root/'lib'):
                dependency=target.relative_to(collection_root).as_posix()
                if dependency not in uses:
                    raise PackageError(f'{name}: Undeclared direct shared reference: {dependency} in {rel}:{line}')
    # Follow only the skill's own documents. Neither RESOURCES nor an index is a reading path.
    reachable = set()
    pending = ['SKILL.md']
    while pending:
        for target in links.get(pending.pop(), ()):
            if target in reachable:
                continue
            reachable.add(target)
            if target.is_relative_to(base / 'references'):
                pending.append(target.relative_to(base).as_posix())
    required = {base / path for path in payload if path.startswith('references/')}
    required.update(collection_root / path for path in (uses or ()) if path.startswith('lib/methods/'))
    unreachable = sorted(path.relative_to(collection_root).as_posix() for path in required - reachable)
    if unreachable:
        raise PackageError(f'{name}: unreachable from SKILL.md: {unreachable}')
    return payload

def library_module(root):
    import importlib.util
    path=within(root,'lib/components/tools/projections/library_view.py',True)
    spec=importlib.util.spec_from_file_location('collection_library_view',path)
    module=importlib.util.module_from_spec(spec)
    # Loading a staged source must not add bytecode to the immutable collection.
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    return module

def check_skill_index_and_map(root):
    module=library_module(root)
    actual,_=module.read_index(root/'lib/catalog/registry/skill-entry-index.md')
    view=module.project(root,root/'packages.json',root/'lib/catalog/catalog.json',root/DISPOSITIONS)
    if actual!=module.skill_index(view):raise PackageError('Stale skill-entry index; regenerate from source declarations')
    module.library_map(root,view)


def check_shared_links(root, paths):
    for rel in paths:
        if not rel.endswith('.md'):continue
        text=(root/rel).read_text()
        for link,line in markdown_links(text):
            parsed=urlsplit(link)
            if parsed.scheme or parsed.netloc:continue
            target=((root/rel).parent/unquote(parsed.path)).resolve() if parsed.path else (root/rel).resolve()
            if not target.is_relative_to(root.resolve()) or not target.is_file():
                raise PackageError(f'Missing shared collection reference: {rel}:{line} -> {link}')
            check_section(target, parsed, rel, line)


def record_link_line(rule, token_type):
    def with_line(state, silent):
        start = state.pos
        first_token = len(state.tokens)
        matched = rule(state, silent)
        if matched and not silent:
            token = next(item for item in state.tokens[first_token:] if item.type == token_type)
            token.meta['line_offset'] = state.src.count('\n', 0, start)
        return matched

    return with_line


@cache
def link_parser():
    try:
        from markdown_it import MarkdownIt
        from markdown_it.rules_inline import image, link
    except ImportError as error:
        raise PackageError('Install package check dependencies: python3 -m pip install -r requirements-package.txt') from error

    parser = MarkdownIt('commonmark').enable('table')
    parser.validateLink = lambda url: True
    parser.inline.ruler.at('link', record_link_line(link, 'link_open'))
    parser.inline.ruler.at('image', record_link_line(image, 'image'))
    return parser


@cache
def markdown_sections(text):
    """Section IDs for the repository's Markdown headings, including duplicates."""
    tokens = link_parser().parse(text)
    sections = set()
    for index, token in enumerate(tokens):
        if token.type != 'heading_open':
            continue
        heading = ''.join(child.content for child in tokens[index + 1].children
                          if child.type in ('text', 'code_inline')).strip().lower()
        base = ''.join(char for char in heading if char in '-_ ' or
                       unicodedata.category(char)[0] in 'LMN').replace(' ', '-')
        name = base
        suffix = 0
        while name in sections:
            suffix += 1
            name = f'{base}-{suffix}'
        sections.add(name)
    return frozenset(sections)


def check_section(target, parsed, source, line):
    if not parsed.fragment or target.suffix.lower() != '.md':
        return
    if unquote(parsed.fragment) not in markdown_sections(target.read_text(encoding='utf-8')):
        raise PackageError(f'Missing Markdown section: {source}:{line} -> {unquote(parsed.geturl())}')


def markdown_links(text):
    for url, line, _ in markdown_targets(text):
        yield url, line


def markdown_targets(text):
    for block in link_parser().parse(text):
        if block.type != 'inline':
            continue
        for token in block.children:
            if token.type in ('link_open', 'image') and 'line_offset' in token.meta:
                attribute = 'src' if token.type == 'image' else 'href'
                yield token.attrs[attribute], block.map[0] + token.meta['line_offset'] + 1, token.type == 'link_open'


def is_upstream(relative):
    parts=relative.parts
    return (parts[:2]==('doc','20-能力参考')
            and any(name.startswith('upstream-') for name in parts[2:]))


def project_instruction_documents(root):
    ignored_directories={'.git','.venv','__pycache__','dist','node_modules'}
    documents=[]
    for current,directories,files in os.walk(root):
        current_parts=Path(current).relative_to(root).parts
        directories[:]=[
            name for name in directories
            if name not in ignored_directories
            and not (not current_parts and name=='archive')
            and not (current_parts==('doc',) and name=='90-归档')
            and not is_upstream(Path(*current_parts,name))
        ]
        for name in ('AGENTS.md','CLAUDE.md'):
            if name in files:
                documents.append((Path(current)/name).relative_to(root).as_posix())
    return documents


def entry_documents(root):
    documents=sorted(set(ENTRY_DOCUMENTS)|set(project_instruction_documents(root)))
    for relative in MAINTAINED_DOCUMENT_ROOTS:
        directory=within(root,relative)
        documents.extend(
            path.relative_to(root).as_posix()
            for path in directory.rglob('*.md')
            if path.is_file() and not is_upstream(path.parent.relative_to(root))
        )
    return sorted(set(documents))


def check_entry_links(root):
    collection_root=root.resolve()
    for rel in entry_documents(root):
        document=within(root,rel,True)
        try:
            text=document.read_text(encoding='utf-8')
        except (OSError,UnicodeError) as error:
            raise PackageError('Cannot read entry document '+rel+': '+str(error)) from error
        for raw,line in markdown_links(text):
            parsed=urlsplit(raw)
            if parsed.scheme or parsed.netloc or parsed.path.startswith('/'):
                continue
            target=(document.parent/unquote(parsed.path)).resolve() if parsed.path else document.resolve()
            if not target.is_relative_to(collection_root):
                raise PackageError(f'Entry document link escapes collection: {rel}:{line} -> {raw}')
            if target.is_dir() and parsed.path.endswith('/') and not parsed.fragment:
                continue
            if not target.is_file():
                raise PackageError(f'Missing entry document link: {rel}:{line} -> {raw}')
            check_section(target, parsed, rel, line)


def check(root,entries=None):
    entries=entries or load_manifest(root)
    payload={}
    for entry in entries:
        files=validate_package(root/entry['source'],entry['name'],root,entry['files'],entry['uses'])
        payload.update({entry['source']+'/'+p:raw for p,raw in files.items()})
    config=json.loads((root/'packages.json').read_text())
    for rel in config['sharedFiles']:
        raw=within(root,rel,True).read_bytes()
        if rel.endswith('.py'):compile(raw,rel,'exec')
        payload[rel]=raw
    check_entry_links(root)
    check_shared_links(root, config['sharedFiles'])
    check_skill_index_and_map(root)
    return payload

def collection_fingerprint(records):
    return digest(json.dumps(records, sort_keys=True, separators=(',', ':')).encode())


def verify_bundle(root, expected=None):
    """Verify a clean extracted collection as data. Do not import its Python files."""
    if expected is not None and not re.fullmatch(r'[a-f0-9]{64}', expected):
        raise PackageError('Expected a lowercase SHA-256 collection fingerprint')
    manifest = json.loads(within(root, 'bundle.json', True).read_bytes(), object_pairs_hook=pairs)
    if (not isinstance(manifest, dict) or set(manifest) != {'schema', 'system', 'layout', 'files', 'fingerprint'}
            or type(manifest['schema']) is not int or manifest['schema'] != 3
            or manifest['system'] != '507-layered-capabilities' or manifest['layout'] != 'skills/ + one lib/'):
        raise PackageError('Invalid collection manifest')
    records = manifest['files']
    if (not isinstance(records, dict) or 'packages.json' not in records or 'lib/catalog/catalog.json' not in records
            or not any(re.fullmatch(r'skills/507-[a-z-]+/SKILL\.md', name) for name in records)
            or not all(isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value)
                       for value in records.values())):
        raise PackageError('Invalid file inventory')
    fingerprint = collection_fingerprint(records)
    if manifest['fingerprint'] != fingerprint or expected is not None and expected != fingerprint:
        raise PackageError('Collection fingerprint mismatch')

    # Walk actual files instead of using untrusted manifest paths for reads.
    seen = set()
    pending = [root]
    while pending:
        for path in pending.pop().iterdir():
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                raise PackageError('Symlink not allowed: ' + rel)
            if path.is_dir():
                pending.append(path)
            elif not path.is_file():
                raise PackageError('Unexpected special file: ' + rel)
            elif rel != 'bundle.json':
                if rel not in records:
                    raise PackageError('Unexpected file: ' + rel)
                sha = hashlib.sha256()
                with path.open('rb') as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b''):
                        sha.update(block)
                if sha.hexdigest() != records[rel]:
                    raise PackageError('File digest mismatch: ' + rel)
                seen.add(rel)
    missing = records.keys() - seen
    if missing:
        raise PackageError('Missing file: ' + min(missing))
    return {'status': 'PASS', 'action': 'verify', 'fingerprint': fingerprint,
            'files': len(seen), 'expectedMatched': expected is not None}


def build(root,output=None):
    payload=check(root)
    for rel in ['packages.json','lib/catalog/catalog.json']:
        payload[rel]=within(root,rel,True).read_bytes()
    records={rel:digest(raw) for rel,raw in payload.items()}
    fingerprint=collection_fingerprint(records)
    manifest={'schema':3,'system':'507-layered-capabilities','layout':'skills/ + one lib/','fingerprint':fingerprint,'files':records}
    raw=(json.dumps(manifest,ensure_ascii=False,indent=2,sort_keys=True)+'\n').encode()
    output=Path(output).absolute() if output else Path.cwd()/'dist'
    if output.is_symlink():raise PackageError('Output symlink is prohibited')
    resolved=output.resolve()
    if resolved.is_relative_to(root.resolve()) or root.resolve().is_relative_to(resolved):
        raise PackageError('Build output overlaps source. Run build from the task directory or use --output with a directory outside the source tree.')
    output.mkdir(parents=True,exist_ok=True);final=output/fingerprint
    expected={**payload,'bundle.json':raw}
    if final.exists():
        if final.is_symlink() or file_map(final)!=expected:raise PackageError('Existing immutable collection differs; preserved')
        return final,manifest
    stage=Path(tempfile.mkdtemp(prefix='.collection-',dir=output))
    try:
        for rel,content in expected.items():
            p=within(stage,rel);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(content)
        if file_map(stage)!=expected:raise PackageError('Staged collection differs')
        for entry in library_module(stage).resource_entries(stage,json.loads((root/'packages.json').read_text())):
            validate_package(stage/entry['source'],entry['name'],stage,entry['files'],entry['uses'])
        check_shared_links(stage, json.loads((root/'packages.json').read_text())['sharedFiles'])
        rename_new(stage,final)
    finally:
        if stage.exists():shutil.rmtree(stage)
    return final,manifest

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['check','build','verify'])
    parser.add_argument('--expected',help='Trusted collection fingerprint for verify')
    parser.add_argument('--root',type=Path,default=DEFAULT_ROOT)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(argv);root=args.root.resolve()
    if args.output and args.action!='build':parser.error('--output is only valid for build')
    if args.expected is not None and args.action!='verify':parser.error('--expected requires verify')
    try:
        if args.action=='verify':
            result=verify_bundle(root,args.expected)
        elif args.action=='build':
            path,record=build(root,args.output);result={'status':'PASS','action':'build','path':str(path),'fingerprint':record['fingerprint'],'files':len(record['files']),'sharedCopies':0}
        else:
            entries=load_manifest(root);data=check(root,entries);result={'status':'PASS','action':'check','skills':len(entries),'files':len(data),'sharedCopies':0}
        print(json.dumps(result,ensure_ascii=False));return 0
    except (PackageError,OSError,ValueError,KeyError,TypeError,UnicodeError,SyntaxError,RecursionError) as error:
        print(json.dumps({'status':'FAIL','action':args.action,'error':str(error)},ensure_ascii=False),file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())

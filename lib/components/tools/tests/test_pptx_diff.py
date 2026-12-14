"""Local stdlib fixtures exercise the public CLI. No Office app or network is required."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile

TOOLS = Path(__file__).resolve().parents[1]
SCRIPT = TOOLS / 'checks/pptx_diff.py'
RECEIPT = TOOLS / 'export/artifact_receipt.py'
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"')
# A valid single-pixel palette, image descriptor and LZW data. No delivered artwork.
HEADER = bytes.fromhex('47494638396101000100800000000000ffffff')
FRAME = bytes.fromhex('2c0000000001000100000202440100')
GIF = HEADER + FRAME * 2 + b';'


def rels(*rows):
    ns = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'
    items = []
    for rid, kind, target in rows:
        mode = ' TargetMode="External"' if target.startswith('https:') else ''
        items.append(f'<Relationship Id="{rid}" Type="{ns}{kind}" Target="{target}"{mode}/>')
    return ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + ''.join(items) + '</Relationships>')


def basic(order=(1, 2)):
    ids = ''.join(f'<p:sldId id="{255+n}" r:id="s{n}"/>' for n in order)
    files = {
        '[Content_Types].xml': '<Types/>',
        'ppt/presentation.xml': f'<p:presentation {NS}><p:sldIdLst>{ids}</p:sldIdLst>'
                                '<p:sldSz cx="12192000" cy="6858000"/></p:presentation>',
        'ppt/_rels/presentation.xml.rels': rels(*[(f's{n}', 'slide', f'slides/slide{n}.xml') for n in order]),
        'ppt/slideLayouts/slideLayout1.xml': f'<p:sldLayout {NS}/>',
        'ppt/slideLayouts/slideLayout2.xml': f'<p:sldLayout {NS} type="title"/>',
        'ppt/slideLayouts/_rels/slideLayout1.xml.rels': rels(('m', 'slideMaster', '../slideMasters/slideMaster1.xml')),
        'ppt/slideMasters/slideMaster1.xml': f'<p:sldMaster {NS}/>',
        'ppt/slideMasters/slideMaster2.xml': f'<p:sldMaster {NS}/>',
        'ppt/slideMasters/_rels/slideMaster1.xml.rels': rels(('th', 'theme', '../theme/theme1.xml')),
        'ppt/theme/theme1.xml': f'<a:theme {NS} name="Theme"/>',
        'ppt/notesSlides/notesSlide1.xml': f'<p:notes {NS}><a:t>private notes</a:t></p:notes>',
        'ppt/media/step.gif': GIF, 'ppt/media/orphan.gif': GIF,
    }
    for n in set(order):
        files[f'ppt/slides/slide{n}.xml'] = (
            f'<p:sld {NS}><p:cSld><p:spTree><p:sp><p:cNvPr id="1" name="text"/><a:t>line{n}</a:t></p:sp>'
            '<p:pic><p:cNvPr id="2" name="pic"/><a:blip r:embed="g"/><a:srcRect l="9"/></p:pic>'
            '<a:hlinkClick r:id="l"/></p:spTree></p:cSld><p:timing/></p:sld>')
        files[f'ppt/slides/_rels/slide{n}.xml.rels'] = rels(
            ('lt', 'slideLayout', '../slideLayouts/slideLayout1.xml'),
            ('n', 'notesSlide', '../notesSlides/notesSlide1.xml'),
            ('g', 'image', '../media/step.gif'),
            ('l', 'hyperlink', 'https://example.invalid/private-link'))
    return files


def pack(path, parts):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, body in parts.items():
            z.writestr(name, body)
    return path


class RevisionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.old = pack(self.root / 'old.pptx', basic())
        self.new = self.root / 'revision.pptx'

    def call(self, parts=None, *options, error=False):
        if parts is not None:
            pack(self.new, parts)
        before = {p: p.stat().st_mtime_ns for p in self.root.iterdir()}
        p = subprocess.run([sys.executable, '-B', SCRIPT, '--before', self.old, '--after', self.new, *options],
                           text=True, capture_output=True)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in self.root.iterdir()})
        self.assertEqual(p.returncode, 2 if error else 0, p.stderr)
        self.assertNotIn('private', p.stdout)
        if error:
            self.assertEqual(json.loads(p.stderr)['status'], 'INPUT_ERROR')
        else:
            output = json.loads(p.stdout)
            self.assertEqual(output['authorization'], 'NOT_PERFORMED')
            self.assertEqual(output['presentationAcceptance'], 'NOT_PERFORMED')
            return output

    def test_only_active_slides_layouts_and_media_count(self):
        v = basic()
        v['ppt/slides/slide5.xml'] = v['ppt/slides/slide2.xml']
        result = self.call(v)
        self.assertEqual(result['after']['slides'], 2)
        self.assertEqual(result['after']['unlistedSlideParts'], 1)
        self.assertEqual(result['after']['usedMasters'], 1)
        self.assertEqual(result['after']['usedLayouts'], 1)
        self.assertEqual(result['after']['media'], {'animatedGif': {'unique': 1, 'pages': [1, 2]}})
        self.assertEqual([p['changes'] for p in result['pairs']], [[], []])

    def test_insert_and_reorder_by_presentation_not_filenames(self):
        result = self.call(basic((2, 3, 1)))
        self.assertEqual([(p['before'], p['after']) for p in result['pairs']], [(1, 3), (2, 1)])
        self.assertEqual(result['unmatchedAfter'], [2])
        self.assertFalse(result['unmatchedBefore'])

    def test_deleted_and_reworked_pages_are_not_guessed(self):
        v = basic((1,))
        v['ppt/slides/slide1.xml'] = f'<p:sld {NS}><a:t>replacement</a:t></p:sld>'
        d = self.call(v)
        self.assertEqual(d['pairs'], [])
        self.assertEqual(d['unmatchedBefore'], [1, 2])
        self.assertEqual(d['unmatchedAfter'], [1])
        self.assertEqual(d['sameIdHints'][0]['via'], 'idOnly')
        result = self.call(v, '--map', '2:1')
        self.assertEqual(result['unmatchedBefore'], [1])
        self.assertIn('nativeObjects', result['pairs'][0]['changes'])

    def test_repeated_slides_and_duplicate_or_bad_map(self):
        v = basic()
        v['ppt/slides/slide2.xml'] = v['ppt/slides/slide1.xml']
        pack(self.old, v)
        self.assertEqual(self.call(v)['pairs'], [])
        self.call(v, '--map', '1:2', '--map', '2:2', error=True)
        for x in ('0:2', '3:1', '1:-1', 'x:2'):
            self.call(v, '--map', x, error=True)

    def test_identical_xml_cannot_hide_damage_through_other_parts(self):
        v = basic()
        v['ppt/media/step.gif'] = HEADER + FRAME + b';'
        v['ppt/notesSlides/notesSlide1.xml'] = f'<p:notes {NS}/>'
        v['ppt/slideMasters/slideMaster1.xml'] = f'<p:sldMaster {NS} show="0"/>'
        v['ppt/theme/theme1.xml'] = f'<a:theme {NS} name="Another"/>'
        rel = 'ppt/slides/_rels/slide1.xml.rels'
        v[rel] = v[rel].replace('private-link', 'private-other')
        result = self.call(v)
        self.assertEqual(result['missingMedia'][0]['kind'], 'animatedGif')
        self.assertEqual(result['after']['media']['staticGif']['pages'], [1, 2])
        p = result['pairs'][0]
        self.assertEqual(p['via'], 'slideXml')
        self.assertTrue({'theme', 'master', 'notes', 'links', 'media'}.issubset(p['changes']))
        self.assertNotIn('links', result['pairs'][1]['changes'])

    def test_partial_removal_preserves_other_uses_and_ignores_orphan_relationship(self):
        v = basic()
        p = 'ppt/slides/slide1.xml'
        v[p] = v[p].replace('<a:blip r:embed="g"/>', '')
        result = self.call(v)
        self.assertEqual(result['after']['media']['animatedGif']['pages'], [2])
        self.assertEqual(result['missingMedia'], [])
        self.assertIn('media', result['pairs'][0]['changes'])
        self.assertFalse(result['pairs'][1]['changes'])

    def test_text_same_crop_layer_playback_and_editability_change(self):
        v = basic()
        p = 'ppt/slides/slide1.xml'
        v[p] = v[p].replace('l="9"', 'l="7"').replace('id="1"', 'id="9"')
        v[p] = v[p].replace('<p:sp>', '<p:pic>').replace('</p:sp>', '</p:pic>')
        v[p] = v[p].replace('<p:timing/>', '<p:transition/>').replace('<a:hlinkClick r:id="l"/>', '')
        d = self.call(v)['pairs'][0]
        self.assertEqual(d['via'], 'text')
        self.assertTrue({'nativeObjects', 'stacking', 'crop', 'timing', 'transition', 'playback'}.issubset(d['changes']))

    def test_inherited_image_and_media_relationships(self):
        v = basic()
        owner = 'ppt/slideMasters/slideMaster1.xml'
        v[owner] = f'<p:sldMaster {NS}><a:blip r:embed="a"/></p:sldMaster>'
        v['ppt/slideMasters/_rels/slideMaster1.xml.rels'] = rels(('a', 'image', '../media/brand.png'))
        v['ppt/media/brand.png'] = b'placeholder'
        p = 'ppt/slides/slide1.xml'
        v[p] = v[p].replace('<p:timing/>', '<a:videoFile r:link="v"/><p:media r:embed="m"/>')
        rel = 'ppt/slides/_rels/slide1.xml.rels'
        extra = rels(('v', 'video', '../media/play.mp4'), ('m', 'media', '../media/play.mp4'))
        v[rel] = v[rel].split('</Relationships>')[0] + extra.split('>', 1)[1]
        v['ppt/media/play.mp4'] = b'structure only'
        result = self.call(v)['after']['media']
        self.assertEqual(result['video'], {'unique': 1, 'pages': [1]})
        self.assertEqual(result['image']['pages'], [1, 2])

    def test_invalid_links_xml_gif_and_archive_are_explicit_errors(self):
        key = 'ppt/slides/_rels/slide1.xml.rels'
        for target in ('../../../../media/file', '../media/not-there.gif'):
            v = basic()
            v[key] = v[key].replace('../media/step.gif', target)
            self.call(v, error=True)
        for name, content in (('../data', 'no'), ('ppt/media/step.gif', HEADER + b','),
                              ('ppt/presentation.xml', '<!DOCTYPE doc><doc/>'),
                              ('ppt/presentation.xml', '<doc'), ('ppt/slides/slide1.xml', '<doc/>'),
                              ('ppt/unknown.xml', ' ' * (8 * 1024 * 1024 + 1))):
            v = basic()
            v[name] = content
            self.call(v, error=True)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            with zipfile.ZipFile(pack(self.new, basic()), 'a') as z:
                z.writestr('ppt/media/step.gif', GIF)
        self.call(error=True)
        self.new.write_bytes(b'not office')
        self.call(error=True)
        self.new.unlink()
        self.new.symlink_to(self.old)
        self.call(error=True)

    def test_notes_text_excludes_numbers_and_observes_links(self):
        v = basic()
        note = 'ppt/notesSlides/notesSlide1.xml'
        markup = ('<p:sp><p:nvSpPr><p:nvPr><p:ph type="sldNum"/></p:nvPr></p:nvSpPr>'
                  '<a:t>1</a:t></p:sp><a:hlinkClick r:id="website"/>')
        v[note] = v[note].replace('</p:notes>', markup + '</p:notes>')
        rel = 'ppt/notesSlides/_rels/notesSlide1.xml.rels'
        v[rel] = rels(('website', 'hyperlink', 'https://example.invalid/private-first'))
        pack(self.old, v)
        v[rel] = v[rel].replace('first', 'second')
        d = self.call(v)
        self.assertEqual(d['before']['notesWithText'], [1, 2])
        self.assertIn('noteLinks', d['pairs'][0]['changes'])
        v[note] = v[note].replace('private notes', '')
        d = self.call(v)
        self.assertEqual(d['after']['notesWithText'], [])
        self.assertIn('notes', d['pairs'][0]['changes'])

    def test_unrelated_replacement_cannot_match_a_shared_asset_by_elimination(self):
        result = self.call(basic((1, 3)))
        self.assertEqual(result['unmatchedBefore'], [2])
        self.assertEqual(result['unmatchedAfter'], [2])

    def test_jump_target_checked_after_matching_renumbered_pages(self):
        v = basic((1, 2, 3))
        key = 'ppt/slides/_rels/slide1.xml.rels'
        v[key] = v[key].replace('/hyperlink"', '/slide"').replace(
            'https://example.invalid/private-link" TargetMode="External"', 'slide2.xml"')
        pack(self.old, v)
        a, b = 'ppt/slides/slide2.xml', 'ppt/slides/slide3.xml'
        v[a], v[b] = v[b], v[a]
        v['ppt/presentation.xml'] = basic((1, 3, 2))['ppt/presentation.xml']
        d = self.call(v)
        self.assertIn('links', d['pairs'][0]['changes'])
        v[key] = v[key].replace('slide2.xml', 'slide3.xml')
        self.assertNotIn('links', self.call(v)['pairs'][0]['changes'])
        v[b] = v[b].replace('line2', 'replacement')
        self.assertIn('linkTargetsUnverified', self.call(v)['pairs'][0]['changes'])

    def test_ignore_unused_layout_referenced_in_master_registry(self):
        v = basic()
        m = 'ppt/slideMasters/slideMaster1.xml'
        v[m] = f'<p:sldMaster {NS}><p:sldLayoutIdLst><p:sldLayoutId r:id="q"/></p:sldLayoutIdLst></p:sldMaster>'
        v['ppt/slideMasters/_rels/slideMaster1.xml.rels'] = rels(
            ('q', 'slideLayout', '../slideLayouts/slideLayout2.xml'))
        pack(self.old, v)
        v['ppt/slideLayouts/slideLayout2.xml'] = f'<p:sldLayout {NS} type="blank"/>'
        self.assertFalse(self.call(v)['pairs'][0]['changes'])
        v['ppt/slideLayouts/slideLayout1.xml'] = f'<p:sldLayout {NS} type="picTx"/>'
        self.assertIn('layout', self.call(v)['pairs'][0]['changes'])

    def test_theme_override_and_custom_show_follow_their_relationships(self):
        v = basic()
        v['ppt/presentation.xml'] = v['ppt/presentation.xml'].replace(
            '</p:presentation>', '<p:custShowLst><p:custShow><p:sldLst><p:sld r:id="s1"/>'
            '</p:sldLst></p:custShow></p:custShowLst></p:presentation>')
        key = 'ppt/slides/_rels/slide1.xml.rels'
        v[key] = v[key].replace('</Relationships>', rels(
            ('over', 'themeOverride', '../theme/override.xml')).split('>', 1)[1])
        v['ppt/theme/override.xml'] = f'<a:themeOverride {NS}/>'
        pack(self.old, v)
        v['ppt/theme/override.xml'] = f'<a:themeOverride {NS}><a:clrScheme/></a:themeOverride>'
        v['ppt/_rels/presentation.xml.rels'] = rels(
            ('s2', 'slide', 'slides/slide1.xml'), ('s1', 'slide', 'slides/slide2.xml'))
        v['ppt/presentation.xml'] = v['ppt/presentation.xml'].replace(
            'id="256" r:id="s1"', 'id="256" r:id="s2"').replace('id="257" r:id="s2"', 'id="257" r:id="s1"')
        d = self.call(v)
        self.assertTrue(d['showSettingsChanged'])
        self.assertIn('themeOverride', d['pairs'][0]['changes'])
        self.assertFalse(d['pairs'][1]['changes'])

    def test_missing_used_layout_registration_is_reported_separately(self):
        v = basic()
        m = 'ppt/slideMasters/slideMaster1.xml'
        v[m] = f'<p:sldMaster {NS}><p:sldLayoutIdLst><p:sldLayoutId r:id="lt"/></p:sldLayoutIdLst></p:sldMaster>'
        v['ppt/slideMasters/_rels/slideMaster1.xml.rels'] = rels(
            ('lt', 'slideLayout', '../slideLayouts/slideLayout1.xml'))
        pack(self.old, v)
        v[m] = f'<p:sldMaster {NS}/>'
        d = self.call(v)
        self.assertEqual(d['before']['unregisteredLayoutPages'], [])
        self.assertEqual(d['after']['unregisteredLayoutPages'], [1, 2])
        self.assertIn('layoutRegistered', d['pairs'][0]['changes'])

    def test_removing_file_still_used_by_another_page_fails(self):
        v = basic()
        p = 'ppt/slides/slide1.xml'
        v[p] = v[p].replace('<a:blip r:embed="g"/>', '')
        del v['ppt/media/step.gif']
        self.call(v, error=True)

    def test_partial_loss_checks_which_pages_still_use_the_content(self):
        v = basic((2, 1))
        page = 'ppt/slides/slide1.xml'
        v[page] = v[page].replace('<a:blip r:embed="g"/>', '')
        report = self.call(v)
        self.assertEqual(report['missingMedia'], [])
        self.assertEqual(report['before']['sharedMediaParts'][0]['pages'], [1, 2])
        self.assertEqual(report['after']['sharedMediaParts'], [])
        change, = report['mediaUseChanges']
        self.assertEqual(change['kind'], 'animatedGif')
        self.assertEqual(change['lostBefore'], [1])
        self.assertEqual(change['gainedAfter'], [])
        self.assertEqual(change['afterPages'], [1])
        self.assertEqual(change['beforePages'], [1, 2])
        self.assertEqual(self.call(basic((2, 1)))['mediaUseChanges'], [])
        pack(self.old, v)
        gain, = self.call(basic())['mediaUseChanges']
        self.assertEqual((gain['lostBefore'], gain['gainedAfter']), ([], [1]))

    def test_same_bytes_do_not_mean_same_part(self):
        v = basic()
        rel = 'ppt/slides/_rels/slide2.xml.rels'
        v[rel] = v[rel].replace('step.gif', 'orphan.gif')
        report = self.call(v)
        self.assertEqual(len(report['before']['sharedMediaParts']), 1)
        self.assertFalse(report['after']['sharedMediaParts'])
        self.assertFalse(report['mediaUseChanges'])
        self.assertFalse(report['missingMedia'])
        self.assertNotIn('step.gif', json.dumps(report))

    def test_unpaired_slides_do_not_prove_a_partial_loss(self):
        report = self.call(basic((2,)))
        self.assertEqual(report['unmatchedBefore'], [1])
        self.assertFalse(report['mediaUseChanges'])
        self.assertFalse(report['missingMedia'])

    def test_inherited_image_is_shared_but_repeated_local_reference_is_one_page(self):
        v = basic()
        p = 'ppt/slides/slide1.xml'
        v[p] = v[p].replace('<a:blip r:embed="g"/>', '<a:blip r:embed="g"/>' * 2)
        q = 'ppt/slides/slide2.xml'
        v[q] = v[q].replace('<a:blip r:embed="g"/>', '')
        v['ppt/slideLayouts/slideLayout1.xml'] = f'<p:sldLayout {NS}><a:blip r:embed="logo"/></p:sldLayout>'
        v['ppt/slideLayouts/_rels/slideLayout1.xml.rels'] = rels(
            ('m', 'slideMaster', '../slideMasters/slideMaster1.xml'), ('logo', 'image', '../media/logo.png'))
        v['ppt/media/logo.png'] = b'logo'
        share, = self.call(v)['after']['sharedMediaParts']
        self.assertEqual((share['kind'], share['pages']), ('image', [1, 2]))
        self.assertEqual(len(share['partKey']), 64)

    def test_external_video_not_hyperlink_or_unused_rel(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'
        v[page] = v[page].replace('<p:timing/>', '<a:videoFile r:link="vid"/>')
        rel = 'ppt/slides/_rels/slide1.xml.rels'
        v[rel] = v[rel].replace('</Relationships>', rels(
            ('vid', 'video', '../media/local.mp4'),
            ('unused', 'audio', 'https://example.invalid/private-sound')).split('>', 1)[1])
        v['ppt/media/local.mp4'] = b'clip'
        pack(self.old, v)
        v[rel] = v[rel].replace('../media/local.mp4"', 'https://example.invalid/private-v" TargetMode="External"')
        rep = self.call(v)
        self.assertFalse(rep['before']['externalMedia'])
        self.assertEqual(rep['after']['externalMedia'], {'video': [1]})
        self.assertEqual(rep['missingMedia'][0]['kind'], 'video')
        self.assertIn('links', rep['pairs'][0]['changes'])

    def test_table_edit_and_flattening_when_other_text_stays(self):
        v = basic()
        page = 'ppt/slides/slide2.xml'
        table = ('<p:graphicFrame><a:graphic>'
                 '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                 '<a:tbl><a:tr h="7"><a:tc/></a:tr></a:tbl>'
                 '</a:graphicData></a:graphic></p:graphicFrame>')
        v[page] = v[page].replace('</p:spTree>', table + '</p:spTree>')
        pack(self.old, v)
        v[page] = v[page].replace('h="7"', 'h="8"')
        rep = self.call(v)
        self.assertEqual(rep['before']['nativeTablePages'], [2])
        self.assertEqual(rep['after']['nativeTablePages'], [2])
        self.assertIn('tables', rep['pairs'][1]['changes'])
        self.assertNotIn('nativeObjects', rep['pairs'][1]['changes'])
        rep = self.call(basic())
        self.assertEqual(rep['after']['nativeTablePages'], [])
        self.assertIn('tables', rep['pairs'][1]['changes'])
        self.assertEqual(rep['pairs'][1]['objectCounts'][0]['tbl'], 1)

    def test_table_text_only_and_non_text_differences_are_distinct(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'
        block = ('<p:graphicFrame><a:graphic>'
                 '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                 '<a:tbl><a:tr h="10"><a:tc><a:txBody><a:p><a:r><a:t>private input</a:t>'
                 '</a:r></a:p></a:txBody></a:tc></a:tr></a:tbl>'
                 '</a:graphicData></a:graphic></p:graphicFrame>')
        v[page] = v[page].replace('</p:spTree>', block + '</p:spTree>')
        pack(self.old, v)
        original = v[page]
        for text, other in ((True, False), (False, True), (True, True)):
            with self.subTest(text=text, markup=other):
                v[page] = original
                if text:
                    v[page] = v[page].replace('private input', 'private revision')
                if other:
                    v[page] = v[page].replace('h="10"', 'h="17"')
                result = self.call(v, '--map', '1:1')
                pair = result['pairs'][0]
                self.assertEqual((pair['before'], pair['after']), (1, 1))
                self.assertIn('tables', pair['changes'])
                evidence = pair['tableEvidence']
                self.assertEqual(evidence['textChanged'], text)
                self.assertEqual(evidence['otherXmlChanged'], other)
                self.assertEqual(evidence['counts'], [1, 1])
                self.assertNotIn('tableEvidence', result['pairs'][1])
        signal = self.call(basic(), '--map', '1:1')['pairs'][0]['tableEvidence']
        self.assertEqual(signal['counts'], [1, 0])
        self.assertTrue(signal['otherXmlChanged'])

    def test_outside_table_text_and_run_boundaries(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'
        table = ('<p:graphicFrame><a:graphic>'
                 '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                 '<a:tbl><a:tr><a:tc><a:txBody><a:p><a:r><a:t>April</a:t>'
                 '</a:r></a:p></a:txBody></a:tc></a:tr></a:tbl>'
                 '</a:graphicData></a:graphic></p:graphicFrame>')
        original = v[page] = v[page].replace('</p:spTree>', table + '</p:spTree>')
        pack(self.old, v)
        for old, new in (('</a:tbl>', '</a:tbl>\n'), ('<a:tbl>', '\n<a:tbl>'),
                         ('<a:tr>', '<a:tr>\n  ')):
            with self.subTest(position=old):
                v[page] = original.replace(old, new)
                pair = self.call(v)['pairs'][0]
                self.assertIn('slideXml', pair['changes'])
                self.assertNotIn('tables', pair['changes'])
                self.assertNotIn('tableEvidence', pair)
        v[page] = original.replace('April', 'Ap</a:t></a:r><a:r><a:t>ril')
        result = self.call(v, '--map', '1:1')
        pair = result['pairs'][0]
        self.assertEqual(pair['before'], 1)
        self.assertFalse(pair['tableEvidence']['textChanged'])
        self.assertTrue(pair['tableEvidence']['otherXmlChanged'])

    def test_style_boundary_can_move_while_words_and_markup_are_identical(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'

        def table(left, right):
            return ('<p:graphicFrame><a:graphic>'
                    '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                    '<a:tbl><a:tr><a:tc><a:txBody><a:p>'
                    f'<a:r><a:t>{left}</a:t></a:r><a:r><a:rPr b="1"/><a:t>{right}</a:t></a:r>'
                    '</a:p></a:txBody></a:tc></a:tr></a:tbl>'
                    '</a:graphicData></a:graphic></p:graphicFrame>')

        base = v[page]
        v[page] = base.replace('</p:spTree>', table('时', '段表') + '</p:spTree>')
        pack(self.old, v)
        for end, text_changed in [('表', False), ('表格', True)]:
            with self.subTest(end=end):
                v[page] = base.replace('</p:spTree>', table('时段', end) + '</p:spTree>')
                result = self.call(v, '--map', '1:1')
                pair = result['pairs'][0]
                self.assertIn('tables', pair['changes'])
                evidence = pair['tableEvidence']
                self.assertEqual(evidence['textChanged'], text_changed)
                self.assertFalse(evidence['otherXmlChanged'])
                self.assertTrue(evidence['runValuesChanged'])
                self.assertNotIn('时段', json.dumps(result, ensure_ascii=False))

    def test_extension_named_table_is_not_a_native_table(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'
        v[page] = v[page].replace('</p:sld>', '<p:extLst><p:ext><x:tbl xmlns:x="urn:sample"/>'
                                 '<a:tbl/></p:ext></p:extLst></p:sld>')
        rep = self.call(v)
        self.assertFalse(rep['after']['nativeTablePages'])
        self.assertNotIn('tables', rep['pairs'][0]['changes'])
        self.assertNotIn('nativeObjects', rep['pairs'][0]['changes'])

    def test_grouped_strict_table(self):
        v = basic()
        page = 'ppt/slides/slide1.xml'
        nested = ('<p:grpSp><p:graphicFrame><a:graphic>'
                  '<a:graphicData uri="http://purl.oclc.org/ooxml/drawingml/table">'
                  '<a:tbl><a:tr><a:tc/></a:tr></a:tbl></a:graphicData>'
                  '</a:graphic></p:graphicFrame></p:grpSp>')
        v[page] = v[page].replace('</p:spTree>', nested + '</p:spTree>').replace(
            'http://schemas.openxmlformats.org/presentationml/2006/main',
            'http://purl.oclc.org/ooxml/presentationml/main').replace(
            'http://schemas.openxmlformats.org/drawingml/2006/main',
            'http://purl.oclc.org/ooxml/drawingml/main')
        rep = self.call(v)
        self.assertEqual(rep['after']['nativeTablePages'], [1])
        self.assertIn('tables', rep['pairs'][0]['changes'])

    def test_media_kind_does_not_depend_on_the_first_page(self):
        for suffix, mime, expected in [('3gp', '', 'video'), ('bin', 'audio/basic', 'audio'),
                                       ('bin', '', 'media')]:
            with self.subTest(suffix=suffix, mime=mime):
                v = basic()
                v['ppt/media/clip.' + suffix] = b'one clip'
                if mime:
                    v['[Content_Types].xml'] = (
                        '<Types><Default Extension="bin" ContentType="video/mp4"/>'
                        f'<Override PartName="/ppt/media/clip.bin" ContentType="{mime}"/></Types>')
                for n, label in [(1, 'video'), (2, 'media')]:
                    page = f'ppt/slides/slide{n}.xml'
                    rel = f'ppt/slides/_rels/slide{n}.xml.rels'
                    v[page] = v[page].replace('<p:timing/>', '<p:media r:embed="vid"/>')
                    extra = rels(('vid', label, '../media/clip.' + suffix))
                    v[rel] = v[rel].replace('</Relationships>', extra.split('>', 1)[1])
                pack(self.old, v)
                v['ppt/presentation.xml'] = basic((2, 1))['ppt/presentation.xml']
                rep = self.call(v)
                self.assertEqual(rep['before']['media'], rep['after']['media'])
                self.assertFalse(rep['missingMedia'] + rep['newMedia'] + rep['mediaUseChanges'])
                self.assertIn(expected, rep['after']['media'])
                self.assertTrue(all(not pair['changes'] for pair in rep['pairs']))

    def test_shared_office_limits_without_large_disk_fixture(self):
        with zipfile.ZipFile(pack(self.new, basic()), 'a', compression=zipfile.ZIP_DEFLATED) as z:
            with z.open('ppt/media/big.mp4', 'w') as stream:
                block = bytes(1024 * 1024)
                for _ in range(257):
                    stream.write(block)
        config = self.root / 'targets.json'
        config.write_text(json.dumps({'schema': 1, 'files': [{'path': self.new.name, 'kind': 'pptx'}]}))
        cmd = [sys.executable, '-B', RECEIPT, '--artifact-root', self.root, '--input', config]
        result = subprocess.run(cmd, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['files'][0]['metadata']['slideParts'], 2)
        self.call()
        with zipfile.ZipFile(self.new, 'a', compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr('ppt/too-large.xml', b'x' * (8 * 1024 * 1024 + 1))
        result = subprocess.run(cmd, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('XML size', json.loads(result.stderr)['error'])


if __name__ == '__main__':
    unittest.main()

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[4]
CLI = ROOT / 'lib/components/tools/projections/library_view.py'
GUIDE = Path('lib/catalog/registry/library-map.json')
METHOD = 'lib/methods/engineering/engineering-evidence.md'


class LibraryMapTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.guide = json.loads((ROOT / GUIDE).read_text())
        self.put(GUIDE, self.guide)
        self.put(METHOD, '# 核验')
        entries = []
        for name in self.guide['cards']:
            base = f'skills/{name}'
            entries.append({'name': name, 'role': 'main', 'source': base, 'resources': 'RESOURCES.md'})
            self.put(f'{base}/SKILL.md', f'---\nname: {name}\ndescription: "{name} 用途"\n---')
            self.put(f'{base}/agents/openai.yaml', f'interface:\n  display_name: "{name} 中文"\n')
            declaration = {'schema': 1, 'files': ['SKILL.md', 'agents/openai.yaml', 'RESOURCES.md'],
                           'uses': [METHOD] if name == '507-build' else []}
            self.put(f'{base}/RESOURCES.md', '```json\n' + json.dumps(declaration) + '\n```\n')
        self.put('packages.json', {'schema': 3, 'skills': entries})
        self.consumer = {'skillId': '507-build', 'when': '验证操作是否完成时'}
        self.catalog = {'methods': [{'source': METHOD, 'title': '核验', 'consumers': [self.consumer]}], 'components': []}
        self.put('catalog.json', self.catalog)
        history = []
        for name, consumers in [('507-fix', ['507-build']), ('507-coach', [])]:
            archived = f'archive/legacy/common/{name}/SKILL.md'
            self.put(archived, f'---\nname: {name}\n---')
            history.append({'id': name, 'source': archived, 'group': 'common', 'reason': name,
                            'decision': 'merge' if consumers else 'drop', 'consumers': consumers,
                            'targets': [METHOD] if consumers else [], 'retained': consumers, 'dropped': [],
                            'verification': 'source fixture'})
        self.put('decisions.json', {'legacy': history, 'date': '2026-11-23', 'historicalPlanning': {}, 'pending': []})

    def put(self, relative, value):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))

    def run_cli(self, *extra):
        return subprocess.run([sys.executable, '-B', str(CLI), '--source-root', '.', '--packages', 'packages.json',
                               '--catalog', 'catalog.json', '--dispositions', 'decisions.json', '--library-map', *extra],
                              cwd=self.root, capture_output=True, text=True, check=False)

    def assert_error(self, *fragments):
        result = self.run_cli()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertEqual(result.stdout, '')
        for fragment in fragments:
            self.assertIn(fragment, json.loads(result.stderr)['error'])

    def test_source_to_renderer_model_and_backlinks(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        model = json.loads(result.stdout)
        self.assertEqual(model['kind'], 'library-map')
        data = model['data']
        self.assertEqual(set(data), {'lanes', 'crosscutting', 'recipes', 'skills', 'resources', 'legacy', 'previousLabels'})
        self.assertEqual(data['previousLabels']['507-执行'], '507-build')
        self.assertEqual((len(data['lanes']), len(data['recipes']), len(data['skills'])), (4, 6, 25))
        self.assertEqual(set(data['crosscutting']), {'507-peer-review', '507-visual-explain'})
        by_name = {row['name']: row for row in data['skills']}
        build = by_name['507-build']
        self.assertEqual(set(build), {'name', 'role', 'displayName', 'description', 'skip', 'input', 'authority', 'stop',
                                      'examples', 'upstream', 'downstream', 'resources', 'aliases'})
        self.assertEqual((build['description'], build['displayName']), ('507-build 用途', '507-build 中文'))
        for name, card in self.guide['cards'].items():
            self.assertEqual(by_name[name]['examples'], card['examples'])
        self.assertEqual(build['aliases'], ['507-fix'])
        self.assertEqual(build['resources'], [METHOD])
        self.assertEqual(data['resources'], [{'source': METHOD, 'kind': 'methods', 'title': '核验', 'consumers': ['507-build'],
                                              'when': {'507-build': '验证操作是否完成时'}}])
        self.assertIn({'id': '507-coach', 'reason': '507-coach', 'decision': 'drop', 'consumers': []}, data['legacy'])
        for recipe in data['recipes']:
            for before, after in zip(recipe['steps'], recipe['steps'][1:]):
                self.assertIn(after, by_name[before]['downstream'])
                self.assertIn(before, by_name[after]['upstream'])

    def test_method_condition_and_manifest_role_are_projected(self):
        self.consumer['when'] = '仅复验提交结果时'
        self.put('catalog.json', self.catalog)
        manifest = json.loads((self.root / 'packages.json').read_text())
        next(s for s in manifest['skills'] if s['name'] == '507-build')['role'] = 'secondary'
        self.put('packages.json', manifest)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)['data']
        self.assertEqual(data['resources'][0]['when'], {'507-build': '仅复验提交结果时'})
        self.assertEqual(next(s for s in data['skills'] if s['name'] == '507-build')['role'], 'secondary')

    def test_missing_or_invalid_condition_names_method_and_consumer(self):
        invalid = ['507-build', {'skillId': '507-build'}]
        invalid.extend({'skillId': '507-build', 'when': value} for value in ('  ', None, False, 2, []))
        for consumer in invalid:
            with self.subTest(consumer=consumer):
                self.catalog['methods'][0]['consumers'] = [consumer]
                self.put('catalog.json', self.catalog)
                self.assert_error('when', METHOD, '507-build')

    def test_unknown_step_rejected(self):
        self.guide['recipes'][0]['steps'][1] = '507-do'
        self.put(GUIDE, self.guide)
        self.assert_error('unknown or missing map skill')

    def test_duplicate_lane_membership_rejected(self):
        self.guide['lanes'][0]['groups'][0]['skills'][0] = self.guide['crosscutting'][0]
        self.put(GUIDE, self.guide)
        self.assert_error('partition')

    def test_group_membership_must_be_complete_and_unique(self):
        groups = self.guide['lanes'][0]['groups']
        removed = groups[0]['skills'].pop()
        self.put(GUIDE, self.guide)
        self.assert_error('partition', removed)
        groups[0]['skills'].append(removed)
        groups[1]['skills'].append(removed)
        self.put(GUIDE, self.guide)
        self.assert_error('partition', removed)

    def test_group_structure_rejects_obsolete_or_empty_groups(self):
        lane = self.guide['lanes'][0]
        groups = lane.pop('groups')
        lane['skills'] = [s for g in groups for s in g['skills']]
        self.put(GUIDE, self.guide)
        self.assert_error('invalid map group')
        del lane['skills']
        for replacement in [[], [{'title': ' ', 'skills': ['507-what']}], [groups[0], groups[0]]]:
            with self.subTest(replacement=replacement):
                lane['groups'] = replacement
                self.put(GUIDE, self.guide)
                self.assert_error('map group')

    def test_invalid_examples_rejected(self):
        card = self.guide['cards']['507-build']
        for value in (None, '单句', [], ['有效', ' '], ['有效', {}], ['重复', '重复']):
            with self.subTest(examples=value):
                card['examples'] = value
                self.put(GUIDE, self.guide)
                self.assert_error('invalid map card examples', '507-build')

    def test_missing_examples_and_missing_card_rejected(self):
        del self.guide['cards']['507-build']['examples']
        self.put(GUIDE, self.guide)
        self.assert_error('invalid map card', '507-build')
        del self.guide['cards']['507-build']
        self.put(GUIDE, self.guide)
        self.assert_error('map cards differ')

    def test_stale_consumers_and_missing_method_rejected(self):
        for consumers in [[], [self.consumer, self.consumer]]:
            with self.subTest(consumers=consumers):
                self.catalog['methods'][0]['consumers'] = consumers
                self.put('catalog.json', self.catalog)
                self.assert_error('resource consumers differ')
        self.catalog['methods'][0]['consumers'] = [self.consumer]
        self.put('catalog.json', self.catalog)
        (self.root / METHOD).unlink()
        self.assert_error('missing source')

    def test_index_mode_remains_separate(self):
        result = self.run_cli('--emit-index')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')

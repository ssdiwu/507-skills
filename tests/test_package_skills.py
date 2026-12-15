"""Enforce direct shared dependencies, no private copies and safe immutable collections.

The user replaced per-skill self-contained copies with one explicit shared core.
The former copy/sync rollback tests are superseded by no-copy and read-only
collection checks; path, identity, source integrity and output protection remain.
"""
import hashlib
import re
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/'scripts/package_skills.py'
spec=importlib.util.spec_from_file_location('packager',SCRIPT);pack=importlib.util.module_from_spec(spec);spec.loader.exec_module(pack)
class CollectionTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)/'collection';self.root.mkdir()
  config=json.loads((ROOT/'packages.json').read_text())
  paths={e['source']+'/'+p for e in pack.load_manifest(ROOT) for p in e['files']}|set(config['sharedFiles'])|{'packages.json','lib/catalog/catalog.json',pack.DISPOSITIONS,*pack.ENTRY_DOCUMENTS}
  paths|={path.relative_to(ROOT).as_posix() for directory in pack.MAINTAINED_DOCUMENT_ROOTS for path in (ROOT/directory).rglob('*.md')}
  decisions=json.loads((ROOT/pack.DISPOSITIONS).read_text());paths|={r['source'] for r in decisions.get('retired',[]) if 'sourceRevision' not in r}
  for rel in paths:
   q=self.root/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/rel,q)
  for rel in pack.ENTRY_DOCUMENTS:
   if rel=='lib/README.md':
    continue
   (self.root/rel).write_text('# Entry fixture\n\n[external](https://example.com) [anchor](#entry-fixture)\n')
  for directory in pack.MAINTAINED_DOCUMENT_ROOTS:
   for source in (ROOT/directory).rglob('*.md'):
    relative=source.relative_to(ROOT)
    (self.root/relative).write_text('# Maintained documentation fixture\n')
 def call(self,action='check',ok=True,extra=()):
  r=subprocess.run([sys.executable,str(SCRIPT),action,'--root',str(self.root),*map(str,extra)],cwd=self.tmp.name,capture_output=True,text=True)
  self.assertEqual(r.returncode,0 if ok else 1,r.stdout+r.stderr);return json.loads(r.stdout if ok else r.stderr)
 def manifest(self,change):
  p=self.root/'packages.json';d=json.loads(p.read_text());change(d);p.write_text(json.dumps(d,ensure_ascii=False))
 def resource(self,name,change):
  p=self.root/'skills'/name/'RESOURCES.md';raw=p.read_text()
  start=raw.index('```json\n')+len('```json\n');end=raw.index('\n```',start)
  data=json.loads(raw[start:end]);change(data)
  p.write_text(raw[:start]+json.dumps(data,ensure_ascii=False,indent=2)+raw[end:])
 def test_invalid_map_cannot_ship_with_a_valid_index(self):
  path=self.root/'lib/catalog/registry/library-map.json'
  guide=json.loads(path.read_text())
  guide['crosscutting'].append('507-design')
  path.write_text(json.dumps(guide,ensure_ascii=False))
  output=self.root.parent/'bad-map'
  result=self.call('build',ok=False,extra=['--output',output])
  self.assertIn('partition',result['error'])
  self.assertFalse(output.exists())
 def test_each_skill_has_a_separate_resource_declaration(self):
  config=json.loads((self.root/'packages.json').read_text())
  for entry in config['skills']:
   self.assertTrue((self.root/entry['source']/'RESOURCES.md').is_file(),entry['name'])
   self.assertNotIn('files',entry);self.assertNotIn('uses',entry)
 def test_verify_clean_bundle_without_executing_its_scripts(self):
  built=self.call('build');root=Path(built['path']);fingerprint=built['fingerprint']
  def check(*args,ok=True):
   return self.call('verify',ok=ok,extra=['--root',root,*args])
  self.assertTrue(check('--expected',fingerprint)['expectedMatched'])
  self.assertFalse(check()['expectedMatched'])
  self.assertIn('fingerprint',check('--expected','0'*64,ok=False)['error'])
  target=root/'lib/components/tools/projections/library_view.py'
  original=target.read_bytes()
  target.write_text("raise SystemExit('never run this')\n")
  self.assertIn('digest mismatch',check(ok=False)['error'])
  # Even when the caller trusts a self-consistent bundle, verification must never import its code.
  meta=root/'bundle.json';raw=meta.read_bytes();manifest=json.loads(raw)
  manifest['files'][target.relative_to(root).as_posix()]=hashlib.sha256(target.read_bytes()).hexdigest()
  manifest['fingerprint']=pack.collection_fingerprint(manifest['files'])
  meta.write_text(json.dumps(manifest))
  self.assertIn('fingerprint',check('--expected',fingerprint,ok=False)['error'])
  self.assertTrue(check('--expected',manifest['fingerprint'])['expectedMatched'])
  meta.write_bytes(raw)
  target.unlink()
  self.assertIn('Missing file',check(ok=False)['error'])
  target.symlink_to(self.root/'packages.json')
  self.assertIn('Symlink',check(ok=False)['error'])
  target.unlink();target.write_bytes(original)
  extra=root/'unexpected.txt';extra.write_text('unlisted')
  self.assertIn('Unexpected file',check(ok=False)['error'])
  extra.unlink()
  meta=root/'bundle.json';raw=meta.read_text()
  for invalid in ('{}','{"schema":3,"schema":3}',raw.replace('"schema": 3','"schema": 3.0')):
   meta.write_text(invalid)
   self.assertEqual(check(ok=False)['status'],'FAIL')
  meta.write_text(raw)
  self.assertEqual(check('--expected',fingerprint)['files'],built['files'])

 def test_build_belongs_to_task_directory(self):
  result=self.call('build')
  self.assertTrue(Path(result['path']).parent.samefile(Path(self.tmp.name)/'dist'))
  self.assertIn('overlaps source',self.call('build',ok=False,extra=['--output',self.root/'dist'])['error'])
  self.assertFalse((self.root/'dist').exists())
 def test_collection_checks_and_never_writes_or_creates_copies(self):
  before=pack.file_map(self.root/'skills');r=self.call();self.assertEqual(r['sharedCopies'],0);self.assertEqual(pack.file_map(self.root/'skills'),before)
  for path in (self.root/'skills').rglob('*'):
   self.assertNotIn(path.suffix,['.py','.ts','.tsx','.js','.mjs','.css']);self.assertNotEqual(path.name,'runtime')
 def test_private_component_rejected_even_if_declared(self):
  for name in ['507-adapt','507-ui-demo','507-track']:
   p=self.root/'skills'/name/'runtime/private.tsx';p.parent.mkdir();p.write_text('export default null')
   self.resource(name,lambda d:d['files'].append('runtime/private.tsx'))
   self.assertIn('prohibited',self.call(ok=False)['error']);p.unlink();p.parent.rmdir()
   self.resource(name,lambda d:d['files'].remove('runtime/private.tsx'))
 def test_shared_copy_header_is_rejected_in_a_text_file(self):
  p=self.root/'skills/507-adapt/references/copied.md';p.parent.mkdir(exist_ok=True);p.write_text('<!-- Generated by 507 package_skills; source=lib/example.md -->')
  self.resource('507-adapt',lambda d:d['files'].append('references/copied.md'))
  self.assertIn('copied shared resource',self.call(ok=False)['error'])
 def test_unmarked_shared_text_copy_and_metadata_spoof_are_rejected(self):
  p=self.root/'skills/507-ui-demo/references/copied.md';p.write_bytes((self.root/'lib/methods/evidence-and-decisions/evidence.md').read_bytes())
  self.resource('507-ui-demo',lambda d:d['files'].append('references/copied.md'))
  self.assertIn('verbatim shared text',self.call(ok=False)['error']);p.unlink()
  self.resource('507-ui-demo',lambda d:d['files'].remove('references/copied.md'))
  meta=self.root/'skills/507-ui-demo/agents/openai.yaml';original=meta.read_text()
  for altered in [original.replace('interface:', 'not_interface:'),original.replace('$507-ui-demo','$other')+'\n# $507-ui-demo\n']:
   meta.write_text(altered);self.call(ok=False)
  meta.write_text(original)
 def test_missing_shared_dependency_fails_instead_of_copying_or_falling_back(self):
  before=pack.file_map(self.root/'skills');(self.root/'lib/components/visual/views/Artifact.tsx').unlink()
  self.assertIn('Missing file',self.call(ok=False)['error']);self.assertEqual(pack.file_map(self.root/'skills'),before)
 def test_build_refuses_bad_sources_and_preserves_existing_delivery(self):
  output=Path(self.tmp.name)/'delivery'
  bundle=Path(self.call('build',extra=['--output',output])['path']);before=pack.file_map(bundle)
  progress=self.root/'PROGRESS.md';original_progress=progress.read_text()
  progress.write_text('First paragraph line.\n[broken](missing.md)\n')
  self.assertEqual(self.call('build',ok=False,extra=['--output',output])['error'],
                   'Missing entry document link: PROGRESS.md:2 -> missing.md')
  self.assertEqual({path.name for path in output.iterdir()},{bundle.name})
  self.assertEqual(pack.file_map(bundle),before)
  progress.write_text(original_progress)
  manifest_path=self.root/'skills/507-ui-demo/RESOURCES.md';original=manifest_path.read_bytes()
  for case in ['private-code','marked-copy','unmarked-copy','missing-dependency']:
   with self.subTest(case=case):
    target=self.root/'skills/507-ui-demo/references/reintroduced.md';removed=None
    if case=='missing-dependency':
     target=self.root/'lib/components/visual/views/Artifact.tsx';removed=target.read_bytes();target.unlink()
    else:
     rel='references/reintroduced.md'
     if case=='private-code':rel='references/reintroduced.tsx';target=self.root/'skills/507-ui-demo'/rel;raw=b'export default null'
     elif case=='marked-copy':raw=b'<!-- Generated by 507 package_skills; source=lib/example.md -->'
     else:raw=(self.root/'lib/methods/evidence-and-decisions/evidence.md').read_bytes()
     target.write_bytes(raw)
     self.resource('507-ui-demo',lambda d:d['files'].append(rel))
    try:
     failure=self.call('build',ok=False,extra=['--output',output]);self.assertEqual(failure['status'],'FAIL')
     expected={'private-code':'private executable/component/runtime','marked-copy':'copied shared resource','unmarked-copy':'verbatim shared text','missing-dependency':'Missing file'}
     self.assertIn(expected[case],failure['error'])
     self.assertEqual({p.name for p in output.iterdir()},{bundle.name})
     self.assertEqual(pack.file_map(bundle),before)
    finally:
     if removed is not None:target.write_bytes(removed)
     else:target.unlink()
     manifest_path.write_bytes(original)
 def test_actual_shared_reference_requires_a_declared_dependency_at_build(self):
  output=Path(self.tmp.name)/'delivery'
  bundle=Path(self.call('build',extra=['--output',output])['path']);before=pack.file_map(bundle)
  dependency='lib/methods/design/reading-page.md'
  self.resource('507-adapt',lambda d:d['uses'].remove(dependency))
  failure=self.call('build',ok=False,extra=['--output',output])
  self.assertIn('Undeclared direct shared reference',failure['error']);self.assertIn(dependency,failure['error'])
  self.assertEqual({p.name for p in output.iterdir()},{bundle.name});self.assertEqual(pack.file_map(bundle),before)
 def test_declared_materials_and_private_implementations_cannot_be_whitelisted(self):
  for rel in ['assets/reference.png','references/raw.pdf','references/archive.zip','references/export.html','scripts/own.py']:
   with self.subTest(path=rel):
    path=self.root/'skills/507-ui-demo'/rel;path.parent.mkdir(exist_ok=True);path.write_bytes(b'synthetic material')
    self.resource('507-ui-demo',lambda d:d['files'].append(rel))
    self.assertIn('prohibited',self.call(ok=False)['error'])
    path.unlink();self.resource('507-ui-demo',lambda d:d['files'].remove(rel))
 def test_material_in_skills_collection_root_is_not_ignored(self):
  p=self.root/'skills/customer.pdf';p.write_bytes(b'synthetic material')
  self.assertIn('customer.pdf',self.call(ok=False)['error'])
 def test_missing_declared_file_and_extra_file_are_both_located(self):
  p=self.root/'skills/507-ui-demo/agents/openai.yaml';raw=p.read_bytes();p.unlink()
  error=self.call(ok=False)['error'];self.assertIn('507-ui-demo',error);self.assertIn('agents/openai.yaml',error);p.write_bytes(raw)
  q=self.root/'skills/507-ui-demo/unlisted.md';q.write_text('not a declared reference')
  self.assertIn('unlisted.md',self.call(ok=False)['error'])
 def test_missing_resource_declaration_and_nonexistent_declared_dependency_fail(self):
  p=self.root/'skills/507-ui-demo/RESOURCES.md';raw=p.read_bytes();p.unlink()
  self.assertIn('RESOURCES.md',self.call(ok=False)['error']);p.write_bytes(raw)
  self.resource('507-ui-demo',lambda d:d['uses'].append('lib/not-present.md'))
  self.assertIn('507-ui-demo',self.call(ok=False)['error'])
 def test_registry_cannot_compete_with_resource_declarations(self):
  self.manifest(lambda d:d['skills'][0].update(files=['SKILL.md']))
  self.assertIn('without duplicate files/uses',self.call(ok=False)['error'])
 def test_resource_declaration_is_strict_and_is_not_treated_as_a_shared_copy(self):
  p=self.root/'skills/507-ui-demo/RESOURCES.md';before=p.read_text()
  for body in ['{}','{"schema":1,"files":[],"uses":[],"uses":[]}','{"schema":1,"files":["SKILL.md","RESOURCES.md","agents/openai.yaml"],"uses":"not a list"}']:
   p.write_text('# Invalid declaration\n```json\n'+body+'\n```\n');self.call(ok=False)
  p.write_text(before+'\n```json\n{}\n```\n');self.assertIn('exactly one',self.call(ok=False)['error'])
  p.write_text(before);self.call()
 def test_unknown_dependency_and_unsafe_path_rejected(self):
  for rel in ['lib/components/missing.py','../escape.py','/tmp/external.py']:
   self.resource('507-skill',lambda d:d['uses'].append(rel));self.call(ok=False)
   self.resource('507-skill',lambda d:d['uses'].remove(rel))
 def test_malformed_manifest_returns_json_error_without_traceback(self):
  p=self.root/'packages.json';before=p.read_text()
  for raw in ['[]','null','{"schema":2,"system":"507-layered-capabilities","sharedRoot":"lib","skills":[7]}']:
   p.write_text(raw);self.assertEqual(self.call(ok=False)['status'],'FAIL')
  p.write_text(before)
 def test_shared_root_and_old_copy_schema_rejected(self):
  self.manifest(lambda d:d.update(schema=1));self.call(ok=False)
 def test_skill_identity_duplicate_or_unknown_rejected(self):
  for value in ['507-what','507-unknown']:
   old=json.loads((self.root/'packages.json').read_text());self.manifest(lambda d:d['skills'][0].update(name=value));self.call(ok=False)
   (self.root/'packages.json').write_text(json.dumps(old))
 def test_roles_and_names_are_validated_independently_of_collection_size(self):
  self.assertEqual(pack.skill_names([{'name':'507-sample','role':'main'},
                                    {'name':'507-sample-plan','role':'secondary'}]),
                   {'507-sample','507-sample-plan'})
  for entries in ([],[{'name':'507-sample-plan','role':'main'}],
                  [{'name':'507-sample','role':'secondary'}],
                  [{'name':'507-sample-plan-draft','role':'secondary'}],
                  [{'name':['507-sample'],'role':'main'}],
                  [{'name':'507-sample','role':[]}],
                  [{'name':'507-sample','role':'main'}]*2):
   with self.subTest(entries=entries),self.assertRaises(pack.PackageError):
    pack.skill_names(entries)
  actual=self.call()
  self.assertEqual(actual['skills'],len(list((self.root/'skills').glob('*/SKILL.md'))))
  self.manifest(lambda d:d['skills'].pop())
  self.assertIn('skill directory',self.call(ok=False)['error'])

 def test_role_mismatch_does_not_reach_the_renderer(self):
  self.manifest(lambda d:d['skills'][0].update(role='secondary'))
  self.assertIn('role or name',self.call(ok=False)['error'])

 def test_reference_cycle_without_a_reading_path_is_rejected(self):
  name='507-track'
  base=self.root/'skills'/name
  for here,there in [('a','b'),('b','a')]:
   (base/'references'/(here+'.md')).write_text(f'[next]({there}.md)\n')
  self.resource(name,lambda d:d['files'].extend(['references/a.md','references/b.md']))
  self.assertIn('unreachable from SKILL.md',self.call(ok=False)['error'])
  p=base/'SKILL.md';p.write_text(p.read_text()+'\n[when needed](references/a.md)\n')
  pack.load_manifest(self.root)

 def test_a_declared_method_alone_is_not_a_reading_path(self):
  p=self.root/'skills/507-build/references/component-reuse.md'
  original=p.read_text()
  changed,count=re.subn(r'(?<!!)\[[^\]]*\]\([^)]*/apple-interaction\.md\)',lambda m:'!'+m[0],original)
  self.assertGreater(count,0)
  p.write_text(changed)
  self.assertIn('unreachable from SKILL.md',self.call(ok=False)['error'])
  p.write_text('\n'.join(line for line in original.splitlines() if 'apple-interaction.md' not in line))
  error=self.call(ok=False)['error']
  self.assertIn('unreachable from SKILL.md',error)
  self.assertIn('apple-interaction.md',error)

 def test_unregistered_skill_or_file_rejected(self):
  p=self.root/'skills/507-ui-demo/private.js';p.write_text('bad');self.call(ok=False);p.unlink()
  q=self.root/'skills/507-extra';q.mkdir();self.call(ok=False)
 def test_symlink_in_skill_or_shared_source_is_rejected(self):
  for rel in ['skills/507-adapt/SKILL.md','lib/components/visual/views/Artifact.tsx']:
   p=self.root/rel;raw=p.read_bytes();saved=Path(self.tmp.name)/'saved';saved.write_bytes(raw);p.unlink();p.symlink_to(saved);self.assertIn('Symlink',self.call(ok=False)['error']);p.unlink();p.write_bytes(raw)
 def test_stale_contract_index_is_detected(self):
  p=self.root/'skills/507-adapt/SKILL.md';p.write_text(p.read_text()+'\nScoped contract change.\n');self.assertIn('Stale skill-entry',self.call(ok=False)['error'])
 def test_entry_document_relative_links_are_checked_with_locations(self):
  progress=self.root/'PROGRESS.md';original=progress.read_text()
  for path in ['lib/methods/prompt-instruction-audit.md','lib/skill-resource-map.md']:
   with self.subTest(path=path):
    progress.write_text(original+f'\n[historical broken entry link]({path})\n')
    error=self.call(ok=False)['error']
    self.assertEqual(error,f'Missing entry document link: PROGRESS.md:{original.count(chr(10))+2} -> {path}')
  progress.write_text(original+'\n[broken entry link](lib/missing-entry.md)\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n```md\nThis is a code example:\n[code example](lib/missing-entry.md)\n```\n`[inline code](lib/missing-entry.md)`\n[unused reference]: lib/missing-entry.md\n')
  self.call()
  progress.write_text(original+'\n> ```md\n> [example](lib/missing-entry.md)\n> ```\n\n- ```md\n  [example](lib/missing-entry.md)\n  ```\n')
  self.call()
  progress.write_text(original+'\n![alt [text](lib/missing-entry.md)](https://example.com/image.png)\n')
  self.call()
  progress.write_text(original+'\n[Guide] (lib/missing-entry.md)\n\n    [indented code](lib/missing-entry.md)\n')
  self.call()
  progress.write_text(original+'\n`single marker\n\n[visible broken link](lib/missing-entry.md)\n\nanother marker`\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\nRun `check` and read [guide](lib/missing-entry.md).\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\nRun `check`, read [guide](lib/missing-entry.md), then run `build`.\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`[code example](lib/missing-entry.md)\n2. continued`\n')
  self.call()
  progress.write_text(original+'\n`single\n[visible before divider](lib/missing-entry.md)\n***\n` another marker\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\nA literal ` and [guide](lib/missing-entry.md).\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`[code example](lib/missing-entry.md)\\`\n')
  self.call()
  progress.write_text(original+'\n`[code example](lib/missing-entry.md)\nclosing`<!-- comment -->\n')
  self.call()
  progress.write_text(original+'\n`single\n[visible after opener](lib/missing-entry.md)\n<!-- ` -->\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`single\n[visible after opener](lib/missing-entry.md)\n> ` -->\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`single\n[visible before comment](lib/missing-entry.md)\n<!-- comment\n` -->\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`single\n[visible before comment](lib/missing-entry.md)\n<!-- comment\n-->\n`\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`single\n[visible before comment](lib/missing-entry.md)\n<!-- note -->\n`\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n`single\n[visible before quote](lib/missing-entry.md)\n> `\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n> `[quoted code](lib/missing-entry.md)\n> closes`\n')
  self.call()
  progress.write_text(original+'\n> `[quoted code](lib/missing-entry.md)\ncloses`\n')
  self.call()
  progress.write_text(original+'\n> `single\n> [visible outer quote](lib/missing-entry.md)\n>> `\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n## Example `[guide](lib/missing-entry.md)`\n')
  self.call()
  progress.write_text(original+'\n`<!--`\n\n[visible after inline code](lib/missing-entry.md)\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n    <!--\n    [indented code](lib/missing-entry.md)\n\n[visible after indented code](lib/missing-entry.md)\n')
  visible_line=progress.read_text().splitlines().index('[visible after indented code](lib/missing-entry.md)')+1
  self.assertIn(f'PROGRESS.md:{visible_line} -> lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n-   list item `code\n    [list continuation code](lib/missing-entry.md)\n    closing`\n')
  self.call()
  progress.write_text(original+'\n- `\n- [visible list link](lib/missing-entry.md)\n- `\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n# `\n[visible heading link](lib/missing-entry.md)\n# `\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n<!--\n~~~\n-->\n[visible broken link](lib/missing-entry.md)\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n```html\n<!--\n```\n[visible after code](lib/missing-entry.md)\n\n<!-- ordinary comment -->\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n-   list item\n\n    [list link](lib/missing-entry.md)\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n-   list item\n\n        [list code](lib/missing-entry.md)\n')
  self.call()
  progress.write_text(original+'\n    - [indented code list](lib/missing-entry.md)\n')
  self.call()
  progress.write_text(original+'\n-   list item\n\n    ~~~md\n    [fenced list code](lib/missing-entry.md)\n    ~~~\n')
  self.call()
  progress.write_text(original+'\n\t[tab indented code](lib/missing-entry.md)\n')
  self.call()
  progress.write_text(original+'\n-   list item\n\n~~~md\n[standalone fence](lib/missing-entry.md)\n~~~\n\n[after fence](lib/missing-entry.md)\n')
  trailing_line=progress.read_text().splitlines().index('[after fence](lib/missing-entry.md)')+1
  self.assertIn(f'PROGRESS.md:{trailing_line} -> lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n-   list item\n\n    ~~~md\n    [list fence code](lib/missing-entry.md)\n[after unclosed list fence](lib/missing-entry.md)\n')
  trailing_line=progress.read_text().splitlines().index('[after unclosed list fence](lib/missing-entry.md)')+1
  self.assertIn(f'PROGRESS.md:{trailing_line} -> lib/missing-entry.md',self.call(ok=False)['error'])
  progress.write_text(original+'\n-   parent item\n\n    - nested item\n\n    [parent list link](lib/missing-entry.md)\n')
  self.assertIn('lib/missing-entry.md',self.call(ok=False)['error'])
  broken_references=[
   ('[broken reference][missing-target]\n\n[missing-target]: lib/missing-reference.md','lib/missing-reference.md'),
   ('[broken reference][missing-target]\n\n[missing-target]:\n  lib/missing-reference.md','lib/missing-reference.md'),
   ('[broken reference][missing-target]\n\n[missing-target]:\nlib/missing-reference.md','lib/missing-reference.md'),
   ('[broken [nested label]](lib/missing-reference.md)','lib/missing-reference.md'),
   ('[outer [inner](lib/missing-reference.md)](README.md)','lib/missing-reference.md'),
   ('[outer [inner][ref]](README.md)\n\n[ref]: lib/missing-reference.md','lib/missing-reference.md'),
   ('[![image](https://example.com/image.png)](lib/missing-reference.md)','lib/missing-reference.md'),
   ('- ```bad` [actual](lib/missing-reference.md)','lib/missing-reference.md'),
   ('> [ref]: lib/missing-reference.md\n\n[ref]','lib/missing-reference.md'),
   ('See [details: [guide](lib/missing-reference.md)].','lib/missing-reference.md'),
   ('See [details: ![guide](lib/missing-reference.png)].','lib/missing-reference.png'),
   ('[broken](lib/missing(reference).md)','lib/missing(reference).md'),
   ('[broken](lib/missing-reference.md (title))','lib/missing-reference.md'),
   ('[duplicate reference][same]\n\n[same]: lib/missing-reference.md\n[same]: README.md','lib/missing-reference.md'),
  ]
  for reference,missing_path in broken_references:
   with self.subTest(reference=reference):
    progress.write_text(original+'\n'+reference+'\n')
    self.assertIn(missing_path,self.call(ok=False)['error'])
  progress.write_text(original+'\n[external](https://example.com) [same page](#entry-fixture)\n')
  self.call()
  progress.write_text(original)
 def test_shared_markdown_link_scanner_ignores_code_and_checks_nested_images(self):
  document=self.root/'lib/methods/README.md';original=document.read_text()
  document.write_text(original+'\n`[code example](missing.md)`\n')
  self.call()
  preview=self.root/'preview(v2).png';preview.write_bytes(b'fixture')
  document.write_text(original+'\n[![preview](../../preview(v2).png)](../README.md)\n[preview]: missing-unused.png\n')
  self.call()
  document.write_text(original+'\n[![preview]](../README.md)\n\n[preview]: missing-reference-image.png\n')
  self.assertIn('missing-reference-image.png',self.call(ok=False)['error'])
  preview.unlink()
  document.write_text(original+'\n[![preview](missing.png)](../README.md)\n')
  self.assertIn('missing.png',self.call(ok=False)['error'])
  document.write_text(original)
  entry=self.root/'lib/README.md';entry_original=entry.read_text()
  entry.write_text(entry_original+'\n`[code example](missing.md)` and [external](//example.com/guide)\n')
  self.call()
  entry.write_text(entry_original+'\n[broken entry link](missing.md)\n')
  error=self.call(ok=False)['error']
  self.assertIn('Missing entry document link: lib/README.md:',error)
  entry.write_text(entry_original)
 def test_markdown_links_report_each_usage_line(self):
  cases=[
   (r'\[示例](missing.md)', []),
   ('[项目说明](README&#46;md)', [('README.md',1)]),
   ('- [ref]: missing.md\n\n[ref]', [('missing.md',3)]),
   ('>   [ref]: missing.md\n\n[ref]', [('missing.md',3)]),
   ('> [ref]: missing.md\n\n[ref]\n[ref]', [('missing.md',3),('missing.md',4)]),
   ('prefix [ok](exists.md)\r\nsecond [bad](missing.md)', [('exists.md',1),('missing.md',2)]),
   ('prefix\n[outer [inner][ref]](ignored.md)\n\n[ref]: missing.md', [('missing.md',2)]),
   ('prefix\n[outer [inner](missing.md)](ignored.md)', [('missing.md',2)]),
   ('prefix\n[![pic](pic.png)](missing.md)', [('missing.md',2),('pic.png',2)]),
   ('prefix\n![alt [inner](ignored.md)](pic.png)', [('pic.png',2)]),
   ('- ```bad` [actual](missing.md)', [('missing.md',1)]),
   ('> ```md\n> [code](ignored.md)\n> ```\n> [actual](missing.md)', [('missing.md',4)]),
   ('- ```md\n  [code](ignored.md)\n  ```\n  [actual](missing.md)', [('missing.md',4)]),
   ('| Doc |\n| --- |\n| [bad](missing.md) |', [('missing.md',3)]),
   ('first `code\nspan`\n[bad\nlabel](missing.md)', [('missing.md',3)]),
  ]
  for source,expected in cases:
   with self.subTest(source=source):
    self.assertEqual(list(pack.markdown_links(source)),expected)
 def test_entry_document_links_cannot_escape_collection(self):
  progress=self.root/'PROGRESS.md';original=progress.read_text()
  progress.write_text(original+'\n[escape](../../outside.md)\n')
  error=self.call(ok=False)['error']
  self.assertIn('Entry document link escapes collection: PROGRESS.md:',error)
  progress.write_text(original)
 def test_markdown_fragment_tracks_heading_and_not_label(self):
  doc=self.root/'PROGRESS.md'
  target=self.root/'doc/20-能力参考/self/README.md'
  target.parent.mkdir(parents=True,exist_ok=True)
  target.write_text('# 旧 `图` 与表\n\n## 保留？\n## 保留？\n\n~~~\n# 失效\n~~~\n')
  doc.write_text('# 接续\n\n[旧标题](doc/20-能力参考/self/README.md#旧-图-与表) [换写法](#接续) [下一个](doc/20-能力参考/self/README.md#保留-1)\n')
  pack.check_entry_links(self.root)
  doc.write_text(doc.read_text().replace('旧标题','新标题'))
  pack.check_entry_links(self.root)
  for bad in ('#旧图与表','#失效','#保留-2'):
   with self.subTest(bad=bad):
    old=doc.read_text()
    doc.write_text(old.replace('#旧-图-与表',bad))
    with self.assertRaisesRegex(pack.PackageError,'Missing Markdown section: PROGRESS.md:3'):
     pack.check_entry_links(self.root)
    doc.write_text(old)
  doc.write_text('[接续](#接续)')
  with self.assertRaisesRegex(pack.PackageError,'Missing Markdown section'):
   pack.check_entry_links(self.root)
  doc.write_text('# 接续\n')
  own=target.with_name('upstream-comparison.md')
  own.write_text('[缺失](no.md)\n')
  with self.assertRaisesRegex(pack.PackageError,'upstream-comparison.md'):
   pack.check_entry_links(self.root)
  own.unlink()
  target.write_text('[缺失](no.md)\n')
  with self.assertRaisesRegex(pack.PackageError,'Missing entry document link: doc/20-能力参考/self'):
   pack.check_entry_links(self.root)

 def test_skill_fragment_validated_before_index_and_shared_reference(self):
  doc=self.root/'skills/507-what/SKILL.md'
  doc.write_text(doc.read_text()+'\n[示意](../../lib/README.md#缺失小节)\n')
  self.assertIn('Missing Markdown section:',self.call(ok=False)['error'])
  (self.root/'lib/README.md').write_text('[local](#missing)')
  with self.assertRaisesRegex(pack.PackageError,'Missing Markdown section'):
   pack.check_shared_links(self.root,['lib/README.md'])

 def test_current_specs_and_nested_agent_instructions_are_link_checked(self):
  self.assertIn('spec/README.md',pack.ENTRY_DOCUMENTS)
  self.assertIn('spec/技能分层与共有资源.md',pack.ENTRY_DOCUMENTS)
  spec_document=self.root/'spec/技能分层与共有资源.md'
  spec_document.write_text('# Spec\n\n[missing](missing.md)\n')
  with self.assertRaisesRegex(pack.PackageError,r'Missing entry document link: spec/技能分层与共有资源\.md:3'):
   pack.check_entry_links(self.root)
  spec_document.write_text('# Spec\n')
  instruction=self.root/'.claude/CLAUDE.md'
  instruction.parent.mkdir()
  instruction.write_text('# Instructions\n\n[missing](missing.md)\n')
  with self.assertRaisesRegex(pack.PackageError,r'Missing entry document link: \.claude/CLAUDE\.md:3'):
   pack.check_entry_links(self.root)
  instruction.unlink()
  instruction.parent.rmdir()
  project_instruction=self.root/'examples/upstream-docs/CLAUDE.md'
  project_instruction.parent.mkdir(parents=True)
  project_instruction.write_text('# Project instructions\n\n[missing](missing.md)\n')
  with self.assertRaisesRegex(pack.PackageError,r'Missing entry document link: examples/upstream-docs/CLAUDE\.md:3'):
   pack.check_entry_links(self.root)
  project_instruction.unlink()
  project_instruction.parent.rmdir()
  rationale=self.root/'doc/10-架构与运行/README.md'
  rationale.write_text('# Rationale\n\n[missing](missing.md)\n')
  with self.assertRaisesRegex(pack.PackageError,r'Missing entry document link: doc/10-架构与运行/README\.md:3'):
   pack.check_entry_links(self.root)
  rationale.write_text('# Rationale\n')
  upstream=self.root/'doc/20-能力参考/reference/upstream-abc123/CLAUDE.md'
  upstream.parent.mkdir(parents=True)
  upstream.write_text('# Upstream instructions\n\n[missing](missing.md)\n')
  pack.check_entry_links(self.root)
  archived=self.root/'archive/CLAUDE.md'
  archived.parent.mkdir()
  archived.write_text('# Historical instructions\n\n[missing](missing.md)\n')
  pack.check_entry_links(self.root)
 def test_skill_markdown_links_use_markdown_tokens_and_report_usage_line(self):
  entry=next(item for item in pack.load_manifest(self.root) if item['name']=='507-ui-demo')
  skill=self.root/'skills/507-ui-demo/SKILL.md'
  original=skill.read_text()
  skill.write_text(original+'\n```md\n[code](references/missing.md)\n```\n`[inline](references/missing.md)`\n\\[escaped](references/missing.md)\n[external](https://example.com)\n')
  pack.validate_package(
   self.root/'skills/507-ui-demo','507-ui-demo',self.root,entry['files'],entry['uses']
  )
  broken='[guide][missing]\n\n[missing]: references/missing.md\n'
  skill.write_text(original+'\n'+broken)
  usage_line=skill.read_text().splitlines().index('[guide][missing]')+1
  with self.assertRaisesRegex(
   pack.PackageError,
   rf'Missing collection reference: SKILL\.md:{usage_line} -> references/missing\.md',
  ):
   pack.validate_package(
    self.root/'skills/507-ui-demo','507-ui-demo',self.root,entry['files'],entry['uses']
   )
  for reference in ('ftp://example.com/file', '//example.com/file', 'file:///private/example'):
   skill.write_text(original+f'\n[unsupported]({reference})\n')
   with self.assertRaisesRegex(pack.PackageError,r'Unsupported absolute reference: SKILL\.md:'):
    pack.validate_package(
     self.root/'skills/507-ui-demo','507-ui-demo',self.root,entry['files'],entry['uses']
    )
  skill.write_text(original)
 def test_frontmatter_cannot_be_replaced_by_body_text(self):
  p=self.root/'skills/507-ui-demo/SKILL.md';p.write_text(p.read_text().removeprefix('---\n'))
  self.assertIn('frontmatter',self.call(ok=False)['error'])
 def test_metadata_and_reference_must_be_valid(self):
  p=self.root/'skills/507-ui-demo/agents/openai.yaml';old=p.read_text();p.write_text(old.replace('$507-ui-demo','$other'));self.call(ok=False);p.write_text(old)
  q=self.root/'skills/507-ui-demo/SKILL.md';q.write_text(q.read_text()+'\n[bad](../../../../escape.md)\n');self.assertIn('escapes',self.call(ok=False)['error'])
 def test_build_has_one_shared_library_and_is_content_addressed(self):
  a=self.call('build');bundle=Path(a['path']);self.assertEqual({p.name for p in bundle.iterdir()},{'skills','lib','packages.json','bundle.json'})
  self.assertEqual(len(list((bundle/'lib').rglob('Artifact.tsx'))),1);self.assertEqual(a['sharedCopies'],0)
  before=pack.file_map(bundle);self.assertEqual(self.call('build')['fingerprint'],a['fingerprint']);self.assertEqual(pack.file_map(bundle),before)
  self.assertEqual(json.loads((bundle/'bundle.json').read_text())['files']['lib/components/visual/views/Artifact.tsx'],pack.digest((bundle/'lib/components/visual/views/Artifact.tsx').read_bytes()))
 def test_changed_shared_source_creates_new_bundle_preserving_old(self):
  old=Path(self.call('build')['path']);before=pack.file_map(old);p=self.root/'lib/components/visual/views/Artifact.tsx';p.write_text(p.read_text()+'\n// valid shared revision\n');new=Path(self.call('build')['path']);self.assertNotEqual(old,new);self.assertEqual(pack.file_map(old),before)
 def test_mutated_immutable_bundle_is_not_overwritten(self):
  p=Path(self.call('build')['path'])/'skills/507-ui-demo/SKILL.md';p.write_text('user modification');self.assertIn('preserved',self.call('build',ok=False)['error']);self.assertEqual(p.read_text(),'user modification')
 def test_output_overlap_and_symlink_rejected(self):
  for output in [self.root,self.root/'lib/output',self.root/'skills/output']:
   self.call('build',ok=False,extra=['--output',output])
  p=self.root/'linked';p.symlink_to(Path(self.tmp.name),target_is_directory=True);self.call('build',ok=False,extra=['--output',p])
 def test_individual_skill_without_explicit_library_refuses_validation(self):
  isolated=Path(self.tmp.name)/'one-skill';shutil.copytree(self.root/'skills/507-ui-demo',isolated)
  with self.assertRaisesRegex(pack.PackageError,'Explicit shared library'):pack.validate_package(isolated,'507-ui-demo')
if __name__=='__main__':unittest.main()

"""Read shared references directly via relative paths under the side-by-side collection layout."""
import os
from pathlib import Path
import sys
import shutil
import tempfile
import unittest
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import package_skills as pack
sys.path.pop(0)
DESIGN = Path('skills/507-design/SKILL.md')
NESTED = Path('skills/507-design/references/solution-design.md')
RESOURCE = Path('lib/methods/evidence-and-decisions/alternatives.md')
CONTRACT = Path('lib/README.md')
INTERACTION = Path('lib/methods/engineering/interaction.md')


def resolve_relative_link(document: Path, link: str) -> Path:
    """Resolve a Markdown relative link from the directory of the linking document."""
    reference = unquote(link.split('#', 1)[0])
    if not reference:
        return document.resolve(strict=True)
    return (document.parent / reference).resolve(strict=True)


class SharedResourcePathsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='507-paths-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.collection = self.base / 'relocated collection'
        entries = [p.relative_to(ROOT) for p in (ROOT / 'skills').glob('*/SKILL.md')]
        for relative in [*entries, NESTED, RESOURCE, CONTRACT, INTERACTION]:
            destination = self.collection / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, destination)
        # Standard installation symlinks the entire collection root (skills/ + lib/ side by side).
        self.alias = self.base / 'host' / 'skills' / '507-skills'
        self.alias.parent.mkdir(parents=True)
        self.alias.symlink_to(self.collection, target_is_directory=True)
        self.expected = (self.collection / RESOURCE).resolve()

    def link_to(self, document, target, section=''):
        for url, _, readable in pack.markdown_targets(document.read_text()):
            parsed = urlsplit(url)
            if (readable and not parsed.scheme and not parsed.netloc
                    and unquote(parsed.path).endswith('/'+target.as_posix())
                    and unquote(parsed.fragment) == section):
                return url
        self.fail(f'{document} has no readable link to {target}#{section}')

    def read_reference(self, document: Path) -> Path:
        return resolve_relative_link(document, self.link_to(document, RESOURCE))

    def test_real_document_in_relocated_collection(self):
        target = self.read_reference(self.collection / DESIGN)
        self.assertEqual(target, self.expected)
        self.assertEqual(target.read_bytes(), (ROOT / RESOURCE).read_bytes())

    def test_full_collection_symlink_resolves_shared_sibling_directly(self):
        target = self.read_reference(self.alias / 'skills/507-design/SKILL.md')
        self.assertEqual(target, self.expected)
        self.assertEqual(target.read_bytes(), (ROOT / RESOURCE).read_bytes())

    def test_flat_discovery_links_follow_the_same_active_collection(self):
        active = self.base / 'active'
        active.symlink_to(self.collection, target_is_directory=True)
        host = self.base / 'single-level'
        (host / 'skills').mkdir(parents=True)
        shutil.copy2(ROOT / 'packages.json', self.collection / 'packages.json')
        (host / 'skills/507-design').symlink_to(active / 'skills/507-design', target_is_directory=True)
        (host / 'lib').symlink_to(active / 'lib', target_is_directory=True)
        (host / 'packages.json').symlink_to(active / 'packages.json')
        successor = self.base / 'successor'
        shutil.copytree(self.collection, successor)
        for bundle in [self.collection, successor]:
            if bundle == successor:
                candidate = self.base / 'candidate'
                candidate.symlink_to(bundle, target_is_directory=True)
                candidate.replace(active)
            for relative in (DESIGN, NESTED):
                document = host / relative
                raw = self.link_to(document, RESOURCE)
                lexical = Path(os.path.normpath(document.parent / raw))
                self.assertTrue(lexical.samefile(bundle / RESOURCE))
                self.assertTrue(self.read_reference(document).samefile(bundle / RESOURCE))
            ref = (host / CONTRACT).parent / '../packages.json'
            self.assertTrue(Path(os.path.normpath(ref)).samefile(bundle / 'packages.json'))
            self.assertTrue(ref.samefile(bundle / 'packages.json'))

    def test_nested_reference_uses_its_own_document_directory(self):
        for doc in (self.collection / NESTED, self.alias / NESTED):
            target = self.read_reference(doc)
            self.assertEqual(target, self.expected)

    def test_missing_resource_is_an_error_not_a_fallback(self):
        self.expected.unlink()
        with self.assertRaises(FileNotFoundError):
            self.read_reference(self.alias / DESIGN)

    def test_all_entries_use_zero_shell_direct_links(self):
        for entry in sorted((self.collection / 'skills').glob('*/SKILL.md')):
            with self.subTest(skill=entry.parent.name):
                text = entry.read_text()
                self.assertNotIn('realpath', text)
                self.assertNotIn('<本文件路径>', text)
                contract_link = self.link_to(entry, CONTRACT)
                return_link = self.link_to(entry, CONTRACT, '阶段返回')
                self.assertIn('阶段返回', pack.markdown_sections((self.collection / CONTRACT).read_text()))

                for link in (contract_link, return_link):
                    resolved = resolve_relative_link(self.alias / 'skills' / entry.parent.name / 'SKILL.md', link)
                    self.assertTrue(resolved.samefile(self.collection / CONTRACT))

    def test_encoded_space_and_section_anchor_use_document_location(self):
        target = self.collection / 'lib/with space.md'
        target.write_text('preserved content\n')
        resolved = resolve_relative_link(
            self.alias / 'skills/507-adapt/SKILL.md',
            '../../lib/with%20space.md#section',
        )
        self.assertEqual(resolved.read_text(), 'preserved content\n')

    def test_anchor_only_keeps_the_current_document(self):
        document = self.alias / 'skills/507-adapt/SKILL.md'
        resolved = resolve_relative_link(document, '#适配并验证')
        self.assertTrue(resolved.samefile(document))


if __name__ == '__main__':
    unittest.main()

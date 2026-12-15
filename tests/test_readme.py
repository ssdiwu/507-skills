"""Check the README overview against the live map and preview configuration offline."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class ReadmeMapTests(unittest.TestCase):
    def test_diagram_and_clickable_index_follow_the_same_map(self):
        result = subprocess.run(
            [sys.executable, "-B", "lib/components/tools/projections/library_view.py",
             "--source-root", ".", "--packages", "packages.json", "--catalog", "lib/catalog/catalog.json",
             "--dispositions", "lib/catalog/registry/skill-dispositions.json", "--library-map"],
            cwd=ROOT, check=True, capture_output=True, text=True)
        data = json.loads(result.stdout)["data"]
        skills = {s["name"]: s for s in data["skills"]}
        names = {k: s["displayName"].removeprefix("507-") for k, s in skills.items()}
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        sys.path.insert(0, str(ROOT / "scripts"))
        try:
            import package_skills as pack
        finally:
            sys.path.pop(0)
        intro = readme.partition("## 技能应用地图\n")[0]
        self.assertIn("#技能应用地图", [unquote(url) for url, _, link in pack.markdown_targets(intro) if link])
        self.assertIn("## 技能应用地图", readme)
        section = readme.split("## 技能应用地图\n", 1)[1].split("\n## ", 1)[0]
        graph = section.split("```mermaid\n", 1)[1].split("```", 1)[0]
        rows = [re.findall(r'"([^"]+)"', line) for line in graph.splitlines() if '"' in line]
        self.assertEqual(len(rows), len(data["lanes"]) + 1)
        groups = {}
        for lane, (title, primary, supporting) in zip(data["lanes"], rows):
            self.assertEqual(title, lane["title"])
            members = [k for group in lane["groups"] for k in group["skills"]]
            groups[title] = members
            for role, box in [("main", primary), ("secondary", supporting)]:
                self.assertCountEqual(re.split(r" · |<br/>", box),
                                      [names[k] for k in members if skills[k]["role"] == role])
        self.assertCountEqual(rows[-1][1].split(" · "), [names[k] for k in data["crosscutting"]])
        index = section.split("<details>", 1)[1].split("</details>", 1)[0]
        groups[rows[-1][0]] = data["crosscutting"]
        sections = re.split(r"^\*\*(.+?)\*\*$", index, flags=re.MULTILINE)
        self.assertEqual(sections[1::2], list(groups))
        for title, body in zip(sections[1::2], sections[2::2]):
            links = re.findall(r"\[([^\]]+)\]\(skills/(507-[a-z-]+)/SKILL.md\)", body)
            self.assertCountEqual(links, [(names[key], key) for key in groups[title]])

        for query, name in [("缓存 方案", "507-design"), ("缓存 修复", "507-build")]:
            self.assertIn(f"`{query}`", section)
            self.assertTrue(any(all(word in example for word in query.split())
                                for example in skills[name]["examples"]), query)


class PreviewTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.base = self.home / ".agents/skills/507-skills"
        self.config = self.home / ".gemini/config/skills.json"
        self.config.parent.mkdir(parents=True)
        section = (ROOT / "README.md").read_text(encoding="utf-8").split("### Antigravity", 1)[1]
        self.script, = re.findall(r"python3 - <<'PY'\n(.*?)\nPY\n", section, re.S)
        manifest = (ROOT / "packages.json").read_bytes()
        self.paths = [self.base / row["source"] for row in json.loads(manifest)["skills"]]
        for path in self.paths:
            path.mkdir(parents=True)
            (path / "SKILL.md").touch()
        (self.base / "packages.json").write_bytes(manifest)

    def preview(self, *, valid=True):
        before = self.config.read_bytes() if self.config.exists() else None
        process = subprocess.run(
            [sys.executable, "-B", "-"], input=self.script, cwd=self.home,
            env={**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)},
            text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(self.config.read_bytes() if self.config.exists() else None, before)
        if valid:
            self.assertEqual(process.returncode, 0, process.stderr)
            return json.loads(process.stdout)
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual(process.stdout, "")

    def test_fresh_preview_preserves_existing_entries_and_replays_without_duplicates(self):
        self.assertEqual(self.preview(), {"entries": [{"path": str(p)} for p in self.paths]})
        old = [{"path": "/example/team"}, {"path": str(self.paths[-1]), "enabled": False}]
        self.config.write_text(json.dumps({"entries": old, "custom": 7}))
        merged = self.preview()
        self.assertEqual(merged, {"custom": 7, "entries": old + [{"path": str(p)} for p in self.paths[:-1]]})
        self.config.write_text(json.dumps(merged))
        self.assertEqual(self.preview(), merged)

    def test_invalid_config_and_same_count_wrong_names_are_rejected(self):
        for raw in ["{", "[]", '{"entries":{}}', '{"entries":[],"entries":[]}', '{"entries":[1]}',
                    '{"entries":[{"path":null}]}', '{"entries":[{"path":false}]}',
                    '{"entries":[{"path":[]}]}', '{"entries":[{"path":" "}]}']:
            with self.subTest(raw=raw):
                self.config.write_text(raw)
                self.preview(valid=False)
        self.config.write_text("{}")
        self.paths[0].rename(self.paths[0].with_name("507-retired"))
        self.preview(valid=False)

    def test_equivalent_directory_does_not_duplicate_a_disabled_entry(self):
        for suffix in ("/", "/."):
            with self.subTest(suffix=suffix):
                entry = {"path": str(self.paths[0]) + suffix, "enabled": False}
                self.config.write_text(json.dumps({"entries": [entry]}))
                self.assertEqual(self.preview()["entries"], [entry] + [{"path": str(p)} for p in self.paths[1:]])

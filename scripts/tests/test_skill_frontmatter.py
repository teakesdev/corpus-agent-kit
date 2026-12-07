"""Every SKILL.md in the kit has frontmatter a YAML loader accepts.

On 2026-12-07 an upstream edit put "Any model works: a local model ..." in the auditors'
`compatibility` line. A plain YAML scalar cannot hold ": ", so both frontmatters stopped
parsing and `hermes plugins validate` reported them as invalid SKILL.md files that Hermes does
not load. The stdlib check below catches that shape without PyYAML (CI installs nothing); when
PyYAML is present the frontmatter is also parsed in full. The Corpus repo parses the upstream
copies in apps/web/src/__tests__/kit-skill-mirror.test.ts.
"""
from pathlib import Path
import re
import unittest

try:
    import yaml
except ImportError:  # CI installs nothing
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {"node_modules", ".git"}
TOP_LEVEL = re.compile(r"^([A-Za-z_][\w-]*):(?:\s+(.*))?$")


def skill_files():
    return sorted(
        p for p in ROOT.rglob("SKILL.md") if not SKIP_DIRS.intersection(p.relative_to(ROOT).parts)
    )


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


class SkillFrontmatter(unittest.TestCase):
    def test_there_are_skills(self):
        self.assertGreater(len(skill_files()), 4)

    def test_plain_values_hold_no_mapping_or_comment_marker(self):
        for path in skill_files():
            rel = path.relative_to(ROOT)
            front = frontmatter(path)
            self.assertIsNotNone(front, f"{rel}: no frontmatter")
            for line in front.splitlines():
                m = TOP_LEVEL.match(line)
                if not m or not m.group(2):
                    continue
                value = m.group(2)
                if value[0] in "\"'>|[{":
                    continue
                self.assertNotIn(": ", value, f"{rel}: `{m.group(1)}` needs quotes or no ': '")
                self.assertNotIn(" #", value, f"{rel}: `{m.group(1)}` needs quotes or no ' #'")

    @unittest.skipIf(yaml is None, "PyYAML is not installed")
    def test_frontmatter_parses_as_yaml(self):
        for path in skill_files():
            rel = path.relative_to(ROOT)
            data = yaml.safe_load(frontmatter(path))
            self.assertIsInstance(data, dict, str(rel))
            self.assertIsInstance(data.get("name"), str, f"{rel}: name")
            self.assertIsInstance(data.get("description"), str, f"{rel}: description")


if __name__ == "__main__":
    unittest.main()

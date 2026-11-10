import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
sys.path.insert(0, str(SKILLS / "implementation-governance-init" / "scripts"))
import initialize_governance  # noqa: E402


class RepositoryTest(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter(self):
        names = [p.name for p in SKILLS.iterdir() if p.is_dir()]
        self.assertEqual(len(names), 4)
        for name in names:
            text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
            match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
            self.assertIsNotNone(match, name)
            self.assertIn(f"name: {name}\n", match.group(1) + "\n")
            self.assertRegex(match.group(1), r"(?m)^description: \S")

    def test_relative_links_resolve(self):
        documents = list(SKILLS.rglob("*.md")) + list((ROOT / "rules").rglob("*.md")) + [ROOT / "README.md"]
        for md in documents:
            text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.DOTALL)
            text = re.sub(r"`[^`\n]*`", "", text)
            for target in re.findall(r"\]\(([^)#]+)\)", text):
                if "://" in target:
                    continue
                self.assertTrue((md.parent / target).exists(), f"{md}: {target}")

    def test_rules_match_skill_copies(self):
        self.assertEqual(
            (ROOT / "rules" / "issue-format.md").read_text(encoding="utf-8"),
            (SKILLS / "document-issue-manager" / "references" / "issue-format.md").read_text(encoding="utf-8"),
        )
        self.assertEqual(
            (ROOT / "rules" / "git-workflow.md").read_text(encoding="utf-8"),
            (SKILLS / "execute-implementation-bundle" / "references" / "git-workflow.md").read_text(encoding="utf-8"),
        )
        templates = ROOT / "rules" / "templates"
        self.assertEqual((templates / "README.md").read_text(encoding="utf-8"), initialize_governance.readme_content())
        self.assertEqual((templates / "TEMPLATE.md").read_text(encoding="utf-8"), initialize_governance.template_content())

    def test_init_then_audit_on_synthetic_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            issues = Path(tmp) / "documents" / "issues"
            issues.mkdir(parents=True)
            (issues / "ISSUE-0001.md").write_text(
                "---\nid: ISSUE-0001\nstatus: open\n---\n\n# Synthetic\n", encoding="utf-8"
            )
            init = SKILLS / "implementation-governance-init" / "scripts" / "initialize_governance.py"
            subprocess.run(
                [sys.executable, "-B", str(init), "--project-root", tmp, "--project-name", "Synthetic", "--apply"],
                check=True, capture_output=True,
            )
            audit = SKILLS / "execute-implementation-bundle" / "scripts" / "audit_bundle.py"
            result = subprocess.run(
                [sys.executable, "-B", str(audit), "--repo", tmp, "--bundle", "BUNDLE-01"],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(json.loads(result.stdout)["bundle"]["next_ready"], "ISSUE-0001")


if __name__ == "__main__":
    unittest.main()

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
        self.assertEqual(len(names), 5)
        self.assertIn("git-privacy-signing", names)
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
        for name in ("execute-implementation-bundle", "repo-changelog-publish"):
            self.assertEqual(
                (ROOT / "rules" / "git-workflow.md").read_bytes(),
                (SKILLS / name / "references/git-workflow.md").read_bytes(),
            )
        self.assertEqual(
            (ROOT / "rules" / "out-of-loop.md").read_bytes(),
            (SKILLS / "repo-changelog-publish/references/out-of-loop.md").read_bytes(),
        )
        templates = ROOT / "rules" / "templates"
        self.assertEqual((templates / "README.md").read_text(encoding="utf-8"), initialize_governance.readme_content())
        self.assertEqual((templates / "TEMPLATE.md").read_text(encoding="utf-8"), initialize_governance.template_content())
        self.assertEqual(
            (templates / "MASTER-IMPLEMENTATION.md").read_text(encoding="utf-8"),
            initialize_governance.master_content("<Project>", "documents", None),
        )
        self.assertEqual(
            (templates / "governance.json").read_text(encoding="utf-8"),
            initialize_governance.governance_content("main", fresh=True),
        )
        self.assertEqual(
            (SKILLS / "implementation-governance-init/scripts/bocchi_markdown.py").read_bytes(),
            (SKILLS / "execute-implementation-bundle/scripts/bocchi_markdown.py").read_bytes(),
        )

    def test_fresh_init_is_strict_and_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            issues = root / "documents" / "issues"
            script = SKILLS / "implementation-governance-init/scripts/initialize_governance.py"
            command = [sys.executable, "-B", str(script), "--project-root", tmp, "--default-branch", "trunk"]
            subprocess.run(command, check=True, capture_output=True)
            self.assertFalse(issues.exists())
            for run in range(2):
                result = subprocess.run([*command, "--apply"], check=True, capture_output=True)
                if run:
                    self.assertEqual(json.loads(result.stdout)["created"], [])
            config = json.loads((issues / "governance.json").read_bytes())
            self.assertEqual(config["default_branch"], "trunk")
            self.assertEqual(config["require_depends_on_from_issue"], 1)
            self.assertEqual(config["require_risk_from_bundle"], 1)
            self.assertIn("depends_on: []", (issues / "TEMPLATE.md").read_text(encoding="utf-8"))
            self.assertFalse(list((issues / "bundles").iterdir()))

    def test_existing_membership_is_checked_before_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            docs = root / "docs"
            folder = docs / "issues" / "bundles"
            folder.mkdir(parents=True)
            for n in (1, 2):
                (folder.parent / f"ISSUE-{n:04d}.md").write_text(
                    f"---\nid: ISSUE-{n:04d}\nstatus: open\n---\n", encoding="utf-8"
                )
            path = folder / "BUNDLE-01-sample.md"
            first = "## Issues\n1. [ISSUE-0001](../ISSUE-0001.md)\n"
            second = "2. [ISSUE-0002](../ISSUE-0002.md)\n"
            for text in (first, first + "~~~\n" + second + "~~~\n", first + second + second,
                         first + second + "3. [ISSUE-0003](../ISSUE-0003.md)\n"):
                path.write_text(text, encoding="utf-8")
                _, _, conflicts = initialize_governance.build_plan(root, docs, "legacy", "Sample", None)
                self.assertTrue(conflicts, text)
            path.write_text(first + second, encoding="utf-8")
            before = path.read_bytes()
            report, files, conflicts = initialize_governance.build_plan(root, docs, "legacy", "Sample", None)
            self.assertFalse(conflicts)
            self.assertEqual(report["initial_bundle"], "preserved-existing")
            initialize_governance.apply_files(files, report["plan"])
            self.assertEqual(path.read_bytes(), before)
            self.assertFalse((root / "documents").exists())
            self.assertNotIn("require_risk_from_bundle", json.loads((folder.parent / "governance.json").read_bytes()))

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
            self.assertNotIn("require_depends_on_from_issue", json.loads((issues / "governance.json").read_bytes()))
            self.assertEqual(json.loads(result.stdout)["bundle"]["next_ready"], "ISSUE-0001")


if __name__ == "__main__":
    unittest.main()

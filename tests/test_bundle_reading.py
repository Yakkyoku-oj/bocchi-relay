"""Check the execution guide as delivered, without a live Git history or user config."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

if __package__:
    from .measure_bundle_reading import ROOT, SKILL, measure
else:
    from measure_bundle_reading import ROOT, SKILL, measure


class BundleGuideTest(unittest.TestCase):
    def test_normal_path_is_smaller_than_the_recorded_baseline(self):
        sizes = measure()
        self.assertLess(sizes["start"], 25534)
        self.assertLess(sizes["audit"], sizes["start"])
        self.assertGreater(sizes["risk"], sizes["start"])
        self.assertGreater(sizes["resume"], sizes["start"])

    def test_standalone_instructions_are_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            dest = base / "skills"
            report = subprocess.check_output(
                [sys.executable, "-B", str(ROOT / "scripts/sync_skills.py"), "--dest", str(dest),
                 "--backup-dir", str(base / "backups"), "--skill", SKILL.name, "--apply"],
                cwd=base, env={**os.environ, "BOCCHI_CONFIG": str(base / "absent.json")})
            self.assertEqual(json.loads(report)["errors"], [])
            self.assertEqual([p.name for p in dest.iterdir()], [SKILL.name])
            skill = dest / SKILL.name
            refs = skill / "references"
            workflow = (ROOT / "rules/git-workflow.md").read_bytes()
            self.assertEqual((refs / "git-workflow.md").read_bytes(), workflow)
            guide = (skill / "SKILL.md").read_text(encoding="utf-8")
            for target in ("acceptance-resume.md", "assignments.md", "git-workflow.md#commit-前の検査",
                           "git-workflow.md#push-前の検査", "git-workflow.md#メールアドレスの保護"):
                self.assertIn(f"](references/{target})", guide)
            for doc in skill.rglob("*.md"):
                text = doc.read_text(encoding="utf-8")
                for link in re.findall(r"\]\(([^)]+)\)", text):
                    if "://" in link:
                        continue
                    path, _, anchor = link.partition("#")
                    target = (doc.parent / path).resolve() if path else doc.resolve()
                    with self.subTest(document=doc.name, link=link):
                        self.assertTrue(target.is_relative_to(skill.resolve()))
                        self.assertTrue(target.is_file())
                        if anchor:
                            headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M)
                            slugs = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings]
                            self.assertIn(anchor, slugs)
            for script in ("audit_bundle.py", "check_git_scope.py", "plan_delegation.py"):
                self.assertTrue((skill / "scripts" / script).is_file())

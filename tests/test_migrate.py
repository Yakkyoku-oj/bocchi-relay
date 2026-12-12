"""Migration tests on synthetic repositories only."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIGRATE = ROOT / "skills" / "implementation-governance-init" / "scripts" / "migrate_to_v1.py"
AUDIT = ROOT / "skills" / "execute-implementation-bundle" / "scripts" / "audit_bundle.py"

OLD_MASTER = """# Synthetic マスター実装指示書

- 2026-11-01 log line: [Issue](ISSUE-0001.md), [plan](../planning/a.md), [site](https://example.com/a.md), [top](#current)

## Current / Next

- Current Bundle: `BUNDLE-01`（first）
- Current Issue: `ISSUE-0001`
- Next Bundle: `BUNDLE-02`（second）

inline `[code](ISSUE-0001.md)` stays

```text
# not a heading
[fenced](ISSUE-0001.md)
```
"""


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


class MigrateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.issues = self.root / "documents" / "issues"
        (self.issues / "bundles").mkdir(parents=True)
        self.master = self.issues / "MASTER-IMPLEMENTATION.md"
        self.master.write_bytes(OLD_MASTER.encode("utf-8"))
        (self.root / "AGENTS.md").write_text("# rules\n", encoding="utf-8")
        self.issue_text = "---\nid: ISSUE-0001\nstatus: open\ndepends_on: []\n---\n\n# ISSUE-0001 One\n"
        (self.issues / "ISSUE-0001.md").write_text(self.issue_text, encoding="utf-8")
        (self.issues / "bundles" / "BUNDLE-01-a.md").write_text(
            "# BUNDLE-01 A\n\nRisk: なし\n\n## Issues\n\n1. [ISSUE-0001](../ISSUE-0001.md) one\n", encoding="utf-8"
        )
        git(self.root, "init", "-q", "-b", "master")
        git(self.root, "config", "user.name", "Synthetic")
        git(self.root, "config", "user.email", "synthetic@example.com")
        git(self.root, "config", "core.autocrlf", "false")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "before")

    def tearDown(self):
        self.tmp.cleanup()

    def migrate(self, *args):
        result = subprocess.run(
            [sys.executable, "-B", str(MIGRATE), "--project-root", self.tmp.name, "--date", "2026-11-11", *args],
            capture_output=True, text=True, encoding="utf-8",
        )
        return result.returncode, json.loads(result.stdout)

    def history(self):
        return (self.issues / "history" / "2026-11.md").read_text(encoding="utf-8")

    def test_dry_run_writes_nothing(self):
        code, report = self.migrate("--regression", "make test")
        self.assertEqual(code, 0, report)
        self.assertEqual(report["status"], "dry-run")
        self.assertEqual(report["current_bundle"], "BUNDLE-01（first）")
        self.assertEqual(report["current_issue"], "ISSUE-0001")
        self.assertEqual(git(self.root, "status", "--short"), "")

    def test_apply_then_audit_is_v1(self):
        code, report = self.migrate("--regression", "make test", "--regression", "make build", "--apply")
        self.assertEqual(code, 0, report)
        governance = json.loads((self.issues / "governance.json").read_text(encoding="utf-8"))
        self.assertEqual(governance["rules_version"], "1")
        self.assertNotIn("require_depends_on_from_issue", governance)
        self.assertNotIn("require_risk_from_bundle", governance)
        self.assertEqual(governance["default_branch"], "master")
        self.assertEqual(governance["regression"], ["make test", "make build"])
        master = self.master.read_text(encoding="utf-8")
        self.assertIn("# Synthetic マスター実装指示書", master)
        self.assertIn("- Current Bundle: `BUNDLE-01（first）`", master)
        self.assertIn("- 次の作業: Current Bundle の完了後は BUNDLE-02（second）。", master)
        self.assertNotIn("log line", master)
        self.assertEqual((self.issues / "ISSUE-0001.md").read_text(encoding="utf-8"), self.issue_text)

        audit = subprocess.run(
            [sys.executable, "-B", str(AUDIT), "--repo", self.tmp.name, "--update-master"],
            capture_output=True, text=True, encoding="utf-8",
        )
        result = json.loads(audit.stdout)
        self.assertEqual(audit.returncode, 0, result["errors"])
        self.assertEqual(result["rules_version"], "1")
        self.assertTrue(result["master_updated"])
        self.assertEqual(result["warnings"], [])

    def test_history_keeps_old_master(self):
        self.migrate("--apply")
        history = self.history()
        self.assertTrue(history.startswith("# 2026-11\n\n## v1 移行（2026-11-11）"))
        self.assertIn("\n#### Synthetic マスター実装指示書\n", history)
        self.assertIn("\n##### Current / Next\n", history)
        self.assertIn("[Issue](../ISSUE-0001.md)", history)
        self.assertIn("[plan](../../planning/a.md)", history)
        self.assertIn("[site](https://example.com/a.md)", history)
        self.assertIn("[top](#current)", history)
        self.assertIn("inline `[code](ISSUE-0001.md)` stays", history)
        self.assertIn("```text\n# not a heading\n[fenced](ISSUE-0001.md)\n```", history)

    def test_existing_history_is_appended(self):
        (self.issues / "history").mkdir()
        (self.issues / "history" / "2026-11.md").write_text("# 2026-11\n\n## BUNDLE-00\n\n- kept\n", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "history")
        self.assertEqual(self.migrate("--apply")[0], 0)
        self.assertTrue(self.history().startswith("# 2026-11\n\n## BUNDLE-00\n\n- kept\n\n## v1 移行"))

    def test_crlf_master_stays_crlf(self):
        self.master.write_bytes(OLD_MASTER.replace("\n", "\r\n").encode("utf-8"))
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "crlf")
        self.assertEqual(self.migrate("--apply")[0], 0)
        raw = self.master.read_bytes()
        self.assertEqual(raw.count(b"\n"), raw.count(b"\r\n"))

    def test_uncommitted_master_blocks_and_writes_nothing(self):
        self.master.write_bytes((OLD_MASTER + "\nmore\n").encode("utf-8"))
        code, report = self.migrate("--apply")
        self.assertEqual(code, 2)
        self.assertEqual(report["status"], "blocked-by-conflict")
        self.assertFalse((self.issues / "governance.json").exists())
        self.assertFalse((self.issues / "history").exists())

    def test_second_run_is_refused(self):
        self.assertEqual(self.migrate("--apply")[0], 0)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "migrated")
        before = self.master.read_bytes()
        code, report = self.migrate("--apply")
        self.assertEqual(code, 2)
        self.assertIn("already migrated", "\n".join(report["conflicts"]))
        self.assertEqual(self.master.read_bytes(), before)

    def test_unassigned_issue_stops_migration_before_writes(self):
        original = self.master.read_bytes()
        (self.issues / "ISSUE-0002.md").write_text(
            self.issue_text.replace("ISSUE-0001", "ISSUE-0002"), encoding="utf-8"
        )
        for args in ((), ("--apply",)):
            code, report = self.migrate(*args)
            self.assertEqual(code, 2)
            self.assertIn("ISSUE-0002", str(report["conflicts"]))
            self.assertEqual(self.master.read_bytes(), original)
            self.assertFalse((self.issues / "governance.json").exists())
            self.assertFalse((self.issues / "history").exists())

    def test_missing_master_is_conflict(self):
        self.master.unlink()
        code, report = self.migrate()
        self.assertEqual(code, 2)
        self.assertIn("missing", "\n".join(report["conflicts"]))


if __name__ == "__main__":
    unittest.main()

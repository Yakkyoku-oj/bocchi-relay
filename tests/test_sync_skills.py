import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import sync_skills  # noqa: E402


def run(*argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = sync_skills.main(list(argv))
    return code, json.loads(buffer.getvalue())


class SyncSkillsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.dest = base / "skills"
        self.backup = base / "backups"
        os.environ["BOCCHI_CONFIG"] = str(base / "missing.json")
        self.common = ["--dest", str(self.dest), "--backup-dir", str(self.backup), "--skill", "repo-changelog-publish"]

    def tearDown(self):
        os.environ.pop("BOCCHI_CONFIG", None)
        self.tmp.cleanup()

    def states(self, report):
        return {s["name"]: s["state"] for s in report["targets"][0]["skills"]}

    def test_dry_run_writes_nothing(self):
        code, report = run(*self.common)
        self.assertEqual(code, 0)
        self.assertEqual(self.states(report), {"repo-changelog-publish": "new"})
        self.assertFalse(self.dest.exists())

    def test_apply_then_idempotent(self):
        self.assertEqual(run(*self.common, "--apply")[0], 0)
        installed = self.dest / "repo-changelog-publish"
        self.assertTrue((installed / "SKILL.md").is_file())
        self.assertTrue((installed / sync_skills.MARKER).is_file())
        _code, report = run(*self.common)
        self.assertEqual(self.states(report), {"repo-changelog-publish": "unchanged"})

    def test_unmanaged_blocks_until_adopt_and_is_backed_up(self):
        existing = self.dest / "repo-changelog-publish"
        existing.mkdir(parents=True)
        (existing / "SKILL.md").write_text("user owned", encoding="utf-8")
        code, report = run(*self.common, "--apply")
        self.assertEqual(code, 2)
        self.assertEqual(report["mode"], "blocked")
        self.assertEqual((existing / "SKILL.md").read_text(encoding="utf-8"), "user owned")
        code, report = run(*self.common, "--apply", "--adopt", "--diff")
        self.assertEqual(code, 0)
        plan = report["targets"][0]["skills"][0]
        self.assertIn("SKILL.md", plan["changed"])
        self.assertIn("user owned", plan["diff"])
        self.assertEqual((Path(plan["backup"]) / "SKILL.md").read_text(encoding="utf-8"), "user owned")

    def test_foreign_marker_is_conflict(self):
        existing = self.dest / "repo-changelog-publish"
        existing.mkdir(parents=True)
        (existing / sync_skills.MARKER).write_text('{"source": "other"}', encoding="utf-8")
        code, report = run(*self.common, "--adopt")
        self.assertEqual(code, 2)
        self.assertEqual(self.states(report), {"repo-changelog-publish": "conflict"})

    def test_refuses_destination_inside_repository(self):
        code, _report = run("--dest", str(sync_skills.REPO_ROOT / "out"), "--backup-dir", str(self.backup))
        self.assertEqual(code, 2)
        self.assertFalse((sync_skills.REPO_ROOT / "out").exists())


if __name__ == "__main__":
    unittest.main()

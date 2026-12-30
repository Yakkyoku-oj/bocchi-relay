import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import bocchi_config  # noqa: E402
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

    def test_rebrand_reads_existing_config_and_updates_managed_skill(self):
        home = Path(self.tmp.name)
        config = home / ".config/bocchi-for-loop/config.json"
        config.parent.mkdir(parents=True)
        config.write_text('{"sync": {"backup_dir": "legacy"}}', encoding="utf-8")
        with patch.dict(os.environ, HOME=str(home), USERPROFILE=str(home)):
            os.environ.pop("BOCCHI_CONFIG")
            self.assertEqual(bocchi_config.load_config()["sync"]["backup_dir"], "legacy")

        skill = self.dest / "repo-changelog-publish"
        skill.mkdir(parents=True)
        (skill / ".bocchi-for-loop.json").write_text(
            '{"source":"bocchi-for-loop","version":"previous"}', encoding="utf-8")
        (skill / "SKILL.md").write_text("previous", encoding="utf-8")
        code, report = run(*self.common, "--apply")
        self.assertEqual(code, 0)
        self.assertEqual(self.states(report)["repo-changelog-publish"], "update")
        self.assertIn("ぼっち Relay", (skill / "scripts/dashboard.html").read_text(encoding="utf-8"))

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

    def test_duplicate_targets_stop_before_all_writes(self):
        base = Path(self.tmp.name)
        config = base / "config.json"
        with patch.dict(os.environ, BOCCHI_CONFIG=str(config)):
            for exists in (False, True):
                if exists:
                    self.dest.mkdir()
                    (self.dest / "keep").write_bytes(b"original")
                cases = [(str(self.dest), str(self.dest), ["codex", "claude"]),
                         (str(self.dest), str(self.dest / "../skills"), ["codex", "claude"]),
                         (str(self.dest), str(base / "other"), ["codex", "codex"])]
                if os.name == "nt":
                    cases.append((str(self.dest), str(base / "SKILLS"), ["codex", "claude"]))
                for first, second, targets in cases:
                    cfg = {"targets": targets, "codex_skills_dir": first, "claude_skills_dir": second,
                           "backup_dir": str(self.backup)}
                    config.write_text(json.dumps({"sync": cfg}), encoding="utf8")
                    before = RecoveryTest.contents(base)
                    for flags in ([], ["--apply"]):
                        code, report = run(*flags)
                        self.assertEqual(code, 2)
                        self.assertIn("duplicate destination", report["errors"][0])
                        self.assertEqual(report["targets"], [])
                        self.assertEqual(RecoveryTest.contents(base), before)
                        self.assertEqual(self.dest.exists(), exists)
                        self.assertFalse(self.backup.exists())
        for flags in ([], ["--apply"]):
            code, report = run("--target", "codex", "--target", "codex", *flags)
            self.assertEqual(code, 2)
            self.assertIn("codex, codex", report["errors"][0])
            self.assertIn("specify once", report["errors"][0])
            self.assertEqual(report["targets"], [])

    def test_relative_and_alias_paths(self):
        previous = os.getcwd()
        try:
            os.chdir(self.tmp.name)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                sync_skills.check_targets([("a", Path("skills")), ("b", self.dest)])
        finally:
            os.chdir(previous)
        self.dest.mkdir()
        alias = Path(self.tmp.name) / "alias"
        if sys.platform == "win32":
            import _winapi
            _winapi.CreateJunction(str(self.dest), str(alias))
        else:
            alias.symlink_to(self.dest, target_is_directory=True)
        for suffix in ("", "missing"):
            with self.assertRaisesRegex(ValueError, "duplicate"):
                sync_skills.check_targets([("a", alias / suffix), ("b", self.dest / suffix)])


class RecoveryTest(unittest.TestCase):
    """Drive the CLI against a tiny distribution and private, disposable roots."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        repo = self.root / "repo"
        self.source = repo / "skills/demo"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_bytes(b"current")
        self.dest = self.root / "agent/demo"
        self.work = sync_skills.workspace(self.dest)
        self.backup = self.root / "backups"
        self.args = ("--dest", str(self.dest.parent), "--backup-dir", str(self.backup))
        for name, value in [("REPO_ROOT", repo), ("ASSETS", {"demo": ()}), ("read_version", lambda: "2"),
                            ("load_config", lambda: {})]:
            mocked = patch.object(sync_skills, name, value)
            mocked.start()
            self.addCleanup(mocked.stop)

    def old(self, managed=True):
        self.dest.mkdir(parents=True)
        (self.dest / "SKILL.md").write_bytes(b"prior")
        (self.dest / "custom").write_bytes(b"local edits")
        if managed:
            (self.dest / sync_skills.MARKER).write_bytes(b'{"source":"bocchi-for-loop","version":"1"}')
        return self.contents(self.dest)

    @staticmethod
    def contents(root):
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def apply(self, *extra, mode="failed"):
        code, report = run(*self.args, "--apply", *extra)
        self.assertEqual((code, report["mode"]), (0 if mode == "apply" else 2, mode), report)
        return report["targets"][0]["skills"][0]

    @staticmethod
    def interrupt(*names, after=False, error=OSError):
        rename = Path.rename

        def move(src, dst):
            if src.name in names:
                if after:
                    rename(src, dst)
                raise error("synthetic failure")
            return rename(src, dst)

        return patch.object(Path, "rename", move)

    def test_backup_copy_marker_and_first_rename_fail_before_switch(self):
        original = self.old()
        def copy_failure(dst, contents):
            (dst / "partial").write_bytes(b"partial")
            raise OSError("copy interrupted")

        for fault in [patch.object(shutil, "copytree", side_effect=OSError("backup")),
                      patch.object(sync_skills, "write_planned", copy_failure),
                      patch.object(Path, "write_text", side_effect=OSError("marker")),
                      self.interrupt("demo")]:
            with self.subTest(fault=fault), fault:
                self.assertEqual(self.apply()["result"], "failed")
                self.assertEqual(self.contents(self.dest), original)
                self.assertFalse(self.work.exists())

    def test_mid_copy_edits_to_active_files_or_marker_are_preserved(self):
        self.old()
        write = sync_skills.write_planned
        for filename in ("custom", sync_skills.MARKER):
            def edit(dst, contents):
                (self.dest / filename).write_bytes(b"another writer")
                return write(dst, contents)

            with self.subTest(filename=filename), patch.object(sync_skills, "write_planned", edit):
                self.assertEqual(self.apply()["result"], "failed")
                self.assertEqual((self.dest / filename).read_bytes(), b"another writer")
                self.assertFalse(self.work.exists())
        self.assertEqual(self.apply("--adopt", mode="blocked")["state"], "conflict")

    def test_interruption_without_exception_handler_leaves_recovery_evidence(self):
        original = self.old()
        with self.interrupt("demo", after=True, error=SystemExit), self.assertRaises(SystemExit):
            run(*self.args, "--apply")
        self.assertFalse(self.dest.exists())
        before = self.contents(self.root)
        plan = self.apply(mode="blocked")
        self.assertEqual(self.contents(Path(plan["recovery"]["previous"])), original)
        self.assertEqual(self.contents(self.root), before)

    def test_switch_failure_restores_then_retry_converges(self):
        original = self.old()
        with self.interrupt("new"):
            plan = self.apply()
        self.assertEqual(plan["result"], "restored")
        self.assertEqual(self.contents(self.dest), original)
        self.assertFalse(self.work.exists())
        self.assertEqual(self.apply(mode="apply")["result"], "installed")
        self.assertEqual(self.contents(Path(plan["backup"])), original)
        self.assertEqual(self.apply(mode="apply")["state"], "unchanged")

    def test_new_install_failure_leaves_no_partial_destination(self):
        for after in (False, True):
            with self.subTest(after=after), self.interrupt("new", after=after):
                self.assertEqual(self.apply()["result"], "failed")
            self.assertFalse(self.dest.exists())
            self.assertFalse(self.work.exists())
        self.assertFalse(self.backup.exists())

    def test_interrupt_after_either_move_restores_unmanaged_without_marker(self):
        original = self.old(managed=False)
        for name in ("demo", "new"):
            with self.subTest(name=name), self.interrupt(name, after=True, error=KeyboardInterrupt):
                self.assertEqual(self.apply("--adopt")["result"], "restored")
                self.assertEqual(self.contents(self.dest), original)

    def test_manual_recovery_and_retry_blocked_until_preserved(self):
        original = self.old()
        with self.interrupt("new", "previous"):
            plan = self.apply()
        self.assertEqual(plan["result"], "manual")
        previous = Path(plan["recovery"]["previous"])
        self.assertEqual(self.contents(previous), original)
        self.assertEqual(self.contents(Path(plan["backup"])), original)
        self.assertFalse(self.dest.exists())
        before = self.contents(self.root)
        self.assertEqual(run(*self.args, "--diff")[0], 2)
        conflict = self.apply("--adopt", mode="blocked")
        self.assertEqual(conflict["recovery"], plan["recovery"])
        self.assertEqual(self.contents(self.root), before)
        previous.rename(self.dest)
        self.work.rename(self.root / "saved")
        self.assertEqual(self.contents(self.dest), original)
        self.assertEqual(self.apply(mode="apply")["result"], "installed")

    def test_occupied_destination_is_never_replaced_on_restore(self):
        original = self.old()
        rename = Path.rename

        def compete(src, dst):
            if src.name == "new":
                dst.mkdir()
                (dst / "other").write_bytes(b"other")
                raise OSError("occupied")
            return rename(src, dst)

        with patch.object(Path, "rename", compete):
            self.assertEqual(self.apply()["result"], "manual")
        self.assertEqual(self.contents(self.dest), {Path("other"): b"other"})
        self.assertEqual(self.contents(self.work / "previous"), original)

    def test_stale_or_foreign_workspace_blocks_all_before_apply(self):
        self.work.mkdir(parents=True)
        (self.work / "keep").write_bytes(b"unknown")
        first = self.root / "first"
        with patch.object(sync_skills, "resolve_targets", return_value=[
                ("codex", first), ("claude", self.dest.parent)]):
            self.apply("--adopt", mode="blocked")
        self.assertFalse(first.exists())
        self.assertEqual(self.contents(self.work), {Path("keep"): b"unknown"})
        self.assertFalse(self.backup.exists())

    def test_partial_apply_stops_later_targets_and_reports_each_result(self):
        original = self.old()
        first, last = self.root / "first", self.root / "last"
        move = sync_skills.move_into_empty

        def fail_second(src, dst):
            if src == self.work / "new":
                raise OSError("second target")
            move(src, dst)

        targets = [("a", first), ("b", self.dest.parent), ("c", last)]
        with patch.object(sync_skills, "resolve_targets", return_value=targets):
            with patch.object(sync_skills, "move_into_empty", fail_second):
                code, report = run(*self.args, "--apply")
            self.assertEqual(code, 2)
            self.assertEqual([t["skills"][0]["result"] for t in report["targets"]],
                             ["installed", "restored", "not_attempted"])
            self.assertFalse(last.exists())
            self.assertEqual(self.contents(self.dest), original)
            self.assertEqual((first / "demo/SKILL.md").read_bytes(), b"current")
            self.assertEqual(run(*self.args, "--apply")[0], 0)
            self.assertTrue(all(t["skills"][0]["state"] == "unchanged"
                                for t in run(*self.args)[1]["targets"]))

    def test_failed_cleanup_keeps_confirmed_install_and_backup(self):
        original = self.old()
        with patch.object(shutil, "rmtree", side_effect=OSError("busy")):
            plan = self.apply()
        self.assertEqual(plan["result"], "installed")
        self.assertIn("recovery", plan)
        self.assertEqual((self.dest / "SKILL.md").read_bytes(), b"current")
        self.assertEqual(self.contents(Path(plan["backup"])), original)
        self.assertEqual(self.apply(mode="blocked")["state"], "conflict")


if __name__ == "__main__":
    unittest.main()

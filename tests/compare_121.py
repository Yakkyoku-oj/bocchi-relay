"""Optional local-history upgrade check. Only these three historical trees are run."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from test_audit import Project, ROOT
from test_compatibility import AUDIT, BOARD, INIT, MANAGER, MARKER, MIGRATE, PUBLISH, snapshot
from test_migrate import OLD_MASTER
from test_shared_sync import sync
from test_standalone import separate, StandaloneTest

BASELINES = (
    "75741b1e56be7c7dd0fa4255409e237dafa3bbd3",
    "a902f4e82879d60257b59285d3ac405f8102123a",
    "eba9d324c32b602b7408efcfc18c6b8a7e47c0be",
)
VERSION = (ROOT / "VERSION").read_text().strip()


class Upgrade(unittest.TestCase):
    def compatible(self, old, new):
        self.assertIs(type(new), type(old))
        if isinstance(old, dict):
            for key, value in old.items():
                self.assertIn(key, new)
                self.compatible(value, new[key])
        if isinstance(old, list):
            for left, right in zip(old, new):
                self.compatible(left, right)

    def cli(self, script, *args):
        result = subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", script, *args],
                                env=self.env, cwd=self.project, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout[:400])
        return json.loads(result.stdout)

    def install(self, source, *args):
        report = self.cli(source / "scripts/sync_skills.py", "--target", "all", *args)
        self.assertEqual([Path(t["dest"]) for t in report["targets"]], self.targets)
        return [s for t in report["targets"] for s in t["skills"]]

    def compare(self, revision, tmp):
        old = tmp / "previous"
        archive = subprocess.check_output(["git", "archive", "--format=zip", revision,
                                           "VERSION", "rules", "scripts", "skills"], cwd=ROOT)
        with zipfile.ZipFile(io.BytesIO(archive)) as files:
            files.extractall(old)
        self.assertEqual((old / "VERSION").read_text().strip(), "1.2.1")
        self.targets = [tmp / name for name in ("codex", "claude")]
        config = tmp / "config.json"
        options = {p.name + "_skills_dir": str(p) for p in self.targets}
        options["backup_dir"] = str(tmp / "backups")
        config.write_bytes(json.dumps({"sync": options}).encode())
        self.env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("GIT_", "BOCCHI_"))}
        self.env.update(BOCCHI_CONFIG=str(config), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                        GIT_ALLOW_PROTOCOL="file")
        self.project = tmp / "project"
        p = Project(self.project, doc="docs")
        p.add_issue(1, status="blocked", extra="blocked_reason: user_acceptance\n")
        p.add_bundle(1, [1])
        (p.issues.parent / "planning").mkdir()
        (p.issues.parent / "planning/task.md").write_bytes("# 計画\n- 追加する\n".encode())
        previous = Project(tmp / "legacy", governance=False)
        previous.add_issue(1)
        previous.add_bundle(1, [1])
        (previous.issues / "MASTER-IMPLEMENTATION.md").write_bytes(OLD_MASTER.encode())
        empty = tmp / "empty"
        empty.mkdir()
        before = [snapshot(r) for r in (p.issues, previous.root, empty)]
        installed = self.targets[0]
        self.install(old, "--skill", PUBLISH, "--apply")
        board = self.cli(installed / BOARD, "--repo", ".")
        self.assertIs(board["verified"], False)
        self.assertIsNone(board["counts"]["issues"])
        html = p.issues.parent / "dashboard/index.html"
        legacy = html.read_bytes()
        self.assertIn(b"<!-- bocchi-for-loop dashboard -->", legacy[:72])
        # Even while both markers say 1.2.1, content changes require an update.
        plans = self.install(ROOT, "--skill", PUBLISH, "--diff")
        self.assertEqual(len(plans), 2)
        self.assertTrue(all(s["state"] == "update" and "scripts/generate_dashboard.py" in s["changed"]
                            for s in plans))
        self.assertEqual(html.read_bytes(), legacy)
        self.install(ROOT, "--skill", PUBLISH, "--apply")
        for target in self.targets:
            board = self.cli(target / BOARD, "--repo", ".")
            self.assertIs(board["verified"], True)
            self.assertEqual(board["counts"]["acceptance"], 1)
        self.assertTrue(all(s["state"] == "unchanged" for s in self.install(ROOT, "--skill", PUBLISH)))
        self.install(old, "--apply")
        original = [snapshot(t) for t in self.targets]
        commands = [(AUDIT, "--repo", ".", "--details"), (AUDIT, "--repo", ".", "--bundle", "BUNDLE-01"),
                    (AUDIT, "--repo", previous.root), (MANAGER, "scan", "--read-only"),
                    (INIT, "--project-root", empty, "--default-branch", "main"),
                    (MIGRATE, "--project-root", previous.root, "--default-branch", "main"),
                    (BOARD, "--repo", ".")]
        def reports():
            return [self.cli(installed / script, *args) for script, *args in commands]

        baseline = reports()
        self.assertTrue(baseline[-1]["verified"])
        self.assertIsNone(baseline[2]["rules_version"])
        plans = self.install(ROOT, "--diff")
        self.assertEqual(len(plans), 10)
        self.assertTrue(all(s["state"] == "update" and s["changed"] for s in plans))
        self.assertEqual([snapshot(t) for t in self.targets], original)

        # Fail the switch to a staged new package, then retry the same upgrade.
        move = sync.move_into_empty
        def interrupt(src, dst):
            if src.name == "new":
                raise OSError("simulated interruption")
            move(src, dst)
        stream = io.StringIO()
        with patch.object(sync, "move_into_empty", interrupt), patch.object(sync, "load_config", return_value={}), \
                patch.object(sys, "stdout", stream):
            status = sync.main(["--dest", str(installed), "--backup-dir", str(tmp / "failure"),
                                "--skill", PUBLISH, "--apply"])
        self.assertEqual(status, 2)
        self.assertEqual(json.loads(stream.getvalue())["targets"][0]["skills"][0]["result"], "restored")
        self.assertEqual([snapshot(t) for t in self.targets], original)
        changes = self.install(ROOT, "--apply")
        self.assertTrue(all(s["state"] == "unchanged" for s in self.install(ROOT, "--apply")))
        self.assertEqual(snapshot(installed), snapshot(self.targets[1]))
        for row in changes:
            marker = json.loads((Path(row["dest"]) / MARKER).read_bytes())
            self.assertEqual(marker, {"version": VERSION, "source": sync.SOURCE_ID})
        current = reports()
        for a, b in zip(baseline, current):
            self.compatible(a, b)
        for key in ("status_counts", "acceptance_queue", "rules_version"):
            self.assertEqual(baseline[0][key], current[0][key])
        for a, b in zip(baseline[0]["details"]["issues"], current[0]["details"]["issues"]):
            self.assertEqual((a["id"], a["status"]), (b["id"], b["status"]))
        copies = separate(self, installed, tmp / "isolated", self.env)
        exercise = StandaloneTest()
        try:
            exercise.exercise(copies, tmp / "exercise", self.env)
        finally:
            exercise.doCleanups()
        self.assertEqual([snapshot(r) for r in (p.issues, previous.root, empty)], before)
        # Preserve edits made since the update. Restore only whole, backed-up skills.
        config.write_bytes(config.read_bytes() + b"\n")
        edited = config.read_bytes()
        note = p.issues / "ISSUE-0001.md"
        note.write_bytes(note.read_bytes() + b"\n## Notes\n- subsequent work\n")
        ledger = snapshot(p.issues)
        for row in changes:
            dest, backup = Path(row["dest"]), Path(row["backup"])
            self.assertIn(dest.resolve().parent, self.targets)
            self.assertTrue(backup.resolve().is_relative_to(tmp / "backups"))
            dest.rename(tmp / (dest.parent.name + "-" + dest.name))
            shutil.copytree(backup, dest)
        self.assertEqual([snapshot(t) for t in self.targets], original)
        self.assertEqual(reports()[0]["status_counts"], baseline[0]["status_counts"])
        self.assertEqual(snapshot(p.issues), ledger)
        self.assertEqual(config.read_bytes(), edited)
        print(f"{revision[:7]} -> {VERSION}: both targets, rollback, CLI and {len(copies)} scripts OK", flush=True)

    def test_history(self):
        for revision in BASELINES:
            with self.subTest(source=revision), tempfile.TemporaryDirectory() as tmp:
                self.compare(revision, Path(tmp).resolve())


if __name__ == "__main__":
    unittest.main(defaultTest="Upgrade")

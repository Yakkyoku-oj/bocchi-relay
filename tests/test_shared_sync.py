"""Exercise canonical content, isolated installations and recovery in temporary roots."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import shared_files as shared  # noqa: E402
import sync_skills as sync  # noqa: E402


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}


class SharedSyncTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.repo = self.base / "distribution"
        self.codex = self.base / "codex"
        self.claude = self.base / "claude"
        self.backups = self.base / "backups"
        for name in ("skills", "rules"):
            shutil.copytree(ROOT / name, self.repo / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.targets = {"codex": self.codex, "claude": self.claude}
        config = {"sync": {f"{name}_skills_dir": str(path) for name, path in self.targets.items()}}
        config["sync"]["backup_dir"] = str(self.backups)
        self.config = config
        for field, value in [("REPO_ROOT", self.repo), ("load_config", lambda: config),
                             ("read_version", lambda: "test")]:
            mocked = patch.object(sync, field, value)
            mocked.start()
            self.addCleanup(mocked.stop)

    def sync(self, *args, code=0):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            status = sync.main(list(args))
        report = json.loads(buffer.getvalue())
        self.assertEqual(status, code, report["errors"])
        return report

    def test_full_plan_and_install_use_sources_without_regeneration(self):
        self.sync("--target", "all", "--apply")
        mapping = shared.mapping()
        for rel in set(mapping.values()):
            with (self.repo / rel).open("ab") as stream:
                stream.write(b"\n# new shared revision\n")
        before = snapshot(self.repo)
        installed = snapshot(self.codex)
        dry = self.sync("--target", "all", "--diff")
        self.assertEqual(dry["mode"], "dry-run")
        self.assertEqual(snapshot(self.codex), installed)
        self.assertEqual(snapshot(self.claude), installed)
        for target in dry["targets"]:
            for plan in target["skills"]:
                expected = {rel.relative_to("skills", plan["name"]).as_posix()
                            for rel in set(mapping) | set(mapping.values())
                            if rel.parts[:2] == ("skills", plan["name"])}
                if plan["name"] == shared.EXECUTE:
                    expected.add("scripts/audit_bundle.py")
                if plan["name"] == shared.PUBLISH:
                    expected.add("scripts/generate_dashboard.py")
                if plan["name"] == "implementation-governance-init":
                    expected.update(("scripts/initialize_governance.py", "scripts/migrate_to_v1.py"))
                self.assertEqual(set(plan["changed"]), expected)
                self.assertEqual(sum(line.startswith("+") and "# new shared revision" in line
                                     for line in plan["diff"].splitlines()), len(expected))
        self.sync("--target", "all", "--apply")
        for root in self.targets.values():
            for dest, src in mapping.items():
                self.assertEqual((root / dest.relative_to("skills")).read_bytes(), before[src])
        self.assertTrue(all(p["state"] == "unchanged" for t in self.sync("--target", "all")["targets"]
                            for p in t["skills"]))
        self.assertEqual(snapshot(self.repo), before)

    def test_only_registered_assets_in_archive_and_checkout(self):
        skill = self.repo / "skills" / shared.PUBLISH
        expected = {Path(name, rel): data for name, files in
                    sync.distribution(self.repo, list(sync.ASSETS)).items() for rel, data in files.items()}
        self.assertEqual(set(expected), set(snapshot(self.repo / "skills")))
        for rel in ("trace.log", "config.json", "references/draft.md", "scripts/stray.py",
                    "missing/deep/foo.tmp", ".cache/debug.txt", "__pycache__/junk.pyc"):
            path = skill / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"private-content")
        (self.repo / "skills/unlisted").mkdir()
        (self.repo / "skills/unlisted/SKILL.md").write_bytes(b"private-content")
        for checkout in (False, True):
            if checkout:
                (self.repo / ".gitignore").write_bytes(b"*.log\n")
                subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
            dest = self.base / str(checkout)
            args = ("--dest", str(dest), "--diff")
            dry = self.sync(*args)
            self.assertNotIn("private-content", json.dumps(dry))
            installed = self.sync(*args, "--apply")
            self.assertEqual([p["added"] for p in dry["targets"][0]["skills"]],
                             [p["added"] for p in installed["targets"][0]["skills"]])
            self.assertEqual({k: v for k, v in snapshot(dest).items() if k.name != sync.MARKER}, expected)
            self.assertFalse((dest / shared.PUBLISH / "missing").exists())

    def test_snapshot_preflight_blocks_all_without_disclosing_findings(self):
        args = ("--target", "all", "--diff")
        self.config["public_check"] = {"forbidden": ["synthetic-private"]}
        self.sync(*args, "--apply")
        before = [snapshot(path) for path in self.targets.values()]
        original = self.repo / "rules/git-workflow.md"
        clean = original.read_bytes()
        for data in (b"synthetic-private", b"bad\x00text", b"\xff", b"bad@" + b"host.invalid"):
            original.write_bytes(data)
            for apply in ([], ["--apply"]):
                report = self.sync(*args, *apply, code=2)
                self.assertNotIn("synthetic-private", json.dumps(report))
                self.assertNotIn("host.invalid", json.dumps(report))
                self.assertEqual(report["targets"], [])
        original.write_bytes(clean)
        self.config["public_check"]["forbidden"] = ["dashboard.html"]
        self.sync(*args, "--apply", code=2)
        self.assertEqual(before, [snapshot(path) for path in self.targets.values()])
        self.assertFalse(self.backups.exists())

    def test_standalone_build_failure_preserves_all_roots(self):
        args = ("--target", "all", "--apply")
        self.sync(*args)
        original = self.repo / "skills" / shared.EXECUTE / "scripts/bocchi_markdown.py"
        clean = original.read_bytes()
        for data in (b"def broken(", b"# missing exports\n", clean + b"\nimport unregistered_helper\n"):
            original.write_bytes(data)
            before = snapshot(self.base)
            report = self.sync(*args, code=2)
            self.assertEqual(report["targets"], [])
            self.assertEqual(snapshot(self.base), before)
        original.write_bytes(clean)
        self.config["public_check"] = {"forbidden": ["def _relay_bocchi_markdown("]}
        before = snapshot(self.base)
        self.sync(*args, code=2)
        self.assertEqual(snapshot(self.base), before)
        self.assertFalse(self.backups.exists())

    def test_publisher_requires_its_build_inputs_before_installation(self):
        args = ("--target", "all", "--skill", shared.PUBLISH, "--apply")
        for rel in ("repo-changelog-publish/scripts/dashboard.html",
                    "execute-implementation-bundle/scripts/audit_bundle.py",
                    "document-issue-manager/scripts/candidate_review.py"):
            source = self.repo / "skills" / rel
            original = source.read_bytes()
            source.write_bytes(b"incomplete")
            self.assertEqual(self.sync(*args, code=2)["targets"], [])
            source.write_bytes(original)
        self.assertFalse(any(p.exists() for p in (self.codex, self.claude, self.backups)))

    def test_missing_or_linked_required_asset_blocks_before_installation(self):
        args = ("--target", "all", "--apply")
        asset = self.repo / "skills" / shared.PUBLISH / "scripts/dashboard.html"
        asset.unlink()
        self.sync(*args, code=2)
        os.link(self.repo / "rules/git-workflow.md", asset)
        self.sync(*args, code=2)
        self.assertFalse(any(p.exists() for p in (self.codex, self.claude, self.backups)))

    def test_single_skill_uses_same_planned_revision_for_both_targets(self):
        source = self.repo / "rules/git-workflow.md"
        source.write_bytes(b"planned revision")
        install = sync.install

        def change_after_plan(*args, **kwargs):
            source.write_bytes(b"later edit")
            return install(*args, **kwargs)

        args = ("--target", "all", "--skill", shared.PUBLISH)
        with patch.object(sync, "install", change_after_plan):
            report = self.sync(*args, "--apply", "--diff")
        for target in report["targets"]:
            plan, = target["skills"]
            self.assertIn("+planned revision", plan["diff"])
            self.assertEqual((Path(plan["dest"]) / "references/git-workflow.md").read_bytes(),
                             b"planned revision")
        for target in self.sync(*args)["targets"]:
            self.assertEqual(target["skills"][0]["changed"], ["references/git-workflow.md"])

    def test_missing_source_and_collision_block_all_targets(self):
        with patch.object(shared, "SHARED", (*shared.SHARED, shared.SHARED[0])):
            self.assertEqual(self.sync("--target", "all", "--apply", code=2)["mode"], "blocked")
        (self.repo / "rules/out-of-loop.md").unlink()
        self.assertTrue(self.sync("--target", "all", "--apply", code=2)["errors"])
        for root in [self.codex, self.claude, self.backups]:
            self.assertFalse(root.exists())

    def test_update_failure_restores_old_distribution(self):
        args = ("--target", "codex", "--skill", shared.PUBLISH, "--apply")
        self.sync(*args)
        old = snapshot(self.codex)
        (self.repo / "rules/git-workflow.md").write_bytes(b"new workflow")
        move = sync.move_into_empty

        def interrupt(src, dst):
            if src.name == "new":
                raise OSError("synthetic failure")
            move(src, dst)

        with patch.object(sync, "move_into_empty", interrupt):
            report = self.sync(*args, code=2)
        self.assertEqual(report["targets"][0]["skills"][0]["result"], "restored")
        self.assertEqual(snapshot(self.codex), old)
        self.sync(*args)
        self.assertEqual((self.codex / shared.PUBLISH / "references/git-workflow.md").read_bytes(),
                         b"new workflow")

    def test_single_skills_run_without_source_or_siblings(self):
        # Missing generated copies must not require a write to the checkout.
        expected = shared.shared_bytes(self.repo)
        for dest in expected:
            (self.repo / dest).unlink()
        before = snapshot(self.repo)
        singles = {}
        for skill in sorted((self.repo / "skills").iterdir()):
            root = self.base / ("single-" + skill.name)
            self.sync("--dest", str(root), "--skill", skill.name, "--apply")
            self.assertEqual([item.name for item in root.iterdir()], [skill.name])
            singles[skill.name] = root / skill.name
            marker = json.loads((root / skill.name / sync.MARKER).read_bytes())
            self.assertEqual(marker, {"source": sync.SOURCE_ID, "version": "test"})
        self.assertEqual(snapshot(self.repo), before)
        self.repo.rename(self.base / "offline")
        for dest, data in expected.items():
            path = singles[dest.parts[1]].joinpath(*dest.parts[2:])
            self.assertFalse(path.is_symlink())
            self.assertEqual(path.read_bytes(), data)

        project = self.base / "project"
        project.mkdir()
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="core.hooksPath",
                   GIT_CONFIG_VALUE_0=str(self.base / "no-hooks"))

        def run(*args):
            proc = subprocess.run(args, cwd=project, env=env, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            return proc.stdout

        def cli(name, script, *args):
            return json.loads(run(sys.executable, "-E", "-s", "-B", "-X", "utf8",
                                  singles[name] / "scripts" / script, *args))

        run("git", "init", "-q", "-b", "main")
        run("git", "-c", "user.name=Synthetic", "-c", "user.email=synthetic@example.org",
            "commit", "-qm", "base", "--allow-empty")
        cli("implementation-governance-init", "initialize_governance.py",
            "--project-root", ".", "--default-branch", "main", "--apply")
        self.assertEqual(cli(shared.EXECUTE, "audit_bundle.py", "--repo", ".")["errors"], [])
        for name in (shared.EXECUTE, shared.PUBLISH):
            result = cli(name, "check_git_scope.py", "--repo", ".", "--branch", "main",
                         "--path", "documents/issues/README.md")
            self.assertEqual(result["result"], "disjoint")

"""Exercise one distributed Python file per directory, outside its installation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_audit import Project
from test_compatibility import AUDIT, BOARD, INIT, MANAGER, MIGRATE, SYNC, snapshot
import test_git_privacy
from test_migrate import OLD_MASTER

IMPORT = """import importlib.util, sys
spec = importlib.util.spec_from_file_location('isolated_skill', sys.argv[1])
spec.loader.exec_module(importlib.util.module_from_spec(spec))
"""
PYTHON = [sys.executable, "-I", "-B", "-S", "-X", "utf8"]


def isolated(path, cwd, env, *args, load=False, data=None):
    assert cwd.resolve() != path.parent.resolve() and list(path.parent.iterdir()) == [path]
    return subprocess.run([*PYTHON, *(["-c", IMPORT] if load else []), path, *args],
                          cwd=cwd, env=env, input=data or b"", capture_output=True)


def separate(case, installed, work, env):
    """Also used by the upgrade check after restoring or changing installations."""
    copies = {}
    for path in sorted(installed.glob("*/scripts/*.py")):
        relative = path.relative_to(installed).as_posix()
        dest = work / str(len(copies)) / path.name
        dest.parent.mkdir(parents=True)
        dest.write_bytes(path.read_bytes())
        loaded = isolated(dest, work, env, load=True)
        case.assertEqual((loaded.returncode, loaded.stdout, loaded.stderr), (0, b"", b""), relative)
        if b'if __name__ == "__main__":' in dest.read_bytes():
            if path.name == "check_migration.py":
                refused = isolated(dest, work, env, data=b"{}")
                case.assertEqual((refused.returncode, json.loads(refused.stdout)), (2, {"result": "blocked"}))
            else:
                help_text = isolated(dest, work, env, "--help")
                case.assertEqual(help_text.returncode, 0, help_text.stderr)
                case.assertIn(b"usage:", help_text.stdout)
        copies[relative] = dest
    case.assertEqual(len({Path(p).parts[0] for p in copies}), 5)
    return copies


class StandaloneTest(unittest.TestCase):
    def test_missing_local_module_is_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            script = root / "only" / "audit_bundle.py"
            script.parent.mkdir()
            script.write_bytes(b"from bocchi_markdown import bundle_fields\n")
            (root / "bocchi_markdown.py").write_bytes(b"bundle_fields = None\n")
            for loading in (True, False):
                result = isolated(script, root, dict(os.environ, PYTHONPATH=str(root)), load=loading)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(b"ModuleNotFoundError", result.stderr)

    def test_all_and_single_installations_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("GIT_", "BOCCHI_"))}
            env.update(BOCCHI_CONFIG=str(root / "absent.json"), GIT_CONFIG_GLOBAL=os.devnull,
                       GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="file", PYTHONPATH=str(root))

            def install(dest, *args):
                p = subprocess.run([sys.executable, "-B", SYNC, "--dest", dest, "--backup-dir",
                                    root / "backups", "--apply", *args], cwd=root, env=env, capture_output=True)
                self.assertEqual(p.returncode, 0, p.stderr + p.stdout)

            full = root / "full"
            install(full)
            all_files = separate(self, full, root / "all", env)
            singles = {}
            for skill in sorted(full.iterdir()):
                dest = root / ("single-" + skill.name)
                install(dest, "--skill", skill.name)
                self.assertEqual(list(dest.iterdir()), [dest / skill.name])
                for file in dest.glob("*/scripts/*.py"):
                    relative = file.relative_to(dest).as_posix()
                    self.assertEqual(file.read_bytes(), all_files[relative].read_bytes())
                    singles[relative] = file
            self.assertEqual(set(singles), set(all_files))
            # Exercise each single-skill result independently, with no installed neighbours.
            for rel, file in singles.items():
                dest = root / "single" / Path(rel).parts[0] / "scripts" / file.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(file.read_bytes())
            single_files = separate(self, root / "single", root / "one", env)
            for label, copies in (("all", all_files), ("single", single_files)):
                with self.subTest(installation=label):
                    self.exercise(copies, root / ("exercise-" + label), env)

    def exercise(self, scripts, root, env):
        def cli(name, *args, code=0):
            result = isolated(scripts[name], project, env, *args)
            self.assertEqual(result.returncode, code, result.stderr + result.stdout)
            self.assertFalse(result.stderr)
            return json.loads(result.stdout)

        root.mkdir()
        project = root / "empty"
        project.mkdir()
        initial = cli(INIT, "--project-root", ".", "--default-branch", "main")
        self.assertEqual(initial["status"], "dry-run")
        self.assertIsInstance(initial["plan"], list)
        self.assertEqual(snapshot(project), {})
        for doc in ("docs", "documents"):
            project = root / ("sample-" + doc)
            p = Project(project, doc=doc, governance=False)
            if doc == "documents":
                (project / "docs").mkdir()
            p.add_issue(1, status="blocked", extra="blocked_reason: user_acceptance\n")
            p.add_bundle(1, [1])
            (p.issues / "MASTER-IMPLEMENTATION.md").write_bytes(OLD_MASTER.encode())
            planning = p.issues.parent / "planning"
            planning.mkdir()
            (planning / "goal.md").write_bytes("# 手続き\n- 選ぶ\n- 確定する\n".encode())
            before = snapshot(project)
            plan = cli(MIGRATE, "--project-root", ".", "--default-branch", "main")
            self.assertEqual(plan["status"], "dry-run")
            self.assertIsInstance(plan["master_chars_after"], int)
            audit = cli(AUDIT, "--repo", ".", "--details")
            self.assertEqual(Path(audit["document_root"]), p.issues.parent)
            self.assertEqual(audit["acceptance_queue"][0]["id"], "ISSUE-0001")
            self.assertEqual(audit["details"]["issues"][0]["bundles"], ["BUNDLE-01"])
            scan = ("scan", "--read-only", "--target", "planning")
            first = cli(MANAGER, *scan)
            self.assertIs(first["complete"], True)
            self.assertEqual(snapshot(project), before)
            candidate = first["candidates"][0]
            entry = {"id": "REQ-01", "revision": 1, "reason": "review", "decision": "accepted",
                     "sources": [{k: candidate[k] for k in ("source", "fingerprint")}], "issues": ["ISSUE-0001"]}
            ledger = p.issues / "_candidates/requirements.json"
            ledger.parent.mkdir()
            ledger.write_bytes(json.dumps({"version": 1, "entries": [entry]}).encode())
            before = snapshot(project)
            reviewed = cli(MANAGER, *scan)
            self.assertEqual(reviewed["requirements"][0]["issues"], ["ISSUE-0001"])
            board = cli(BOARD, "--repo", ".")
            self.assertIs(board["verified"], True)
            self.assertEqual(board["counts"]["acceptance"], 1)
            after = snapshot(project)
            html = after.pop(Path(doc) / "dashboard/index.html").decode()
            self.assertEqual(after, before)
            data = json.loads(html.split('id="dashboard-data">')[1].split("</script>")[0])
            self.assertEqual(data["plans"][0]["requirements"], ["REQ-01"])
            self.assertEqual(data["plans"][0]["bundles"], ["BUNDLE-01"])
            p.add_bundle(1, [99])
            before = snapshot(p.issues)
            failed = cli(AUDIT, "--repo", ".", "--update-master", code=2)
            self.assertIs(failed["master_updated"], False)
            self.assertTrue(failed["errors"])
            unknown = cli(BOARD, "--repo", ".")
            self.assertIs(unknown["verified"], False)
            self.assertIsNone(unknown["counts"]["issues"])
            self.assertEqual(snapshot(p.issues), before)

        git = test_git_privacy.PrivacyTest()
        git.setUp()
        self.addCleanup(git.doCleanups)
        old, new = git.pair()
        ref = "refs/heads/main"
        git.git("update-ref", ref, new)
        url = str(root / "local.git")
        git.git("remote", "add", "origin", url)
        approval = dict(action="replace-email-signing-history", signed=False, old=old, new=new, url=url, ref=ref)
        script = scripts["git-privacy-signing/scripts/check_migration.py"]
        for live, code, expected in [(old, 0, "matched"), (new, 0, "already_current"), ("", 2, "blocked")]:
            plan = json.dumps(dict(repo=".", approval=approval, live=live, ref=ref)).encode()
            result = isolated(script, git.root, git.env, data=plan)
            self.assertEqual((result.returncode, json.loads(result.stdout)), (code, {"result": expected}))
        self.assertEqual(git.git("rev-parse", "HEAD"), new)
        self.assertEqual(git.git("status", "--porcelain"), "")

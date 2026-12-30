"""Exercise the public CLI from isolated skill installations, with synthetic projects only."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_audit import Project, bundle, issue
import test_migrate

ROOT = Path(__file__).resolve().parents[1]
SYNC = ROOT / "scripts/sync_skills.py"
INIT = "implementation-governance-init/scripts/initialize_governance.py"
MIGRATE = "implementation-governance-init/scripts/migrate_to_v1.py"
AUDIT = "execute-implementation-bundle/scripts/audit_bundle.py"
MANAGER = "document-issue-manager/scripts/document_issue_manager.py"
BOARD = "repo-changelog-publish/scripts/generate_dashboard.py"
PUBLISH = "repo-changelog-publish"
MARKER = ".bocchi-for-loop.json"


def snapshot(folder):
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


class CompatibilityTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.dest = self.base / "installed"
        self.repo = self.base / "project"
        self.repo.mkdir()

    def cli(self, script, *args, code=0, plain=False):
        # The sole configuration and installation roots belong to this test.
        env = dict(os.environ, BOCCHI_CONFIG=str(self.base / "absent.json"))
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", self.dest / script, *args],
                                cwd=self.repo, env=env, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout.decode() if plain else json.loads(result.stdout)

    def sync(self, *args):
        return self.cli(SYNC, "--dest", self.dest, "--backup-dir", self.base / "backup", *args)

    def fields(self, row, **types):
        # The 1.1.0 public fields must still exist. Permit new diagnostics.
        for key, expected in types.items():
            self.assertIn(key, row)
            self.assertIs(type(row[key]), expected, key)

    def test_old_audit_contract_and_document_roots(self):
        self.sync("--apply")
        for doc, governed, both in [("documents", False, False), ("docs", True, False),
                                    ("documents", True, True)]:
            with self.subTest(doc=doc, governed=governed, both=both):
                self.repo = self.base / (doc + str(governed))
                p = Project(self.repo, doc=doc, governance=governed)
                p.add_issue(1, status="done", extra=f"source: {doc}/planning/plan.md\n")
                p.add_issue(2, status="blocked", extra="blocked_reason: user_acceptance\n")
                p.add_issue(3, depends=[1])
                p.add_bundle(1, [1, 2, 3], risk="storage")
                planning = self.repo / doc / "planning"
                planning.mkdir()
                (planning / "plan.md").write_bytes("# Plan\n- 項目を追加する\n".encode())
                if both:
                    other = Project(self.repo, doc="docs", agents=False)
                    other.add_issue(99)
                    (self.repo / "docs/planning").mkdir()
                    (self.repo / "docs/planning/skip.md").write_bytes(b"# Skip\n- Ignore me\n")
                before = snapshot(self.repo)
                report = self.cli(AUDIT, "--repo", ".", "--bundle", "BUNDLE-01", "--today", "2026-12-13")
                self.fields(report, repository=str, document_root=str, document_root_reason=str,
                            rules_version=str if governed else type(None), issue_count=int, bundle_count=int,
                            status_counts=dict, bundles_complete=int, incomplete_bundles=list, next_ready_bundle=str,
                            in_progress=list, blocked=list, acceptance_queue=list, blocked_review_days=int,
                            master_chars=int, warnings=list, errors=list, broken_links=list, bundle=dict)
                self.assertEqual(report["rules_version"], "1" if governed else None)
                self.assertNotIn("details", report)
                self.assertNotIn("master_updated", report)
                self.assertEqual(report["issue_count"], 3)
                self.assertEqual(report["status_counts"], dict(open=1, in_progress=0, blocked=1, done=1, wont_do=0))
                self.fields(report["incomplete_bundles"][0], id=str, title=str, done=int, total=int,
                            complete=bool, has_ready=bool, risk=list)
                self.fields(report["bundle"], id=str, path=str, risk=list, complete=bool, members=list,
                            next_ready=str, active=type(None))
                self.fields(report["bundle"]["members"][2], id=str, status=str, ready=bool, unmet_dependencies=list)
                for key in ("blocked", "acceptance_queue"):
                    self.fields(report[key][0], id=str, title=str, reason=str, days=int, needs_decision=bool)
                self.assertEqual(report["bundle"]["next_ready"], "ISSUE-0003")
                details = self.cli(AUDIT, "--repo", ".", "--doc-root", self.repo / doc, "--details")
                self.assertEqual(details["details"]["bundles"][0]["next_ready"], "ISSUE-0003")
                scan = self.cli(MANAGER, "scan", "--read-only")
                self.assertTrue(scan["complete"])
                self.assertEqual(len(scan["candidates"]), 1)
                self.assertEqual(snapshot(self.repo), before)
                board = self.cli(BOARD, "--repo", ".")
                self.assertTrue(board["verified"])
                self.assertEqual(board["counts"]["plans"], 1)
                self.assertEqual(board["counts"]["issues"], 3)
                self.assertEqual(board["counts"]["acceptance"], 1)
                path = Path(doc) / "dashboard/index.html"
                self.assertEqual(Path(board["output"]), self.repo / path)
                after = snapshot(self.repo)
                after.pop(path)
                self.assertEqual(after, before)
                self.assertEqual(self.cli(MANAGER, "scan", "--json"), scan)

    def test_installed_rule_copies_and_generated_templates_match_sources(self):
        self.sync("--apply")
        for script, rule in [(AUDIT, "git-workflow.md"), (BOARD, "git-workflow.md"),
                             (BOARD, "out-of-loop.md"), (MANAGER, "issue-format.md")]:
            copy = self.dest / Path(script).parts[0] / "references" / rule
            self.assertEqual(copy.read_bytes(), (ROOT / "rules" / rule).read_bytes())
        self.cli(INIT, "--project-root", ".", "--project-name", "<Project>",
                 "--default-branch", "main", "--apply")
        templates = snapshot(ROOT / "rules/templates")
        self.assertEqual({p.as_posix() for p in templates},
                         {"README.md", "TEMPLATE.md", "MASTER-IMPLEMENTATION.md", "governance.json"})
        self.assertEqual(snapshot(self.repo / "documents/issues"), templates)

    def test_fresh_install_and_opt_in_boundaries_are_independent(self):
        self.sync("--apply")
        args = ("--project-root", ".", "--default-branch", "trunk", "--project-name", "Example")
        initial = self.cli(INIT, *args, "--dry-run")
        self.fields(initial, project_root=str, document_root=str, document_root_reason=str, project_name=str,
                    current_issue=type(None), initial_bundle=str, plan=list, created=list,
                    conflicts=list, warnings=list, status=str)
        self.assertEqual(initial["status"], "dry-run")
        self.assertFalse(list(self.repo.iterdir()))
        self.assertEqual(self.cli(INIT, *args, "--apply")["status"], "applied")
        ledger = self.repo / "documents/issues"
        config = ledger / "governance.json"
        settings = json.loads(config.read_bytes())
        dep, risk = "require_depends_on_from_issue", "require_risk_from_bundle"
        self.assertEqual((settings["rules_version"], settings[dep], settings[risk]), ("1", 1, 1))
        self.assertEqual(settings["default_branch"], "trunk")
        (ledger / "ISSUE-0001.md").write_bytes(issue(1).replace("depends_on: []\n", "").encode())
        (ledger / "bundles/BUNDLE-01-example.md").write_bytes(bundle(1, [1]).replace("Risk: なし", "").encode())
        for first, second, expected in [(1, 1, ["ISSUE-0001", "BUNDLE-01"]), (2, 1, ["BUNDLE-01"]),
                                        (1, 2, ["ISSUE-0001"]), (2, 2, [])]:
            with self.subTest(issue=first, bundle=second):
                settings.update({dep: first, risk: second})
                config.write_bytes(json.dumps(settings).encode())
                before = snapshot(self.repo)
                result = self.cli(AUDIT, "--repo", ".", code=2 if expected else 0)
                self.assertEqual(sorted(x.split()[0] for x in result["errors"]), sorted(expected))
                self.assertEqual(snapshot(self.repo), before)
                if expected:
                    failed = self.cli(AUDIT, "--repo", ".", "--update-master", code=2)
                    self.assertFalse(failed["master_updated"])
                    self.assertEqual(snapshot(self.repo), before)
                else:
                    self.assertTrue(all(any(key in w for w in result["warnings"]) for key in ("Risk", "depends_on")))
        self.assertTrue(self.cli(AUDIT, "--repo", ".", "--update-master")["master_updated"])
        self.assertFalse(self.cli(AUDIT, "--repo", ".", "--update-master")["master_updated"])

    def test_pre_v1_migration_and_legacy_candidate_cli(self):
        self.sync("--apply")
        fixture = test_migrate.MigrateTest()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        self.repo = fixture.root
        git = test_migrate.git
        tip = git(self.repo, "rev-parse", "HEAD")
        index = git(self.repo, "ls-files", "--stage")
        before = snapshot(fixture.issues)
        self.assertIsNone(self.cli(AUDIT, "--repo", ".")["rules_version"])
        args = ("--project-root", ".", "--date", "2026-11-11", "--regression", "make test")
        plan = self.cli(MIGRATE, *args)
        self.fields(plan, project_root=str, document_root=str, document_root_reason=str, conflicts=list,
                    warnings=list, status=str, project_name=str, default_branch=str, regression=list,
                    current_bundle=str, current_issue=str, next_step=str, master_chars_before=int,
                    master_chars_after=int, plan=list)
        self.assertEqual(plan["status"], "dry-run")
        self.assertEqual(snapshot(fixture.issues), before)
        applied = self.cli(MIGRATE, *args, "--apply")
        self.assertEqual(applied["status"], "applied")
        self.assertEqual(len(applied["written"]), 3)
        self.assertEqual(self.cli(AUDIT, "--repo", ".")["rules_version"], "1")
        self.assertIn("log line", fixture.history())
        result = self.cli(MANAGER, "scan", "--documents", "documents", "--issues", "documents/issues",
                          "--date", "2026-11-11", plain=True)
        self.assertTrue(result.startswith("Wrote "))
        self.assertTrue((fixture.issues / "_candidates/candidates-2026-11-11.md").exists())
        for name, content in before.items():
            if name != Path("MASTER-IMPLEMENTATION.md"):
                self.assertEqual((fixture.issues / name).read_bytes(), content)
        self.assertEqual(git(self.repo, "rev-parse", "HEAD"), tip)
        self.assertEqual(git(self.repo, "ls-files", "--stage"), index)

    def test_standalone_privacy_install(self):
        name = "git-privacy-signing"
        self.sync("--skill", name, "--apply")
        self.assertEqual([p.name for p in self.dest.iterdir()], [name])
        for rule in ("git-privacy-signing.md", "git-workflow.md"):
            self.assertEqual((self.dest / name / "references" / rule).read_bytes(),
                             (ROOT / "rules" / rule).read_bytes())
        for script in ("inspect_identity.py", "verify_history.py", "check_migration.py"):
            self.assertTrue((self.dest / name / "scripts" / script).is_file())
        self.assertEqual(self.cli(name + "/scripts/verify_history.py", "--repo", ".",
                                  "--old", "bad", "--new", "bad", code=2), {"history_matches": False})

    def test_single_then_full_install_and_rollback(self):
        p = Project(self.repo)
        p.add_issue(1)
        p.add_bundle(1, [1])
        ledger = snapshot(p.issues)
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        one = self.sync("--skill", PUBLISH, "--diff")
        self.assertEqual((one["mode"], one["version"]), ("dry-run", version))
        self.assertFalse(self.dest.exists())
        self.sync("--skill", PUBLISH, "--apply")
        self.assertEqual([d.name for d in self.dest.iterdir()], [PUBLISH])
        standalone = self.cli(BOARD, "--repo", ".")
        self.assertTrue(standalone["verified"])
        self.assertEqual(standalone["counts"]["issues"], 1)
        p.add_bundle(1, [99])
        unavailable = self.cli(BOARD, "--repo", ".")
        self.assertFalse(unavailable["verified"])
        self.assertIsNone(unavailable["counts"]["issues"])
        p.add_bundle(1, [1])
        self.sync("--apply")
        self.assertTrue(self.cli(BOARD, "--repo", ".")["verified"])
        originals = {}
        for skill in self.dest.iterdir():
            marker = skill / MARKER
            meta = json.loads(marker.read_bytes())
            self.assertEqual(meta["version"], version)
            meta["version"] = "previous"
            marker.write_bytes(json.dumps(meta).encode())
            (skill / "SKILL.md").write_bytes(b"synthetic prior version\n")
            originals[skill.name] = snapshot(skill)
        planned = self.sync("--diff")["targets"][0]["skills"]
        self.assertEqual(len(planned), 5)
        for entry in planned:
            self.assertEqual(entry["state"], "update")
            self.assertEqual(entry["changed"], ["SKILL.md"])
            self.assertFalse(entry["removed"])
            self.assertEqual(snapshot(self.dest / entry["name"]), originals[entry["name"]])
        updates = self.sync("--apply")["targets"][0]["skills"]
        self.assertTrue(all(p["state"] == "unchanged" for p in self.sync()["targets"][0]["skills"]))
        for item in updates:
            folder = self.dest / item["name"]
            backup = Path(item["backup"])
            self.assertEqual(snapshot(backup), originals[item["name"]])
            folder.rename(self.base / ("new-" + item["name"]))
            shutil.copytree(backup, folder)
            self.assertEqual(snapshot(folder), originals[item["name"]])
        self.assertEqual(snapshot(p.issues), ledger)

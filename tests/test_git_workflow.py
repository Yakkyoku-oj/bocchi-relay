"""Exercise the documented Git gates using disposable repositories and local transport only."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

from test_audit import AUDIT, Project

SKILLS = Path(__file__).resolve().parents[1] / "skills"
CHECK = SKILLS / "execute-implementation-bundle/scripts/check_git_scope.py"
PUBLISH_CHECK = SKILLS / "repo-changelog-publish/scripts/check_git_scope.py"
PLAN = "docs/planning/plan [1].md"
LOG = "docs/changelogs/2000-01-01.md"


class GitWorkflowTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "sample"
        self.root.mkdir()
        self.destination = self.root.parent / "local.git"
        self.env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="file",
                        GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="1",
                        GIT_CONFIG_KEY_0="core.hooksPath", GIT_CONFIG_VALUE_0=str(self.root.parent / "no-hooks"))
        self.git("init", "-q", "-b", "trunk")
        self.git("config", "user.name", "Synthetic")
        self.git("config", "user.email", "synthetic@example.org")
        self.git("config", "core.autocrlf", "false")
        self.git("init", "--bare", "-q", "-b", "trunk", str(self.destination))
        self.ledger = ["docs/issues/" + name for name in
                       ("ISSUE-0001.md", "bundles/BUNDLE-01.md", "MASTER-IMPLEMENTATION.md")]
        for name in self.ledger:
            self.write(name, "unchanged\n")
        self.write(LOG, "# 2000-01-01\n")
        self.git("add", "--", *self.ledger, LOG)
        self.git("commit", "-qm", "base")
        self.base = self.git("rev-parse", "HEAD")
        self.send(self.base)

    def git(self, *args):
        return subprocess.run(["git", "--literal-pathspecs", *args], cwd=self.root, env=self.env,
                              text=True, encoding="utf-8", capture_output=True, check=True).stdout.strip()

    def send(self, tip):
        self.git("push", "-q", "--no-follow-tags", str(self.destination), f"{tip}:refs/heads/trunk")

    def remote_tip(self):
        return self.git("ls-remote", "--exit-code", str(self.destination), "refs/heads/trunk").split()[0]

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())

    def check(self, *args, code=0, branch="trunk", root=None):
        result = subprocess.run([sys.executable, "-B", str(CHECK), "--repo", str(root or self.root),
                                 "--branch", branch, *args], env=self.env, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def docs_commit(self):
        self.write(PLAN, "# Proposal\n")
        self.write(LOG, "# 2000-01-01\n\n## 文書のみ\n\n- [Plan](../planning/plan%20%5B1%5D.md)\n")
        self.assertEqual(self.check("--path", PLAN, "--path", LOG)["result"], "disjoint")
        self.git("add", "--", PLAN, LOG)
        self.git("commit", "-qm", "docs: record proposal", "--only", "--", PLAN, LOG)
        return self.git("rev-parse", "HEAD")

    def test_private_email_replacement_preserves_evidence_but_blocks_push(self):
        backup = str(self.root.parent / "private.bundle")
        self.git("bundle", "create", backup, "trunk")
        restored = str(self.root.parent / "restored")
        self.git("clone", "-q", "-b", "trunk", backup, restored)
        self.assertEqual(self.git("-C", restored, "rev-parse", "HEAD"), self.base)
        for args in (("rev-list", "--objects", "trunk"), ("ls-tree", "-r", "trunk")):
            self.assertEqual(self.git("-C", restored, *args), self.git(*args))
        self.root = Path(restored)
        self.git("fsck", "--full")
        self.git("config", "user.name", "Synthetic")

        # Rebuild only the synthetic root in isolation, without moving trunk.
        def record(rev):
            return self.git("show", "-s", "--format=%T%n%P%n%an <%ae> %ai%n%cn <%ce> %ci%n%B", rev)

        original = record(self.base)
        public = "1+synthetic@users.noreply.github.com"
        self.env.update(GIT_AUTHOR_EMAIL=public, GIT_COMMITTER_EMAIL=public,
                        GIT_AUTHOR_DATE=self.git("show", "-s", "--format=%ai", self.base),
                        GIT_COMMITTER_DATE=self.git("show", "-s", "--format=%ci", self.base))
        candidate = self.git("commit-tree", "HEAD^{tree}", "-m", "base")
        self.assertEqual(record(candidate), original.replace("synthetic@example.org", public))
        self.git("switch", "-q", "-c", "candidate", candidate)
        result = self.check("--remote-tip", self.base, "--approved", candidate,
                            branch="candidate", code=2)
        self.assertEqual(result["result"], "blocked")
        self.assertEqual(self.remote_tip(), self.base)

    def test_distributed_checks_are_identical(self):
        self.assertEqual(CHECK.read_bytes(), PUBLISH_CHECK.read_bytes())

    def test_scoped_commit_preserves_unrelated_staging_and_ledger(self):
        self.write("other.md", "staged\n")
        self.git("add", "--", "other.md")
        self.write("other.md", "unstaged\n")
        index = self.git("ls-files", "--stage", "--", "other.md")
        tip = self.docs_commit()
        self.assertEqual(set(self.git("diff", "--name-only", self.base, tip).splitlines()), {PLAN, LOG})
        self.assertEqual(index, self.git("ls-files", "--stage", "--", "other.md"))
        self.assertEqual(self.git("diff", "--cached", "--name-only"), "other.md")
        self.assertEqual((self.root / "other.md").read_bytes(), b"unstaged\n")
        self.assertEqual(self.git("status", "--porcelain", "--", *self.ledger), "")
        self.assertEqual(self.check("--remote-tip", self.remote_tip(), "--approved", tip)["result"], "matched")

    def test_overlap_branch_and_root_mismatch_stop_without_changing_state(self):
        self.write(LOG, "another task\n")
        self.git("add", "--", LOG)
        self.write(LOG, "another task\nnew work\n")
        before = self.git("ls-files", "--stage")
        self.assertIn("staged", self.check("--path", LOG, code=2)["error"])
        self.check("--path", PLAN, branch="different", code=2)
        self.check("--path", PLAN, root=self.root / "docs", code=2)
        self.check("--path", "../outside", code=2)
        self.assertEqual(self.git("ls-files", "--stage"), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), self.base)
        self.assertEqual((self.root / LOG).read_bytes(), b"another task\nnew work\n")

    def test_unapproved_bundle_and_other_commit_block_publication(self):
        for title in ("BUNDLE-01: pending approval", "unrelated work"):
            self.git("commit", "--allow-empty", "-qm", title)
        pending = self.git("rev-parse", "HEAD^")
        other = self.git("rev-parse", "HEAD")
        tip = self.docs_commit()
        blocked = self.check("--remote-tip", self.remote_tip(), "--approved", tip, code=2)
        self.assertEqual(blocked["outgoing"], [pending, other, tip])
        self.assertEqual(blocked["unapproved"], [pending, other])
        self.assertEqual(self.remote_tip(), self.base)

    def test_unknown_tip_divergence_and_unverified_approval_stop(self):
        tip = self.docs_commit()
        for ref in ("0" * 40, "HEAD", self.base[:7]):
            self.check("--remote-tip", ref, "--approved", tip, code=2)
        self.check("--remote-tip", self.base, code=2)
        self.check("--remote-tip", self.base, "--approved", self.base, code=2)
        tree = self.git("rev-parse", "HEAD^{tree}")
        divergent = self.git("commit-tree", tree, "-p", self.base, "-m", "diverged")
        self.check("--remote-tip", divergent, "--approved", tip, code=2)
        self.assertEqual(self.remote_tip(), self.base)

    def test_merged_side_history_and_changes_after_approval_are_not_hidden(self):
        self.git("switch", "-qc", "side")
        self.git("commit", "--allow-empty", "-qm", "unrelated side work")
        side = self.git("rev-parse", "HEAD")
        self.git("switch", "-q", "trunk")
        docs = self.docs_commit()
        self.git("merge", "--no-ff", "-qm", "merge", "side")
        merge = self.git("rev-parse", "HEAD")
        result = self.check("--remote-tip", self.base, "--approved", docs, "--approved", merge, code=2)
        self.assertEqual(result["unapproved"], [side])
        self.assertEqual(self.remote_tip(), self.base)

    def refresh_master(self):
        result = subprocess.run([sys.executable, "-B", str(AUDIT), "--repo", str(self.root),
                                 "--update-master"], env=self.env, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_conditional_master_pointer_preserves_resume_choices(self):
        project = Project(self.root)
        project.add_bundle(1, [1])
        master = project.issues / "MASTER-IMPLEMENTATION.md"
        template = (SKILLS.parent / "rules/templates" / master.name).read_bytes()
        master.write_bytes(template)
        prefix = template.split(b"<!-- bocchi:generated:start -->")[0]
        self.assertIn("承認範囲・送信先の履歴".encode(), prefix)
        for status in ("open", "in_progress", "blocked", "done"):
            with self.subTest(status=status):
                extra = "blocked_reason: user_acceptance\n" if status == "blocked" else ""
                project.add_issue(1, status=status, extra=extra)
                issue = project.issues / "ISSUE-0001.md"
                original = issue.read_bytes()
                report = self.refresh_master()
                self.assertEqual(bool(report["in_progress"]), status == "in_progress")
                self.assertEqual(bool(report["acceptance_queue"]), status == "blocked")
                self.assertEqual(report["next_ready_bundle"], "BUNDLE-01" if status == "open" else None)
                snapshot = master.read_bytes()
                self.assertTrue(snapshot.startswith(prefix))
                self.assertLessEqual(len(snapshot.decode()), 10000)
                self.assertFalse(self.refresh_master()["master_updated"])
                self.assertEqual(master.read_bytes(), snapshot)
                self.assertEqual(issue.read_bytes(), original)
        self.assertEqual(self.git("status", "--porcelain", "--", *self.ledger), "")

    def test_retry_after_simulated_auth_error_uses_existing_commit_once(self):
        project = Project(self.root)
        project.add_bundle(1, [1])
        project.add_issue(1, status="done")
        master = project.issues / "MASTER-IMPLEMENTATION.md"
        master.write_bytes((SKILLS.parent / "rules/templates" / master.name).read_bytes())
        self.assertTrue(self.refresh_master()["master_updated"])
        snapshot = master.read_bytes()
        tip = self.docs_commit()
        self.check("--remote-tip", self.remote_tip(), code=2)
        self.assertFalse(self.refresh_master()["master_updated"])
        failed = Mock(side_effect=PermissionError("simulated authentication failure"))

        def retry(transport):
            report = self.check("--remote-tip", self.remote_tip(), "--approved", tip)
            if report["result"] == "matched":
                transport(report["tip"])
            return report["result"]

        with self.assertRaises(PermissionError):
            retry(failed)
        self.assertFalse(self.refresh_master()["master_updated"])
        self.assertEqual(self.remote_tip(), self.base)
        self.assertEqual(retry(self.send), "matched")
        self.assertEqual(self.remote_tip(), tip)
        self.assertEqual(retry(failed), "already_current")
        self.assertFalse(self.refresh_master()["master_updated"])
        self.assertEqual(master.read_bytes(), snapshot)
        failed.assert_called_once_with(tip)
        self.assertEqual(self.git("rev-list", "--count", f"{self.base}..HEAD"), "1")
        self.assertEqual((self.root / LOG).read_text(encoding="utf-8").count("## 文書のみ"), 1)

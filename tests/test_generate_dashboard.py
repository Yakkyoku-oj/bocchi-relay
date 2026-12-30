"""Synthetic repositories for offline dashboard generation. No remote data or services."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_audit import Project
from test_shared_sync import snapshot, sync
import test_git_workflow

SKILLS = Path(__file__).resolve().parents[1] / "skills"
PUBLISH = SKILLS / "repo-changelog-publish"
SCRIPT = PUBLISH / "scripts/generate_dashboard.py"
sys.path.insert(0, str(SCRIPT.parent))
import generate_dashboard as dashboard  # noqa: E402


class DashboardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name) / "sample"
        self.repo.mkdir()
        self.docs = self.repo / "documents"
        self.output = self.docs / "dashboard/index.html"

    def write(self, name, content):
        path = self.docs / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode())
        return path

    def sample(self):
        p = Project(self.repo, doc=self.docs.name)
        self.write("planning/group/a.md", "# 原文 A\n\n## 目的\n\n設定を保持する。\n\n## その他\n非表示\n")
        self.write("planning/b.txt", "Text plan\n\nSecond paragraph\n")
        self.write("planning/new.md", "# 未対応\n")
        p.add_issue(1, status="done", extra=f"source: [{self.docs.name}/planning/group/a.md#one, planning/b.txt]\n")
        p.add_issue(2, status="wont_do", extra="source: ../planning/b.txt\n")
        p.add_issue(3, status="blocked", extra="priority: A\nblocked_reason: user_acceptance\n")
        with (p.issues / "ISSUE-0003.md").open("a", encoding="utf-8") as handle:
            handle.write("\n## Notes\n- 確認手順: 開き直す\n- 期待結果: 値が残る\n- 非表示\n")
        p.add_issue(4, depends=[2, 3], extra="source: planning/missing.md\n")
        p.add_issue(5, depends=[1])
        p.add_bundle(1, [1, 2])
        p.add_bundle(2, [3], risk="storage")
        p.add_bundle(3, [4, 5], risk="permission")
        return p

    def data(self):
        return dashboard.collect(self.repo, self.output)

    def test_complete_audit_and_many_to_many_do_not_duplicate_issues(self):
        p = self.sample()
        expected, _ = p.audit(details=True)
        data = self.data()
        self.assertTrue(data["verified"], data["warnings"])
        counts = data["counts"]
        self.assertEqual(counts["plans"], 3)
        self.assertEqual(counts["issues"], expected["issue_count"])
        self.assertEqual(counts["complete"], expected["bundles_complete"])
        self.assertEqual(data["next_bundle"], expected["next_ready_bundle"])
        self.assertEqual(data["queue"], [q["id"] for q in expected["acceptance_queue"]])
        self.assertEqual(data["issues"][2]["confirmation_steps"], "開き直す")
        self.assertEqual(data["issues"][3]["unmet"], {"ISSUE-0002": "wont_do", "ISSUE-0003": "user_acceptance"})
        self.assertTrue(data["issues"][3]["unknown_source"])
        self.assertEqual(data["bundles"][0]["states"], {"done": 1, "wont_do": 1})
        self.assertTrue(data["bundles"][1]["ready_for_handoff"])
        self.assertFalse(data["bundles"][1]["complete"])
        self.assertEqual(data["bundles"][2]["next_ready"], "ISSUE-0005")
        plan = next(p for p in data["plans"] if p["title"] == "原文 A")
        self.assertEqual(plan["purpose"], "設定を保持する。")
        self.assertEqual(plan["issues"], ["ISSUE-0001"])
        self.assertEqual(plan["bundles"], ["BUNDLE-01"])
        self.assertEqual(len(data["issues"][0]["plans"]), 2)
        self.assertIn("未対応", {p["state"] for p in data["plans"]})
        self.assertNotIn("非表示", str(data))

    def test_ledger_links_and_unissued_requirements_use_reviewed_evidence(self):
        self.sample()
        self.write("planning/mapped.md", "# 手続き\n- 選ぶ\n- 確定する\n")
        script = SKILLS / "document-issue-manager/scripts/document_issue_manager.py"
        run = subprocess.run([sys.executable, "-B", str(script), "scan", "--read-only", "--target",
                              "planning/mapped.md"], cwd=self.repo, capture_output=True, check=True)
        candidates = json.loads(run.stdout)["candidates"]
        entries = [{"id": f"REQ-0{n}", "revision": 1, "reason": "review", "decision": "accepted",
                    "sources": [{k: row[k] for k in ("source", "fingerprint")}],
                    "issues": ["ISSUE-0005"] if n == 1 else []} for n, row in enumerate(candidates, 1)]
        self.write("issues/_candidates/requirements.json", json.dumps({"version": 1, "entries": entries}))
        def mapped():
            return next(p for p in self.data()["plans"] if p["title"] == "手続き")
        plan = mapped()
        self.assertEqual(plan["issues"], ["ISSUE-0005"])
        self.assertEqual(plan["bundles"], ["BUNDLE-03"])
        self.assertEqual(plan["unissued"], ["REQ-02"])
        self.assertEqual(plan["state"], "未起票")
        standalone = self.isolate_generator()
        self.cli()
        expected = self.embedded(self.output)
        self.cli(script=standalone)
        actual = self.embedded(self.output)
        for key in ("counts", "issues", "bundles", "queue", "plans", "verified", "warnings"):
            self.assertEqual(actual[key], expected[key], key)
        self.write("planning/mapped.md", "# 手続き\n- 変更後\n")
        self.assertEqual(mapped()["state"], "再確認")
        self.write("issues/_candidates/requirements.json", "{")
        self.cli(script=standalone)
        self.assertEqual({p["state"] for p in self.embedded(self.output)["plans"]}, {"再確認"})

    def isolate_generator(self):
        files = sync.distribution(SKILLS.parent, [PUBLISH.name])[PUBLISH.name]
        script = self.repo.parent / "standalone" / SCRIPT.name
        script.parent.mkdir()
        script.write_bytes(files["scripts/" + SCRIPT.name])
        return script

    def test_standalone_ignores_untrusted_code_and_preserves_project(self):
        self.sample()
        standalone = self.isolate_generator()
        for name in ("audit_bundle", "bocchi_markdown", "candidate_parser", "document_issue_manager"):
            (self.repo / (name + ".py")).write_bytes(b"raise AssertionError('untrusted module')\n")
        before = snapshot(self.repo)
        report = self.cli(script=standalone, env=dict(os.environ, PYTHONPATH=str(self.repo)))
        self.assertTrue(report["verified"])
        self.assertEqual(report["counts"]["issues"], 5)
        previous = self.output.read_bytes()
        self.cli("--output", "documents/issues/wrong.html", script=standalone, success=False)
        after = snapshot(self.repo)
        self.assertEqual(after.pop(self.output.relative_to(self.repo)), previous)
        self.assertEqual(after, before)
        protected = self.write("other.html", "unrelated")
        self.cli("--output", "documents/other.html", script=standalone, success=False)
        self.assertEqual(protected.read_bytes(), b"unrelated")
        os.link(self.output, self.repo / "alias.html")
        self.cli(script=standalone, success=False)
        self.assertEqual(self.output.read_bytes(), previous)

    def test_documents_wins_and_docs_works_in_isolation(self):
        self.docs = self.repo / "docs"
        self.sample()
        self.assertEqual(self.data()["counts"]["issues"], 5)
        self.docs = self.repo / "documents"
        self.write("planning/only.md", "# 企画のみ\n")
        data = self.data()
        self.assertEqual(len(data["plans"]), 1)
        self.assertFalse(data["verified"])
        self.assertIsNone(data["counts"]["issues"])
        self.assertIsNone(data["counts"]["complete"])
        self.assertIsNone(data["next_bundle"])

    def test_invalid_membership_and_missing_or_broken_audit_are_unknown(self):
        p = self.sample()
        p.add_issue(6)
        data = self.data()
        self.assertFalse(data["verified"])
        self.assertIsNone(data["counts"]["open"])
        self.assertTrue(data["warnings"])
        self.assertFalse(data["bundles"])
        for value in (None, {}, {"errors": [], "issue_count": 0, "bundle_count": 0},
                      {"errors": [], "details": {"issues": [{}], "bundles": []}}):
            with patch.object(dashboard, "read_audit", return_value=value):
                data = self.data()
                self.assertIsNone(data["counts"]["issues"])
                self.assertTrue(data["plans"])
                self.assertFalse(data["verified"])

    def test_swapped_member_target_is_unverified_on_legacy_root(self):
        self.docs = self.repo / "docs"
        p = self.sample()
        path = p.issues / "bundles/BUNDLE-01-synthetic.md"
        path.write_bytes(path.read_bytes().replace(b"../ISSUE-0001.md", b"../ISSUE-0002.md"))
        data = self.data()
        self.assertFalse(data["verified"])
        self.assertIsNone(data["counts"]["complete"])
        self.assertFalse(data["bundles"])

    def test_installed_siblings_and_older_or_broken_audit(self):
        self.sample()
        skills = self.repo.parent / "installed"
        audit = "execute-implementation-bundle"
        shutil.copytree(SKILLS / audit, skills / audit)
        script = skills / audit / "scripts/audit_bundle.py"
        with patch.object(dashboard, "SKILLS", skills):
            self.assertTrue(self.data()["verified"])
            for code in ("print('{}')", "raise RuntimeError", "print('invalid')"):
                script.write_text(code, encoding="utf-8")
                data = self.data()
                self.assertFalse(data["verified"])
                self.assertIsNone(data["counts"]["issues"])
                self.assertEqual(data["plans"][0]["state"], "未確認")

    def test_target_code_and_pythonpath_are_never_imported(self):
        self.sample()
        marker = self.repo / "ran"
        snippet = f"open({str(marker)!r}, 'w').close()\n"
        self.write("planning/fake.py", snippet)
        (self.repo / "sitecustomize.py").write_text(snippet, encoding="utf-8")
        self.write("../skills/execute-implementation-bundle/scripts/audit_bundle.py", snippet)
        result = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "--repo", "."], cwd=self.repo,
                                env={**os.environ, "PYTHONPATH": str(self.repo)}, check=True, capture_output=True)
        self.assertTrue(json.loads(result.stdout)["verified"])
        with patch.object(dashboard, "SKILLS", self.repo.parent / "empty"):
            self.assertFalse(self.data()["verified"])
        self.assertFalse(marker.exists())

    def cli(self, *args, script=SCRIPT, success=True, env=None):
        result = subprocess.run([sys.executable, "-I", "-B", str(script), "--repo", str(self.repo), *args],
                                env=env, cwd=self.repo, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        if not success:
            self.assertTrue(result.stderr)
            return
        return json.loads(result.stdout)

    def embedded(self, path):
        html = path.read_text(encoding="utf-8")
        text = html.split('id="dashboard-data">', 1)[1].split("</script>", 1)[0]
        return json.loads(text)

    def test_cli_default_and_relative_output_and_only_publisher_installed(self):
        self.docs = self.repo / "docs"
        self.sample()
        self.write("planning/a #1_日本.md", "# 空白\n")
        info = self.cli()
        path = self.docs / "dashboard/index.html"
        self.assertEqual(Path(info["output"]), path)
        data = self.embedded(path)
        self.assertEqual(data["counts"], info["counts"])
        self.assertEqual(data["warnings"], info["warnings"])
        self.assertRegex(data["generated"], r"^\d{4}-\d{2}-\d{2}T")
        self.assertTrue(data["verified"])
        self.assertTrue(any(p["href"].startswith("../planning/a%20%23") for p in data["plans"]))
        copy = self.repo.parent / "installed" / PUBLISH.name
        shutil.copytree(PUBLISH, copy)
        info = self.cli("--output", "other/preview.html", script=copy / "scripts" / SCRIPT.name)
        data = self.embedded(self.repo / "other/preview.html")
        self.assertFalse(data["verified"])
        self.assertIsNone(info["counts"]["complete"])
        self.assertTrue(data["warnings"])
        self.assertTrue(all(p["href"].startswith("../docs/planning/") for p in data["plans"]))

    def test_no_document_script_links_private_fields_or_log(self):
        self.sample()
        drive = "Q:"
        evil = ["</script><script>window.bad=1</script>", "[link](javascript:alert(2))",
                drive + r"\Users\someone\profile", "/" + "home/person/confidential",
                "Authorization: Bearer fakeXYZ", "api_key=never-copy", "token: never-copy",
                "[INFO] execution dump", "private@example.org", "https://user:pass@example.org"]
        for i, value in enumerate(evil):
            self.write(f"planning/v{i}.md", f"# {value}\n\n## 目的\n{value}\n")
        self.write("planning/api_key=hidden.md", "# ok\n")
        self.cli()
        html = self.output.read_text(encoding="utf-8")
        self.assertNotIn(str(self.repo), html)
        for marker in [*evil, "hidden.md", "non-public", "never-copy", "fakeXYZ", "非表示"]:
            self.assertNotIn(marker, html)
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("<script src=", html)
        self.assertNotIn("innerHTML", html)
        self.assertTrue(self.embedded(self.output)["verified"])

    def test_preserve_last_good_on_replace_failure_and_invalid_template(self):
        self.sample()
        self.cli()
        old = self.output.read_bytes()
        with patch.object(dashboard.os, "replace", side_effect=OSError("full")):
            with self.assertRaisesRegex(OSError, "full"):
                dashboard.generate(self.repo)
        self.assertEqual(self.output.read_bytes(), old)
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])
        copy = self.repo.parent / "installed" / PUBLISH.name
        shutil.copytree(PUBLISH, copy)
        (copy / "scripts/dashboard.html").write_bytes(b"incomplete")
        self.cli(script=copy / "scripts" / SCRIPT.name, success=False)
        self.assertEqual(self.output.read_bytes(), old)

    def test_git_state_and_project_files_unchanged(self):
        git = test_git_workflow.GitWorkflowTest()
        git.setUp()
        self.addCleanup(git.doCleanups)
        self.repo = git.root
        self.docs = self.repo / "documents"
        self.sample()
        git.git("add", "--", "documents/planning")

        def snapshot():
            return {p: p.read_bytes() for p in self.repo.rglob("*") if p.is_file()}
        before = snapshot()
        self.cli()
        after = snapshot()
        after.pop(self.docs / "dashboard/index.html")
        self.assertEqual(before, after)

    def test_refuse_overwriting_ledger_git_or_unrelated_files(self):
        self.sample()
        existing = self.write("dashboard/index.html", "belongs to another task")
        for target in (existing, self.docs / "issues/ISSUE-0001.md", self.docs / "issues/x.html",
                       self.repo / ".git/config.html", self.docs / "planning/a.html"):
            before = target.read_bytes() if target.exists() else None
            self.cli("--output", str(target), success=False)
            self.assertEqual(target.read_bytes() if target.exists() else None, before)

    def test_rebrand_regenerates_legacy_dashboard(self):
        self.sample()
        marker = "<!doctype html>\n<!-- bocchi-for-loop dashboard -->\n"
        self.write("dashboard/index.html", marker + "<html>old</html>")
        self.cli()
        html = self.output.read_text(encoding="utf-8")
        self.assertTrue(html.startswith(marker))
        self.assertIn("<title>開発状況 | ぼっち Relay</title>", html)
        self.assertRegex(html, r"</svg>\s*ぼっち Relay\s*</div>")

    def test_offline_views_preserve_relationships_in_one_file(self):
        self.sample()
        self.cli()
        html = self.output.read_text(encoding="utf-8")
        self.assertEqual(list(self.output.parent.iterdir()), [self.output])
        for text in ("<style>", "<dialog", "概要", "計画書", "Issue", "Bundle", "確認手順",
                     "期待結果", "引き渡し候補", "受入完了", "未確認", "ID・件名", "リスク"):
            self.assertIn(text, html)
        for remote in ("fetch(", "XMLHttpRequest", "import(", "<iframe", "<link ", "src=", "@import"):
            self.assertNotIn(remote, html)
        data = self.embedded(self.output)
        self.assertEqual(data["queue"], ["ISSUE-0003"])
        self.assertEqual(data["bundles"][2]["risk"], ["permission"])
        self.assertEqual(data["issues"][0]["plans"], ["PLAN-001", "PLAN-002"])

    def test_scoped_document_and_fix_commits_exclude_tracked_dashboard(self):
        git = test_git_workflow.GitWorkflowTest()
        git.setUp()
        self.addCleanup(git.doCleanups)
        self.repo = git.root
        self.docs = self.repo / "documents"
        self.output = self.docs / "dashboard/index.html"
        self.sample()
        tracked = self.output.relative_to(self.repo).as_posix()
        self.cli()
        git.git("add", "--", "documents")
        git.git("commit", "-qm", "initial dashboard")
        git.write("unrelated.txt", "staged\n")
        git.git("add", "--", "unrelated.txt")

        def scan():
            result = dashboard.sibling("document-issue-manager", "document_issue_manager.py",
                                       "scan", "--read-only", "--documents", str(self.docs))
            self.assertTrue(result["complete"])
            return result

        def ledger():
            return {p: p.read_bytes() for p in (self.docs / "issues").rglob("*") if p.is_file()}

        initial = ledger()
        log = "documents/changelogs/2000-01-01.md"
        cases = [("文書のみ", "documents/planning/extra.md", "docs: plan"),
                 ("ループ外", "display.txt", "fix(ISSUE-0001): restore label")]
        for category, target, subject in cases:
            git.write(target, "# Proposal\n- 新しい要件を記録する\n")
            git.write(log, (self.repo / log).read_text(encoding="utf-8") + "\n## " + category + "\n" + subject
                      if (self.repo / log).is_file() else "# 2000-01-01\n## 文書のみ\n- [企画](../planning/extra.md)\n")
            before = scan()
            self.assertTrue(self.cli()["verified"])
            self.assertEqual(before, scan())
            self.assertNotIn("dashboard/", str(before))
            self.assertIn(tracked, git.git("diff", "--name-only").splitlines())
            self.assertEqual(git.check("--path", target, "--path", log)["result"], "disjoint")
            git.git("add", "--", target, log)
            git.git("commit", "-qm", subject, "--only", "--", target, log)
            self.assertEqual(set(git.git("diff", "--name-only", "HEAD^", "HEAD").splitlines()), {target, log})
            self.assertEqual(git.git("diff", "--cached", "--name-only"), "unrelated.txt")
            self.assertEqual(initial, ledger())

    def test_publication_instructions_limit_generation_and_disclosure(self):
        skill = (PUBLISH / "SKILL.md").read_text(encoding="utf-8")
        self.assertLess(skill.index("Stop after the entry"), skill.index("generate the local dashboard"))
        self.assertLess(skill.index("generate the local dashboard"), skill.index("Stage the individual files"))
        for rule in ("both **文書のみ** and **ループ外**", "Do not generate for read-only requests",
                     "creation alone", "scripts/generate_dashboard.py", "local by default, even when tracked",
                     "explicitly requests publication", "exclude any old HTML", "If HTML is required, stop"):
            self.assertIn(rule, skill)

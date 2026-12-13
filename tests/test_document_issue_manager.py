"""Local discovery tests. All documents and review records are synthetic."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/document-issue-manager/scripts"
sys.path.insert(0, str(SCRIPTS))
import document_issue_manager as manager  # noqa: E402


class ScanTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.docs = self.root / "documents"
        self.issues = self.docs / "issues"

    def put(self, name, body="- TODO: sample\n", root=None):
        path = (root or self.docs) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body.encode() if isinstance(body, str) else body)
        return path

    def cli(self, *args, code=0):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "document_issue_manager.py"), "scan",
             "--date", "2000-01-01", *args], cwd=self.root, capture_output=True,
            text=True, encoding="utf-8",
        )
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        return proc.stdout

    def scan(self, *args, code=0):
        return json.loads(self.cli("--read-only", *args, code=code))

    def snapshot(self):
        return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

    def test_six_steps_in_a_table_have_their_own_acceptance_and_parent(self):
        lines = ["# 製品", "## 設定を引き継ぐ", "", "| 工程 | 内容 | 受入条件 |", "| ---: | :--- | --- |"]
        lines.extend(fr"| {n} | 手順 {n} \| 左右 | 値 {n} が残る |" for n in range(1, 7))
        self.put("planning/flow.md", "\n".join(lines))
        rows = [c for c in self.scan()["candidates"] if c["kind"] == "table"]
        self.assertEqual(len(rows), 6)
        for n, row in enumerate(rows, 1):
            self.assertEqual(row["source"], "documents/planning/flow.md")
            self.assertEqual(row["section"], ["製品", "設定を引き継ぐ"])
            self.assertEqual(row["section_lines"], [1, 2])
            self.assertEqual(row["table_header_line"], 4)
            self.assertEqual(row["columns"]["内容"], f"手順 {n} | 左右")
            self.assertEqual(row["acceptance"], [f"値 {n} が残る"])
            self.assertEqual(row["line"], str(n + 5))
            self.assertEqual((row["line_start"], row["line_end"]), (n + 5, n + 5))
            self.assertEqual(row["raw"], lines[n + 4])

    def test_step_children_continuations_and_plain_text_are_traceable(self):
        long = "入力" * 90 + "終端"
        self.put("a.md", "# 開始\n1. 設定を開く\n   1) 項目を選ぶ\n      - " + long +
                 "\n        次の行\n      - 受入条件：選択が残る\n2. 閉じる\n")
        self.put("b.txt", "初回は選択画面を表示する。\n二回目には表示しない。\n")
        items = self.scan()["candidates"]
        child = next(c for c in items if c["line"] == "4")
        self.assertEqual([p["content"] for p in child["parents"]], ["設定を開く", "項目を選ぶ"])
        self.assertEqual([p["line"] for p in child["parents"]], [2, 3])
        self.assertEqual(child["line_end"], 5)
        self.assertIn(long, child["content"])
        self.assertIn("次の行", child["raw"])
        self.assertLessEqual(len(child["title"]), 140)
        self.assertEqual(next(c for c in items if c["line"] == "6")["acceptance"], ["選択が残る"])
        self.assertFalse(next(c for c in items if c["line"] == "7")["parents"])
        self.assertEqual(items[-1]["content"], "初回は選択画面を表示する。\n二回目には表示しない。")
        self.cli()
        output = (self.issues / "_candidates/candidates-2000-01-01.md").read_text(encoding="utf-8")
        for detail in (long, "設定を開く", "選択が残る", "documents/a.md:4-5"):
            self.assertIn(detail, output)

    def test_context_ignores_examples_code_contents_and_separators(self):
        self.put("a.md", "# 目次\n- [実装](#part)\n# Example\n- TODO: fake\n## 試す\n実装例\n"
                 "# 本文\n~~~text\n- TODO: fake\n~~~\n    - TODO: example\n<!--\n# 修正例\n-->\n"
                 "例：追加する\n---\n> TODO: sample\n- [ ] 選択を保存する\n\n## 受入条件\n保存値を表示する。\n")
        rows = self.scan()["candidates"]
        self.assertEqual([c["content"] for c in rows], ["選択を保存する", "保存値を表示する。"])
        self.assertEqual(rows[-1]["acceptance"], ["保存値を表示する。"])

    def test_broken_tables_and_unclosed_code_report_source_and_line(self):
        self.put("problem.md", "工程 | 期待結果\n--- | ---\n有効 | 表示\n欠落 | 値 | 余分\n\n~~~\n不明\n")
        report = self.scan(code=2)
        self.assertEqual([e["line"] for e in report["errors"]], [4, 6])
        self.assertTrue(all(e["source"] == "documents/problem.md" for e in report["errors"]))
        self.assertEqual(report["candidates"][0]["acceptance"], ["表示"])
        self.assertFalse(self.issues.exists())

    def test_single_column_nested_table_and_unknown_input(self):
        self.put("a.md", "1. 確認する\n   | 受入条件 |\n   | - |\n   | 残る |\n")
        row = self.scan()["candidates"][-1]
        self.assertEqual(row["parents"], [{"line": 1, "content": "確認する"}])
        self.assertEqual(row["acceptance"], ["残る"])
        self.put("b.md", "| 工程 | 受入条件 |\n| --- | 不明 |\n\n文字\0化け\n")
        self.put("c.md", "| 内容 | 内容 |\n| --- | --- |\n| a | b |\n")
        errors = self.scan(code=2)["errors"]
        self.assertEqual([(e["source"], e["line"]) for e in errors], [
            ("documents/b.md", 1), ("documents/b.md", 2), ("documents/b.md", 4), ("documents/c.md", 1),
        ])

    def mapping(self, *entries):
        return self.put("issues/_candidates/requirements.json", json.dumps({"version": 1, "entries": entries}))

    def entry(self, *rows, number=1, decision="accepted", issues=(), revision=1):
        return {"id": f"REQ-{number:02d}", "revision": revision, "decision": decision, "reason": "判定理由",
                "sources": [{"source": row["source"], "fingerprint": row["fingerprint"]} for row in rows],
                "issues": list(issues)}

    def test_mixed_scope_reorder_resume_and_missing_exception(self):
        path = "planning/change.md"
        header = "# 更新\n| 対象 | 受入条件 |\n| --- | --- |\n"
        rows = ["| 案内 | 最終ページの本文を確認する |",
                "| 保存 | 旧版を表示する。不明形式は上書きしない |",
                "| 書出し | 提供元の許可まで保留する |"]
        self.put(path, header + "\n".join(rows))
        link, save, export = self.scan()["candidates"]
        for i in range(1, 4):
            self.put(f"issues/ISSUE-{i:04d}.md", f"# Task {i}\n")
        accepted = [self.entry(link, issues=["ISSUE-0001"]),
                    self.entry(save, number=2, issues=["ISSUE-0002", "ISSUE-0003"])]
        self.mapping(*accepted)
        self.put(path, header + "\n".join(reversed(rows)))
        before = self.snapshot()
        pending, resumed, small = self.scan()["candidates"]
        self.assertEqual(self.snapshot(), before)
        self.assertEqual(pending["state"], "undecided")
        self.assertEqual(resumed["requirements"], ["REQ-02"])
        self.assertEqual(resumed["acceptance"], ["旧版を表示する。不明形式は上書きしない"])
        self.assertEqual(small["requirements"], ["REQ-01"])
        self.mapping(*accepted, self.entry(export, number=3, decision="deferred"))
        self.put(path, header + "\n".join(rows).replace("。不明形式は上書きしない", ""))
        before = self.snapshot()
        report = self.scan()
        self.assertEqual(self.snapshot(), before)
        states = {item["id"]: item["state"] for item in report["requirements"]}
        self.assertEqual(states, {"REQ-01": "issued", "REQ-02": "recheck", "REQ-03": "deferred"})
        self.assertEqual(report["candidates"][1]["state"], "undecided")

    def test_review_survives_move_same_day_and_preserves_history(self):
        plan = "# 保存\n- 選択する\n"
        self.put("a.md", plan)
        row = self.scan()["candidates"][0]
        self.cli()
        original = self.issues / "_candidates/candidates-2000-01-01.md"
        reviewed = original.read_bytes() + b"\nReview: accepted\n"
        original.write_bytes(reviewed)
        ledger = self.mapping(self.entry(row, decision="deferred"), self.entry(row, revision=2))
        saved = ledger.read_bytes()
        self.put("a.md", "追記\n\n" + plan)
        before = self.snapshot()
        report = self.scan()
        self.assertEqual(before, self.snapshot())
        added, moved = report["candidates"]
        self.assertEqual(added["state"], "undecided")
        self.assertEqual(moved["state"], "accepted_unissued")
        self.assertEqual(moved["requirements"], ["REQ-01"])
        self.assertEqual(moved["fingerprint"], row["fingerprint"])
        self.assertNotEqual(moved["line"], row["line"])
        self.assertEqual(report["requirements"][0]["revision"], 2)
        self.cli()
        self.assertEqual(ledger.read_bytes(), saved)
        self.assertEqual(original.read_bytes(), reviewed)
        new = original.with_name("candidates-2000-01-01-2.md").read_text(encoding="utf-8")
        self.assertIn("accepted_unissued", new)
        self.assertIn("追記", new)
        self.assertFalse(list(self.issues.glob("ISSUE-*.md")))

    def test_change_removal_and_duplicate_require_review_but_partial_scans_do_not(self):
        original = self.put("planning/a.md", "- 選ぶ\n")
        self.put("elsewhere/b.md", "- 保存する\n")
        row = self.scan("--target", original)["candidates"][0]
        self.mapping(self.entry(row))
        for value, status in (("- 変更\n", "changed_or_removed"), ("- 選ぶ\n- 選ぶ\n", "duplicate")):
            original.write_text(value, encoding="utf-8")
            report = self.scan()
            self.assertEqual(report["requirements"][0]["state"], "recheck")
            self.assertEqual(report["requirements"][0]["sources"][0]["status"], status)
            if status == "duplicate":
                self.assertTrue(all(c["state"] == "recheck" for c in report["candidates"]
                                    if c["source"] == row["source"]))
        original.unlink()
        partial = self.scan("--target", "elsewhere")["requirements"][0]
        self.assertEqual(partial["state"], "out_of_scope")
        self.assertEqual(partial["sources"][0]["status"], "out_of_scope")
        self.assertEqual(self.scan("--target", "planning")["requirements"][0]["sources"][0]["status"], "missing")
        self.assertEqual(self.scan()["requirements"][0]["state"], "recheck")
        self.put("planning/a.md", b"\xff")
        broken = self.scan(code=2)["requirements"][0]
        self.assertEqual(broken["sources"][0]["status"], "unverified")

    def test_many_to_many_review_and_legacy_sources(self):
        self.put("a.md", "- 開く\n- 閉じる\n")
        self.put("b.md", "- 保留\n- 対象外\n")
        for n in (1, 2):
            self.put(f"issues/ISSUE-{n:04d}.md",
                     f"---\nid: ISSUE-{n:04d}\nstatus: open\nsource:\n  - documents/a.md\n---\n")
        before = self.snapshot()
        legacy = self.scan()
        self.assertEqual(legacy["requirements"], [])
        self.assertEqual(before, self.snapshot())
        a, b, c, d = legacy["candidates"]
        self.mapping(self.entry(a, b, issues=["ISSUE-0001", "ISSUE-0002"]),
                     self.entry(a, number=2, issues=["ISSUE-0002"]),
                     self.entry(c, number=3, decision="deferred"),
                     self.entry(d, number=4, decision="excluded"))
        report = self.scan()
        self.assertEqual(report["candidates"][0]["requirements"], ["REQ-01", "REQ-02"])
        self.assertEqual([r["state"] for r in report["requirements"]], ["issued", "issued", "deferred", "excluded"])
        self.assertTrue(all(r["reason"] == "判定理由" for r in report["requirements"]))
        self.assertEqual(len(report["requirements"][0]["sources"]), 2)
        self.cli()
        self.assertTrue(all(p.read_bytes() == data for p, data in before.items() if data is not None))
        self.mapping(self.entry(a, issues=["ISSUE-0099"]))
        unknown = self.scan()["requirements"][0]
        self.assertEqual(unknown["state"], "recheck")
        self.assertEqual(unknown["unknown_issues"], ["ISSUE-0099"])

    def test_audit_sources_bridge_legacy_backlogs_and_reviews(self):
        root = self.root / "docs"
        self.put("planning/a.md", "1. 確認する\n", root)
        self.put("issues/MASTER-IMPLEMENTATION.md", "# Master\n", root)
        self.put("issues/ISSUE-0031.md", "---\nid: ISSUE-0031\nstatus: open\nsource:\n"
                 "  - docs/planning/a.md#section\n---\n# 既存\n", root)
        self.put("issues/bundles/BUNDLE-11-test.md", "## Issues\n1. [ISSUE-0031](../ISSUE-0031.md)\n", root)
        audit = SCRIPTS.parents[1] / "execute-implementation-bundle/scripts/audit_bundle.py"
        before = self.snapshot()
        result = subprocess.run([sys.executable, "-B", str(audit), "--repo", str(self.root), "--details"],
                                capture_output=True, check=True)
        issue = json.loads(result.stdout)["details"]["issues"][0]
        row = self.scan()["candidates"][0]
        self.assertEqual(issue["source"][0].split("#")[0], row["source"])
        self.assertEqual(row["state"], "undecided")
        self.assertEqual(self.snapshot(), before)
        ledger = {"version": 1, "entries": [self.entry(row, issues=[issue["id"]])]}
        self.put("issues/_candidates/requirements.json", json.dumps(ledger), root)
        self.assertEqual(self.scan()["requirements"][0]["state"], "issued")
        self.assertFalse(self.docs.exists())

    def test_merging_sources_and_splitting_decisions_on_a_partial_scan(self):
        self.put("planning/a.md", "1. 開く\n")
        self.put("planning/ab/b.md", "2. 見る\n")
        a, b = self.scan()["candidates"]
        self.mapping(self.entry(a, b), self.entry(a, number=2, decision="deferred"))
        report = self.scan("--target", "planning/a.md")
        self.assertEqual(report["candidates"][0]["state"], "mixed")
        self.assertEqual(report["requirements"][0]["state"], "partial")
        self.assertEqual(report["requirements"][0]["decision"], "accepted")
        self.assertEqual([s["status"] for s in report["requirements"][0]["sources"]], ["matched", "out_of_scope"])
        self.put("issues/ISSUE-0001.md", "---\nid: ISSUE-0001\nstatus: open\n---\n")
        self.mapping(self.entry(a, b, issues=["ISSUE-0001"]))
        for name in ("planning/a.md", "planning/ab"):
            report = self.scan("--target", name)
            self.assertEqual(report["requirements"][0]["state"], "partial")
            self.assertEqual(report["requirements"][0]["issues"], ["ISSUE-0001"])
            self.assertEqual(report["candidates"][0]["state"], "partial")
        self.assertEqual(self.scan()["requirements"][0]["state"], "issued")
        self.put("planning/ab/b.md", "2. 変更\n")
        self.assertEqual(self.scan()["requirements"][0]["state"], "recheck")

    def test_duplicate_numbered_steps_keep_prior_decision_for_review(self):
        self.put("a.md", "1. 保存する\n")
        self.mapping(self.entry(self.scan()["candidates"][0]))
        self.put("a.md", "1. 保存する\n2. 保存する\n")
        report = self.scan()
        self.assertEqual(report["requirements"][0]["sources"][0]["status"], "duplicate")
        self.assertEqual([c["state"] for c in report["candidates"]], ["recheck", "recheck"])

    def test_bad_ledger_prevents_output(self):
        self.put("a.md")
        row = self.scan()["candidates"][0]
        entry = self.entry(row)
        for entries in ((entry, entry), ({**entry, "reason": ""},), ({**entry, "sources": []},),
                        ({**entry, "decision": "invalid"},), ({**entry, "issues": ["../x"]},)):
            self.mapping(*entries)
            before = self.snapshot()
            report = self.scan(code=2)
            self.assertIn("requirements.json", str(report["errors"]))
            self.cli(code=2)
            self.assertEqual(before, self.snapshot())

    def test_default_and_explicit_legacy_roots(self):
        self.assertTrue(self.scan(code=2)["errors"])
        self.assertEqual(self.snapshot(), {})
        legacy = self.root / "docs"
        self.put("plan.md", root=legacy)
        self.assertEqual(self.scan()["files"], ["docs/plan.md"])
        self.assertIn("Wrote 1 candidates", self.cli())
        self.assertTrue((legacy / "issues/_candidates/candidates-2000-01-01.md").is_file())
        self.assertFalse(self.docs.exists())
        self.put("new.md")
        self.assertEqual(self.scan()["files"], ["documents/new.md"])
        self.assertEqual(self.scan("--documents", "docs")["files"], ["docs/plan.md"])
        self.cli("--documents", "docs", "--issues", "documents/issues", code=2)
        self.assertFalse(self.issues.exists())

    def test_narrow_targets_are_read_only_and_exclusions_apply(self):
        file = self.put("planning/child/a.md")
        self.put("planning/b.TXT")
        self.put("other.md")
        self.put("planning/image.png", b"\xff")
        for folder in ("issues", "CHANGELOGS", "dashboard", "_candidates", ".git", "__pycache__"):
            self.put("planning/" + folder + "/ignored.md")
        before = self.snapshot()
        result = self.scan("--target", "planning", "--target", file)
        self.assertEqual(result["files"], ["documents/planning/b.TXT", "documents/planning/child/a.md"])
        self.assertTrue(result["complete"])
        self.assertEqual(len(result["candidates"]), 2)
        self.assertEqual(self.scan("--target", "documents/planning/child/a.md")["files"],
                         ["documents/planning/child/a.md"])
        self.assertEqual(before, self.snapshot())

    def test_bad_target_does_not_fall_back_or_write(self):
        self.put("other.md")
        self.put("issues/ISSUE-0001.md")
        outside = self.put("private.md", root=self.root)
        self.put("bad.bin")
        before = self.snapshot()
        for target in ("", "planning/missing", outside, "../private.md", "issues/ISSUE-0001.md", "bad.bin"):
            with self.subTest(target=target):
                report = self.scan("--target", target, code=2)
                self.assertEqual(report["files"], [])
                self.assertFalse(report["complete"])
                self.assertTrue(report["errors"][0]["reason"])
        self.cli("--target", "missing", code=2)
        self.cli("--date", "../invalid", code=2)
        self.assertEqual(before, self.snapshot())

    def test_partial_scan_reports_invalid_utf8_and_failed_reads(self):
        self.put("bad.md", b"\xff")
        self.put("good.md")
        report = self.scan(code=2)
        self.assertEqual(report["files"], ["documents/good.md"])
        self.assertFalse(report["complete"])
        self.assertIn("bad.md", report["errors"][0]["source"])
        self.assertIn("utf-8", report["errors"][0]["reason"].lower())
        self.cli(code=2)
        self.assertFalse(self.issues.exists())
        with patch.object(Path, "read_text", side_effect=PermissionError("denied")):
            report = manager.discover(self.docs, self.issues, [Path("good.md")])
        self.assertFalse(report["complete"])
        self.assertIn("denied", str(report["errors"]))
        self.assertIn("good.md", str(report["errors"]))

    def test_links_cannot_widen_scope_or_redirect_writes(self):
        outside = self.put("outside/private.md", root=self.root)
        self.put("planning/ok.md")
        link = self.docs / "planning/link"
        def link_directory(path):
            if sys.platform == "win32":
                import _winapi
                _winapi.CreateJunction(str(outside.parent), str(path))
            else:
                path.symlink_to(outside.parent, target_is_directory=True)

        link_directory(link)
        for args in ((), ("--target", "planning/link/private.md")):
            report = self.scan(*args, code=2)
            self.assertNotIn("private.md", str(report["candidates"]))
            self.assertIn("link", str(report["errors"]))
        link_directory(self.issues)
        self.cli("--target", "planning/ok.md", code=2)
        self.assertFalse((outside.parent / "_candidates").exists())

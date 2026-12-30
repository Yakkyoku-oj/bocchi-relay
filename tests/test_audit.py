"""v1 audit tests on synthetic repositories only."""

import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "execute-implementation-bundle" / "scripts"
AUDIT = SCRIPTS / "audit_bundle.py"
INIT = ROOT / "skills" / "implementation-governance-init" / "scripts" / "initialize_governance.py"
sys.path.insert(0, str(SCRIPTS))
import audit_bundle  # noqa: E402

TODAY = dt.date(2026, 11, 10)
MARKERS = f"{audit_bundle.GENERATED_START}\n{audit_bundle.GENERATED_END}\n"


def issue(number, status="open", depends=(), extra="", updated="2026-11-01"):
    deps = ", ".join(f"ISSUE-{d:04d}" for d in depends)
    return (
        f"---\nid: ISSUE-{number:04d}\nstatus: {status}\ndepends_on: [{deps}]\n{extra}"
        f"updated_at: {updated}\n---\n\n# ISSUE-{number:04d} Synthetic {number}\n"
    )


def bundle(number, members, risk="なし"):
    lines = "\n".join(f"{i}. [ISSUE-{m:04d}](../ISSUE-{m:04d}.md) item" for i, m in enumerate(members, 1))
    return f"# BUNDLE-{number:02d} Synthetic bundle\n\nRisk: {risk}\n\n## Issues\n\n{lines}\n"


class Project:
    def __init__(self, root: Path, doc="documents", agents=True, governance=True):
        self.root = root
        self.issues = root / doc / "issues"
        (self.issues / "bundles").mkdir(parents=True)
        (self.issues / "MASTER-IMPLEMENTATION.md").write_text("# Master\n\n" + MARKERS, encoding="utf-8")
        if agents:
            (root / "AGENTS.md").write_text("# rules\n", encoding="utf-8")
        if governance:
            (self.issues / "governance.json").write_text(json.dumps({"rules_version": "1"}), encoding="utf-8")

    def add_issue(self, number, **kw):
        (self.issues / f"ISSUE-{number:04d}.md").write_text(issue(number, **kw), encoding="utf-8")

    def add_bundle(self, number, members, risk="なし"):
        self.write_bundle(number, bundle(number, members, risk))

    def write_bundle(self, number, text):
        path = self.issues / "bundles" / f"BUNDLE-{number:02d}-synthetic.md"
        path.write_text(text, encoding="utf-8")

    def configure(self, **options):
        data = {"rules_version": "1", **options}
        (self.issues / "governance.json").write_text(json.dumps(data), encoding="utf-8")

    def set_dependencies(self, number, declaration):
        path = self.issues / f"ISSUE-{number:04d}.md"
        path.write_text(issue(number).replace("depends_on: []", declaration), encoding="utf-8")

    def audit(self, selected=None, **kw):
        return audit_bundle.audit(self.root, selected, today=TODAY, **kw)


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.project = Project(Path(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_regrouping_keeps_hold_local_and_independent_work_ready(self):
        p = self.project
        p.add_issue(1, status="blocked", extra="blocked_reason: decision\n")
        p.add_issue(2, depends=[1])
        p.add_issue(3)
        p.add_issue(4, depends=[3])
        p.add_issue(5)
        p.add_bundle(1, [1, 2])
        for reader, editor in [([3, 5], [4]), ([3], [4, 5])]:
            with self.subTest(reader=reader, editor=editor):
                p.add_bundle(2, reader)
                p.add_bundle(3, editor)
                report, ok = p.audit(details=True)
                self.assertTrue(ok, report["errors"])
                self.assertEqual(report["next_ready_bundle"], "BUNDLE-02")
                items = {i["id"]: i for i in report["details"]["issues"]}
                self.assertEqual({k for k, v in items.items() if v["ready"]},
                                 {"ISSUE-0003", "ISSUE-0005"})
                self.assertEqual(items["ISSUE-0002"]["unmet_dependencies"], ["ISSUE-0001"])
                self.assertEqual(items["ISSUE-0004"]["unmet_dependencies"], ["ISSUE-0003"])
                self.assertTrue(all(len(i["bundles"]) == 1 for i in items.values()))

    def test_handoff_is_a_status_candidate_only(self):
        p = self.project
        p.add_bundle(1, [1, 2])
        p.add_issue(3, depends=[2])
        p.add_bundle(2, [3])
        for first, last, reason, complete, candidate in (
            ("done", "done", "", True, True),
            ("wont_do", "wont_do", "", True, True),
            ("done", "wont_do", "", True, True),
            ("wont_do", "blocked", "user_acceptance", False, True),
            ("blocked", "blocked", "user_acceptance", False, True),
            ("done", "blocked", "external", False, False),
            ("done", "blocked", "", False, False),
            ("done", "open", "user_acceptance", False, False),
            ("done", "in_progress", "", False, False),
            ("done", "unknown", "", False, False),
        ):
            with self.subTest(first=first, last=last, reason=reason):
                p.add_issue(1, status=first, extra="blocked_reason: user_acceptance\n")
                p.add_issue(2, status=last, extra=f"blocked_reason: {reason}\n")
                report, valid = p.audit("BUNDLE-01")
                self.assertTrue(valid)
                self.assertIs(report["bundle"]["complete"], complete)
                self.assertIs(report["bundle"]["ready_for_handoff"], candidate)
                self.assertEqual(report["bundles_complete"], int(complete))
                self.assertEqual(report["bundles_ready_for_handoff"], int(candidate))
                self.assertEqual(len(report["incomplete_bundles"]), 2 - int(complete))
                self.assertEqual(len(report["acceptance_queue"]),
                                 (first == "blocked") + (last == "blocked" and reason == "user_acceptance"))
                downstream, _ = p.audit("BUNDLE-02")
                self.assertIs(downstream["bundle"]["has_ready"], last == "done")
                overall, _ = p.audit(details=True)
                self.assertEqual(overall["details"]["bundles"][0],
                                 {k: v for k, v in report["bundle"].items() if k != "path"})
                self.assertEqual(report["bundle"]["acceptance_queue"], overall["acceptance_queue"])
                generated = audit_bundle.render_generated(overall)
                self.assertIn(f"完了 {int(complete)}・引き渡し候補 {int(candidate)}", generated)
                self.assertEqual("BUNDLE-01" in generated, not complete)
                if not complete:
                    row = next(line for line in generated.splitlines() if line.startswith("| BUNDLE-01 "))
                    self.assertIn(f"| {'はい' if candidate else 'いいえ'} |", row)
                self.assertEqual(generated.count("手順未記録"), len(report["acceptance_queue"]))

    def test_invalid_membership_never_allows_handoff(self):
        p = self.project
        p.add_issue(1, status="done")
        for members in ([], [1, 2], [1, 1], [1]):
            p.add_bundle(1, members)
            if members == [1]:
                p.add_bundle(2, [1])
            report, valid = p.audit("BUNDLE-01")
            self.assertFalse(valid)
            self.assertFalse(report["bundle"]["complete"])
            self.assertFalse(report["bundle"]["ready_for_handoff"])
            self.assertEqual(report["bundles_ready_for_handoff"], 0)

    def test_dependency_boundary_is_numeric_inclusive_and_opt_in(self):
        p = self.project
        p.add_bundle(1, [9999, 10000, 10001])
        for n in (9999, 10000, 10001):
            p.set_dependencies(n, "")
        for config in ({}, {"require_risk_from_bundle": 1}):
            p.configure(**config)
            result, valid = p.audit()
            self.assertTrue(valid)
            self.assertEqual(len(result["warnings"]), 1)
            self.assertIn("depends_on", result["warnings"][0])
            self.assertIn("ISSUE-10001", result["warnings"][0])

        p.configure(require_depends_on_from_issue=10000)
        result, valid = p.audit()
        self.assertFalse(valid)
        self.assertIn("ISSUE-9999", result["warnings"][0])
        self.assertNotIn("ISSUE-9999", str(result["errors"]))
        for n in (10000, 10001):
            self.assertIn(f"ISSUE-{n}", str(result["errors"]))

    def test_dependency_syntax_and_block_boundaries(self):
        p = self.project
        p.configure(require_depends_on_from_issue=1)
        p.add_issue(1, status="done")
        p.add_issue(2)
        p.add_bundle(1, [1, 2, 3])
        for value, unmet in (("[]", []), ("[ ]", []), ("[ISSUE-0001, 'ISSUE-0002']", ["ISSUE-0002"]),
                             ("\n  - ISSUE-0001\n  - ISSUE-0002 # reason", ["ISSUE-0002"])):
            with self.subTest(value=value):
                p.set_dependencies(3, "depends_on: " + value + "\nsource:\n  - sample.md")
                result, valid = p.audit("BUNDLE-01")
                self.assertTrue(valid, result["errors"])
                self.assertEqual(result["bundle"]["members"][-1]["unmet_dependencies"], unmet)
        for value, reason in (("", "empty"), ("ISSUE-0001", "format"), ("[BAD]", "ID"),
                              ("[ISSUE-0001x]", "ID"), ("[ISSUE-0001,]", "ID"),
                              ("\n  - ISSUE-0001\n  - bad", "ID"), ("[]\n  - ISSUE-0002", "format"),
                              ("[]\ndepends_on: []", "format")):
            with self.subTest(value=value):
                p.set_dependencies(3, "depends_on: " + value)
                result, valid = p.audit()
                self.assertFalse(valid)
                self.assertIn(reason, str(result["errors"]))

    def test_invalid_lists_do_not_hide_reference_errors(self):
        p = self.project
        p.add_bundle(1, [1, 2])
        p.set_dependencies(1, "depends_on: [ISSUE-0001, BAD, ISSUE-0009, ISSUE-0002]")
        p.add_issue(2, depends=(1,))
        for pre_v1 in (False, True):
            if pre_v1:
                (p.issues / "governance.json").unlink()
            result, valid = p.audit()
            self.assertFalse(valid)
            self.assertIn("depends on missing ISSUE-0009", str(result["errors"]))
            self.assertIn("self-reference", str(result["errors"]))
            self.assertIn("ISSUE-0001 -> ISSUE-0002 -> ISSUE-0001", str(result["errors"]))

    def test_two_and_three_digit_bundle_ids(self):
        p = self.project
        p.add_issue(1, status="done")
        p.add_issue(2)
        p.add_bundle(7, [1])
        p.add_bundle(113, [2], risk="storage, permission")
        result, valid = p.audit("BUNDLE-113")
        self.assertTrue(valid, result["errors"])
        self.assertEqual(result["bundle"]["next_ready"], "ISSUE-0002")
        self.assertEqual(result["bundle"]["risk"], ["storage", "permission"])
        self.assertEqual([b["id"] for b in result["incomplete_bundles"]], ["BUNDLE-113"])
        self.assertTrue(p.audit("BUNDLE-07")[1])
        self.assertFalse(p.audit("BUNDLE-7")[1])

    def test_risk_boundary_is_numeric_inclusive_and_independent(self):
        p = self.project
        for n in (99, 100, 101):
            p.add_issue(n)
            p.write_bundle(n, bundle(n, [n]).replace("Risk: なし", ""))
        p.configure(require_depends_on_from_issue=1)
        result, valid = p.audit("BUNDLE-99")
        self.assertTrue(valid)
        self.assertEqual(len(result["warnings"]), 1)
        self.assertIn("Risk: missing", result["warnings"][0])
        self.assertEqual(result["bundle"]["risk_status"], "missing")
        p.configure(require_risk_from_bundle=100)
        result, valid = p.audit()
        self.assertFalse(valid)
        self.assertIn("BUNDLE-99", result["warnings"][0])
        self.assertNotIn("BUNDLE-99", str(result["errors"]))
        for n in (100, 101):
            self.assertIn(f"BUNDLE-{n}", str(result["errors"]))

    def test_legacy_risk_spelling_and_multiple_categories(self):
        p = self.project
        p.add_issue(1)
        for line, risks in (("リスク区分：なし", []), ("Risk: none", []), ("Risk: -", []),
                            ("リスク区分: storage、recovery", ["storage", "recovery"]),
                            ("Risk: data-migration, permission", ["data-migration", "permission"])):
            with self.subTest(line=line):
                p.write_bundle(1, bundle(1, [1]).replace("Risk: なし", line))
                result, valid = p.audit("BUNDLE-01")
                self.assertTrue(valid)
                self.assertEqual(result["bundle"]["risk"], risks)
                self.assertEqual(result["bundle"]["risk_status"], "valid")
                self.assertEqual(result["warnings"], [])

    def test_invalid_risk_is_diagnosed_even_in_legacy_v1(self):
        p = self.project
        p.add_issue(1)
        for value, reason in (("", "empty"), ("surprise", "unknown"), ("none, permission", "mixed"),
                              ("なし、storage", "mixed"), ("なし\nRisk: なし", "duplicate"),
                              ("storage, storage", "duplicate"), ("storage,", "empty")):
            with self.subTest(value=value):
                p.add_bundle(1, [1], risk=value)
                p.configure()
                result, valid = p.audit("BUNDLE-01")
                self.assertTrue(valid)
                self.assertIn(reason, str(result["warnings"]))
                self.assertIn(reason, result["bundle"]["risk_status"])
                self.assertIn("要確認", audit_bundle.render_generated(result))
                p.configure(require_risk_from_bundle=1)
                result, valid = p.audit("BUNDLE-01")
                self.assertFalse(valid)
                self.assertIn(reason, str(result["errors"]))

    def test_only_links_in_issues_section_count_as_members(self):
        p = self.project
        p.add_issue(1)
        example = "1. [ISSUE-0001](../ISSUE-0001.md)\n"
        text = ("# BUNDLE-01\n\n" + example + "Risk: なし\n\n"
                "~~~md\nRisk: storage\n## Issues\n" + example + "~~~\n"
                "## Issues\n" + example + "    " + example + "2. [ISSUE-0001] text\n"
                "<!--\n" + example + "-->\n```\n" + example + "```\n"
                "### Example\n" + example + "## Handoff\n" + example)
        p.write_bundle(1, text)
        result, valid = p.audit("BUNDLE-01")
        self.assertTrue(valid, result["errors"])
        self.assertEqual(result["bundle"]["risk"], [])
        self.assertEqual(len(result["bundle"]["members"]), 1)
        p.write_bundle(1, "Risk: なし\n## Example\n" + example)
        result, valid = p.audit()
        self.assertFalse(valid)
        self.assertIn("has no Issue members", str(result["errors"]))

    def test_check_identity_in_each_view_and_refuse_master_or_init(self):
        p = self.project
        p.add_issue(1, status="done")
        p.add_issue(2, status="done")
        p.add_issue(3)
        p.add_bundle(2, [3])
        master = p.issues / "MASTER-IMPLEMENTATION.md"
        original = master.read_bytes()
        for case in ("swap", "target", "duplicate id", "empty link", "external"):
            with self.subTest(case=case):
                for n in (1, 2):
                    body = issue(n, status="done")
                    if case == "swap":
                        body = body.replace(f"id: ISSUE-{n:04}", f"id: ISSUE-{3-n:04}")
                    if case == "duplicate id":
                        body = body.replace("status:", f"id: ISSUE-{n:04}\nstatus:")
                    (p.issues / f"ISSUE-{n:04}.md").write_bytes(body.encode())
                link = {"target": "../ISSUE-0002.md", "empty link": "",
                        "external": "https://example.org/ISSUE-0001.md"}.get(case, "../ISSUE-0001.md")
                p.write_bundle(1, bundle(1, [1, 2]).replace("../ISSUE-0001.md", link))
                all_rows, valid = p.audit(details=True)
                single, valid_one = p.audit("BUNDLE-01")
                self.assertFalse(valid or valid_one)
                self.assertEqual(all_rows["errors"], single["errors"])
                self.assertIn(".md:", str(single["errors"]))
                self.assertEqual(all_rows["next_ready_bundle"], "BUNDLE-02")
                for row in (all_rows["details"]["bundles"][0], single["bundle"]):
                    for field in ("membership_valid", "complete", "ready_for_handoff", "has_ready"):
                        self.assertFalse(row[field])
                cmd = [sys.executable, "-B", AUDIT, "--repo", p.root, "--update-master"]
                result = subprocess.run(cmd, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(json.loads(result.stdout)["master_updated"])
                self.assertEqual(master.read_bytes(), original)
                check = subprocess.run([sys.executable, "-B", INIT, "--project-root", p.root,
                                        "--project-name", "test"], capture_output=True)
                self.assertNotEqual(check.returncode, 0)
                self.assertIn(".md:", str(json.loads(check.stdout)["conflicts"]))

    def test_legacy_relative_member_path_and_fragment(self):
        p = self.project
        p.add_issue(1)
        p.write_bundle(1, bundle(1, [1]).replace("../ISSUE-0001.md", "./.././ISSUE%2D0001.md#notes"))
        result, ok = p.audit("BUNDLE-01")
        self.assertTrue(ok, result["errors"])
        self.assertEqual(result["bundle"]["next_ready"], "ISSUE-0001")
        self.assertEqual(result["broken_links"], [])

    def test_dependency_cycle_is_error(self):
        p = self.project
        p.add_issue(1, depends=(2,))
        p.add_issue(2, depends=(1,))
        p.add_bundle(1, [1, 2])
        result, valid = p.audit()
        self.assertFalse(valid)
        self.assertTrue(any(e.startswith("dependency cycle") for e in result["errors"]))

    def test_done_member_cannot_unlock_a_cycle(self):
        p = self.project
        p.add_issue(1, depends=(2,))
        p.add_issue(2, status="done", depends=(1,))
        p.add_issue(3)
        p.add_bundle(1, [1, 2, 3])
        result, valid = p.audit("BUNDLE-01")
        self.assertFalse(valid)
        self.assertEqual(result["bundle"]["next_ready"], "ISSUE-0003")
        member = result["bundle"]["members"][0]
        self.assertFalse(member["ready"])
        self.assertEqual(member["unmet_dependency_reasons"], {"ISSUE-0002": "cycle"})

    def test_missing_and_duplicate_membership(self):
        p = self.project
        p.add_issue(1)
        p.add_issue(2)
        p.add_issue(3)
        p.add_bundle(1, [1, 3])
        p.add_bundle(2, [3, 4])
        result, valid = p.audit()
        self.assertFalse(valid)
        errors = "\n".join(result["errors"])
        self.assertIn("ISSUE-0002 belongs to 0 bundles", errors)
        self.assertIn("ISSUE-0003 belongs to 2 bundles", errors)
        self.assertIn("BUNDLE-02 references missing ISSUE-0004", errors)

    def test_block_list_dependencies(self):
        p = self.project
        p.add_issue(1)
        (p.issues / "ISSUE-0002.md").write_text(
            "---\nid: ISSUE-0002\nstatus: open\ndepends_on:\n  - ISSUE-0001\n---\n\n# Two\n", encoding="utf-8"
        )
        p.add_bundle(1, [1, 2])
        result, _ = p.audit("BUNDLE-01")
        members = {m["id"]: m for m in result["bundle"]["members"]}
        self.assertEqual(members["ISSUE-0002"]["unmet_dependencies"], ["ISSUE-0001"])

    def test_unmet_reasons_and_independent_ready_bundle(self):
        p = self.project
        p.add_issue(1, depends=(2, 3, 4, 9))
        p.add_issue(2, status="done")
        p.add_issue(3, status="wont_do")
        p.add_issue(4, status="blocked", extra="blocked_reason: user_acceptance\n")
        p.add_issue(5, depends=(2,))
        p.add_bundle(1, [1, 2, 3, 4])
        p.add_bundle(2, [5])
        result, valid = p.audit("BUNDLE-01")
        self.assertFalse(valid)
        first = result["bundle"]["members"][0]
        self.assertEqual(first["unmet_dependencies"], ["ISSUE-0003", "ISSUE-0004", "ISSUE-0009"])
        self.assertEqual(first["unmet_dependency_reasons"], {
            "ISSUE-0003": "wont_do", "ISSUE-0004": "user_acceptance", "ISSUE-0009": "missing",
        })
        self.assertFalse(first["ready"])
        self.assertIsNone(result["bundle"]["next_ready"])
        self.assertFalse(result["incomplete_bundles"][0]["has_ready"])
        self.assertEqual(result["next_ready_bundle"], "BUNDLE-02")
        self.assertEqual(p.audit("BUNDLE-02")[0]["bundle"]["next_ready"], "ISSUE-0005")

    def test_omitted_legacy_dependencies_only_are_compatible(self):
        p = self.project
        p.add_bundle(1, [1])
        for line in ("", "depends_on:", "depends_on: [BAD]", "depends_on: []"):
            p.set_dependencies(1, line)
            for boundary in (1, 2):
                with self.subTest(line=line, boundary=boundary):
                    p.configure(require_depends_on_from_issue=boundary)
                    report, valid = p.audit("BUNDLE-01")
                    ready = line == "depends_on: []" or (not line and boundary == 2)
                    self.assertEqual(valid, boundary == 2 or line == "depends_on: []")
                    self.assertEqual(report["bundle"]["members"][0]["ready"], ready)
                    self.assertEqual(report["incomplete_bundles"][0]["has_ready"], ready)
                    self.assertEqual(report["next_ready_bundle"], "BUNDLE-01" if ready else None)
                    self.assertEqual(report["bundle"]["next_ready"], "ISSUE-0001" if ready else None)

    def test_broken_membership_prevents_completion_and_recommendation(self):
        p = self.project
        p.add_issue(1, status="done")
        p.add_issue(2)
        p.add_issue(3)
        p.add_bundle(1, [1])
        p.add_bundle(2, [1, 2])
        p.add_bundle(3, [3, 9])
        p.add_bundle(4, [])
        for n in range(1, 5):
            with self.subTest(bundle=n):
                result, valid = p.audit(f"BUNDLE-{n:02d}")
                self.assertFalse(valid)
                selected = result["bundle"]
                self.assertFalse(selected["complete"])
                self.assertFalse(any(m["ready"] for m in selected["members"]))
                self.assertIsNone(selected["next_ready"])
                self.assertIsNone(result["next_ready_bundle"])
                self.assertFalse(any(b["has_ready"] for b in result["incomplete_bundles"]))
                self.assertEqual(result["bundles_complete"], 0)

    def test_blocked_dependencies_cannot_hide_a_ready_sibling(self):
        p = self.project
        p.add_issue(1, depends=(2,))
        p.add_issue(2, status="wont_do")
        p.add_issue(3)
        p.add_bundle(1, [1, 2, 3])
        result, valid = p.audit("BUNDLE-01")
        self.assertTrue(valid)
        self.assertEqual(result["bundle"]["next_ready"], "ISSUE-0003")
        self.assertEqual(result["next_ready_bundle"], "BUNDLE-01")

    def test_detail_rows_keep_unassigned_and_unresolved_references(self):
        p = self.project
        p.add_issue(1, depends=[9], extra="source: old plan.md#anchor\n")
        drive = "Z:"
        p.add_issue(2, extra=f"source:\n  - synthetic.md\n  - /private/hidden.md\n  - {drive}/hidden.md\n")
        p.add_bundle(1, [1])
        report, valid = p.audit(details=True)
        self.assertFalse(valid)
        one, two = report["details"]["issues"]
        self.assertEqual(one["source"], ["old plan.md#anchor"])
        self.assertEqual(one["unmet_dependency_reasons"], {"ISSUE-0009": "missing"})
        self.assertEqual(two["bundles"], [])
        self.assertFalse(two["ready"])
        self.assertEqual(two["source"], ["synthetic.md"])
        self.assertNotIn("hidden", str(report["details"]))

    def test_missing_title_does_not_export_a_log_heading(self):
        p = self.project
        p.add_issue(1, status="blocked", extra="blocked_reason: user_acceptance\n# private metadata\n")
        p.add_bundle(1, [1])
        path = p.issues / "ISSUE-0001.md"
        metadata = path.read_text(encoding="utf-8").split("# ISSUE")[0]
        path.write_text(metadata + "~~~\n# private example\n~~~\n## Notes\n~~~\n# private log\n~~~\n"
                        "# private output\n", encoding="utf-8")
        report, valid = p.audit(details=True)
        self.assertTrue(valid)
        self.assertEqual(report["details"]["issues"][0]["title"], "")
        self.assertNotIn("private", str(report["acceptance_queue"]))
        self.assertNotIn("private", audit_bundle.render_generated(report))

    def test_confirmation_never_pairs_a_retry_with_an_old_result(self):
        p = self.project
        p.add_issue(1, status="blocked", extra="blocked_reason: user_acceptance\n")
        p.add_bundle(1, [1])
        path = p.issues / "ISSUE-0001.md"
        with path.open("a", encoding="utf-8") as file:
            file.write("\n## Notes\n- 確認手順: old\n- 期待値: old\n### 再確認\n- 確認手順：再試行\n")
        report, valid = p.audit(details=True)
        self.assertTrue(valid)
        row = report["details"]["issues"][0]
        self.assertEqual(row["confirmation_steps"], "再試行")
        self.assertIsNone(row["expected_result"])
        self.assertIn("期待結果未記録", audit_bundle.render_generated(report))

    def test_blocked_inventory_and_acceptance_queue(self):
        p = self.project
        p.add_issue(1, status="blocked", extra="blocked_reason: user_acceptance\n", updated="2026-10-01")
        p.add_issue(2, status="blocked", extra="blocked_reason: external\n", updated="2026-10-20")
        p.add_issue(3, status="blocked", updated="2026-11-05")
        p.add_bundle(1, [1, 2, 3])
        result, valid = p.audit()
        self.assertTrue(valid)
        rows = {b["id"]: b for b in result["blocked"]}
        self.assertEqual(rows["ISSUE-0002"]["days"], 21)
        self.assertTrue(rows["ISSUE-0002"]["needs_decision"])
        self.assertFalse(rows["ISSUE-0001"]["needs_decision"])
        self.assertFalse(rows["ISSUE-0003"]["needs_decision"])
        self.assertEqual(rows["ISSUE-0003"]["reason"], "unspecified")
        self.assertEqual([q["id"] for q in result["acceptance_queue"]], ["ISSUE-0001"])

    def test_wont_do_counts_as_complete_in_both_views(self):
        p = self.project
        p.add_issue(1, status="done")
        p.add_issue(2, status="wont_do")
        p.add_bundle(1, [1, 2])
        result, _ = p.audit("BUNDLE-01")
        self.assertTrue(result["bundle"]["complete"])
        self.assertEqual(result["incomplete_bundles"], [])

    def test_open_member_keeps_bundle_incomplete(self):
        p = self.project
        p.add_issue(1, status="wont_do")
        p.add_issue(2)
        p.add_bundle(1, [1, 2])
        self.assertFalse(p.audit("BUNDLE-01")[0]["bundle"]["complete"])

    def test_multiple_in_progress_is_warning(self):
        p = self.project
        p.add_issue(1, status="in_progress")
        p.add_issue(2, status="in_progress")
        p.add_bundle(1, [1])
        p.add_bundle(2, [2])
        result, valid = p.audit()
        self.assertTrue(valid, result["errors"])
        self.assertIn("2 Issues are in_progress at once: ISSUE-0001 (BUNDLE-01), ISSUE-0002 (BUNDLE-02)", result["warnings"])

    def test_single_in_progress_has_no_warning(self):
        p = self.project
        p.add_issue(1, status="in_progress")
        p.add_bundle(1, [1])
        self.assertEqual(p.audit()[0]["warnings"], [])

    def test_invalid_blocked_reason_is_warning(self):
        p = self.project
        p.add_issue(1, status="blocked")
        p.add_issue(2, status="blocked", extra="blocked_reason: someday\n")
        p.add_issue(3, status="blocked", extra="blocked_reason: decision\n")
        p.add_bundle(1, [1, 2, 3])
        result, valid = p.audit()
        self.assertTrue(valid, result["errors"])
        self.assertEqual(
            result["warnings"],
            ["2 blocked Issue(s) have a missing or unknown blocked_reason: ISSUE-0001, ISSUE-0002"],
        )

    def test_v1_project_has_no_legacy_warnings(self):
        p = self.project
        p.add_issue(1)
        p.add_bundle(1, [1])
        result, _ = p.audit()
        self.assertEqual(result["warnings"], [])
        self.assertEqual(result["rules_version"], "1")


class LegacyWarningTest(unittest.TestCase):
    def test_pre_v1_blocked_without_reason_is_not_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp), governance=False)
            p.add_issue(1, status="blocked")
            p.add_bundle(1, [1])
            result, _ = p.audit()
            self.assertFalse(any("blocked_reason" in w for w in result["warnings"]))

    def test_legacy_formats_are_warnings_not_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp), doc="docs", agents=False, governance=False)
            p.add_issue(1, status="done")
            p.add_bundle(1, [1])
            (p.issues / "implementable_issue_bundles_2026-01-01.md").write_text("# old\n", encoding="utf-8")
            (p.issues.parent / "changelogs").mkdir()
            (p.issues.parent / "changelogs" / "CHANGELOG.md").write_text("# old\n", encoding="utf-8")
            (p.issues / "ISSUE-0001.md").write_text(issue(1, status="done") + "\n[gone](missing.md)\n", encoding="utf-8")
            (p.issues / "MASTER-IMPLEMENTATION.md").write_text("x" * 10001, encoding="utf-8")
            result, valid = p.audit()
            self.assertTrue(valid, result["errors"])
            text = "\n".join(result["warnings"])
            for expected in ("pre-v1", "docs/ is used", "AGENTS.md is missing", "changelogs/CHANGELOG.md",
                             "implementable_issue_bundles_2026-01-01.md", "10001 characters", "broken relative link"):
                self.assertIn(expected, text)
            self.assertEqual(result["broken_links"], ["ISSUE-0001.md: missing.md"])


class MasterGenerationTest(unittest.TestCase):
    def test_audit_failures_keep_master_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            p.configure(require_depends_on_from_issue=1, require_risk_from_bundle=1)
            master = p.issues / "MASTER-IMPLEMENTATION.md"
            before = master.read_bytes().replace(b"\n", b"\r\n")
            master.write_bytes(before)
            for deps, members, risk in (("[ISSUE-0009]", [1], "なし"), ("[BAD]", [1], "なし"),
                                        ("[]", [1, 9], "なし"), ("[]", [1, 1], "なし"),
                                        ("[]", [], "なし"), ("[]", [1], "mystery")):
                with self.subTest(deps=deps, members=members, risk=risk):
                    p.set_dependencies(1, "depends_on: " + deps)
                    p.add_bundle(1, members, risk)
                    code, report = self.run_cli(tmp, "--bundle", "BUNDLE-01", "--update-master")
                    self.assertEqual(code, 2)
                    self.assertFalse(report["master_updated"])
                    self.assertEqual(master.read_bytes(), before)

    def test_invalid_governance_is_not_pre_v1_and_cannot_update_master(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            p.add_issue(1)
            p.add_bundle(1, [1])
            master = p.issues / "MASTER-IMPLEMENTATION.md"
            before = master.read_bytes()
            for data in ("{", "[]", "{}", '{"rules_version":"2"}', '{"rules_version":1}',
                         '{"rules_version":"1","blocked_review_days":null}',
                         '{"rules_version":"1","master_char_limit":"100"}',
                         '{"rules_version":"1","regression":[false]}',
                         '{"rules_version":"1","default_branch":7}',
                         '{"rules_version":"1","require_risk_from_bundle":"2"}',
                         '{"rules_version":"1","require_depends_on_from_issue":1.5}',
                         '{"rules_version":"1","require_depends_on_from_issue":false}',
                         '{"rules_version":"1","require_risk_from_bundle":0}'):
                with self.subTest(data=data):
                    (p.issues / "governance.json").write_text(data, encoding="utf-8")
                    code, report = self.run_cli(tmp, "--update-master")
                    self.assertEqual(code, 2)
                    self.assertIn("governance.json", str(report["errors"]))
                    self.assertNotIn("pre-v1", str(report["warnings"]))
                    self.assertFalse(report["master_updated"])
                    self.assertEqual(master.read_bytes(), before)

    def run_cli(self, root, *args):
        result = subprocess.run(
            [sys.executable, "-B", str(AUDIT), "--repo", str(root), "--today", "2026-11-10", *args],
            capture_output=True, text=True, encoding="utf-8",
        )
        return result.returncode, json.loads(result.stdout)

    def test_details_are_opt_in_read_only_and_share_the_selected_view(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp), doc="docs")
            p.add_issue(1, status="wont_do", extra="priority: A\nsource:\n  - 'plan a.md#1'\n  - b.md\n")
            p.add_issue(2, status="blocked", extra=(
                "blocked_reason: user_acceptance\npriority: B\nsource: [\"plan, c.md\", 'd.md#section']\n"))
            p.add_issue(3, depends=[1, 2])
            p.add_bundle(1, [1])
            p.add_bundle(2, [2, 3], risk="storage")
            with (p.issues / "bundles/BUNDLE-02-synthetic.md").open("a", encoding="utf-8") as file:
                file.write("\n## 目的\n\n確認を\n分離する\n\nprivate log\n## Handoff\nprivate log\n")
            with (p.issues / "ISSUE-0002.md").open("a", encoding="utf-8") as file:
                file.write("\n- 確認手順: private log\n## Notes\n### 記録\n- 確認手順: 操作する\n"
                           "- 期待結果: 表示される\n- private log\n~~~\n- 確認手順: private log\n~~~\n"
                           "<!-- - 期待結果: private log -->\n## Other\n- 確認手順: private log\n")
            master = p.issues / "MASTER-IMPLEMENTATION.md"
            before = master.read_bytes()
            code, plain = self.run_cli(tmp)
            self.assertEqual(code, 0)
            self.assertNotIn("details", plain)
            self.assertNotIn("操作する", str(plain))
            code, report = self.run_cli(tmp, "--bundle", "BUNDLE-02", "--details")
            self.assertEqual(code, 0)
            self.assertEqual(master.read_bytes(), before)
            self.assertEqual(plain, {k: v for k, v in report.items() if k not in ("details", "bundle")})
            self.assertNotIn("private log", str(report))
            first, second = report["details"]["bundles"]
            self.assertTrue(first["complete"])
            self.assertEqual(second, {k: v for k, v in report["bundle"].items() if k != "path"})
            self.assertEqual(second["purpose"], "確認を 分離する")
            self.assertEqual(second["risk"], ["storage"])
            self.assertEqual(second["acceptance_queue"], plain["acceptance_queue"])
            self.assertEqual([b["id"] for b in plain["incomplete_bundles"]], ["BUNDLE-02"])
            one, two, three = report["details"]["issues"]
            self.assertEqual(one["source"], ["plan a.md#1", "b.md"])
            self.assertEqual(two["source"], ["plan, c.md", "d.md#section"])
            self.assertEqual(two["priority"], "B")
            self.assertEqual(two["bundles"], ["BUNDLE-02"])
            self.assertEqual(two["confirmation_steps"], "操作する")
            self.assertEqual(two["expected_result"], "表示される")
            self.assertIsNone(three["confirmation_steps"])
            self.assertEqual(three["depends_on"], ["ISSUE-0001", "ISSUE-0002"])
            self.assertEqual(three["unmet_dependency_reasons"],
                             {"ISSUE-0001": "wont_do", "ISSUE-0002": "user_acceptance"})

    def test_update_master_preserves_mixed_line_endings_outside_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            master = p.issues / "MASTER-IMPLEMENTATION.md"
            prefix = b"# Synthetic\n\r\n" + audit_bundle.GENERATED_START.encode() + b"\r\n"
            suffix = audit_bundle.GENERATED_END.encode() + b"\nkeep\r\nend"
            master.write_bytes(prefix + b"old\n" + suffix)
            for changed in (True, False):
                code, report = self.run_cli(tmp, "--update-master")
                self.assertEqual(code, 0)
                self.assertIs(report["master_updated"], changed)
                raw = master.read_bytes()
                self.assertTrue(raw.startswith(prefix))
                self.assertTrue(raw.endswith(suffix))
                self.assertNotIn(b"\n", raw[len(prefix):-len(suffix)].replace(b"\r\n", b""))

    def test_update_master_is_idempotent_and_refuses_on_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            p.add_issue(1, status="done")
            p.add_issue(2, status="blocked", extra="blocked_reason: user_acceptance\n")
            p.add_bundle(1, [1, 2])
            code, report = self.run_cli(tmp, "--update-master")
            self.assertEqual(code, 0, report["errors"])
            self.assertTrue(report["master_updated"])
            master = (p.issues / "MASTER-IMPLEMENTATION.md").read_text(encoding="utf-8")
            self.assertEqual(report["master_chars"], len(master))
            self.assertIn("- 適用版: v1", master)
            self.assertIn("- ISSUE-0002 Synthetic 2", master)
            self.assertFalse(self.run_cli(tmp, "--update-master")[1]["master_updated"])
            p.add_issue(3)  # belongs to no Bundle -> audit error
            code, report = self.run_cli(tmp, "--update-master")
            self.assertEqual(code, 2)
            self.assertFalse(report["master_updated"])
            self.assertEqual((p.issues / "MASTER-IMPLEMENTATION.md").read_text(encoding="utf-8"), master)

    def test_ambiguous_markers_are_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            master = p.issues / "MASTER-IMPLEMENTATION.md"
            before = (MARKERS * 2).encode()
            master.write_bytes(before)
            code, report = self.run_cli(tmp, "--update-master")
            self.assertEqual(code, 2)
            self.assertIn("ambiguous", str(report["errors"]))
            self.assertEqual(master.read_bytes(), before)

    def test_missing_markers_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Project(Path(tmp))
            p.add_issue(1)
            p.add_bundle(1, [1])
            (p.issues / "MASTER-IMPLEMENTATION.md").write_text("# no markers\n", encoding="utf-8")
            code, report = self.run_cli(tmp, "--update-master")
            self.assertEqual(code, 2)
            self.assertIn("markers not found", "\n".join(report["errors"]))


class RunThroughTest(unittest.TestCase):
    """Script side of one v1 Bundle: init -> start -> finish -> regenerate -> commit."""

    def git(self, root, *args):
        return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout

    def test_one_bundle_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.git(root, "init", "-q", "-b", "main")
            self.git(root, "config", "user.name", "Synthetic")
            self.git(root, "config", "user.email", "synthetic@example.com")
            (root / "AGENTS.md").write_text("# rules\n", encoding="utf-8")
            issues = root / "documents" / "issues"
            issues.mkdir(parents=True)
            (issues / "ISSUE-0001.md").write_text(issue(1), encoding="utf-8")
            subprocess.run([sys.executable, "-B", str(INIT), "--project-root", tmp, "--project-name", "Synthetic", "--apply"],
                           check=True, capture_output=True)
            governance = json.loads((issues / "governance.json").read_text(encoding="utf-8"))
            self.assertEqual(governance["rules_version"], "1")
            self.assertEqual(governance["default_branch"], "main")
            audit = [sys.executable, "-B", str(AUDIT), "--repo", tmp, "--today", "2026-11-10"]
            subprocess.run(audit + ["--update-master"], check=True, capture_output=True)
            self.git(root, "add", "-A")
            self.git(root, "commit", "-q", "-m", "init governance")

            ready = json.loads(subprocess.run(audit + ["--bundle", "BUNDLE-01"], check=True, capture_output=True,
                                              text=True, encoding="utf-8").stdout)
            self.assertEqual(ready["bundle"]["next_ready"], "ISSUE-0001")
            self.assertEqual(ready["warnings"], [])

            (issues / "ISSUE-0001.md").write_text(issue(1, status="done") + "\n## Notes\n\n- 2026-11-10: done\n", encoding="utf-8")
            (issues / "history").mkdir()
            (issues / "history" / "2026-11.md").write_text("# 2026-11\n\n## BUNDLE-01\n\n- ISSUE-0001 done\n", encoding="utf-8")
            done = json.loads(subprocess.run(audit + ["--bundle", "BUNDLE-01", "--update-master"], check=True,
                                             capture_output=True, text=True, encoding="utf-8").stdout)
            self.assertTrue(done["bundle"]["complete"])
            self.assertTrue(done["master_updated"])
            master = (issues / "MASTER-IMPLEMENTATION.md").read_text(encoding="utf-8")
            self.assertLess(len(master), 10000)
            self.assertIn("完了 1", master)
            self.git(root, "add", "-A")
            self.git(root, "commit", "-q", "-m", "BUNDLE-01: synthetic\n\nIssues: ISSUE-0001\nAgent: test")
            self.assertEqual(self.git(root, "status", "--short"), "")
            self.assertIn("BUNDLE-01", self.git(root, "log", "-1", "--format=%s"))


if __name__ == "__main__":
    unittest.main()

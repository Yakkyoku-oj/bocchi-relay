"""Passing safeguards for the inputs in baseline_cases, independent of known defects."""

import tempfile
import unittest
from pathlib import Path

import baseline_cases as cases


class BaselineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_missing_dependency_is_reported(self):
        report = cases.missing_dependency(self.root)
        self.assertIn("ISSUE-0001 depends on missing ISSUE-0009", report["errors"])
        bundle = report["bundle"]
        member = bundle["members"][0]
        self.assertEqual({
            "ready": member["ready"], "unmet": member["unmet_dependencies"],
            "next": bundle["next_ready"], "has_ready": report["incomplete_bundles"][0]["has_ready"],
            "next_bundle": report["next_ready_bundle"],
        }, cases.TARGETS["missing_dependency"])

    def test_missing_member_is_reported(self):
        report = cases.missing_member(self.root)
        self.assertIn("BUNDLE-01 references missing ISSUE-0009", report["errors"])
        self.assertEqual({
            "complete": report["bundle"]["complete"], "count": report["bundles_complete"],
        }, cases.TARGETS["missing_member"])

    def test_empty_risk_does_not_lose_members(self):
        report = cases.empty_risk(self.root)
        self.assertEqual([m["id"] for m in report["bundle"]["members"]], ["ISSUE-0001"])
        self.assertEqual({
            "risk": report["bundle"]["risk"], "diagnosed": bool(report["warnings"] or report["errors"]),
        }, cases.TARGETS["empty_risk"])

    def test_rescan_preserves_review_and_finds_the_new_item(self):
        result = cases.rescan(self.root)
        self.assertEqual(result, cases.TARGETS["rescan"])

    def test_initialization_preserves_existing_issues(self):
        plan, result, errors = cases.two_issues(self.root)
        self.assertEqual({"plan": plan["status"], "apply": result["status"], "errors": errors},
                         cases.TARGETS["two_issues"])
        self.assertIn("ISSUE-0002", str(plan["conflicts"]))
        issues = self.root / "documents" / "issues"
        self.assertEqual(len(list(issues.iterdir())), 2)
        for n in (1, 2):
            path = issues / f"ISSUE-{n:04d}.md"
            self.assertEqual(path.read_bytes(), cases.issue(n).encode("utf-8"))

    def test_scoped_commit_can_still_follow_an_unapproved_commit(self):
        result = cases.outgoing(self.root / "git")
        self.assertEqual(result["committed"], ["plan.md"])
        self.assertEqual(result["staged"], ["unrelated"])
        self.assertEqual(result["outgoing"], ["unapproved", "docs"])


if __name__ == "__main__":
    unittest.main()

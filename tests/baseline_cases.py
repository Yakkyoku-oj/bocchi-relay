"""Synthetic inputs for the 1.2 fixes. Run from the repository root with -B."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from test_audit import INIT, ROOT, Project, audit_bundle, issue

SCAN = ROOT / "skills" / "document-issue-manager" / "scripts" / "document_issue_manager.py"


def missing_dependency(root):
    project = Project(root)
    project.add_issue(1, depends=(9,))
    project.add_bundle(1, [1])
    return project.audit("BUNDLE-01")[0]


def missing_member(root):
    project = Project(root)
    project.add_issue(1, status="done")
    project.add_bundle(1, [1, 9])
    return project.audit("BUNDLE-01")[0]


def empty_risk(root):
    project = Project(root)
    project.add_issue(1)
    project.add_bundle(1, [1], risk="")
    return project.audit("BUNDLE-01")[0]


def rescan(root):
    planning = root / "documents" / "planning"
    planning.mkdir(parents=True)
    plan = planning / "sample.md"
    plan.write_text("- TODO: first\n", encoding="utf-8")
    command = [sys.executable, "-B", str(SCAN), "scan", "--date", "2000-01-01"]
    subprocess.run(command, cwd=root, check=True, capture_output=True)
    candidates = root / "documents" / "issues" / "_candidates"
    original = candidates / "candidates-2000-01-01.md"
    reviewed = original.read_bytes() + b"\nReview: defer first\n"
    original.write_bytes(reviewed)
    plan.write_text("- TODO: first\n- TODO: second\n", encoding="utf-8")
    subprocess.run(command, cwd=root, check=True, capture_output=True)
    return {
        "review_preserved": original.is_file() and original.read_bytes() == reviewed,
        "second_found": any(b"second" in p.read_bytes() for p in candidates.glob("*.md")),
    }


def two_issues(root):
    issues = root / "documents" / "issues"
    issues.mkdir(parents=True)
    for n in (1, 2):
        (issues / f"ISSUE-{n:04d}.md").write_bytes(issue(n).encode("utf-8"))

    command = [
        sys.executable, "-B", str(INIT), "--project-root", str(root),
        "--project-name", "Synthetic", "--default-branch", "trunk",
    ]

    def run(*args):
        completed = subprocess.run([*command, *args], cwd=root, capture_output=True)
        if completed.returncode not in (0, 2):
            completed.check_returncode()
        return json.loads(completed.stdout)

    dry_run = run()
    result = run("--apply")
    errors = []
    if result["status"] == "applied":
        errors = audit_bundle.audit(root, None)[0]["errors"]
    return dry_run, result, errors


def outgoing(root):
    root.mkdir()
    # Avoid inherited worktrees, indexes, global hooks, signing and remote configuration.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)

    def git(*args):
        return subprocess.run(
            ["git", "-c", "core.hooksPath=disabled-hooks", *args],
            cwd=root, env=env, capture_output=True, check=True, text=True, encoding="utf-8",
        ).stdout.splitlines()

    def add(name):
        (root / name).write_text("Synthetic\n", encoding="utf-8")
        git("add", "--", name)

    git("init", "-q", "-b", "trunk")
    git("config", "user.name", "Synthetic")
    git("config", "user.email", "synthetic@example.org")
    add("base")
    git("commit", "-qm", "base")
    git("tag", "published")
    add("pending")
    git("commit", "-qm", "unapproved")
    add("unrelated")
    add("plan.md")
    git("commit", "-qm", "docs", "--only", "--", "plan.md")
    return {
        "committed": git("diff", "--name-only", "HEAD^", "HEAD"),
        "staged": git("diff", "--cached", "--name-only"),
        "outgoing": git("log", "--reverse", "--format=%s", "published..HEAD"),
    }


# Use the same target values when promoting these cases to regression tests.
TARGETS = {
    "missing_dependency": {
        "ready": False, "unmet": ["ISSUE-0009"], "next": None,
        "has_ready": False, "next_bundle": None,
    },
    "missing_member": {"complete": False, "count": 0},
    "empty_risk": {"risk": [], "diagnosed": True},
    "rescan": {"review_preserved": True, "second_found": True},
    "two_issues": {"plan": "blocked-by-conflict", "apply": "blocked-by-conflict", "errors": []},
}


def compare(name, actual):
    expected = TARGETS[name]
    label = "MATCH" if actual == expected else "DIFF"
    print(f"{name} [{label}]  actual={actual}  expected={expected}")


def main():
    # Keep outstanding target behavior visible without treating bugs as passing tests.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        dep = missing_dependency(root / "dependency")
        bundle = dep["bundle"]
        member = bundle["members"][0]
        compare("missing_dependency", {
            "ready": member["ready"], "unmet": member["unmet_dependencies"],
            "next": bundle["next_ready"], "has_ready": dep["incomplete_bundles"][0]["has_ready"],
            "next_bundle": dep["next_ready_bundle"],
        })

        missing = missing_member(root / "member")
        compare("missing_member", {
            "complete": missing["bundle"]["complete"], "count": missing["bundles_complete"],
        })

        risk = empty_risk(root / "risk")
        compare("empty_risk", {
            "risk": risk["bundle"]["risk"], "diagnosed": bool(risk["warnings"] or risk["errors"]),
        })

        compare("rescan", rescan(root / "scan"))
        plan, result, errors = two_issues(root / "init")
        compare("two_issues", {"plan": plan["status"], "apply": result["status"], "errors": errors})

        # The synthetic history is the input for a manual publication decision.
        print("outgoing", outgoing(root / "git"), "expected decision: STOP (unapproved commit)")


if __name__ == "__main__":
    main()

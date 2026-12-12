"""Read-only local checks. The caller verifies scope, permission and the live destination separately."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def check(repo: Path, branch: str, paths: list[str], remote_tip: str | None, approved: list[str]) -> dict:
    if any(os.environ.get(key) for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE")):
        raise ValueError("explicit Git repository, worktree or index override requires manual verification")

    def git(*args):
        proc = subprocess.run(
            ["git", "--no-optional-locks", "--no-replace-objects", "--literal-pathspecs", *args],
            cwd=repo, capture_output=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        )
        if proc.returncode:
            raise ValueError(f"git {args[0]} failed: {proc.stderr.decode('utf-8', 'replace').strip()}")
        return proc.stdout.decode("utf-8").rstrip("\r\n")

    if Path(git("rev-parse", "--show-toplevel")).resolve() != repo:
        raise ValueError("expected the repository root")
    git("status", "--short", "--branch", "--untracked-files=all")
    if not branch or git("branch", "--show-current") != branch:
        raise ValueError("unexpected or detached branch")
    if git("ls-files", "--unmerged", "-z"):
        raise ValueError("unresolved index entries")
    head = git("rev-parse", "--verify", "HEAD")
    if paths:
        if approved or remote_tip is not None:
            raise ValueError("check paths and outgoing commits separately")
        staged = {Path(p) for p in git("diff", "--cached", "--no-renames", "--name-only", "-z").split("\0") if p}
        for name in paths:
            path = Path(name)
            if path.anchor or ".." in path.parts or not path.parts or (repo / path).is_dir():
                raise ValueError("expected individual repository-relative files")
            if path in staged:
                raise ValueError(f"target has pre-existing staged changes: {name}")
        return {"result": "disjoint", "tip": head}

    if not remote_tip or any(not re.fullmatch(f"[a-f0-9]{{{len(head)}}}", oid) for oid in [remote_tip, *approved]):
        raise ValueError("use verified full commit IDs")
    if remote_tip == head:
        return {"result": "already_current", "tip": head, "outgoing": []}
    if git("rev-parse", "--is-shallow-repository") != "false":
        raise ValueError("cannot verify the full range in a shallow repository")
    if git("rev-parse", "--verify", remote_tip + "^{commit}") != remote_tip:
        raise ValueError("destination tip must be a commit")
    git("merge-base", "--is-ancestor", remote_tip, head)
    outgoing = git("rev-list", "--reverse", "--topo-order", f"{remote_tip}..{head}", "--").splitlines()
    authorized = set(approved)
    unapproved = [oid for oid in outgoing if oid not in authorized]
    extra = sorted(set(approved) - set(outgoing))
    result = "blocked" if not outgoing or unapproved or extra else "matched"
    return {"result": result, "tip": head, "outgoing": outgoing, "unapproved": unapproved, "extra": extra}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--branch", required=True, help="independently confirmed local branch")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--path", action="append", default=[], help="exact file, checked before staging")
    mode.add_argument("--remote-tip", help="verified current destination commit, never a tracking branch name")
    parser.add_argument("--approved", action="append", default=[], help="one authorized outgoing commit ID per option")
    args = parser.parse_args()
    try:
        report = check(args.repo.resolve(strict=True), args.branch, args.path, args.remote_tip, args.approved)
    except (OSError, ValueError, RuntimeError) as exc:
        report = {"result": "blocked", "error": str(exc)}
    print(json.dumps(report))
    return 2 if report["result"] == "blocked" else 0


if __name__ == "__main__":
    sys.exit(main())

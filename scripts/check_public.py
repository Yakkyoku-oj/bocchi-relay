#!/usr/bin/env python3
"""Fail when files that would be committed contain personal or project-specific data.

Built-in rules catch personal home-directory paths, drive-letter absolute paths and
e-mail addresses. Project names and user names are never written in this repository;
list them in the user config (`public_check.forbidden`) or pass `--forbid`.
Run this before every commit. Exit code 0 means no findings.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bocchi_config import REPO_ROOT, load_config  # noqa: E402

# A placeholder such as <name> or <user> is allowed; a concrete name is not.
BUILTIN_RULES = {
    "windows-user-path": re.compile(r"[A-Za-z]:[\\/]+Users[\\/]+(?!<)[^\\/\s'\"`]+", re.IGNORECASE),
    "unix-home-path": re.compile(r"(?<![\w.~])/(?:home|Users)/(?!<)[A-Za-z0-9._-]+"),
    "drive-absolute-path": re.compile(r"(?<![\w])[A-Za-z]:[\\/](?!<)[A-Za-z0-9_.-]"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"),
}
ALLOWED_EMAIL = re.compile(r"@(?:example\.(?:com|org|net)|users\.noreply\.github\.com)$", re.IGNORECASE)
ALLOW_MARKER = "public-check: allow"


def candidate_files(root: Path) -> list[Path]:
    """Files git would track (tracked + untracked, honoring .gitignore)."""
    try:
        output = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
            check=True, capture_output=True,
        ).stdout.decode("utf-8")
        return [root / name for name in output.split("\0") if name]
    except (OSError, subprocess.CalledProcessError):
        return [p for p in root.rglob("*") if p.is_file() and ".git" not in p.relative_to(root).parts]


PUBLIC_NOTICE = "Copyright (c) 2026 Yakkyoku-oj"  # public-check: allow


def scan(root: Path, forbidden: list[str], *, explicit: tuple[str, ...] = ()) -> list[dict[str, object]]:
    literal_rules = [(term, re.compile(re.escape(term), re.IGNORECASE)) for term in forbidden if term.strip()]
    findings: list[dict[str, object]] = []
    for path in candidate_files(root):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for number, line in enumerate(lines, start=1):
            if ALLOW_MARKER in line:
                continue
            for rule, pattern in BUILTIN_RULES.items():
                for match in pattern.finditer(line):
                    if rule == "email" and ALLOWED_EMAIL.search(match.group(0)):
                        continue
                    findings.append({"file": rel, "line": number, "rule": rule, "match": match.group(0)})
            for term, pattern in literal_rules:
                # Only the approved notice in this distribution, never an explicit CLI ban.
                if (root == REPO_ROOT and rel == "LICENSE" and number == 3
                        and line == PUBLIC_NOTICE and term not in explicit
                        and term.casefold() in PUBLIC_NOTICE.split()[-1].casefold()):
                    continue
                if pattern.search(line):
                    findings.append({"file": rel, "line": number, "rule": "forbidden-term", "match": term})
        for term, pattern in literal_rules:
            if pattern.search(rel):
                findings.append({"file": rel, "line": 0, "rule": "forbidden-term-in-path", "match": term})
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="tree to scan (default: this repository)")
    parser.add_argument("--forbid", action="append", default=[], help="extra forbidden term (repeatable)")
    args = parser.parse_args(argv)
    forbidden = list(load_config().get("public_check", {}).get("forbidden", [])) + args.forbid
    findings = scan(args.root.resolve(), forbidden, explicit=tuple(args.forbid))
    print(json.dumps({"root": "<repository>" if args.root.resolve() == REPO_ROOT else str(args.root),
                      "forbidden_terms": len(forbidden), "findings": findings}, ensure_ascii=False, indent=2))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())

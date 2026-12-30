#!/usr/bin/env python3
"""Fail when files that would be committed contain personal or project-specific data.

Built-in rules catch personal home-directory paths, drive-letter absolute paths and
e-mail addresses. Project names and user names are never written in this repository;
list them in the user config (`public_check.forbidden`) or pass `--forbid`.
Exit 0 for a complete check without findings, 1 for findings, 2 for an incomplete check alone.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from collections.abc import Iterator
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
IMAGE_HEADERS = {
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".gif": (b"GIF87a", b"GIF89a"),
}


def linked(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def tree_files(directory: Path) -> Iterator[Path]:
    # Outside Git, propagate directory errors instead of silently omitting a subtree.
    for path in directory.iterdir():
        if path.name == ".git":
            continue
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode) and not linked(info):
            yield from tree_files(path)
        else:
            yield path


def candidate_files(root: Path) -> list[Path]:
    """Files git would track (tracked + untracked, honoring .gitignore)."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
            check=True, capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError):
        if any(os.path.lexists(parent / ".git") for parent in (root, *root.parents)):
            raise
        return sorted(tree_files(root), key=lambda p: p.as_posix())
    if result.stderr:
        raise OSError("Git reported a problem listing candidates")
    names = result.stdout.decode("utf-8").split("\0")
    return [root / name for name in sorted(set(names)) if name]


def read_candidate(root: Path, path: Path) -> bytes:
    # A tracked directory may have been replaced by a link in the working tree.
    # Inspect directories from the root down, before touching their children.
    current = root
    for part in path.relative_to(root).parts[:-1]:
        current /= part
        if linked(current.lstat()):
            raise OSError("linked path")
    info = path.lstat()
    if linked(info) or not stat.S_ISREG(info.st_mode):
        raise OSError("not a regular file")
    return path.read_bytes()


def approved_holder(root: Path, path: Path, lines: list[str]) -> tuple[int, int] | None:
    """Return the line and start of the holder, only for the pinned MIT header."""
    if root != REPO_ROOT or path.name != "LICENSE" or path.parent != root or path.is_symlink():
        return None
    header = ((n, line) for n, line in enumerate(lines, 1) if line.strip())
    if next(header, (0, ""))[1] != "MIT License":
        return None
    number, notice = next(header, (0, ""))
    match = re.fullmatch(r"Copyright \(c\) [0-9]{4} (\S+)", notice)
    if not match:
        return None
    approval = REPO_ROOT / "rules" / "license-notice.sha256"
    try:
        if approval.resolve() != approval or not approval.is_file():
            return None
        expected = approval.read_bytes()
    except (OSError, RuntimeError):
        return None
    digest = hashlib.sha256(notice.encode("utf-8")).hexdigest().encode("ascii")
    if expected not in (digest, digest + b"\n", digest + b"\r\n"):
        return None
    return number, match.start(1)


def scan_report(root: Path, forbidden: list[str], *, explicit: tuple[str, ...] = (),
                planned: dict[str, bytes] | None = None) -> dict:
    """Check either the working tree or an exact in-memory distribution snapshot."""
    literal_rules = [(term, re.compile(re.escape(term), re.IGNORECASE)) for term in forbidden if term.strip()]
    findings: list[dict[str, object]] = []
    coverage = {"total": 0, "checked": 0, "excluded": 0, "failed": 0}
    diagnostics = []
    report = {"findings": findings, "coverage": coverage, "diagnostics": diagnostics,
              "enumeration_complete": True}
    try:
        paths = candidate_files(root) if planned is None else [root / rel for rel in sorted(planned)]
    except (OSError, subprocess.CalledProcessError, UnicodeError):
        report["enumeration_complete"] = False
        diagnostics.append({"reason": "enumeration"})
        return report
    coverage["total"] = len(paths)
    for index, path in enumerate(paths, 1):
        rel = path.relative_to(root).as_posix()
        # Path rules apply even when the contents are excluded or unreadable.
        # Avoid repeating a sensitive path in any finding for the same file.
        path_rules = ["email-in-path" for hit in BUILTIN_RULES["email"].finditer(rel)
                      if not ALLOWED_EMAIL.search(hit.group())]
        path_rules.extend("forbidden-term-in-path" for _, pattern in literal_rules if pattern.search(rel))
        label = f"<candidate:{index}>" if path_rules else rel
        for rule in path_rules:
            findings.append({"file": label, "line": 0, "rule": rule, "match": "<redacted>"})
        try:
            data = read_candidate(root, path) if planned is None else planned[rel]
        except OSError as exc:
            coverage["failed"] += 1
            reason = "missing" if isinstance(exc, FileNotFoundError) else "unreadable"
            diagnostics.append({"candidate": index, "reason": reason})
            continue
        if data.startswith(IMAGE_HEADERS.get(path.suffix.lower(), ())):
            coverage["excluded"] += 1
            diagnostics.append({"candidate": index, "reason": "image"})
            continue
        try:
            text = data.decode("utf-8")
            if "\0" in text:
                raise ValueError("unexpected NUL")
        except ValueError:
            coverage["failed"] += 1
            diagnostics.append({"candidate": index, "reason": "unsupported_content"})
            continue
        coverage["checked"] += 1
        lines = text.splitlines()
        holder = approved_holder(root, path, lines) if planned is None else None
        for number, line in enumerate(lines, start=1):
            # The distribution license uses only the pinned, holder-only exception.
            if ALLOW_MARKER in line and not (root == REPO_ROOT and rel == "LICENSE"):
                continue
            for rule, pattern in BUILTIN_RULES.items():
                for match in pattern.finditer(line):
                    if rule == "email" and ALLOWED_EMAIL.search(match.group(0)):
                        continue
                    findings.append({"file": label, "line": number, "rule": rule, "match": match.group(0)})
            for term, pattern in literal_rules:
                hit = pattern.search(line)
                if not hit:
                    continue
                # A term also present before the holder must still be reported.
                if holder and number == holder[0] and hit.start() >= holder[1] and term not in explicit:
                    continue
                findings.append({"file": label, "line": number, "rule": "forbidden-term", "match": term})
    return report


def scan(root: Path, forbidden: list[str], *, explicit: tuple[str, ...] = ()) -> list[dict[str, object]]:
    """Compatibility view for callers interested only in matches. Use scan_report for coverage."""
    return scan_report(root, forbidden, explicit=explicit)["findings"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=REPO_ROOT, help="tree to scan (default: this repository)")
    parser.add_argument("--forbid", action="append", default=[], help="extra forbidden term (repeatable)")
    args = parser.parse_args(argv)
    forbidden = list(load_config().get("public_check", {}).get("forbidden", [])) + args.forbid
    report = scan_report(args.root.resolve(), forbidden, explicit=tuple(args.forbid))
    print(json.dumps({"root": "<repository>" if args.root.resolve() == REPO_ROOT else str(args.root),
                      "forbidden_terms": len(forbidden), **report}, ensure_ascii=False, indent=2))
    if report["findings"]:
        return 1
    return 2 if report["coverage"]["failed"] or not report["enumeration_complete"] else 0


if __name__ == "__main__":
    sys.exit(main())

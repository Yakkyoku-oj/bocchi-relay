#!/usr/bin/env python3
"""Create reviewable local issue candidates from project documents."""

from __future__ import annotations

import argparse
import datetime as dt
import html
from itertools import count
import json
import os
import re
import stat
import sys
from pathlib import Path

if __name__ == "__main__":
    # A read-only CLI invocation also leaves the installed skill directory unchanged.
    sys.dont_write_bytecode = True

from candidate_parser import parse_candidates
from candidate_review import reconcile

TASK_PATTERNS = [
    re.compile(pattern, re.IGNORECASE)
    for pattern in [
        r"不具合",
        r"修正",
        r"実装",
        r"追加",
        r"改修",
        r"導入",
        r"調整",
        r"拡充",
        r"リファイン",
        r"TODO",
        r"task",
        r"bug",
        r"fix",
        r"implement",
    ]
]

EXCLUDED_PARTS = {"changelogs", "issues", "dashboard", "_candidates", ".git", "__pycache__"}


def should_scan(path: Path, documents: Path) -> bool:
    rel = path.relative_to(documents)
    if any(part.casefold() in EXCLUDED_PARTS for part in rel.parts):
        return False
    return path.suffix.lower() in {".md", ".txt"}


def looks_like_task(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    if not (stripped.startswith("#") or stripped.startswith("-") or stripped.startswith("*")):
        return False
    return any(pattern.search(stripped) for pattern in TASK_PATTERNS)


def area_for(path: Path, documents: Path) -> str:
    rel = path.relative_to(documents)
    return rel.parts[0] if len(rel.parts) > 1 else "planning"


def check_path(path: Path, root: Path) -> None:
    """Reject traversal, symlinks and Windows junctions, including intermediate ones."""
    if not path.is_relative_to(root) or ".." in path.relative_to(root).parts:
        raise ValueError(f"outside selected root: {path}")
    current = root
    for part in path.relative_to(root).parts:
        current /= part
        try:
            info = current.lstat()
        except FileNotFoundError:
            break  # Output directories may not exist yet.
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
            raise ValueError(f"linked paths are not scanned or written: {current}")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"outside selected root after resolution: {path}")


def select_root(explicit: Path | None) -> Path:
    root = explicit
    if root is None:
        root = Path("documents")
        try:
            root.lstat()
        except FileNotFoundError:
            root = Path("docs")
    root = root.parent.resolve() / root.name
    check_path(root, root.parent)
    if not root.is_dir():
        raise ValueError(f"documents directory not found: {root}. Select --documents or initialize the backlog.")
    return root.resolve()


def discover(documents: Path, issues: Path, targets: list[Path | str]) -> dict:
    report = {"document_root": documents.as_posix(), "targets": [], "files": [],
              "candidates": [], "errors": []}
    visited = set()

    def visit(path: Path, explicit: bool = False):
        try:
            rel = path.relative_to(documents)
            if path.is_relative_to(issues) or any(p.casefold() in EXCLUDED_PARTS for p in rel.parts):
                if explicit:
                    raise ValueError("target is excluded")
                return
            check_path(path, documents)
            mode = path.stat().st_mode
            source = path.relative_to(documents.parent).as_posix()
            if explicit:
                report["targets"].append({"source": source, "directory": stat.S_ISDIR(mode)})
            if path in visited:
                return
            visited.add(path)
            if stat.S_ISDIR(mode):
                for child in sorted(path.iterdir(), key=lambda p: p.name):
                    visit(child)
            elif stat.S_ISREG(mode) and should_scan(path, documents):
                text = path.read_text(encoding="utf-8-sig")
                entries = parse_candidates(text, source, area_for(path, documents), report["errors"], looks_like_task)
                report["candidates"].extend(entries)
                report["files"].append(source)
            elif explicit:
                raise ValueError("expected a directory or .md/.txt file")
        except (OSError, ValueError, RuntimeError) as exc:
            report["errors"].append({"source": str(path), "reason": str(exc)})

    for target in targets or [documents]:
        if not str(target).strip():
            report["errors"].append({"source": str(target), "reason": "empty target"})
            continue
        target = Path(target)
        if not target.is_absolute():
            target = (documents.parent if target.parts[:1] == (documents.name,) else documents) / target
        visit(target, explicit=True)
    report["errors"].sort(key=lambda e: (e["source"], e.get("line", 0)))
    report["complete"] = not report["errors"]

    def issue_exists(identifier):
        path = issues / f"{identifier}.md"
        check_path(path, documents)
        return path.is_file()

    ledger = issues / "_candidates" / "requirements.json"
    try:
        check_path(ledger, documents)
        reconcile(report, ledger, issue_exists)
    except (OSError, ValueError, RuntimeError) as exc:
        report["errors"].append({"source": str(ledger), "reason": str(exc)})
        report["complete"] = False
    return report


def scan_documents(documents: Path) -> list[dict]:
    """Preserve the original helper for callers expecting a candidate list."""
    root = select_root(documents)
    report = discover(root, root / "issues", [])
    if not report["complete"]:
        raise ValueError(report["errors"])
    return report["candidates"]


def write_candidates(candidates: list[dict], issues: Path, today: str, *, requirements=()) -> Path:
    out_dir = issues / "_candidates"
    today = dt.date.fromisoformat(today).isoformat()
    grouped: dict[str, list[dict]] = {}
    for candidate in candidates:
        grouped.setdefault(candidate["area"], []).append(candidate)

    lines = [
        f"# Issue Candidates {today}",
        "",
        "Review these candidates before creating ISSUE files. Not every item should become an issue.",
        "",
    ]
    for area in sorted(grouped):
        lines.extend([f"## {html.escape(area)}", ""])
        for item in grouped[area]:
            title = re.sub(r"([\\`*<>\[\]])", r"\\\1", item["title"])
            lines.append(f"- [ ] {title}")
            span = item["line"]
            if item.get("line_end", int(span)) != int(span):
                span += f"-{item['line_end']}"
            source = item["source"].replace("`", "%60")
            lines.append(f"  - Source: `{source}:{span}`")
            # Keep the full evidence inert even when a source embeds Markdown or HTML.
            evidence = json.dumps(item, ensure_ascii=False, indent=2).replace("`", "\\u0060")
            lines.extend(["", "```json", evidence, "```", ""])
        lines.append("")
    if requirements:
        lines.extend(["## Review status", ""])
        for entry in requirements:
            if entry["state"] == "out_of_scope":
                continue
            evidence = json.dumps(entry, ensure_ascii=False, indent=2).replace("`", "\\u0060")
            lines.extend([f"### {entry['id']} ({entry['state']})", "", "```json", evidence, "```", ""])
    contents = "\n".join(lines)
    out_dir.mkdir(parents=True, exist_ok=True)
    for number in count(1):
        suffix = "" if number == 1 else f"-{number}"
        out_path = out_dir / f"candidates-{today}{suffix}.md"
        try:
            stream = out_path.open("x", encoding="utf-8", newline="\n")
        except FileExistsError:
            continue
        with stream:
            stream.write(contents)
        return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="scan documents and write a candidate review file")
    scan.add_argument("--documents", type=Path, help="default: documents, otherwise docs")
    scan.add_argument("--issues", type=Path, help="default: issues under the selected document root")
    scan.add_argument("--target", action="append", default=[],
                      help="file or directory under the document root (repeatable)")
    scan.add_argument("--read-only", "--json", action="store_true", help="print JSON without writing files")
    scan.add_argument("--date", default=dt.date.today().isoformat())

    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    report = {"document_root": None, "targets": [], "files": [], "candidates": [], "errors": []}
    try:
        today = dt.date.fromisoformat(args.date).isoformat()
        documents = select_root(args.documents)
        # Normalize sibling-checkout paths without following links before check_path.
        issues = Path(os.path.abspath(args.issues)) if args.issues else documents / "issues"
        if issues == documents:
            raise ValueError("--issues must be below the selected document root")
        check_path(issues / "_candidates", documents)
        report = discover(documents, issues, args.target)
        if report["complete"] and not args.read_only:
            out_path = write_candidates(report["candidates"], issues, today, requirements=report["requirements"])
            print(f"Wrote {len(report['candidates'])} candidates to {out_path}")
    except (OSError, ValueError, RuntimeError) as exc:
        report["complete"] = False
        report["errors"].append({"source": str(args.documents or "documents/docs"), "reason": str(exc)})
    if args.read_only:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for error in report["errors"]:
            line = f":{error['line']}" if "line" in error else ""
            print(f"{error['source']}{line}: {error['reason']}", file=sys.stderr)
    return 0 if report["complete"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

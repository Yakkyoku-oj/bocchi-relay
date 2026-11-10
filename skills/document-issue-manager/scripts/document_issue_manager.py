#!/usr/bin/env python3
"""Create reviewable local issue candidates from project documents."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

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

EXCLUDED_PARTS = {"changelogs", "issues", ".git", "__pycache__"}


def should_scan(path: Path, documents: Path) -> bool:
    rel = path.relative_to(documents)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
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


def scan_documents(documents: Path) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    for path in sorted(documents.rglob("*")):
        if not path.is_file() or not should_scan(path, documents):
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(lines, start=1):
            if looks_like_task(line):
                title = re.sub(r"^[-*#\s]+", "", line).strip()
                title = re.sub(r"\s+", " ", title)
                if len(title) > 140:
                    title = title[:137] + "..."
                candidates.append(
                    {
                        "title": title,
                        "source": str(path.relative_to(documents.parent)).replace("\\", "/"),
                        "line": str(number),
                        "area": area_for(path, documents),
                    }
                )
    return candidates


def write_candidates(candidates: list[dict[str, str]], issues: Path, today: str) -> Path:
    out_dir = issues / "_candidates"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"candidates-{today}.md"
    grouped: dict[str, list[dict[str, str]]] = {}
    for candidate in candidates:
        grouped.setdefault(candidate["area"], []).append(candidate)

    lines = [
        f"# Issue Candidates {today}",
        "",
        "Review these candidates before creating ISSUE files. Not every item should become an issue.",
        "",
    ]
    for area in sorted(grouped):
        lines.extend([f"## {area}", ""])
        for item in grouped[area]:
            lines.append(f"- [ ] {item['title']}")
            lines.append(f"  - Source: `{item['source']}:{item['line']}`")
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan = subparsers.add_parser("scan", help="scan documents and write a candidate review file")
    scan.add_argument("--documents", default="documents", type=Path)
    scan.add_argument("--issues", default="documents/issues", type=Path)
    scan.add_argument("--date", default=dt.date.today().isoformat())

    args = parser.parse_args()
    if args.command == "scan":
        documents = args.documents.resolve()
        issues = args.issues.resolve()
        if not documents.exists():
            raise SystemExit(f"documents directory not found: {documents}")
        issues.mkdir(parents=True, exist_ok=True)
        candidates = scan_documents(documents)
        out_path = write_candidates(candidates, issues, args.date)
        print(f"Wrote {len(candidates)} candidates to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

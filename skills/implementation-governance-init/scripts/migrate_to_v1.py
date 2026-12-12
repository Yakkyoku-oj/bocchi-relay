#!/usr/bin/env python3
"""Plan or apply the migration of an existing pre-v1 Master to rules v1.

Dry run by default. `--apply` appends the whole old Master to
issues/history/YYYY-MM.md, creates issues/governance.json, and replaces the Master
with the v1 layout. Issue and Bundle files are never touched.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from initialize_governance import (
    DEFAULT_NEXT_STEP,
    check_membership,
    detect_default_branch,
    governance_content,
    load_issues,
    master_content,
    project_name,
    resolve_document_root,
)

GENERATED_START = "<!-- bocchi:generated:start -->"
MIGRATION_HEADING = "## v1 移行"
MASTER_TITLE_SUFFIX = "マスター実装指示書"
HEADING_DEMOTION = 3  # the old H1 lands under "### 移行前の Master"
FENCE = re.compile(r"^ {0,3}(```|~~~)")
HEADING = re.compile(r"^(#{1,6})(?=\s)")
INLINE_CODE = re.compile(r"(`[^`\n]*`)")
LINK = re.compile(r"(\]\(<?)([^)\s>]+)")
NOT_RELATIVE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#|/)", re.IGNORECASE)


def rebase_links(text: str) -> str:
    """Rewrite relative link targets for a file one directory deeper."""

    def rebase(match: re.Match[str]) -> str:
        prefix, target = match.groups()
        return match.group(0) if NOT_RELATIVE.match(target) else f"{prefix}../{target}"

    parts = INLINE_CODE.split(text)
    return "".join(part if index % 2 else LINK.sub(rebase, part) for index, part in enumerate(parts))


def archive_body(master_text: str) -> str:
    """Keep the old Master verbatim except heading depth and relative link bases."""
    lines: list[str] = []
    in_fence = False
    for line in master_text.split("\n"):
        if FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence:
            line = HEADING.sub(lambda m: "#" * min(6, len(m.group(1)) + HEADING_DEMOTION), line)
            line = rebase_links(line)
        lines.append(line)
    return "\n".join(lines).strip("\n")


def history_section(master_text: str, date: str, default_branch: str, regression: list[str]) -> str:
    commands = "・".join(regression) or "未設定"
    return f"""{MIGRATION_HEADING}（{date}）

運用ルール v1 へ移行した。Issue・Bundle 本文は変更していない。移行前の Master の全文を下に原文のまま移した（見出しを{HEADING_DEMOTION}段下げ、相対リンクの起点だけ `history/` に合わせた）。

- 設定: `issues/governance.json`（rules_version 1、default_branch {default_branch}、全体回帰 {commands}）。

### 移行前の Master

{archive_body(master_text)}
"""


def pointer(text: str, label: str) -> str | None:
    match = re.search(rf"^\s*(?:-\s*)?{label}\s*[:：]\s*(.+?)\s*$", text, re.MULTILINE)
    return match.group(1).replace("`", "") if match else None


def title_name(text: str) -> str | None:
    match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    if not match:
        return None
    return match.group(1).replace(MASTER_TITLE_SUFFIX, "").strip() or None


def has_uncommitted_changes(project_root: Path, paths: list[Path]) -> bool | None:
    """Return None when the project is not under Git."""
    try:
        output = subprocess.run(
            ["git", "-C", str(project_root), "status", "--porcelain", "--", *map(str, paths)],
            capture_output=True, text=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    return bool(output.strip())


def read_text(path: Path) -> str:
    return path.read_bytes().decode("utf-8")


def with_newlines(text: str, newline: str) -> bytes:
    return text.replace("\r\n", "\n").replace("\n", newline).encode("utf-8")


def build_plan(project_root: Path, document_root: Path, arguments: argparse.Namespace) -> tuple[dict, dict[Path, bytes]]:
    issue_directory = document_root / "issues"
    master = issue_directory / "MASTER-IMPLEMENTATION.md"
    governance = issue_directory / "governance.json"
    month = arguments.date.strftime("%Y-%m")
    history = issue_directory / "history" / f"{month}.md"
    conflicts: list[str] = []
    warnings: list[str] = []
    report: dict[str, object] = {
        "project_root": str(project_root),
        "document_root": str(document_root),
        "conflicts": conflicts,
        "warnings": warnings,
    }

    if not master.is_file():
        conflicts.append(f"missing {master}; use the initializer for a project without a Master")
        return report, {}
    try:
        raw_master = read_text(master)
        raw_history = read_text(history) if history.is_file() else ""
    except (OSError, UnicodeDecodeError) as error:
        conflicts.append(f"cannot read existing document: {error}")
        return report, {}

    if governance.exists():
        conflicts.append(f"already migrated; refusing to overwrite: {governance}")
    if GENERATED_START in raw_master:
        conflicts.append(f"Master already has the v1 generated region: {master}")
    if not conflicts:
        issues = load_issues(issue_directory, conflicts)
        check_membership(issues, sorted((issue_directory / "bundles").glob("BUNDLE-*.md")), conflicts)
    if history.exists() and not history.is_file():
        conflicts.append(f"history path is not a regular file: {history}")
    if MIGRATION_HEADING in raw_history:
        conflicts.append(f"history already has a v1 migration section: {history}")
    dirty = has_uncommitted_changes(project_root, [master, history])
    if dirty:
        conflicts.append("commit or finish the uncommitted changes to the Master and history file first")
    elif dirty is None:
        warnings.append("not a Git repository; back up the Master before applying")

    master_text = raw_master.replace("\r\n", "\n")
    newline = "\r\n" if "\r\n" in raw_master else "\n"
    history_newline = "\r\n" if "\r\n" in raw_history else ("\n" if raw_history else newline)
    default_branch = arguments.default_branch or detect_default_branch(project_root)
    regression = arguments.regression or []
    if not regression:
        warnings.append("regression is empty; pass --regression or fill governance.json before running a Bundle")

    name = project_name(arguments.project_name or title_name(master_text), project_root)
    current_bundle = arguments.current_bundle or pointer(master_text, "Current Bundle") or "未選択"
    current_issue = arguments.current_issue or pointer(master_text, "Current Issue") or "未選択"
    next_bundle = pointer(master_text, "Next Bundle")
    next_step = arguments.next_step or (
        f"Current Bundle の完了後は {next_bundle}。" if next_bundle else DEFAULT_NEXT_STEP
    )
    new_master = master_content(name, document_root.name, current_issue, current_bundle, next_step)

    existing_history = raw_history.replace("\r\n", "\n").rstrip("\n")
    head = f"{existing_history}\n\n" if existing_history else f"# {month}\n\n"
    new_history = head + history_section(master_text, arguments.date.isoformat(), default_branch, regression)

    report.update({
        "project_name": name,
        "default_branch": default_branch,
        "regression": regression,
        "current_bundle": current_bundle,
        "current_issue": current_issue,
        "next_step": next_step,
        "master_chars_before": len(master_text),
        "master_chars_after": len(new_master),
        "plan": [
            {"path": str(history), "action": "append" if raw_history else "create"},
            {"path": str(governance), "action": "create"},
            {"path": str(master), "action": "replace"},
        ],
    })
    return report, {
        history: with_newlines(new_history, history_newline),
        governance: with_newlines(governance_content(default_branch, regression), newline),
        master: with_newlines(new_master, newline),
    }


def apply_files(files: dict[Path, bytes]) -> list[str]:
    """The Master goes last, so a stopped run still fails the already-migrated checks visibly."""
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    return [str(path) for path in files]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project-root", type=Path, required=True, help="project or repository root")
    parser.add_argument("--project-name", help="name for the new Master (default: the old Master's title)")
    parser.add_argument("--default-branch", help="default branch for governance.json (default: detected, else main)")
    parser.add_argument("--regression", action="append", help="full regression command; repeat for several")
    parser.add_argument("--current-bundle", help="Current Bundle (default: read from the old Master)")
    parser.add_argument("--current-issue", help="Current Issue (default: read from the old Master)")
    parser.add_argument("--next-step", help="text for 次の作業 in the new Master")
    parser.add_argument("--date", type=dt.date.fromisoformat, default=dt.date.today(), help="migration date (YYYY-MM-DD)")
    parser.add_argument("--apply", action="store_true", help="write after a conflict-free plan")
    arguments = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    project_root = arguments.project_root.resolve()
    document_root, reason, root_conflicts = resolve_document_root(project_root)
    if document_root is None or not document_root.is_dir():
        conflicts = root_conflicts or [f"no document root found in {project_root}"]
        print(json.dumps({"project_root": str(project_root), "status": "blocked-by-conflict", "conflicts": conflicts},
                         ensure_ascii=False, indent=2))
        return 2

    report, files = build_plan(project_root, document_root, arguments)
    report["document_root_reason"] = reason
    code = 0
    if report["conflicts"]:
        report["status"] = "blocked-by-conflict"
        code = 2
    elif arguments.apply:
        try:
            report["written"] = apply_files(files)
            report["status"] = "applied"
        except OSError as error:
            report["status"] = "blocked-during-apply"
            report["conflicts"] = [f"write stopped; restore the listed files from Git: {error}"]
            code = 2
    else:
        report["status"] = "dry-run"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())

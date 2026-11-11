"""Audit Bundle membership, Issue dependencies, and execution readiness.

Read-only by default; prints one JSON report. `--update-master` rewrites only the
generated region of MASTER-IMPLEMENTATION.md (between the bocchi markers) and only
when the audit has no errors.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

ISSUE_ID = re.compile(r"ISSUE-\d{4,}")
BUNDLE_ID = re.compile(r"BUNDLE-\d{2,}")
MEMBER_LINE = re.compile(r"^\d+\. \[(ISSUE-\d{4,})\]", re.MULTILINE)
RISK_LINE = re.compile(r"^(?:Risk|リスク区分)\s*[:：]\s*(.+)$", re.MULTILINE)
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
STATUSES = ("open", "in_progress", "blocked", "done", "wont_do")
FINISHED = ("done", "wont_do")
BLOCKED_REASONS = ("user_acceptance", "external", "decision", "dependency")
GENERATED_START = "<!-- bocchi:generated:start -->"
GENERATED_END = "<!-- bocchi:generated:end -->"
STANDARD_ISSUE_FILES = {"MASTER-IMPLEMENTATION.md", "README.md", "TEMPLATE.md"}
DEFAULTS = {"blocked_review_days": 14, "master_char_limit": 10000}


@dataclass(frozen=True)
class Issue:
    issue_id: str
    status: str
    dependencies: tuple[str, ...]
    path: Path
    title: str = ""
    updated_at: str = ""
    blocked_reason: str = ""


@dataclass(frozen=True)
class Bundle:
    bundle_id: str
    path: Path
    members: tuple[str, ...]
    title: str
    risk: tuple[str, ...]


def frontmatter(text: str) -> dict[str, str]:
    """Parse top-level keys; block lists (`- item`) are joined into the key's value."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    closing = text.find("\n---\n", 4)
    if closing < 0:
        return {}
    values: dict[str, str] = {}
    key = None
    for line in text[4:closing].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            key = key.strip()
            values[key] = value.strip()
        elif key and line.strip().startswith("-"):
            values[key] = (values[key] + " " + line.strip()[1:].strip()).strip()
    return values


def first_heading(text: str) -> str:
    match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    return match.group(1).strip() if match else ""


def load_issues(issue_directory: Path) -> dict[str, Issue]:
    issues: dict[str, Issue] = {}
    for path in sorted(issue_directory.glob("ISSUE-*.md")):
        text = path.read_text(encoding="utf-8")
        values = frontmatter(text)
        issue_id = values.get("id", "")
        if not ISSUE_ID.fullmatch(issue_id):
            raise ValueError(f"invalid or missing Issue id in {path}")
        if issue_id in issues:
            raise ValueError(f"duplicate Issue id {issue_id}")
        issues[issue_id] = Issue(
            issue_id,
            values.get("status", ""),
            tuple(ISSUE_ID.findall(values.get("depends_on", ""))),
            path,
            first_heading(text),
            values.get("updated_at", "").strip("'\""),
            values.get("blocked_reason", "").strip("'\""),
        )
    return issues


def bundle_number(bundle_id: str) -> int:
    return int(bundle_id.split("-")[1])


def load_bundles(bundle_directory: Path) -> dict[str, Bundle]:
    bundles: dict[str, Bundle] = {}
    if not bundle_directory.is_dir():
        return bundles
    for path in bundle_directory.glob("BUNDLE-*.md"):
        bundle_id = "-".join(path.stem.split("-")[:2]).upper()
        if not BUNDLE_ID.fullmatch(bundle_id):
            raise ValueError(f"invalid Bundle file name {path.name}")
        if bundle_id in bundles:
            raise ValueError(f"duplicate Bundle id {bundle_id}")
        text = path.read_text(encoding="utf-8")
        risk_match = RISK_LINE.search(text)
        risk = tuple(r.strip() for r in re.split(r"[,、]", risk_match.group(1)) if r.strip()) if risk_match else ()
        risk = tuple(r for r in risk if r.lower() not in {"none", "なし", "-"})
        bundles[bundle_id] = Bundle(bundle_id, path, tuple(MEMBER_LINE.findall(text)), first_heading(text), risk)
    return dict(sorted(bundles.items(), key=lambda item: bundle_number(item[0])))


def resolve_document_root(repository: Path, explicit: Path | None = None) -> tuple[Path | None, str]:
    """Resolve one document root without mixing standard and legacy trees."""
    if explicit is not None:
        root = explicit if explicit.is_absolute() else repository / explicit
        root = root.resolve()
        if not root.is_dir():
            return None, f"document root is not a directory: {root}"
        return root, "explicit document root"

    standard = repository / "documents"
    legacy = repository / "docs"
    if standard.exists():
        if not standard.is_dir():
            return None, f"standard document root is not a directory: {standard}"
        return standard.resolve(), "documents selected as the standard root"
    if legacy.exists():
        if not legacy.is_dir():
            return None, f"legacy document root is not a directory: {legacy}"
        return legacy.resolve(), "docs selected as the legacy compatibility root"
    return None, (
        f"no document root found; create {standard / 'issues' / 'MASTER-IMPLEMENTATION.md'} "
        "or run implementation-governance-init first"
    )


def load_governance(issue_directory: Path, errors: list[str]) -> dict | None:
    path = issue_directory / "governance.json"
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        errors.append(f"invalid {path}: {error}")
        return None
    if not isinstance(data, dict):
        errors.append(f"invalid {path}: expected an object")
        return None
    return data


def find_cycles(issues: dict[str, Issue]) -> list[list[str]]:
    cycles: list[list[str]] = []
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> None:
        state[node] = 1
        stack.append(node)
        for dependency in issues[node].dependencies:
            if dependency not in issues:
                continue
            if state.get(dependency) == 1:
                cycles.append(stack[stack.index(dependency):] + [dependency])
            elif dependency not in state:
                visit(dependency)
        stack.pop()
        state[node] = 2

    sys.setrecursionlimit(max(sys.getrecursionlimit(), len(issues) * 2 + 100))
    for issue_id in sorted(issues):
        if issue_id not in state:
            visit(issue_id)
    return cycles


def broken_links(paths: list[Path]) -> list[str]:
    found: list[str] = []
    for path in paths:
        text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("#"):
                continue
            target = unquote(target.split("#", 1)[0].strip("<>"))
            if target and not (path.parent / target).exists():
                found.append(f"{path.name}: {target}")
    return found


def legacy_warnings(repository: Path, document_root: Path, issue_directory: Path, resolution: str) -> list[str]:
    warnings: list[str] = []
    if "legacy" in resolution:
        warnings.append("legacy: docs/ is used as the document root")
    if not (repository / "AGENTS.md").is_file():
        warnings.append("legacy: AGENTS.md is missing at the repository root")
    for legacy_log in (document_root / "CHANGELOG.md", document_root / "changelogs" / "CHANGELOG.md"):
        if legacy_log.is_file():
            rel = legacy_log.relative_to(document_root).as_posix()
            warnings.append(f"legacy: monolithic {rel} exists beside dated changelogs")
    for path in sorted(issue_directory.glob("*.md")):
        if path.name in STANDARD_ISSUE_FILES or path.name.startswith("ISSUE-"):
            continue
        if "bundle" in path.name.lower():
            warnings.append(f"legacy: Bundle summary document outside bundles/: {path.name}")
    return warnings


def days_since(value: str, today: dt.date) -> int | None:
    try:
        return (today - dt.date.fromisoformat(value[:10])).days
    except ValueError:
        return None


def audit(
    repository: Path,
    selected: str | None,
    explicit_root: Path | None = None,
    today: dt.date | None = None,
) -> tuple[dict[str, object], bool]:
    today = today or dt.date.today()
    document_root, resolution = resolve_document_root(repository, explicit_root)
    result: dict[str, object] = {"repository": str(repository), "errors": []}
    if document_root is None:
        result["errors"] = [resolution]
        return result, False

    result["document_root"] = str(document_root)
    result["document_root_reason"] = resolution
    issue_directory = document_root / "issues"
    master = issue_directory / "MASTER-IMPLEMENTATION.md"
    errors: list[str] = []
    warnings: list[str] = []
    if not master.is_file():
        result["errors"] = [f"missing {master}"]
        return result, False

    try:
        issues = load_issues(issue_directory)
        bundles = load_bundles(issue_directory / "bundles")
    except ValueError as error:
        result["errors"] = [str(error)]
        return result, False

    governance = load_governance(issue_directory, errors)
    settings = {**DEFAULTS, **(governance or {})}
    result["rules_version"] = governance.get("rules_version") if governance else None

    membership: dict[str, list[str]] = {issue_id: [] for issue_id in issues}
    for bundle in bundles.values():
        if not bundle.members:
            errors.append(f"{bundle.bundle_id} has no Issue members")
        for issue_id in bundle.members:
            if issue_id not in issues:
                errors.append(f"{bundle.bundle_id} references missing {issue_id}")
            else:
                membership[issue_id].append(bundle.bundle_id)
    for issue_id, owners in membership.items():
        if len(owners) != 1:
            errors.append(f"{issue_id} belongs to {len(owners)} bundles: {owners}")
    for issue in issues.values():
        for dependency in issue.dependencies:
            if dependency not in issues:
                errors.append(f"{issue.issue_id} depends on missing {dependency}")
        if issue.status not in STATUSES:
            warnings.append(f"{issue.issue_id} has unknown status {issue.status!r}")
    for cycle in find_cycles(issues):
        errors.append("dependency cycle: " + " -> ".join(cycle))

    def ready(issue: Issue) -> bool:
        return issue.status == "open" and all(
            issues[d].status == "done" for d in issue.dependencies if d in issues
        )

    # Summary used by the Master generated region and the dashboard.
    status_counts = {status: 0 for status in STATUSES}
    for issue in issues.values():
        status_counts[issue.status] = status_counts.get(issue.status, 0) + 1
    bundle_rows = []
    for bundle in bundles.values():
        members = [issues[m] for m in bundle.members if m in issues]
        done = sum(1 for m in members if m.status in FINISHED)
        bundle_rows.append({
            "id": bundle.bundle_id,
            "title": bundle.title,
            "done": done,
            "total": len(members),
            "complete": bool(members) and done == len(members),
            "has_ready": any(ready(m) for m in members),
            "risk": list(bundle.risk),
        })
    blocked = []
    for issue in issues.values():
        if issue.status != "blocked":
            continue
        days = days_since(issue.updated_at, today)
        blocked.append({
            "id": issue.issue_id,
            "title": issue.title,
            "reason": issue.blocked_reason or "unspecified",
            "days": days,
            "needs_decision": days is not None
            and days > settings["blocked_review_days"]
            and issue.blocked_reason != "user_acceptance",
        })
    master_chars = len(master.read_text(encoding="utf-8"))
    if governance is None:
        warnings.append("pre-v1: issues/governance.json is missing (rules version unknown)")
    else:
        invalid_blocked = [b["id"] for b in blocked if b["reason"] not in BLOCKED_REASONS]
        if invalid_blocked:
            warnings.append(
                f"{len(invalid_blocked)} blocked Issue(s) have a missing or unknown blocked_reason: "
                + ", ".join(invalid_blocked)
            )
    active = [i.issue_id for i in issues.values() if i.status == "in_progress"]
    if len(active) > 1:
        labels = [f"{issue_id} ({', '.join(membership[issue_id]) or 'no Bundle'})" for issue_id in active]
        warnings.append(f"{len(active)} Issues are in_progress at once: " + ", ".join(labels))
    if master_chars > settings["master_char_limit"]:
        warnings.append(f"MASTER-IMPLEMENTATION.md has {master_chars} characters (limit {settings['master_char_limit']})")
    warnings.extend(legacy_warnings(repository, document_root, issue_directory, resolution))
    links = broken_links([master] + [i.path for i in issues.values()] + [b.path for b in bundles.values()])
    if links:
        warnings.append(f"{len(links)} broken relative link(s); see broken_links")

    result.update({
        "issue_count": len(issues),
        "bundle_count": len(bundles),
        "status_counts": status_counts,
        "bundles_complete": sum(1 for row in bundle_rows if row["complete"]),
        "incomplete_bundles": [row for row in bundle_rows if not row["complete"]],
        "next_ready_bundle": next(
            (row["id"] for row in bundle_rows if not row["complete"] and row["has_ready"]), None
        ),
        "in_progress": active,
        "blocked": blocked,
        "acceptance_queue": [b for b in blocked if b["reason"] == "user_acceptance"],
        "blocked_review_days": settings["blocked_review_days"],
        "master_chars": master_chars,
        "warnings": warnings,
        "broken_links": links,
        "errors": errors,
    })

    if selected:
        normalized = selected.upper()
        if not BUNDLE_ID.fullmatch(normalized):
            errors.append(f"invalid bundle id {selected!r}; expected BUNDLE-NN")
        elif normalized not in bundles:
            errors.append(f"bundle not found: {normalized}")
        else:
            bundle = bundles[normalized]
            member_results: list[dict[str, object]] = []
            for issue_id in bundle.members:
                issue = issues.get(issue_id)
                if issue is None:
                    continue
                unmet = [d for d in issue.dependencies if d in issues and issues[d].status != "done"]
                member_results.append({
                    "id": issue_id,
                    "status": issue.status,
                    "ready": issue.status == "open" and not unmet,
                    "unmet_dependencies": unmet,
                })
            result["bundle"] = {
                "id": normalized,
                "path": str(bundle.path),
                "risk": list(bundle.risk),
                "complete": bool(member_results) and all(m["status"] in FINISHED for m in member_results),
                "members": member_results,
                "next_ready": next((m["id"] for m in member_results if m["ready"]), None),
                "active": next((m["id"] for m in member_results if m["status"] == "in_progress"), None),
            }
    return result, not errors


def render_generated(result: dict) -> str:
    """Deterministic Markdown for the Master generated region (no dates, so reruns are stable)."""
    version = result.get("rules_version")
    lines = [f"- 適用版: v{version}" if version else "- 適用版: 未記録"]
    counts = "・".join(f"{k} {v}" for k, v in result["status_counts"].items() if v)
    lines.append(f"- Issue: {result['issue_count']}件（{counts or 'なし'}）")
    lines.append(f"- Bundle: {result['bundle_count']}件（完了 {result['bundles_complete']}）")
    lines.append(f"- 次の ready Bundle: {result['next_ready_bundle'] or 'なし'}")
    if result["incomplete_bundles"]:
        lines += ["", "### 未完了 Bundle", "", "| Bundle | 完了／所属 | リスク区分 |", "|---|---|---|"]
        for row in result["incomplete_bundles"]:
            title = row["title"].replace(row["id"], "", 1).strip()
            lines.append(f"| {row['id']} {title} | {row['done']}/{row['total']} | {', '.join(row['risk']) or '—'} |")
    lines += ["", "### 利用者の確認キュー", ""]
    lines += [f"- {q['id']} {q['title'].replace(q['id'], '', 1).strip()}" for q in result["acceptance_queue"]] or ["- なし"]
    others = [b for b in result["blocked"] if b["reason"] != "user_acceptance"]
    lines += ["", "### blocked", ""]
    if others:
        lines += ["| Issue | 理由 | 最終更新からの日数 | 継続／wont_do の判断 |", "|---|---|---|---|"]
        for b in others:
            days = "不明" if b["days"] is None else str(b["days"])
            lines.append(f"| {b['id']} | {b['reason']} | {days} | {'要' if b['needs_decision'] else '—'} |")
    else:
        lines.append("- なし")
    return "\n".join(lines)


def update_master(master: Path, generated: str) -> bool:
    raw = master.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    start, end = text.find(GENERATED_START), text.find(GENERATED_END)
    if start < 0 or end < start:
        raise ValueError(f"generated region markers not found in {master}")
    new = text[: start + len(GENERATED_START)] + "\n" + generated + "\n" + text[end:]
    if new == text:
        return False
    master.write_bytes(new.replace("\n", newline).encode("utf-8"))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, required=True, help="repository root")
    parser.add_argument("--bundle", help="bundle id such as BUNDLE-02 or BUNDLE-113")
    parser.add_argument("--doc-root", type=Path, help="optional document root; otherwise resolve documents before docs")
    parser.add_argument("--today", type=dt.date.fromisoformat, help="date used for elapsed days (YYYY-MM-DD)")
    parser.add_argument("--update-master", action="store_true", help="rewrite the Master generated region")
    arguments = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # JSON stays UTF-8 even when redirected on Windows
    repository = arguments.repo.resolve()
    result, valid = audit(repository, arguments.bundle, arguments.doc_root, arguments.today)
    if arguments.update_master:
        if not valid:
            result["master_updated"] = False
            result["errors"].append("Master not updated because the audit has errors")
        else:
            master = Path(str(result["document_root"])) / "issues" / "MASTER-IMPLEMENTATION.md"
            try:
                result["master_updated"] = update_master(master, render_generated(result))
                result["master_chars"] = len(master.read_text(encoding="utf-8"))
            except ValueError as error:
                result["errors"].append(str(error))
                valid = False
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if valid else 2


if __name__ == "__main__":
    sys.exit(main())

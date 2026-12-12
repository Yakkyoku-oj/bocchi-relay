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
# Keep recognisable edges in malformed declarations for cycle and reference checks.
DEPENDENCY_REF = re.compile(r"(?<![\w-])ISSUE-\d{4,}(?![\w-])")
BUNDLE_ID = re.compile(r"BUNDLE-\d{2,}")
MEMBER_LINE = re.compile(r"^ {0,3}\d+\.[ \t]+\[(ISSUE-\d{4,})\]\([^)]+\)")
RISK_LINE = re.compile(r"^ {0,3}(?:Risk|リスク区分)[ \t]*[:：][ \t]*(.*)$")
RISK_CATEGORIES = {"data-migration", "storage", "recovery", "permission"}
NO_RISK = {"none", "なし", "-"}
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
STATUSES = ("open", "in_progress", "blocked", "done", "wont_do")
FINISHED = ("done", "wont_do")
BLOCKED_REASONS = ("user_acceptance", "external", "decision", "dependency")
GENERATED_START = "<!-- bocchi:generated:start -->"
GENERATED_END = "<!-- bocchi:generated:end -->"
STANDARD_ISSUE_FILES = {"MASTER-IMPLEMENTATION.md", "README.md", "TEMPLATE.md"}
DEFAULTS = {"blocked_review_days": 14, "master_char_limit": 10000}
ISSUE_BOUNDARY = "require_depends_on_from_issue"
BUNDLE_BOUNDARY = "require_risk_from_bundle"


@dataclass(frozen=True)
class Issue:
    issue_id: str
    status: str
    dependencies: tuple[str, ...]
    path: Path
    title: str = ""
    updated_at: str = ""
    blocked_reason: str = ""
    dependency_problem: str = ""


@dataclass(frozen=True)
class Bundle:
    bundle_id: str
    path: Path
    members: tuple[str, ...]
    title: str
    risk: tuple[str, ...]
    risk_status: str = "valid"


def frontmatter(text: str) -> dict[str, str]:
    """Keep the shape of depends_on so malformed lists cannot become empty lists."""
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    closing = text.find("\n---\n", 4)
    if closing < 0:
        return {}
    values: dict[str, str] = {}
    key = None
    for line in text[4:closing].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            key = key.strip()
            if key == "depends_on" and key in values:
                values[key] += "\n" + line
            else:
                values[key] = value.strip()
        elif key == "depends_on":
            values[key] += "\n" + line
        elif key and line.strip().startswith("-"):
            values[key] = (values[key] + " " + line.strip()[1:].strip()).strip()
    return values


def parse_dependencies(value: str | None) -> tuple[tuple[str, ...], str]:
    if value is None:
        return (), "missing"
    head, *block = [re.sub(r"(?:^|\s)#.*", "", line).strip() for line in value.split("\n")]
    if not head and not block:
        return (), "empty"
    if not block and head.startswith("[") and head.endswith("]"):
        items = head[1:-1].split(",") if head[1:-1].strip() else []
    elif not head and all(re.match(r"^-\s+", line) for line in block):
        items = [line[1:] for line in block]
    else:
        return tuple(DEPENDENCY_REF.findall("\n".join([head, *block]))), "invalid format"

    dependencies = []
    problem = ""
    for item in items:
        token = item.strip()
        if len(token) >= 2 and token[0] in "'\"" and token[-1] == token[0]:
            token = token[1:-1]
        if ISSUE_ID.fullmatch(token):
            dependencies.append(token)
        else:
            problem = "invalid ID"
            dependencies.extend(DEPENDENCY_REF.findall(token))
    return tuple(dependencies), problem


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
        dependencies, problem = parse_dependencies(values.get("depends_on"))
        issues[issue_id] = Issue(
            issue_id,
            values.get("status", ""),
            dependencies,
            path,
            first_heading(text),
            values.get("updated_at", "").strip("'\""),
            values.get("blocked_reason", "").strip("'\""),
            problem,
        )
    return issues


def id_number(identifier: str) -> int:
    return int(identifier.split("-")[1])


def parse_risk(lines: list[str]) -> tuple[tuple[str, ...], str]:
    if not lines:
        return (), "missing"
    values = [item.strip() for line in lines for item in re.split(r"[,、]", line)]
    risks = tuple(v for v in values if v and v.lower() not in NO_RISK)
    if len(lines) > 1:
        return risks, "duplicate lines"
    if "" in values:
        return risks, "empty"
    if len(set(values)) != len(values) or (not risks and len(values) > 1):
        return risks, "duplicate category"
    if risks and len(risks) != len(values):
        return risks, "mixed none and categories"
    if any(v not in RISK_CATEGORIES for v in risks):
        return risks, "unknown category"
    return risks, "valid"


def parse_bundle(bundle_id: str, path: Path, text: str) -> Bundle:
    members = []
    risk_lines = []
    in_issues = False
    fence = ""
    in_comment = False
    for line in text.splitlines():
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        if line.startswith(("    ", "\t")):
            continue
        opening = re.match(r"^ {0,3}(~{3,}|`{3,})", line)
        if opening:
            fence = opening[1]
            continue
        if "<!--" in line:
            line, _, tail = line.partition("<!--")
            in_comment = "-->" not in tail
        if re.match(r"^ {0,3}#{1,6}(?:\s|$)", line):
            in_issues = bool(re.fullmatch(r"##\s+Issues(?:\s+#+)?", line.strip(), re.IGNORECASE))
        elif risk := RISK_LINE.match(line):
            risk_lines.append(risk[1])
        elif in_issues and (member := MEMBER_LINE.match(line)):
            members.append(member[1])
    risks, status = parse_risk(risk_lines)
    return Bundle(bundle_id, path, tuple(members), first_heading(text), risks, status)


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
        bundles[bundle_id] = parse_bundle(bundle_id, path, text)
    return dict(sorted(bundles.items(), key=lambda item: id_number(item[0])))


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
    if not path.exists() and not path.is_symlink():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        errors.append(f"invalid {path}: {error}")
        return {}
    if not isinstance(data, dict):
        errors.append(f"invalid {path}: expected an object")
        return {}
    if data.get("rules_version") != "1":
        errors.append(f"invalid {path}: missing or unsupported rules_version (expected \"1\")")
    if "default_branch" in data and not isinstance(data["default_branch"], str):
        errors.append(f"invalid {path}: default_branch must be a string")
    commands = data.get("regression", [])
    if not isinstance(commands, list) or not all(isinstance(cmd, str) for cmd in commands):
        errors.append(f"invalid {path}: regression must be a list of strings")
    for key, minimum in (("blocked_review_days", 0), ("master_char_limit", 1),
                         (ISSUE_BOUNDARY, 1), (BUNDLE_BOUNDARY, 1)):
        if key in data and (type(data[key]) is not int or data[key] < minimum):
            errors.append(f"invalid {path}: {key} must be an integer >= {minimum}")
            del data[key]  # Continue read-only diagnostics with safe defaults.
    return data


def required(identifier: str, boundary: int | None) -> bool:
    return boundary is not None and id_number(identifier) >= boundary


def check_declarations(field: str, problems: dict[str, str], boundary: int | None,
                       warnings: list[str], errors: list[str]) -> None:
    legacy: dict[str, list[str]] = {}
    for identifier, problem in problems.items():
        if not problem:
            continue
        if required(identifier, boundary):
            errors.append(f"{identifier} {field}: {problem}")
        else:
            legacy.setdefault(problem, []).append(identifier)
    for reason, identifiers in legacy.items():
        warnings.append(f"{field}: {reason} ({len(identifiers)}): " + ", ".join(identifiers))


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


def member_state(
    issue: Issue, issues: dict[str, Issue], can_start: bool,
    boundary: int | None, cycle_edges: set[tuple[str, str]],
) -> dict:
    unmet = {}
    for dependency in issue.dependencies:
        target = issues.get(dependency)
        if target is None:
            unmet[dependency] = "missing"
        elif (issue.issue_id, dependency) in cycle_edges:
            unmet[dependency] = "cycle"
        elif target.status == "blocked":
            unmet[dependency] = target.blocked_reason or "blocked"
        elif target.status != "done":
            unmet[dependency] = target.status or "unknown"
    legacy_omission = issue.dependency_problem == "missing" and not required(issue.issue_id, boundary)
    dependencies_valid = not issue.dependency_problem or legacy_omission
    return {
        "id": issue.issue_id,
        "status": issue.status,
        "ready": can_start and issue.status == "open" and dependencies_valid and not unmet,
        "depends_on_status": issue.dependency_problem or "valid",
        "unmet_dependencies": list(unmet),
        "unmet_dependency_reasons": unmet,
    }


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
    if result["rules_version"] == "1":
        check_declarations("depends_on", {i.issue_id: i.dependency_problem for i in issues.values()},
                           settings.get(ISSUE_BOUNDARY), warnings, errors)
        check_declarations("Risk", {b.bundle_id: b.risk_status for b in bundles.values() if b.risk_status != "valid"},
                           settings.get(BUNDLE_BOUNDARY), warnings, errors)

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
            if dependency == issue.issue_id:
                errors.append(f"{issue.issue_id} depends_on self-reference")
            elif dependency not in issues:
                errors.append(f"{issue.issue_id} depends on missing {dependency}")
        if issue.status not in STATUSES:
            warnings.append(f"{issue.issue_id} has unknown status {issue.status!r}")
    cycle_edges = set()
    for cycle in find_cycles(issues):
        cycle_edges.update(zip(cycle, cycle[1:]))
        errors.append("dependency cycle: " + " -> ".join(cycle))

    normalized = selected.upper() if selected else None
    if normalized and not BUNDLE_ID.fullmatch(normalized):
        errors.append(f"invalid bundle id {selected!r}; expected BUNDLE-NN")
    elif normalized and normalized not in bundles:
        errors.append(f"bundle not found: {normalized}")

    # Summary used by the Master generated region and the dashboard.
    status_counts = {status: 0 for status in STATUSES}
    for issue in issues.values():
        status_counts[issue.status] = status_counts.get(issue.status, 0) + 1
    bundle_rows = []
    risk_boundary = settings.get(BUNDLE_BOUNDARY)
    for bundle in bundles.values():
        membership_valid = bool(bundle.members) and all(
            len(membership.get(m, ())) == 1 for m in bundle.members
        )
        risk_error = bundle.risk_status != "valid" and required(bundle.bundle_id, risk_boundary)
        can_start = membership_valid and not risk_error
        members = [
            member_state(issues[m], issues, can_start, settings.get(ISSUE_BOUNDARY), cycle_edges)
            for m in dict.fromkeys(bundle.members) if m in issues
        ]
        done = sum(1 for m in members if m["status"] in FINISHED)
        next_ready = next((m["id"] for m in members if m["ready"]), None)
        row = {
            "id": bundle.bundle_id,
            "title": bundle.title,
            "done": done,
            "total": len(bundle.members),
            "membership_valid": membership_valid,
            "complete": membership_valid and done == len(bundle.members),
            "has_ready": next_ready is not None,
            "risk": list(bundle.risk),
            "risk_status": bundle.risk_status,
        }
        bundle_rows.append(row)
        if bundle.bundle_id == normalized:
            result["bundle"] = {
                **row,
                "path": str(bundle.path),
                "members": members,
                "next_ready": next_ready,
                "active": next((m["id"] for m in members if m["status"] == "in_progress"), None),
            }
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
            risk = ", ".join(row["risk"]) or "—"
            if row.get("risk_status", "valid") != "valid":
                risk = "要確認"
            lines.append(f"| {row['id']} {title} | {row['done']}/{row['total']} | {risk} |")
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

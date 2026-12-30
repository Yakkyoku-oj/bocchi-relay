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

from bocchi_markdown import bundle_fields, identity_problem, visible_lines

ISSUE_ID = re.compile(r"ISSUE-\d{4,}")
# Keep recognisable edges in malformed declarations for cycle and reference checks.
DEPENDENCY_REF = re.compile(r"(?<![\w-])ISSUE-\d{4,}(?![\w-])")
BUNDLE_ID = re.compile(r"BUNDLE-\d{2,}")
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
    priority: str = ""
    source: tuple[str, ...] = ()
    confirmation_steps: str | None = None
    expected_result: str | None = None
    identity_error: str = ""

    @property
    def awaiting_acceptance(self) -> bool:
        return self.status == "blocked" and self.blocked_reason == "user_acceptance"


@dataclass(frozen=True)
class Bundle:
    bundle_id: str
    path: Path
    members: tuple[str, ...]
    title: str
    risk: tuple[str, ...]
    risk_status: str = "valid"
    purpose: str = ""
    link_errors: tuple[str, ...] = ()


def frontmatter(text: str) -> dict[str, str]:
    """Keep item boundaries for depends_on and source, including malformed lists."""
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
        elif key in ("depends_on", "source"):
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


def parse_sources(value: str) -> tuple[str, ...]:
    """Read relative references as data only. Never resolve or open their targets."""
    value = re.sub(r"[ \t]+#.*", "", value).strip()
    if value.startswith("[") and value.endswith("]"):
        entries = re.findall(r"""'[^']*'|"[^"]*"|[^,'"\s][^,]*""", value[1:-1])
    elif value.startswith("- ") or "\n" in value:
        entries = [line.strip()[2:] for line in value.splitlines() if line.strip().startswith("- ")]
    else:
        entries = [value]
    result = []
    for entry in entries:
        ref = entry.strip().strip("'\"").strip()
        if not ref or re.match(r"[/\\]|[a-zA-Z][\w+.-]*:", unquote(ref)):
            continue
        result.append(ref)
    return tuple(result)


def section_lines(text: str, *names: str):
    """Only visible lines under the named level-two heading, including subheadings."""
    active = False
    for line in visible_lines(text):
        if re.match(r"^ {0,3}#{1,2}(?:\s|$)", line):
            active = line.strip().rstrip("#").strip().lower() in names
        elif active:
            yield line.strip()


def confirmation(text: str) -> tuple[str | None, str | None]:
    """Read just the latest explicitly labelled pair, never the surrounding Notes."""
    steps = expected = None
    new_entry = True
    for line in section_lines(text, "## notes"):
        if line.startswith("###"):
            new_entry = True
        match = re.fullmatch(r"-\s+(確認手順|期待結果|期待値)\s*[:：]\s*(.*)", line)
        if not match:
            continue
        if new_entry or match[1] == "確認手順":
            steps = expected = None
            new_entry = False
        if match[1] == "確認手順":
            steps = match[2] or None
        else:
            expected = match[2] or None
    return steps, expected


def purpose_text(text: str) -> str:
    paragraph = []
    for line in section_lines(text, "## 目的", "## purpose"):
        if (not line and paragraph) or line.startswith("#"):
            break
        if line:
            paragraph.append(line)
    return " ".join(paragraph)


def first_heading(text: str) -> str:
    """Read a document title only before the first section, outside metadata and code."""
    if text.startswith("---\n"):
        _, _, text = text[4:].partition("\n---\n")
    for line in visible_lines(text):
        if re.match(r"^ {0,3}#{2,6}(?:\s|$)", line):
            break
        if match := re.match(r"^ {0,3}#\s+(.+)$", line):
            return match[1].strip()
    return ""


def load_issues(issue_directory: Path, *, details: bool = False) -> dict[str, Issue]:
    issues: dict[str, Issue] = {}
    for path in sorted(issue_directory.glob("ISSUE-*.md")):
        text = path.read_text(encoding="utf-8")
        values = frontmatter(text)
        declared = values.get("id", "")
        if not ISSUE_ID.fullmatch(declared):
            raise ValueError(f"invalid or missing Issue id in {path}")
        # Keep a swapped internal ID from transferring status to another file.
        issue_id = path.stem if ISSUE_ID.fullmatch(path.stem) else declared
        if issue_id in issues:
            raise ValueError(f"duplicate Issue id {issue_id}")
        dependencies, problem = parse_dependencies(values.get("depends_on"))
        reason = values.get("blocked_reason", "").strip("'\"")
        steps, expected = confirmation(text) if reason == "user_acceptance" else (None, None)
        issues[issue_id] = Issue(
            issue_id,
            values.get("status", ""),
            dependencies,
            path,
            first_heading(text),
            values.get("updated_at", "").strip("'\""),
            reason,
            problem,
            priority=values.get("priority", "").strip("'\""),
            source=parse_sources(values.get("source", "")) if details else (),
            confirmation_steps=steps,
            expected_result=expected,
            identity_error=identity_problem(path, text, declared),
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
    problems = []
    members, risk_lines = bundle_fields(text, path, problems)
    risks, status = parse_risk(risk_lines)
    return Bundle(bundle_id, path, members, first_heading(text), risks, status, purpose_text(text),
                  tuple(problems))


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
    *,
    details: bool = False,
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
        issues = load_issues(issue_directory, details=details)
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
    errors.extend(issue.identity_error for issue in issues.values() if issue.identity_error)
    for bundle in bundles.values():
        errors.extend(bundle.link_errors)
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
    blocked = []
    queue = {}
    for issue in issues.values():
        if issue.status != "blocked":
            continue
        days = days_since(issue.updated_at, today)
        item = {
            "id": issue.issue_id,
            "title": issue.title,
            "reason": issue.blocked_reason or "unspecified",
            "days": days,
            "needs_decision": days is not None
            and days > settings["blocked_review_days"]
            and not issue.awaiting_acceptance,
        }
        if issue.awaiting_acceptance:
            item["steps_recorded"] = bool(issue.confirmation_steps)
            item["expected_recorded"] = bool(issue.expected_result)
            queue[issue.issue_id] = item
        blocked.append(item)

    bundle_rows = []
    bundle_details = []
    states = {}
    risk_boundary = settings.get(BUNDLE_BOUNDARY)
    for bundle in bundles.values():
        membership_valid = bool(bundle.members) and not bundle.link_errors and all(
            len(membership.get(m, ())) == 1 and not issues[m].identity_error for m in bundle.members
        )
        risk_error = bundle.risk_status != "valid" and required(bundle.bundle_id, risk_boundary)
        can_start = membership_valid and not risk_error
        members = [
            member_state(issues[m], issues, can_start, settings.get(ISSUE_BOUNDARY), cycle_edges)
            for m in dict.fromkeys(bundle.members) if m in issues
        ]
        done = sum(1 for m in members if m["status"] in FINISHED)
        waiting = [queue[m["id"]] for m in members if m["id"] in queue]
        next_ready = next((m["id"] for m in members if m["ready"]), None)
        row = {
            "id": bundle.bundle_id,
            "title": bundle.title,
            "done": done,
            "total": len(bundle.members),
            "membership_valid": membership_valid,
            "complete": membership_valid and done == len(bundle.members),
            "ready_for_handoff": membership_valid and done + len(waiting) == len(bundle.members),
            "has_ready": next_ready is not None,
            "risk": list(bundle.risk),
            "risk_status": bundle.risk_status,
        }
        bundle_rows.append(row)
        if details or bundle.bundle_id == normalized:
            view = {
                **row,
                "members": members,
                "next_ready": next_ready,
                "active": next((m["id"] for m in members if m["status"] == "in_progress"), None),
                "purpose": bundle.purpose,
                "acceptance_queue": waiting,
            }
            if bundle.bundle_id == normalized:
                result["bundle"] = {**view, "path": str(bundle.path)}
            if details:
                bundle_details.append(view)
                states.update((m["id"], m) for m in members)
    if details:
        issue_details = []
        for issue_id, issue in issues.items():
            # An unassigned Issue is still visible for diagnostics, but cannot start.
            state = states.get(issue_id) or member_state(
                issue, issues, False, settings.get(ISSUE_BOUNDARY), cycle_edges
            )
            issue_details.append({
                **state,
                "title": issue.title,
                "priority": issue.priority,
                "source": list(issue.source),
                "bundles": membership[issue_id],
                "depends_on": list(issue.dependencies),
                "blocked_reason": issue.blocked_reason if issue.status == "blocked" else "",
                "confirmation_steps": issue.confirmation_steps if issue.awaiting_acceptance else None,
                "expected_result": issue.expected_result if issue.awaiting_acceptance else None,
            })
        result["details"] = {"bundles": bundle_details, "issues": issue_details}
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
        "bundles_ready_for_handoff": sum(1 for row in bundle_rows if row["ready_for_handoff"]),
        "incomplete_bundles": [row for row in bundle_rows if not row["complete"]],
        "next_ready_bundle": next(
            (row["id"] for row in bundle_rows if not row["complete"] and row["has_ready"]), None
        ),
        "in_progress": active,
        "blocked": blocked,
        "acceptance_queue": list(queue.values()),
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
    lines.append(f"- Bundle: {result['bundle_count']}件（完了 {result['bundles_complete']}・"
                 f"引き渡し候補 {result['bundles_ready_for_handoff']}）")
    lines.append(f"- 次の ready Bundle: {result['next_ready_bundle'] or 'なし'}")
    if result["incomplete_bundles"]:
        lines += ["", "### 未完了 Bundle", "", "| Bundle | 完了／所属 | 引き渡し候補 | リスク区分 |",
                  "|---|---|---|---|"]
        for row in result["incomplete_bundles"]:
            title = row["title"].replace(row["id"], "", 1).strip()
            risk = ", ".join(row["risk"]) or "—"
            if row.get("risk_status", "valid") != "valid":
                risk = "要確認"
            candidate = "はい" if row["ready_for_handoff"] else "いいえ"
            lines.append(f"| {row['id']} {title} | {row['done']}/{row['total']} | {candidate} | {risk} |")
    lines += ["", "### 利用者の確認キュー", ""]
    if not result["acceptance_queue"]:
        lines.append("- なし")
    for q in result["acceptance_queue"]:
        steps = "手順記録済み" if q["steps_recorded"] else "手順未記録"
        expected = "期待結果記録済み" if q["expected_recorded"] else "期待結果未記録"
        lines.append(f"- {q['id']} {q['title'].replace(q['id'], '', 1).strip()}（{steps}・{expected}）")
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
    start, end = raw.find(GENERATED_START), raw.find(GENERATED_END)
    if start < 0 or end < start:
        raise ValueError(f"generated region markers not found in {master}")
    if any(raw.count(marker) != 1 or marker in generated for marker in (GENERATED_START, GENERATED_END)):
        raise ValueError(f"ambiguous generated region markers in {master}")
    start += len(GENERATED_START)
    newline = "\r\n" if raw.startswith("\r\n", start) else "\n"
    new = raw[:start] + newline + generated.replace("\n", newline) + newline + raw[end:]
    if new == raw:
        return False
    master.write_bytes(new.encode("utf-8"))
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, required=True, help="repository root")
    parser.add_argument("--bundle", help="bundle id such as BUNDLE-02 or BUNDLE-113")
    parser.add_argument("--doc-root", type=Path, help="optional document root; otherwise resolve documents before docs")
    parser.add_argument("--today", type=dt.date.fromisoformat, help="date used for elapsed days (YYYY-MM-DD)")
    parser.add_argument("--update-master", action="store_true", help="rewrite the Master generated region")
    parser.add_argument("--details", action="store_true", help="include all Bundle and Issue rows, including finished work")
    arguments = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")  # JSON stays UTF-8 even when redirected on Windows
    repository = arguments.repo.resolve()
    result, valid = audit(repository, arguments.bundle, arguments.doc_root, arguments.today, details=arguments.details)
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

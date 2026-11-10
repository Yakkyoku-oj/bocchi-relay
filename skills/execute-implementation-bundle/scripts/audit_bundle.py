"""Audit bundle membership, Issue dependencies, and execution readiness."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ISSUE_ID = re.compile(r"ISSUE-\d{4}")
MEMBER_LINE = re.compile(r"^\d+\. \[(ISSUE-\d{4})\]", re.MULTILINE)


@dataclass(frozen=True)
class Issue:
    issue_id: str
    status: str
    dependencies: tuple[str, ...]
    path: Path


def frontmatter(text: str) -> dict[str, str]:
    text = text.replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return {}
    closing = text.find("\n---\n", 4)
    if closing < 0:
        return {}
    values: dict[str, str] = {}
    for line in text[4:closing].splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip()
    return values


def load_issues(issue_directory: Path) -> dict[str, Issue]:
    issues: dict[str, Issue] = {}
    for path in sorted(issue_directory.glob("ISSUE-*.md")):
        values = frontmatter(path.read_text(encoding="utf-8"))
        issue_id = values.get("id", "")
        if not ISSUE_ID.fullmatch(issue_id):
            raise ValueError(f"invalid or missing Issue id in {path}")
        if issue_id in issues:
            raise ValueError(f"duplicate Issue id {issue_id}")
        dependencies = tuple(ISSUE_ID.findall(values.get("depends_on", "")))
        issues[issue_id] = Issue(issue_id, values.get("status", ""), dependencies, path)
    return issues


def load_bundles(bundle_directory: Path) -> dict[str, tuple[Path, tuple[str, ...]]]:
    bundles: dict[str, tuple[Path, tuple[str, ...]]] = {}
    for path in sorted(bundle_directory.glob("BUNDLE-*.md")):
        bundle_id = "-".join(path.stem.split("-")[:2])
        members = tuple(MEMBER_LINE.findall(path.read_text(encoding="utf-8")))
        bundles[bundle_id] = (path, members)
    return bundles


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


def audit(
    repository: Path,
    selected: str | None,
    explicit_root: Path | None = None,
) -> tuple[dict[str, object], bool]:
    document_root, resolution = resolve_document_root(repository, explicit_root)
    result: dict[str, object] = {"repository": str(repository), "errors": []}
    if document_root is None:
        result["errors"] = [resolution]
        return result, False

    result["document_root"] = str(document_root)
    result["document_root_reason"] = resolution
    issue_directory = document_root / "issues"
    master = issue_directory / "MASTER-IMPLEMENTATION.md"
    bundle_directory = issue_directory / "bundles"
    errors: list[str] = []
    if not master.is_file():
        result["errors"] = [f"missing {master}"]
        return result, False

    try:
        issues = load_issues(issue_directory)
        bundles = load_bundles(bundle_directory)
    except ValueError as error:
        return {
            "repository": str(repository),
            "document_root": str(document_root),
            "document_root_reason": resolution,
            "errors": [str(error)],
        }, False

    membership: dict[str, list[str]] = {issue_id: [] for issue_id in issues}
    for bundle_id, (_path, members) in bundles.items():
        if not members:
            errors.append(f"{bundle_id} has no Issue members")
        for issue_id in members:
            if issue_id not in issues:
                errors.append(f"{bundle_id} references missing {issue_id}")
            else:
                membership[issue_id].append(bundle_id)

    for issue_id, owners in membership.items():
        if len(owners) != 1:
            errors.append(f"{issue_id} belongs to {len(owners)} bundles: {owners}")
    for issue in issues.values():
        for dependency in issue.dependencies:
            if dependency not in issues:
                errors.append(f"{issue.issue_id} depends on missing {dependency}")

    result = {
        "repository": str(repository),
        "document_root": str(document_root),
        "document_root_reason": resolution,
        "issue_count": len(issues),
        "bundle_count": len(bundles),
        "errors": errors,
    }
    if selected:
        normalized = selected.upper()
        if not re.fullmatch(r"BUNDLE-\d{2}", normalized):
            errors.append(f"invalid bundle id {selected!r}; expected BUNDLE-00")
        elif normalized not in bundles:
            errors.append(f"bundle not found: {normalized}")
        else:
            path, members = bundles[normalized]
            member_results: list[dict[str, object]] = []
            for issue_id in members:
                issue = issues.get(issue_id)
                if issue is None:
                    continue
                unmet = [
                    dependency
                    for dependency in issue.dependencies
                    if issues[dependency].status != "done"
                ]
                member_results.append(
                    {
                        "id": issue_id,
                        "status": issue.status,
                        "ready": issue.status == "open" and not unmet,
                        "unmet_dependencies": unmet,
                    }
                )
            result["bundle"] = {
                "id": normalized,
                "path": str(path),
                "complete": bool(member_results)
                and all(member["status"] == "done" for member in member_results),
                "members": member_results,
                "next_ready": next(
                    (member["id"] for member in member_results if member["ready"]), None
                ),
                "active": next(
                    (
                        member["id"]
                        for member in member_results
                        if member["status"] == "in_progress"
                    ),
                    None,
                ),
            }
    return result, not errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True, help="repository root")
    parser.add_argument("--bundle", help="bundle id such as BUNDLE-02")
    parser.add_argument(
        "--doc-root",
        type=Path,
        help="optional document root; otherwise resolve documents before docs",
    )
    arguments = parser.parse_args()
    repository = arguments.repo.resolve()
    result, valid = audit(repository, arguments.bundle, arguments.doc_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if valid else 2


if __name__ == "__main__":
    sys.exit(main())

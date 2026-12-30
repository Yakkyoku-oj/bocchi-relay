#!/usr/bin/env python3
"""Plan or safely create a minimal local implementation-governance structure."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from bocchi_markdown import bundle_fields, identity_problem


ISSUE_ID = re.compile(r"ISSUE-\d{4,}")
RULES_VERSION = "1"


@dataclass(frozen=True)
class IssueInfo:
    issue_id: str
    status: str
    dependencies: tuple[str, ...]
    path: Path


def resolve_document_root(project_root: Path) -> tuple[Path | None, str, list[str]]:
    """Choose one root and report malformed root candidates as conflicts."""
    standard = project_root / "documents"
    legacy = project_root / "docs"
    conflicts: list[str] = []

    if standard.exists():
        if not standard.is_dir():
            conflicts.append(f"standard document root is not a directory: {standard}")
            return None, "documents is present but unusable", conflicts
        return standard, "documents selected as the standard root", conflicts

    if legacy.exists():
        if not legacy.is_dir():
            conflicts.append(f"legacy document root is not a directory: {legacy}")
            return None, "docs is present but unusable", conflicts
        return legacy, "docs selected as the legacy compatibility root", conflicts

    return standard, "neither root exists; documents will be created", conflicts


def read_issue(path: Path, conflicts: list[str] | None = None) -> IssueInfo | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    closing = text.find("\n---", 3)
    if closing < 0:
        return None
    metadata = text[3:closing]
    issue_match = re.search(r"^id:\s*(ISSUE-\d{4,})\s*$", metadata, re.MULTILINE)
    if not issue_match:
        return None
    problem = identity_problem(path, text, issue_match[1])
    if problem and conflicts is not None:
        conflicts.append(problem)
    status_match = re.search(r"^status:\s*([^\s]+)", metadata, re.MULTILINE)
    depends_match = re.search(
        r"^depends_on:\s*(.*?)(?=^[A-Za-z_][A-Za-z0-9_-]*:|\Z)",
        metadata,
        re.MULTILINE | re.DOTALL,
    )
    dependencies = tuple(ISSUE_ID.findall(depends_match.group(1))) if depends_match else ()
    return IssueInfo(
        issue_id=issue_match.group(1),
        status=status_match.group(1) if status_match else "",
        dependencies=dependencies,
        path=path,
    )


def load_issues(issue_directory: Path, conflicts: list[str]) -> list[IssueInfo]:
    issues: list[IssueInfo] = []
    for path in sorted(issue_directory.glob("ISSUE-*.md")):
        try:
            issue = read_issue(path, conflicts)
        except (OSError, UnicodeError) as error:
            conflicts.append(f"cannot read existing Issue {path}: {error}")
            continue
        if issue is None:
            conflicts.append(f"cannot parse existing Issue without changing it: {path}")
            continue
        issues.append(issue)
    return issues


def check_membership(issues: list[IssueInfo], bundles: list[Path], conflicts: list[str]) -> None:
    """Never infer grouping or report success with unassigned existing Issues."""
    owners: dict[str, list[str]] = {}
    for issue in issues:
        if issue.issue_id in owners:
            conflicts.append(f"duplicate Issue id: {issue.issue_id}")
        owners[issue.issue_id] = []
    seen = set()
    for path in bundles:
        bundle_id = "-".join(path.stem.split("-")[:2])
        if not re.fullmatch(r"BUNDLE-\d{2,}", bundle_id) or bundle_id in seen:
            conflicts.append(f"invalid or duplicate Bundle id: {path.name}")
        seen.add(bundle_id)
        try:
            members, _ = bundle_fields(path.read_text(encoding="utf-8"), path, conflicts)
        except (OSError, UnicodeError) as error:
            conflicts.append(f"cannot read existing Bundle {path}: {error}")
            continue
        if not members:
            conflicts.append(f"{bundle_id} has no Issue members")
        for member in members:
            if member not in owners:
                conflicts.append(f"{bundle_id} references missing {member}")
            else:
                owners[member].append(bundle_id)
    for identifier, assignments in owners.items():
        if len(assignments) != 1:
            conflicts.append(f"{identifier}: assign exactly one Bundle before applying (found {assignments})")


def project_name(value: str | None, project_root: Path) -> str:
    name = (value or project_root.name or "Project").replace("\r", " ").replace("\n", " ").strip()
    return name or "Project"


def readme_content() -> str:
    return """# ローカル Issue 管理

このディレクトリは、GitHub Issues を使用しない実装タスクを Markdown で管理する。

## ステータス

- `open`: 未着手
- `in_progress`: 実装中
- `blocked`: 前提条件または意思決定待ち
- `done`: 完了
- `wont_do`: 実施しない

`blocked` には frontmatter の `blocked_reason` で理由を付ける（`user_acceptance`: 利用者の実機・実サイト確認待ち、`external`: 外部要因、`decision`: 判断待ち、`dependency`: 前提作業待ち）。

Issue の要件・依存関係・Done Criteria を正本とし、Bundle は実装順序と引き継ぎを定義する。件数と一覧は Master の生成領域にあり、手で書かない。過去の記録は `history/YYYY-MM.md` に追記する。
"""


def template_content() -> str:
    return """---
id: ISSUE-0001
status: open
priority: B
area: operations
depends_on: []
source:
  - <source-document>
created_at: YYYY-MM-DD
updated_at: YYYY-MM-DD
---

# タイトル

## Background

## Scope

## Tasks

- [ ] 実装タスク

## Done Criteria

- [ ] 完了条件

## Notes
"""


DEFAULT_NEXT_STEP = "最新の監査で進行中の作業と確認待ちを確認し、実行依頼に沿って再開先を選ぶ。取り込み時は記録・承認範囲・送信先の履歴を照合する。"


def master_content(
    name: str,
    root_name: str,
    current: str | None,
    current_bundle: str = "未選択",
    next_step: str = DEFAULT_NEXT_STEP,
) -> str:
    current_label = current or "未登録（Issue 作成後に Bundle を作成する）"
    return f"""# {name} マスター実装指示書

この文書は現在位置・共通規則・状況（自動生成）だけを置き、1万字以内に保つ。過去の経緯は `{root_name}/issues/history/YYYY-MM.md` に追記する。

## 現在位置

- Current Bundle: `{current_bundle}`
- Current Issue: `{current_label}`
- 次の作業: {next_step}

## ドキュメントルート

- 採用ルート: `{root_name}`
- Issue 管理: `{root_name}/issues/`（Bundle は `bundles/`、履歴は `history/`、設定は `governance.json`）
- Changelog: `{root_name}/changelogs/`

`documents/` が存在する場合は標準ルートとして優先し、ない場合だけ `docs/` を互換ルートとして使用する。両方を混在させず、既存文書を自動移行しない。

## 共通規則

1. `ISSUE-*.md` を要件、依存関係、status、Done Criteria の正本とする。
2. Bundle は Issue の実装順序、Entry Conditions、Exit Conditions、handoff を定義する。
3. 着手時は対象 Issue だけを `in_progress` にし、検証結果を Notes に要点と証拠パスで追記する。
4. Issue 本文・Notes・`issues/history/` は追記のみとする。Master の「現在位置」と生成領域は置き換えて更新し、経緯を Master に書かない。
5. 引き渡し候補の Bundle は検証と必要な独立照合を経て引き渡し時に commit する。既定ブランチへの push と取り込みは、利用者の「取り込んでOK」の後だけ行う。取り込み許可と受入結果は別に記録する。
6. 実装と自動回帰が終わり、利用者の実機・実サイト確認だけが残る Issue は `status: blocked`・`blocked_reason: user_acceptance` とし、Notes に確認手順と期待結果を書く。
7. 件数と一覧は手で書かず、監査スクリプトの `--update-master` で生成する。

## 状況（自動生成）

<!-- bocchi:generated:start -->
<!-- bocchi:generated:end -->

## 実行

Bundle の監査、実装、検証、Issue Notes の更新、commit は `execute-implementation-bundle` が行う。
"""


def governance_content(default_branch: str, regression: list[str] | None = None, *, fresh: bool = False) -> str:
    data = {
        "rules_version": RULES_VERSION,
        "default_branch": default_branch,
        "regression": regression or [],
        "blocked_review_days": 14,
        "master_char_limit": 10000,
    }
    if fresh:
        data.update(require_depends_on_from_issue=1, require_risk_from_bundle=1)
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def detect_default_branch(project_root: Path) -> str:
    for args in (["symbolic-ref", "--short", "refs/remotes/origin/HEAD"], ["symbolic-ref", "--short", "HEAD"]):
        try:
            output = subprocess.run(
                ["git", "-C", str(project_root), *args], capture_output=True, text=True, check=True
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            continue
        if output:
            return output.split("/", 1)[1] if output.startswith("origin/") else output
    return "main"


def initial_bundle_content(issue: IssueInfo) -> str:
    return f"""# BUNDLE-01 初期実装

Risk: なし

## 目的

初期化時点で登録済みの Issue を、実装ガバナンスに従って開始できる状態にする。

## Issues

1. [{issue.issue_id}](../{issue.path.name}) 初期実装対象

## Entry Conditions

- `MASTER-IMPLEMENTATION.md` が存在する。
- `{issue.issue_id}` の依存 Issue がある場合、それらが `done` である。

## Exit Conditions

- `{issue.issue_id}` の Tasks と Done Criteria が証拠付きで満たされている。
- 検証結果と残存リスクが Issue Notes に記録されている。

## Handoff

完了後は Master の Current Issue と次の Bundle 選択を更新する。
"""


def add_directory_plan(path: Path, plan: list[dict[str, str]], conflicts: list[str]) -> None:
    if path.exists() and not path.is_dir():
        conflicts.append(f"required directory is not a directory: {path}")
        plan.append({"path": str(path), "action": "conflict"})
    elif path.exists():
        plan.append({"path": str(path), "action": "preserve"})
    else:
        plan.append({"path": str(path), "action": "create"})


def add_file_plan(
    path: Path,
    content: str,
    plan: list[dict[str, str]],
    conflicts: list[str],
) -> None:
    if not path.exists():
        plan.append({"path": str(path), "action": "create"})
        return
    if not path.is_file():
        conflicts.append(f"required file is not a regular file: {path}")
        plan.append({"path": str(path), "action": "conflict"})
        return
    try:
        existing = path.read_text(encoding="utf-8")
    except OSError as error:
        conflicts.append(f"cannot read existing file: {path}: {error}")
        plan.append({"path": str(path), "action": "conflict"})
        return
    if existing == content:
        plan.append({"path": str(path), "action": "preserve"})
    else:
        conflicts.append(f"existing file differs; refusing to overwrite: {path}")
        plan.append({"path": str(path), "action": "conflict"})


def build_plan(
    project_root: Path,
    selected_root: Path,
    root_reason: str,
    name: str,
    current_issue: str | None,
    default_branch: str = "main",
) -> tuple[dict[str, object], dict[Path, str], list[str]]:
    conflicts: list[str] = []
    warnings: list[str] = []
    plan: list[dict[str, str]] = []
    files: dict[Path, str] = {}

    if selected_root.exists() and not selected_root.is_dir():
        conflicts.append(f"selected document root is not a directory: {selected_root}")
    elif not selected_root.exists():
        plan.append({"path": str(selected_root), "action": "create"})
    else:
        plan.append({"path": str(selected_root), "action": "preserve"})

    issue_directory = selected_root / "issues"
    bundle_directory = issue_directory / "bundles"
    add_directory_plan(issue_directory, plan, conflicts)
    add_directory_plan(bundle_directory, plan, conflicts)

    issues = load_issues(issue_directory, conflicts) if issue_directory.is_dir() else []
    issue_by_id = {issue.issue_id: issue for issue in issues}
    if current_issue is not None:
        if not ISSUE_ID.fullmatch(current_issue):
            conflicts.append(f"invalid current Issue id: {current_issue}")
        elif current_issue not in issue_by_id:
            conflicts.append(f"current Issue does not exist: {current_issue}")
    else:
        current_issue = next(
            (issue.issue_id for issue in issues if issue.status == "in_progress"),
            next((issue.issue_id for issue in issues if issue.status == "open"), None),
        )

    existing_bundles = sorted(bundle_directory.glob("BUNDLE-*.md")) if bundle_directory.is_dir() else []
    fresh = not issues and not existing_bundles
    generated = {
        issue_directory / "README.md": readme_content(),
        issue_directory / "TEMPLATE.md": template_content(),
        issue_directory / "MASTER-IMPLEMENTATION.md": master_content(name, selected_root.name, current_issue),
        issue_directory / "governance.json": governance_content(default_branch, fresh=fresh),
    }
    for path, content in generated.items():
        files[path] = content
        add_file_plan(path, content, plan, conflicts)

    if existing_bundles or len(issues) > 1:
        check_membership(issues, existing_bundles, conflicts)
    if existing_bundles:
        warnings.append(f"existing Bundle detected; no initial Bundle created: {existing_bundles[0]}")
        initial_bundle = "preserved-existing"
    elif len(issues) > 1:
        initial_bundle = "blocked-by-unassigned-issues"
    elif issues:
        selected_issue = issue_by_id.get(current_issue or "") or issues[0]
        initial_path = bundle_directory / "BUNDLE-01-initialization.md"
        initial_content = initial_bundle_content(selected_issue)
        files[initial_path] = initial_content
        add_file_plan(initial_path, initial_content, plan, conflicts)
        initial_bundle = str(initial_path)
        warnings.append("confirm dependencies and Risk before accepting the initial Bundle")
    else:
        warnings.append("no valid Issue exists; initial Bundle creation deferred")
        initial_bundle = "deferred-until-issue-exists"

    report: dict[str, object] = {
        "project_root": str(project_root),
        "document_root": str(selected_root),
        "document_root_reason": root_reason,
        "project_name": name,
        "current_issue": current_issue,
        "initial_bundle": initial_bundle,
        "plan": plan,
        "created": [],
        "conflicts": conflicts,
        "warnings": warnings,
    }
    return report, files, conflicts


def apply_files(files: dict[Path, str], plan: list[dict[str, str]]) -> list[str]:
    created: list[str] = []
    for item in plan:
        if item["action"] != "create":
            continue
        path = Path(item["path"])
        if path.suffix:
            content = files[path]
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="") as handle:
                handle.write(content)
        else:
            path.mkdir(parents=True, exist_ok=True)
        created.append(str(path))
    return created


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True, help="project or repository root")
    parser.add_argument("--project-name", help="name written to a new Master")
    parser.add_argument("--current-issue", help="existing Issue id such as ISSUE-0001")
    parser.add_argument("--default-branch", help="default branch recorded in governance.json (default: detected, else main)")
    parser.add_argument("--apply", action="store_true", help="create missing paths after a conflict-free plan")
    parser.add_argument("--dry-run", action="store_true", help="show the plan without writing; this is the default")
    arguments = parser.parse_args()
    if arguments.apply and arguments.dry_run:
        parser.error("--apply and --dry-run cannot be used together")

    project_root = arguments.project_root.resolve()
    if not project_root.is_dir():
        print(json.dumps({"errors": [f"project root is not a directory: {project_root}"]}, ensure_ascii=False, indent=2))
        return 2

    selected_root, reason, root_conflicts = resolve_document_root(project_root)
    if selected_root is None:
        print(json.dumps({"project_root": str(project_root), "conflicts": root_conflicts}, ensure_ascii=False, indent=2))
        return 2

    report, files, conflicts = build_plan(
        project_root,
        selected_root,
        reason,
        project_name(arguments.project_name, project_root),
        arguments.current_issue,
        arguments.default_branch or detect_default_branch(project_root),
    )
    conflicts.extend(root_conflicts)
    report["conflicts"] = conflicts

    if conflicts:
        report["status"] = "blocked-by-conflict"
    elif arguments.apply:
        try:
            report["created"] = apply_files(files, report["plan"])
        except (OSError, KeyError) as error:
            report["status"] = "blocked-during-apply"
            report["conflicts"] = [f"write stopped without overwriting existing files: {error}"]
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 2
        report["status"] = "applied"
    else:
        report["status"] = "dry-run"

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if conflicts else 0


if __name__ == "__main__":
    sys.exit(main())

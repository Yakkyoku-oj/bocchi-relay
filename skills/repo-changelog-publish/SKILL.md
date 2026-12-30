---
name: repo-changelog-publish
description: "Record eligible non-Bundle documents or fixes in the dated changelog. Commit scoped changes and publish only as authorized. Excludes Bundle handoffs and read-only requests."
---

# Repo Changelog Publish

Apply the [identity policy](references/git-workflow.md#メールアドレスの保護) before and after commits and before pushing. Respect a confirmed repository-specific email choice and optional signing. This skill never force-pushes. A separate, explicitly requested migration belongs to git-privacy-signing. Never invoke it as a retry or infer permission from integration approval.

Use this skill only for eligible changes outside a Bundle. Audits, candidate discussions, document drafting and reviews do not trigger logging or Git writes. Route issuance to `document-issue-manager`. In v1, `execute-implementation-bundle` owns Bundle verification, history, changelog, scoped commit, integration and re-audit. Never repeat a Bundle commit or push it through this skill, even after integration approval.

## Mandatory repository preflight

Do not inspect files, modify the changelog, commit, or push until Git repository validation succeeds.

1. Resolve the exact repository root before any repository work. Verify it with `git -C <candidate-root> rev-parse --show-toplevel`.
2. Run `git -C <repository-root> status --short --branch` as a hard gate. If it fails for any reason, including a dubious-ownership or `safe.directory` error, stop the workflow immediately. Do not continue merely because files are readable or editable.
3. On trust or ownership failure, read [Git trust recovery](references/git-trust.md); report the exact repository path and execution identity. Never use wildcard trust or proceed until preflight succeeds.
4. Verify the expected branch, both diffs, index entries and untracked paths. For retries, check prior dated entries, commit contents and actual remote state, including after authentication or transport failures. Reuse completed steps. Do not duplicate a log entry, commit or push.

Before locating a changelog, resolve one document root for the repository:

1. Use `<repository-root>/documents` when it exists.
2. Otherwise use `<repository-root>/docs` as the legacy compatibility root.
3. If both exist, use only `documents` and report that it was selected as the standard root.
4. If neither exists, stop with an actionable error naming `<repository-root>/documents/changelogs/` and explain that the governance initializer or an explicit project setup is required.

Do not mix the two roots, and never move, delete, copy, or overwrite files under the unselected root. Use `<doc-root>` below and include the selected path in the changelog report.

Check `<doc-root>/issues/governance.json` after preflight. If absent, preserve pre-v1 behavior with no automatic commit or push. Honor only explicitly requested Git operations. Stop for malformed or unsupported configuration. Follow the [Git workflow](references/git-workflow.md) and the requested scope. Recording alone ends after the dated entry. Commit only for an authorized commit or publication request. Push only for an explicit publication request.

## Classify the requested change

Use the [decision table](references/out-of-loop.md). List the requested paths, read the actual changes, and check extensions, content, links and consumers. Include the full contents of new untracked files. Check moved or removed link targets. Separate mixed work and stop any part whose ownership or effect cannot be verified.

- **文書のみ** covers standalone proposals, research reports, plans, indexes and links. Future specifications and acceptance examples qualify only as clear proposals. Leave Issues, Bundles and Master untouched. No Issue ID is required.
- **ループ外** covers a verified defect within an existing Issue's acceptance criteria without changing contracts, schema or screen structure. Confirm the Issue ID, reproduce the defect and verify the fix.
- Return active instructions (including operational Markdown), current contracts and acceptance changes, configuration, implementation, Issue status or Bundle artifacts to their own workflows. Never combine them into a document publication.

## Record only when requested

1. Confirm the authorized documents or fix and the requested recording, commit or publication scope. Stop here for creation or review alone.
2. Locate the repo changelog area:
   - Prefer an existing `<doc-root>/changelogs/` directory when present.
   - If `<doc-root>/CHANGELOG.md` exists but `<doc-root>/changelogs/` does not, create `<doc-root>/changelogs/` and leave `<doc-root>/CHANGELOG.md` unchanged.
3. Create or update the date-specific changelog file for the work date, using ISO format: `YYYY-MM-DD.md`.
   - Use the current date from the active environment unless the user specifies a different work date.
   - Preserve existing entries. For documents append the purpose and relative links under `## 文書のみ`. For a fix include the change and related Issue IDs under `## ループ外`.
   - If creating a new file, use a clear Japanese title such as `# 変更履歴 YYYY-MM-DD`.
4. Write the date-based changelog content in Japanese by default.
   - Use concise Japanese headings and bullets grouped by user-visible outcome.
   - Keep technical identifiers, file names, database columns, task names, issue IDs, and UI labels in their original spelling when that is clearer.
   - Explain what changed and why it matters in Japanese.
5. Do not modify legacy monolithic changelogs such as `<doc-root>/CHANGELOG.md` unless the user explicitly asks for that exact file to be edited.
6. Stop after the entry for a record-only request. For both **文書のみ** and **ループ外**, [generate the local dashboard](#local-dashboard) after preflight, scope confirmation and the dated entry, before an authorized commit. Then follow the [commit checks](references/git-workflow.md#commit-前の検査). Use `scripts/check_git_scope.py --path` for each target before staging. Review every hunk including the dated entry. Stop on overlapping staged files, inseparable edits or changed ownership. Preserve other staged and unstaged work.
7. Stage the individual files, check the exact staged and remaining differences, then use a path-limited commit. For documents use a `docs:` subject. For fixes include the same related Issue IDs as in the entry, for example `fix(ISSUE-0101): ...`. Verify the parent diff and unchanged pre-existing index entries.
8. For explicit publication only, apply the [separate push checks](references/git-workflow.md#push-前の検査). Verify the actual destination URL, branch and live tip. Compare every outgoing commit to the authorized scope and use `scripts/check_git_scope.py --remote-tip` with the independently approved IDs. Stop on unrelated commits, unapproved Bundles or unknown scope. Send only the checked revision and verify delivery.

## Local dashboard

Do not generate for read-only requests, creation alone, or a retry of an already completed commit. Use the trusted directory containing this SKILL.md, including after installation. The synchronized generator embeds its HTML template, read-only audit and requirements review. It also runs as a single file. When running the development source directly, keep `scripts/dashboard.html` beside it and the audit and issue skills in their original sibling directories. Never search the target project for missing scripts.

1. Check the ownership, worktree and index of `<doc-root>/dashboard/index.html` even when tracked. Do not overwrite staged, unrelated or unexplained changes. If the output is unavailable, apply the failure rule below.
2. Run `python -I -B "<skill-dir>/scripts/generate_dashboard.py" --repo "<repository-root>"`. Check exit status, output path, counts and warnings. Report missing audit data as unverified. Do not edit the ledger or run a writing audit to fill gaps. Keep generated dashboards out of candidate extraction.
3. Keep HTML local by default, even when tracked. Only include it when the user explicitly requests publication of that file and this run succeeded. Inspect the full generated content, diff, project identifiers, links, confirmation text and warnings before adding its exact path to the authorized scope. Do not stage the dashboard directory.
4. On failure, report the cause and exclude any old HTML from this delivery. If HTML is required, stop before staging, commit or push. Otherwise continue only with the independently authorized files. Never reuse an earlier dashboard as evidence of success.

## Guardrails

- Exclude unrelated untracked files by default.
- Preserve existing changelog history; do not migrate, rewrite, split, trim, or delete old changelog content unless the user explicitly requests migration work.
- If push or commit requires credentials, surface the failure clearly.
- If the user also asks to create or update a skill, complete the repository work first, then update the skill and validate it separately.
- When the request mentions `<doc-root>/CHANGELOG.md`, treat it as legacy unless the user explicitly says to edit that file; otherwise use `<doc-root>/changelogs/YYYY-MM-DD.md`.

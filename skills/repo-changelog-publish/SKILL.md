---
name: repo-changelog-publish
description: "Record requested repository work in a date-based changelog, commit scoped changes, and push the current branch when publication is requested. Excludes read-only summaries."
---

# Repo Changelog Publish

Use this skill for changes outside a Bundle and for explicit publication requests. In v1 projects (`<doc-root>/issues/governance.json` exists), a Bundle's changelog section and commit are made by `execute-implementation-bundle`; do not commit a Bundle's work from here.

## Out-of-loop changes (v1)

A change that belongs to no Bundle may be recorded with a changelog entry only when it fixes a defect within an existing Issue's acceptance scope and changes no contract, schema, or screen structure. Put it under a 「ループ外」 heading in the dated changelog, name the related Issue IDs, and include an Issue ID in the commit message (for example `fix(ISSUE-0101): ...`). Anything else needs an Issue and a Bundle: report that instead of committing. Never mix an out-of-loop change into a Bundle that is in progress.

## Mandatory repository preflight

Do not inspect files, modify the changelog, commit, or push until Git repository validation succeeds.

1. Resolve the exact repository root before any repository work. Verify it with `git -C <candidate-root> rev-parse --show-toplevel`.
2. Run `git -C <repository-root> status --short --branch` as a hard gate. If it fails for any reason, including a dubious-ownership or `safe.directory` error, stop the workflow immediately. Do not continue merely because files are readable or editable.
3. On trust or ownership failure, read [Git trust recovery](references/git-trust.md); report the exact repository path and execution identity. Never use wildcard trust or proceed until preflight succeeds.

Before locating a changelog, resolve one document root for the repository:

1. Use `<repository-root>/documents` when it exists.
2. Otherwise use `<repository-root>/docs` as the legacy compatibility root.
3. If both exist, use only `documents` and report that it was selected as the standard root.
4. If neither exists, stop with an actionable error naming `<repository-root>/documents/changelogs/` and explain that the governance initializer or an explicit project setup is required.

Do not mix the two roots, and never move, delete, copy, or overwrite files under the unselected root. Use `<doc-root>` below and include the selected path in the changelog report.

After the mandatory repository preflight passes, follow this sequence.

1. Inspect `git status --short` and identify only the files relevant to the requested work.
2. Locate the repo changelog area:
   - Prefer an existing `<doc-root>/changelogs/` directory when present.
   - If `<doc-root>/CHANGELOG.md` exists but `<doc-root>/changelogs/` does not, create `<doc-root>/changelogs/` and leave `<doc-root>/CHANGELOG.md` unchanged.
3. Create or update the date-specific changelog file for the work date, using ISO format: `YYYY-MM-DD.md`.
   - Use the current date from the active environment unless the user specifies a different work date.
   - If the date file already exists, append a concise entry under an appropriate heading rather than creating a duplicate file.
   - If creating a new file, use a clear Japanese title such as `# 変更履歴 YYYY-MM-DD`.
4. Write the date-based changelog content in Japanese by default.
   - Use concise Japanese headings and bullets grouped by user-visible outcome.
   - Keep technical identifiers, file names, database columns, task names, issue IDs, and UI labels in their original spelling when that is clearer.
   - Explain what changed and why it matters in Japanese.
5. Do not modify legacy monolithic changelogs such as `<doc-root>/CHANGELOG.md` unless the user explicitly asks for that exact file to be edited.
6. Do not stage unrelated changes unless the user explicitly asks for them.
7. Before committing, review the diff for the files being staged.
8. Create a non-amended commit with a concrete message that reflects the shipped change.
9. Push the current branch to `origin`.

Guardrails:

- Exclude unrelated untracked files by default.
- Preserve existing changelog history; do not migrate, rewrite, split, trim, or delete old changelog content unless the user explicitly requests migration work.
- If push or commit requires credentials, surface the failure clearly.
- If the user also asks to create or update a skill, complete the repository work first, then update the skill and validate it separately.
- When the request mentions `<doc-root>/CHANGELOG.md`, treat it as legacy unless the user explicitly says to edit that file; otherwise use `<doc-root>/changelogs/YYYY-MM-DD.md`.

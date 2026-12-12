---
name: document-issue-manager
description: "Create, split, merge, or update document-derived local Markdown Issues when requested in repositories using a local backlog. Excludes bundle execution and GitHub Issue management."
---

# Document Issue Manager

Use this skill to turn project documents into a local implementation backlog under `<doc-root>/issues/`.

## Document Root Resolution

Resolve the document root once before scanning or writing:

1. Select `<repository-root>/documents` when that directory exists.
2. If it does not exist and `<repository-root>/docs` exists, select `docs` as the legacy compatibility root.
3. If both exist, select only `documents` and report that it won because it is the standard root.
4. If neither exists, stop with an actionable message to run `implementation-governance-init`; do not create a second root as part of issue discovery.

Use only the selected root for `planning/`, `issues/`, and `changelogs/`. Never move, delete, copy, or overwrite files under the unselected root. Report the selected absolute path when the skill creates or updates an Issue.

## Core Workflow

1. Inspect the selected `<doc-root>/` structure and find the planning/source documents relevant to the request.
2. Prefer these sources first when present:
   - `<doc-root>/planning/future_implementation_tasks_*.md`
   - `<doc-root>/planning/integrated_project_documents_*.md`
   - category documents in the top-level folders of `<doc-root>/` (for example `<doc-root>/operations/` or `<doc-root>/articles/`), excluding `issues/` and `changelogs/`
3. Keep `<doc-root>/changelogs/` out of task discovery unless the user explicitly asks to mine changelogs.
4. Create or update `<doc-root>/issues/README.md` and `<doc-root>/issues/TEMPLATE.md` if missing.
5. Extract implementation-sized tasks, not broad research themes. A good issue has one owner, one area, clear source links, and concrete done criteria.
6. When the source contains many candidates, create a candidate review file first under `<doc-root>/issues/_candidates/` rather than issuing everything automatically.
7. When the user approves or scope is clearly limited, create `ISSUE-0001.md`, `ISSUE-0002.md`, etc. using the next available numeric id.
8. Preserve existing issue files; do not renumber them.
9. Update status in-place when requested instead of deleting issue files.
10. Keep each Issue small and link to the planning section that defines it instead of copying the plan into the Issue.
11. When creating a Bundle, write its `Risk:` line (`data-migration`, `storage`, `recovery`, `permission`, or `なし`) and list members as `N. [ISSUE-NNNN](../ISSUE-NNNN.md)`. Bundle IDs have two or more digits.
12. Issue only on the default branch, one agent at a time, so numbers never collide.
13. In v1 projects (`<doc-root>/issues/governance.json` exists), finish by running `execute-implementation-bundle`'s audit with `--update-master`; do not hand-edit counts or lists in the Master or README.

## Issue Format

Before creating or restructuring an Issue, read the repository README/template and [issue format](references/issue-format.md). Preserve existing repository conventions.

For every new Issue, check the actual prerequisites and record `depends_on` even if an older template omits it. Use `[]` only after confirming there are none. Check the entire Bundle for risk categories before writing `Risk: なし`. List every confirmed category, separated by commas. Confirm each issued Issue has exactly one Bundle before treating the audit as complete. Never backfill these fields in older records automatically.

## Candidate Extraction

Use `scripts/document_issue_manager.py` as a helper when useful. Run it with any available Python 3.10+ runtime (`<python>` below). Pass the resolved root explicitly:

```sh
<python> <skill-dir>/scripts/document_issue_manager.py scan --documents <doc-root> --issues <doc-root>/issues
```

The script creates `<doc-root>/issues/_candidates/candidates-YYYY-MM-DD.md` with task-like headings and bullets. Review the candidates before issuing them.

## Guardrails

- Do not edit legacy changelogs while creating issues.
- Do not treat every heading as an issue. Prefer tasks with explicit defects, implementation work, or done criteria.
- Do not create duplicate issues for the same task. Search existing `<doc-root>/issues/ISSUE-*.md` first.
- Keep issue text concise. Link back to source documents instead of copying long sections.
- If a task is too broad, split it into implementation-sized issues and keep the source theme as context.
- If the user asks to commit or publish after creating issues, review the diff and stage only the intended issue/document files.

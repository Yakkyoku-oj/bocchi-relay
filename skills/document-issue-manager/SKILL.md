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
4. For authorized Issue creation, create missing `<doc-root>/issues/README.md` and `<doc-root>/issues/TEMPLATE.md` as needed. Keep discovery read-only unless a review file was requested.
5. Extract implementation-sized tasks, not broad research themes. A good issue has one owner, one area, clear source links, and concrete done criteria.
6. Review candidate evidence before issuing work. For mixed scopes, bulk issuance, splits or merges, apply the [boundary review](references/boundary-review.md) before assigning IDs. For a large authorized backlog, save the decisions under `<doc-root>/issues/_candidates/` first.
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

Use `scripts/document_issue_manager.py` with Python 3.10+ from the project root. For inspection, start with a read-only scan of the requested scope. Do not create templates, Issues or review files for an inspection request.

```sh
python -B <skill-dir>/scripts/document_issue_manager.py scan --documents <doc-root> --target planning --read-only
```

The default root is `documents`, falling back to `docs` only if absent. Repeat `--target` for individual files or directories. Use paths relative to that root, paths prefixed by its name, or absolute paths inside it. Omit targets only for an intended whole-root scan. The scanner reads UTF-8 Markdown and text, skips issues, changelogs, dashboard, candidate output and internal directories, and refuses linked paths including junctions.

`--read-only` (also `--json`) returns the root, targets, files, candidates, errors and completeness as JSON without creating directories. A failed or partial scan exits 2. Report the failing path and reason and resolve it before using the results. Never widen the scan to work around a failure.

When a review file is requested, omit `--read-only`. The existing `scan --documents <doc-root> --issues <doc-root>/issues --date YYYY-MM-DD` command remains available. The default destination is `<doc-root>/issues/_candidates/`; an explicit Issue directory must stay under the chosen root.

### Review before issuing

- Check each candidate against the source. Heading names and line numbers, parent steps, table headers, column values, acceptance text and original line range accompany the full text. Only the display title may be shortened. The scanner handles ordinary Markdown headings, lists, paragraphs and pipe tables (escape literal pipes with `\|`). Inspect unfamiliar Markdown and examples manually. A match is not approval.
- Each write creates a new `candidates-YYYY-MM-DD.md` snapshot. Later runs use `-2`, `-3`, etc. Existing reviews stay intact. The script never creates Issues or writes the optional decision ledger. Keep any legacy review notes. Bring them into the ledger only after comparing them with their original evidence.
- For decisions that should survive rescans, follow the [review format](references/issue-format.md#optional-requirement-reviews). After review, reserve an unused stable ID. Copy the candidate's `source` and `fingerprint` exactly. Record the decision, reason, and any split or merge. After authorized issuance, link the actual Issue IDs in a new revision and verify against the Issue files and audit.
- Inspect both `candidates` and `requirements`, including old references with no current match. Resolve `recheck` items before reusing decisions. When `state` is `partial`, report the recorded decision and the unverified references separately. Check the remaining sources only within the authorized scope. An `undecided` candidate may already have a legacy Issue. Search before issuing.

## Guardrails

- Do not edit legacy changelogs while creating issues.
- Do not treat every heading as an issue. Prefer tasks with explicit defects, implementation work, or done criteria.
- Do not create duplicate issues for the same task. Search existing `<doc-root>/issues/ISSUE-*.md` first.
- Keep issue text concise. Link back to source documents instead of copying long sections.
- If a task is too broad, split it into implementation-sized issues and keep the source theme as context.
- Check a failure that would pass the proposed criteria against the original request. Preserve exceptions, prohibitions and release conditions. Never use the previous item's length or a count quota to choose the next boundary.
- If the user asks to commit or publish after creating issues, review the diff and stage only the intended issue/document files.

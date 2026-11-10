---
name: implementation-governance-init
description: "Initialize missing local Issue, Bundle, and Master governance when requested. Preserve existing files and stop on conflicts; hand off implementation to execute-implementation-bundle."
---

# Implementation Governance Init

Initialize the minimum local implementation-governance structure for a project. This skill only prepares governance documents; it does not implement Issues or execute a Bundle.

## Root resolution

Resolve exactly one document root before planning any write:

1. Select `<project-root>/documents` when it exists.
2. If it does not exist and `<project-root>/docs` exists, select `docs` as the legacy compatibility root.
3. If both exist, select only `documents` and report that it is preferred as the standard root.
4. If neither exists, select `documents` and plan its creation.

Do not mix the two trees. Never move, delete, copy, or overwrite an existing file under either root. A non-directory `documents` or `docs` entry is a conflict and stops initialization.

## Inputs and outputs

Use the bundled helper with the repository or project root. The helper defaults to a dry run; `--apply` is required to create anything.

```sh
<python> <skill-dir>/scripts/initialize_governance.py --project-root <project-root> --project-name "Project name"
<python> <skill-dir>/scripts/initialize_governance.py --project-root <project-root> --project-name "Project name" --apply
```

Optional `--current-issue ISSUE-0001` identifies the Issue to show as current in a newly generated Master. If omitted, the helper derives the first `in_progress` or `open` Issue. Existing Issue files are inspected but never rewritten.

The JSON report includes the selected root and reason, planned/created paths, existing compatible files, conflicts, warnings, and whether an initial Bundle was created or deferred.

## Initialization contract

The helper may create only missing paths below the selected root:

- `issues/README.md`
- `issues/TEMPLATE.md`
- `issues/MASTER-IMPLEMENTATION.md` (rules v1 layout: current position, common rules, generated region)
- `issues/governance.json` (rules version, default branch, regression commands, thresholds)
- `issues/bundles/` and an initial Bundle only when at least one valid Issue exists and no Bundle file exists

Existing README, template, Master, Issue, or Bundle files are compared with the proposed content. Identical files are reported as preserved; differing files are reported as conflicts and block `--apply`. The helper never silently merges or overwrites documents.

If no Issue exists, the helper creates the Master and shared templates but defers the initial Bundle until an Issue is created. This keeps the output compatible with Bundle membership audits, which require every Bundle member to be a real Issue.

## Verification and handoff

After a dry-run, review the report and stop on any conflict. Run with `--apply` only when the plan is limited to expected missing paths. Then:

1. Fill `regression` in `governance.json` with the project's full regression commands (for example its test, typecheck and build commands). Ask the user only when the repository gives no clue.
2. Run the Bundle audit from `execute-implementation-bundle` with `--update-master` to fill the Master generated region.

Optional `--default-branch` sets the branch recorded in `governance.json`; otherwise the helper detects it from Git and falls back to `main`. Projects that already have governance documents are migrated by the migration tooling, not by this initializer. Use that skill to select and execute the next ready Bundle; do not implement the generated or existing Issues from this initializer.

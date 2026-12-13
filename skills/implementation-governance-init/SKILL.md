---
name: implementation-governance-init
description: "Initialize missing local Issue, Bundle, and Master governance, or migrate an existing pre-v1 project to rules v1, when requested. Preserve existing records and stop on conflicts; hand off implementation to execute-implementation-bundle."
---

# Implementation Governance Init

Offer repository-local email protection (recommended, optional) and independent GPG signing during setup. Refer interested users to git-privacy-signing. Initialization never changes Git identity, keys, history or remote settings. If the optional skill is absent, report the option without attempting a migration.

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
- `issues/bundles/` and an initial Bundle only when exactly one valid Issue exists and no Bundle file exists

Existing README, template, Master, Issue, or Bundle files are compared with the proposed content. Identical files are reported as preserved; differing files are reported as conflicts and block `--apply`. The helper never silently merges or overwrites documents.

If no Issue exists, the helper creates the Master and shared templates but defers the initial Bundle until an Issue is created. This keeps the output compatible with Bundle membership audits, which require every Bundle member to be a real Issue.

An empty new backlog enables `require_depends_on_from_issue` and `require_risk_from_bundle` from 1. Existing Issues and pre-v1 migrations do not get these thresholds automatically. For an existing backlog, inspect warnings before opting in from future numbers. Never reset existing settings.

Treat `depends_on: []` and `Risk: なし` as decisions to confirm against the source and scope before applying. If the proposed initial Bundle needs risk categories, prepare its explicit membership and Risk line first and repeat the dry run. If multiple Issues are unassigned, agree on grouping and assign each Issue exactly once in an Issues section before retrying. Do not put every Issue in one Bundle by default. Migration also stops on unresolved membership.

## Verification and handoff

After a dry-run, review the report and stop on any conflict. Run with `--apply` only when the plan is limited to expected missing paths. Then:

1. Fill `regression` in `governance.json` with the project's full regression commands (for example its test, typecheck and build commands). Ask the user only when the repository gives no clue.
2. Run the Bundle audit from `execute-implementation-bundle` with `--update-master` to fill the Master generated region.

Optional `--default-branch` sets the branch recorded in `governance.json`; otherwise the helper detects it from Git and falls back to `main`. Projects that already have governance documents are migrated as described below, not by this initializer. Use `execute-implementation-bundle` to select and execute the next ready Bundle; do not implement the generated or existing Issues from this initializer.

## Migrate an existing project to v1

Use this only when the user asks to migrate a project whose audit reports `pre-v1`. The helper defaults to a dry run:

```sh
<python> <skill-dir>/scripts/migrate_to_v1.py --project-root <project-root> --regression "<full regression command>"
<python> <skill-dir>/scripts/migrate_to_v1.py --project-root <project-root> --regression "<full regression command>" --apply
```

Repeat `--regression` for several commands. `--current-bundle`, `--current-issue`, `--next-step`, `--default-branch`, and `--project-name` override what the helper reads or detects.

1. Run the Bundle audit from `execute-implementation-bundle` without `--update-master`. Errors stop the migration, because the generated region cannot be filled until they are resolved.
2. Run the dry run and show the user the plan, the current position it read from the old Master, and the regression commands. Stop on any conflict. The helper refuses a Master or history file with uncommitted changes, so Git holds the pre-migration state; do not commit other work to get past this without the user's approval.
3. After the user approves, run with `--apply`. It appends the whole old Master to `issues/history/YYYY-MM.md`, creates `issues/governance.json`, and replaces the Master. It does not change Issue, Bundle, README, or AGENTS files.
4. Run the audit with `--update-master` and report its warnings.
5. Add a line to the project's `AGENTS.md` saying that it follows rules v1 (`<doc-root>/issues/governance.json`).
6. Stage only those files and commit them after the user approves. Do not push.

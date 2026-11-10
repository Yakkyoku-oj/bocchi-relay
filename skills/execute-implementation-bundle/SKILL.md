---
name: execute-implementation-bundle
description: "Execute or continue a requested local implementation Bundle governed by MASTER-IMPLEMENTATION.md, or audit its status read-only. Excludes ordinary unbundled coding tasks."
---

# Execute Implementation Bundle

Implement one repository bundle as an umbrella objective while preserving each Issue as the status and acceptance source of truth.

## Resolve the document root

Resolve the repository document root once at the start of every run:

1. Use `<repository-root>/documents` when that directory exists.
2. Otherwise use `<repository-root>/docs` as the legacy compatibility root.
3. If both directories exist, use only `documents` and report that it was selected because it is the standard root.
4. If neither exists, stop with an actionable error naming `<repository-root>/documents/issues/MASTER-IMPLEMENTATION.md` and explaining that the governance initializer should be run first.

Do not mix files from both roots, and never move, delete, copy, or overwrite legacy `docs/` files. Use `<doc-root>` below for the selected root and include the selected path in reports and handoffs.

## Locate and load governance

1. Find the repository root from the current working directory.
2. Read repository `AGENTS.md` and the required orientation documents in its prescribed order.
3. Require `<doc-root>/issues/MASTER-IMPLEMENTATION.md`. If it is missing, stop and explain that this skill needs a bundle-governed repository.
4. Read the selected bundle under `<doc-root>/issues/bundles/` completely.
5. Read every Issue listed in the bundle before changing code. Read linked planning sections and accepted ADRs as each Issue becomes active.
6. Treat planning/ADR as product-policy sources, Issue files as requirement/status sources, and bundle files as sequencing/handoff guidance.

Run the deterministic audit before selection or implementation:

```sh
python <skill-dir>/scripts/audit_bundle.py --repo <repository-root> --bundle BUNDLE-02
```

Use the available Python runtime. Omit `--bundle` only for a repository-wide membership audit.

## Select the bundle

- Use the bundle explicitly named by the user.
- Otherwise continue a bundle containing an `in_progress` Issue.
- Otherwise use the current/next bundle named by the master instruction, after confirming it has a ready Issue.
- If that pointer is stale, select the earliest incomplete bundle allowed by the master dependency structure and individual `depends_on` values.
- A deferred technical-probe bundle may remain open only when the master explicitly permits it and no active consumer depends on it.
- Never infer bundle completion from its document. Derive it from the statuses of all member Issues.

Report the chosen bundle, ready Issue, unmet dependencies, and intended verification before editing.

## Execute Issue by Issue

For each member Issue in dependency order:

1. Confirm every `depends_on` Issue is `done`. Do not bypass a dependency because another Issue in the bundle looks easy.
2. Change only the active Issue to `in_progress`.
3. Inspect the relevant code, migrations, contracts, tests, and current worktree. Preserve unrelated user changes.
4. Implement the Issue scope without expanding product boundaries or hardcoding project-specific data.
5. Verify in proportion to risk. Start with focused tests, then run the bundle's affected backend/frontend/build/E2E checks.
6. Check every Task and Done Criterion against evidence. Mark only satisfied checkboxes.
7. Set the Issue to `done` only when all required work is complete. Append dated Notes with behavior, changed areas, commands/results, and residual risks.
8. Re-run the audit and continue to the next ready member Issue.

Do not batch-change all member statuses. If an Issue is blocked by a product decision, new authority, unsafe operation, or failed prerequisite, stop the dependent path and report the exact blocker.

## Control scope and safety

- Follow repository filesystem, credential, loopback, generic-product, and Git rules.
- Keep independent experiments outside production domain paths unless the Issue explicitly promotes them.
- Apply schema and API contract changes before their consumers; include migration upgrade/downgrade coverage where relevant.
- Avoid concurrent writers to the same schema, API contract, Issue, or screen.
- Do not create extra Issues merely to record incidental findings. Report candidates unless the user asks to maintain the backlog.
- Do not commit, push, publish, purge, or perform external writes unless explicitly requested.
- Delegate only under the established-subtask policy below; preserve all repository and runtime restrictions.

## Delegate established subtasks by role

When executing an authorized bundle, the parent may choose to delegate qualifying subtasks to a subagent in the **implementation-helper** role under the conditions below; a separate delegation request is not required. Delegation is optional, applies within the active Issue, and does not authorize additional Issues or override user instructions, repository ownership/model restrictions, or runtime permissions. Read-only status/planning requests remain read-only.

### Model selection

Roles are fixed by this skill; models are not. Read the user's configuration outside the repository (`$BOCCHI_CONFIG`, otherwise `~/.config/bocchi-for-loop/config.json`) and use `roles.implementation_helper.models` as an ordered preference list. Try each model in order with the subagent tool actually available. If a listed model is used in place of an earlier one, record the substitution in the active Issue Notes. If the configuration is missing or no listed model can be selected, report the limitation and retain the task in the parent; do not pick an unlisted model. Agent-specific tool parameters are in the appendices: [Codex](references/agent-codex.md), [Claude Code](references/agent-claude-code.md).

### Eligibility and parent responsibility

- Delegate only when behavior, inputs/outputs, relevant contracts, permitted files, and acceptance checks are already established, with no unresolved product or architectural decision. Judge uncertainty and risk, not task length.
- Suitable examples are a local implementation following an accepted pattern, regression cases with specified expected results, a mechanical change across an explicit file list, or running defined checks and collecting evidence.
- Keep requirement interpretation, design and schema/API contract decisions, security/permission boundaries, migration/recovery strategy, unexplained failures, and cross-component integration with the parent. After these are resolved, separately bounded routine portions may qualify.
- The parent reads the required governance and all member Issues, checks dependencies, selects and activates the Issue, and remains the sole writer of Issue status/checklists/Notes, Bundle handoff, and Master pointers. A child may supply proposed documentation text, but cannot declare an Issue or Bundle complete.

### Dispatch and return

1. Before dispatch, inspect current changes and ownership. Assign one writer per permitted file and avoid concurrent edits to a shared screen, schema, or contract, including parent edits. Run parallel subtasks only when their inputs and outputs are independent; otherwise serialize them. Delegate only when the benefit outweighs dispatch and review overhead.
2. Select the model as described above. Give the child a self-contained brief rather than the full conversation history.
3. Supply the repository and selected document-root paths, active Issue, relevant AGENTS/skill rules, established decisions and source references, exact edit ownership, preserved existing changes, required deliverables/checks, and permission boundaries. The child must read applicable instructions and needed source sections before acting. Do not make it reselect the bundle or rediscover already-settled design.
4. Tell the child to stop the affected work and return evidence when it encounters ambiguity, an unmet dependency, changed files or ownership conflicts, an unexpected test failure, a need for broader edits or new authority, or unresolved design or cross-component decisions. It must not guess, relax checks, take over another writer, or spawn further subagents. The parent resolves the cause and either reissues a bounded task or takes it back.
5. Require changed-file and behavior summaries, commands/results and evidence paths, acceptance coverage, and unresolved limitations. The parent inspects actual diffs and evidence, verifies relevant acceptance criteria and integration, and runs the remaining required regression/Exit checks. Do not rerun valid checks merely to duplicate them, but investigate unsupported claims or mismatched evidence. Record delegated scope/model and verified results in the active Issue Notes before updating status.

### Existing repositories

Use this policy on future qualifying work after the normal governance audit; no Issue renumbering, status reset, document migration, or bulk owner replacement is needed. Honor repository-specific model assignments and existing single-writer schedules unless the user explicitly supersedes them. Treat historical model mentions as history, not automatic current authorization. Audit errors, blocked dependencies, authentication requirements, and external-write gates remain blockers on the affected path; delegation cannot bypass them.

## Close the bundle

When all member Issues are `done`:

1. Run the bundle Exit Conditions and the relevant repository-wide regression checks.
2. Confirm the audit reports the selected document root, complete membership, no duplicate/missing Issue, and no unmet dependency.
3. Update the master's current/next pointer only if it is now stale; do not rewrite the dependency graph or bundle scope without a product-plan change.
4. Record a concise handoff: completed Issues, migrations/contracts, verification, unresolved risks, and the next bundle's Entry Conditions.
5. Leave the worktree uncommitted unless the user explicitly requested Git publication.

If the user asks only for bundle status or planning, perform read-only audit and reporting; do not implement.

---
name: execute-implementation-bundle
description: "Execute or continue a requested local implementation Bundle governed by MASTER-IMPLEMENTATION.md, including its commit and, after the user's approval, its integration; or audit its status read-only. Excludes ordinary unbundled coding tasks."
---

# Execute Implementation Bundle

Implement one repository bundle as an umbrella objective while preserving each Issue as the status and acceptance source of truth. The user only names the Bundle and later answers 「取り込んでOK」; every Git step in between belongs to this skill.

## Resolve the document root

Resolve the repository document root once at the start of every run:

1. Use `<repository-root>/documents` when that directory exists.
2. Otherwise use `<repository-root>/docs` as the legacy compatibility root.
3. If both directories exist, use only `documents` and report that it was selected because it is the standard root.
4. If neither exists, stop with an actionable error naming `<repository-root>/documents/issues/MASTER-IMPLEMENTATION.md` and explaining that the governance initializer should be run first.

Do not mix files from both roots, and never move, delete, copy, or overwrite legacy `docs/` files. Use `<doc-root>` below for the selected root and include the selected path in reports and handoffs.

## Rules version

Read `<doc-root>/issues/governance.json`. When it exists and `rules_version` is `1`, follow this whole skill (v1). When it is missing, the project is pre-v1: execute Issues as below, but do not commit, push, or rewrite the Master layout; leave the worktree uncommitted unless the user explicitly asks for Git publication, and mention in the report that the project can be migrated to v1. Never create `governance.json` from this skill.

## Run the audit first

```sh
python <skill-dir>/scripts/audit_bundle.py --repo <repository-root> --bundle BUNDLE-02
```

The JSON report is the source for status, counts, readiness, blocked items, the user's acceptance queue, rules version, and warnings. Do not count or list Issues by reading documents. Errors stop the affected path; warnings (legacy formats, Master size, broken links) are reported, not fixed, unless the Bundle is about them. Omit `--bundle` for a repository-wide audit.

## Read only what the Bundle needs

1. Read repository `AGENTS.md` (or `CLAUDE.md`) and its required orientation documents.
2. Read only the 「現在位置」 and 「共通規則」 sections of `<doc-root>/issues/MASTER-IMPLEMENTATION.md`; the generated region is the audit report you already have.
3. Read the selected Bundle completely, then every member Issue before changing code.
4. Read linked planning sections and accepted ADRs as each Issue becomes active, and only the linked section, not the whole document.
5. Do not read `issues/README.md` lists, evidence logs such as `verification.md`, `issues/history/`, or changelogs unless a specific question requires it.

Treat planning/ADR as product-policy sources, Issue files as requirement/status sources, and Bundle files as sequencing/handoff guidance.

## Select the bundle

- Use the bundle explicitly named by the user.
- Otherwise continue a bundle containing an `in_progress` Issue. If `in_progress` Issues span more than one Bundle, do not pick one: report them and ask the user which to continue.
- Otherwise use the Master's current Bundle, or the audit's `next_ready_bundle`.
- A deferred technical-probe bundle may remain open only when the master explicitly permits it and no active consumer depends on it.
- Use the audit's `complete` and `ready_for_handoff` flags. Valid membership and all members `done` or `wont_do` mean complete. If only `blocked` members with `blocked_reason: user_acceptance` remain, the Bundle is also a handoff candidate but still incomplete. Only `done` satisfies a dependency. Neither flag proves verification, review, commit, push, or acceptance.
- One Bundle at a time per project: do not start another Bundle while one is in progress.

Report the chosen bundle, ready Issue, unmet dependencies, risk categories, and intended verification before editing.

## Resume a handoff or a user check

Before moving the Master pointer, starting work, closing, or integrating, check for an earlier handoff or a pending result. For either case, follow the [resume decision table](references/acceptance-resume.md) first. A request for status stays read-only. Do not restart a waiting Issue or close a handed-off Bundle again just because it is a candidate. Use the selected `bundle.acceptance_queue` for this Bundle and `--details` for labelled steps and expected results. Confirm missing fields from the active Issue and report gaps.

## Start the Bundle (v1)

Git steps follow [git workflow](references/git-workflow.md).

1. Confirm the current branch. Local agents work directly on `default_branch`; agents that cannot reach the user's machine create `bundle/<number>-<slug>` from the latest default branch.
2. Inspect `git status`. Record unrelated pre-existing changes and never stage, revert, or overwrite them. If the Bundle must touch a file that already has unrelated changes, stop and report.
3. Update the Master 「現在位置」 (replace, do not append) to the selected Bundle and Issue.

## Execute Issue by Issue

For each member Issue in dependency order:

1. Confirm every `depends_on` Issue is `done`. Do not bypass a dependency because another Issue in the bundle looks easy.
2. Change only the active Issue to `in_progress` and update `updated_at`.
3. Inspect the relevant code, migrations, contracts, tests, and current worktree. Preserve unrelated user changes.
4. Implement the Issue scope without expanding product boundaries or hardcoding project-specific data.
5. Verify in proportion to risk. Start with focused tests, then the bundle's affected checks.
6. Check every Task and Done Criterion against evidence. Mark only satisfied checkboxes.
7. Set the Issue to `done` only when all required work is complete. When implementation and automated checks are complete and only the user's hands-on confirmation on real hardware, a real site, or real assets remains, set `status: blocked` with `blocked_reason: user_acceptance`. In a dated `## Notes` entry, put the exact action on a single `- 確認手順: ...` line followed by a single `- 期待結果: ...` line. Keep evidence links separate. Repeat both fields for a new attempt. Leave unverified criteria unchecked. For other blockers set `blocked_reason` to `external`, `decision`, or `dependency`. Update `updated_at` on every status change.
8. Append dated Notes with the essentials only: behavior, changed areas, commands/results, evidence paths, residual risks. Do not repeat them in the Bundle, Master, or README.
9. Re-run the audit and continue to the next ready member Issue.

Do not batch-change all member statuses. If an Issue is blocked by a product decision, new authority, unsafe operation, or failed prerequisite, stop the dependent path and report the exact blocker.

## Control scope and safety

- Follow repository filesystem, credential, loopback, generic-product, and Git rules.
- Keep independent experiments outside production domain paths unless the Issue explicitly promotes them.
- Apply schema and API contract changes before their consumers; include migration upgrade/downgrade coverage where relevant.
- Avoid concurrent writers to the same schema, API contract, Issue, or screen.
- Do not create extra Issues merely to record incidental findings. Report candidates unless the user asks to maintain the backlog.
- Git: only the steps in this skill. No other pushes, publication, purge, or external writes unless explicitly requested.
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

## Independent review (risk Bundles only)

Check `risk_status` first. Resolve any missing or invalid declaration against the actual scope before skipping review. For any risk category (`data-migration`, `storage`, `recovery`, `permission`), review the proposed handoff after regression and before commit, including work awaiting user confirmation:

1. Dispatch an **independent-reviewer** subagent using `roles.independent_reviewer.models`; it must not be the model that implemented the Bundle, and it gets no implementation history.
2. Give it only the Bundle's Exit Conditions, the member Issues' Done Criteria, the Bundle's `git diff`, and the evidence paths cited in Notes. Do not let it read the whole repository.
3. It returns a list of mismatches (criterion, what the diff or evidence shows, why it does not satisfy the criterion). It does not edit files.
4. The parent resolves each mismatch or records it as a residual risk, and records the review (model, mismatches, resolution) in the relevant Issue Notes.

If no listed reviewer model is available, record that the review was not performed and why, and list it in the completion report.

## Close the bundle (v1)

For a first handoff, require `bundle.ready_for_handoff`, a clean audit, the Exit Conditions, and evidence for every criterion except explicitly pending user checks. Resolve missing steps or expected results before handoff. For a partial or earlier handoff, apply the resume decision table and perform only the outstanding work.

1. Run every command in `governance.json` `regression`. Record each command and its result in the last Issue's Notes. If `regression` is empty or a command cannot run here, run the relevant checks instead and record why and which scope was not covered. A failing regression stops the close.
2. Run the independent review if the Bundle has risk categories.
3. Append the handoff to `<doc-root>/issues/history/YYYY-MM.md` (create it if missing): completed Issues, migrations/contracts, verification, residual risks, the next Bundle's Entry Conditions. Keep it short.
4. Add a `## BUNDLE-NN ...` section to `<doc-root>/changelogs/YYYY-MM-DD.md` (Japanese, user-visible outcome).
5. Update the Master 「現在位置」 (replace) and run the audit with `--update-master`. The audit must report no errors.
6. Stage only the Bundle's files and commit with the message format in the git workflow reference (`BUNDLE-NN: ...`, `Issues:`, `Agent:` trailer). Do not push the default branch.
7. Report: completed Issues, verification results, review result, the audit's `blocked` list with elapsed days (ask 継続／wont_do for items with `needs_decision`), the `acceptance_queue` with each Issue's confirmation steps, and the question 「取り込んでOK？」.

## Integrate after 「取り込んでOK」 (v1)

Verify the destination and the entire outgoing range against the approved changes. Stop on unrelated or unapproved commits. Skip any integration already completed. Integration alone leaves acceptance status unchanged. A new commit needs approval covering it.

- Default-branch flow: push `default_branch`.
- Branch flow: rebase onto the latest default branch, fast-forward merge, push, delete the local and remote `bundle/*` branch, then rerun the audit with `--update-master` and commit any generated-region change.
- If push or rebase fails (conflict, credentials, rejection), stop and report; never force-push.

## Pre-v1 close

Run the Exit Conditions and relevant repository-wide regression checks, confirm the audit has no errors, update the Master current/next pointer only if stale, record a concise handoff, and leave the worktree uncommitted unless the user explicitly requested Git publication.

If the user asks only for bundle status or planning, perform read-only audit and reporting; do not implement.

---
name: execute-implementation-bundle
description: "Execute or continue a requested local implementation Bundle governed by MASTER-IMPLEMENTATION.md, including its commit and, after the user's approval, its integration; or audit its status read-only. Excludes ordinary unbundled coding tasks."
---

# Execute Implementation Bundle

Apply the [identity policy](references/git-workflow.md#メールアドレスの保護) before and after commits and before pushing. Respect a confirmed repository-specific email choice and optional signing. This skill never force-pushes. A separate, explicitly requested migration belongs to git-privacy-signing. Never invoke it as a retry or infer permission from integration approval.

Implement one requested Bundle at a time, using its member Issues as the requirement and status source. This skill owns v1 verification, handoff, changelog, scoped commit, integration and re-audit. Do not call the publication skill to repeat a Bundle step.

An audit, review or candidate discussion stays read-only. Route requested issuance to `document-issue-manager`. Do not infer implementation or publication from issuance. Explicit publication of eligible work outside a Bundle belongs to `repo-changelog-publish`.

## Verify Git before changes

Before changing repository state verify trust, the exact repository root, expected branch, untracked files, both diffs and the existing index as described in the [Git workflow](references/git-workflow.md). Stop on failed preflight or ownership conflict. Never override trust or another writer's staging. For a retry, identify existing records and commits and check actual delivery before resuming at the first incomplete step.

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

Check the user's instructions, project policy and actual host permissions before delegating. A role setting grants no authority. Read only the relevant roles from `$BOCCHI_CONFIG` or, if unset, `~/.config/bocchi-for-loop/config.json`. Keep configuration and credentials private. Use the existing ordered `models` list and optional `reasoning_effort` of `roles.implementation_helper` or `roles.independent_reviewer`.

1. Apply the calling runtime's rules first, for both roles. See [Codex](references/agent-codex.md) or [Claude Code](references/agent-claude-code.md). Remove inapplicable entries before ranking. Never try, reserve or count them as failures or substitutions.
2. Verify the host can select a model and inspect its inventory, resolved identities and selectable efforts. Distinguish missing or empty configuration, no permission, an unsupported override, an unverified list, an unavailable candidate and an unsupported effort. Do not probe a service to guess. If effort is configured, use only a candidate with that confirmed setting. Otherwise leave effort to the host.
3. Preserve the remaining order. A fallback requires an earlier applicable candidate to have been skipped and a later one actually used. Record the reason and the result in Notes. If no listed model qualifies, keep the implementation in the parent. Never silently dispatch a default or an unlisted model. A failed dispatch is not completed work.

Use the [offline decision cases](references/delegation.md) to check the selection. Compare routine and harder reasoning on the same synthetic inputs by counting wrong decisions, corrections and reread lines. Report unsupported settings as untested. Keep hard decisions and status changes in the parent regardless of effort.

### Reserve independent review before implementation

Resolve the risk declaration against the actual work before relying on an empty risk list. For a risk Bundle or a project requiring review, identify the parent and **all** implementation participants, including previous sessions and helpers. Use the host's canonical model identity. A different alias, session or reasoning effort on the same model does not establish independence.

Before every helper assignment, check the eligible reviewer list against those identities and the proposed helper. If the helper would consume the last independent option, keep the task in the parent and reserve that option. If availability, identities, authority or fresh context cannot be verified, keep implementation in the parent and report the review gap. Recalculate when participants or tool capabilities change. Use the [offline checks](references/delegation.md) when planning. Reservation alone never counts as review.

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

## Independent review (risk Bundles and project requirements)

Check `risk_status` first. Resolve any missing or invalid declaration against the actual scope before skipping review. For any risk category (`data-migration`, `storage`, `recovery`, `permission`), review the proposed handoff after regression and before commit, including work awaiting user confirmation:

1. Recheck authorization, capabilities and the final participant list. When required and permitted, dispatch an **independent-reviewer** with a verified distinct model from `roles.independent_reviewer.models`, in fresh context without implementation history.
2. Supply only Exit Conditions, all member Done Criteria, the scoped change against the baseline (including staged and unstaged changes), the reviewed contents of new files including untracked ones, and cited evidence. Exclude unrelated files, personal settings, secrets and full history. Require read-only review and no further delegation.
3. It returns a list of mismatches (criterion, what the diff or evidence shows, why it does not satisfy the criterion). It does not edit files.
4. The parent resolves each mismatch or records it as a residual risk. Record the reviewer's role and identity, findings and resolution in the relevant Issue Notes. If publishing model identifiers is prohibited, record the host and applicable preference position instead, keeping private configuration out of public files.

Record what the reviewer actually inspected. Recheck affected criteria after corrections. If review is unavailable, interrupted, or not independent, mark it **not performed** for the affected scope. Record the reason, unchecked criteria, residual risk and the parent's separate verification in Notes and in the report. Never count parent verification as independent. Stop the handoff if the project's mandatory review conditions remain unsatisfied.

## Close the bundle (v1)

For a first handoff, require `bundle.ready_for_handoff`, a clean audit, the Exit Conditions, and evidence for every criterion except explicitly pending user checks. Resolve missing steps or expected results before handoff. For a partial or earlier handoff, apply the resume decision table and perform only the outstanding work.

1. Run every configured `regression` command. Record each command and outcome in the last Issue's Notes. For an absent or empty list, record that checks were not configured. For a genuine execution barrier, identify the missing prerequisite and run any usable checks. In either case run relevant alternative checks and record their results and the unverified scope. A failed check, including an alternative, stops handoff, completion records, commit and push. Resolve it and rerun verification. Never reclassify a failure as unavailable. Preserve project-specific gates.
2. Run independent review for risk categories or when required by the project.
3. Append the handoff to `<doc-root>/issues/history/YYYY-MM.md` (create it if missing): completed Issues, migrations/contracts, verification, residual risks, the next Bundle's Entry Conditions. Keep it short.
4. Add a `## BUNDLE-NN ...` section to `<doc-root>/changelogs/YYYY-MM-DD.md` (Japanese, user-visible outcome).
5. Update the Master 「現在位置」 (replace) and run the audit with `--update-master`. The audit must report no errors.
6. Follow the [scoped commit checks](references/git-workflow.md#commit-前の検査). Before staging compare each target with the original index using `scripts/check_git_scope.py --path` for each file. Check ownership of every change including shared log entries. Stop on overlapping staging or inseparable edits. Stage only verified paths and use a path-limited commit with the required Bundle ID, Issues and Agent trailers. Verify the actual diff and preservation of all pre-existing staged changes. Do not push the default branch.
7. Report: completed Issues, verification results, review result, the audit's `blocked` list with elapsed days (ask 継続／wont_do for items with `needs_decision`), the `acceptance_queue` with each Issue's confirmation steps, and the question 「取り込んでOK？」.

## Integrate after 「取り込んでOK」 (v1)

Follow the [push checks](references/git-workflow.md#push-前の検査) independently of the commit checks. Confirm the actual push URL, branch and live tip, inspect every outgoing commit and compare against separately approved IDs with `scripts/check_git_scope.py --remote-tip`. Stop on unrelated or unapproved commits or uncertain scope. Skip integration already completed. Integration alone leaves acceptance status unchanged. A new commit needs approval covering it.

- On the default branch push only the verified revision to the configured destination.
- For the work-branch flow, share the branch and create a handoff PR only when authorized. After approval, rebase only this unintegrated branch onto the latest default branch. Recheck the diff, verification and approvals after rebase, then fast-forward and push the verified revision. Clean up only the authorized, integrated work branch after confirming delivery.
- In both flows verify the destination tip and repeat the audit with `--update-master`. If the generated region alone changed, verify and commit only that delta with the Bundle ID. Recheck approval for the additional commit and inspect the entire outgoing range before any further push. An unchanged Master needs no commit.
- If push or rebase fails (conflict, credentials, rejection), stop and report; never force-push.

## Pre-v1 close

Run the Exit Conditions and relevant repository-wide regression checks, confirm the audit has no errors, update the Master current/next pointer only if stale, record a concise handoff, and leave the worktree uncommitted unless the user explicitly requested Git publication.

If the user asks only for bundle status or planning, perform read-only audit and reporting; do not implement.

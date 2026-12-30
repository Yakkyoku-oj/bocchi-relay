---
name: execute-implementation-bundle
description: "Execute or continue a requested local implementation Bundle governed by MASTER-IMPLEMENTATION.md, including its commit and, after the user's approval, its integration; or audit its status read-only. Excludes ordinary unbundled coding tasks."
---

# Execute Implementation Bundle

## Scope and stop conditions

Run one requested Bundle. The parent owns selection, status, verification, handoff and integration. In v1 this includes the changelog and scoped commit. Never repeat them through `repo-changelog-publish`. Route issuance to `document-issue-manager` and explicit eligible non-Bundle publication to the publication skill.

- Audit, status, planning and candidate discussion are read-only. Report results and stop before any write, implementation or delegation.
- Stop the affected operation on unclear authority, conflicting ownership, failed checks or missing required evidence. Report the cause and what remains. Use the applicable sections linked below as mandatory instructions. If a required reference is unavailable, stop that step.
- This skill never force-pushes. A separate explicit request is required for `git-privacy-signing` history migration. Never use migration as a retry. No other pushes, publication, purge or external writes without explicit authorization.

## Inspect and select

1. Read the project's applicable AGENTS.md or CLAUDE.md and required orientation. Use `documents/` if present (report its precedence if both exist), otherwise `docs/`. Use only that root and give its path in reports and handoffs. If neither exists, stop and suggest `implementation-governance-init` for `documents/issues/MASTER-IMPLEMENTATION.md`.
2. Read `issues/governance.json` there. Use v1 for `rules_version` 1. Absence means pre-v1. Stop on malformed or unsupported settings.
3. Run `python -B <skill-dir>/scripts/audit_bundle.py --repo <root>` read-only. Use `--bundle BUNDLE-NN` for the selected Bundle, omit it for the project. Take counts, status, readiness, rules version, blocked items and acceptance queue from JSON. Errors block affected work even if ready. Report warnings, fixing only those in scope.
4. Read only 現在位置 and 共通規則 in `issues/MASTER-IMPLEMENTATION.md`. Choose an explicit request first, otherwise the in-progress Bundle (ask if several), then the Master pointer or `next_ready_bundle`. Never start a second Bundle during active work. A deferred technical probe may stay open only with explicit Master permission and no dependent active consumer.
5. Read the full Bundle for order, entry, exit and handoff, and every member Issue for scope, dependencies, state and acceptance. Read relevant linked plan and accepted ADR sections for product policy as each Issue becomes active. Avoid backlog lists, evidence logs, history and changelogs unless answering a specific question.

Use `complete` and `ready_for_handoff` from the audit. With valid membership, done and wont_do count toward completion. Only done satisfies a dependency. Pending members must all be blocked for user acceptance to qualify for handoff. Neither flag proves verification, review, acceptance, commit or delivery.

## Before changing anything

- Check for previous attempts, pending results or delivery before moving the pointer, starting, closing or integrating. If any apply, follow the [resume table](references/acceptance-resume.md) first. Never restart a waiting Issue or repeat a handoff. Use `bundle.acceptance_queue` and `--details`, checking missing steps or expectations against the Issue and reporting gaps.
- Apply [scope](references/git-workflow.md#依頼の範囲と担当), [prohibitions](references/git-workflow.md#禁止事項) and [preflight steps 1-2](references/git-workflow.md#commit-前の検査) before edits. Follow the [local default branch](references/git-workflow.md#ローカルで既定ブランチを使う場合) or [work branch](references/git-workflow.md#作業ブランチを使う場合) route. Preserve unrelated work. Stop and report conflicting files.
- Validate Entry Conditions and actual risk. If `risk_status` is anything but `valid`, resolve against the source before relying on an empty list. Any `data-migration`, `storage`, `recovery`, `permission` or project review requirement triggers [reviewer reservation](references/assignments.md) **before implementation**. Reserve again before every helper assignment. Optional helpers must follow that same reference, only within an active Issue.
- Report the selected Bundle, ready Issue, unmet dependencies, risks and intended checks before editing. For new v1 work replace the Master current position with the selected Bundle and Issue.

## Work on one Issue

1. Verify every dependency exists and is done. Set only the active Issue to `in_progress`. Update `updated_at` on every status change.
2. Inspect relevant code, contracts, migrations, tests and live changes. Respect filesystem, credential, loopback, generic-product and Git rules. Avoid concurrent writers on shared surfaces. Keep experiments outside production paths unless explicitly promoted. Change schemas and APIs before consumers and test applicable upgrades and downgrades. Report incidental candidates without issuing extra work.
3. Verify each task and Done Criterion with focused then affected checks. Check only satisfied boxes. Append dated Notes with behavior, changed areas, commands/results, evidence paths and residual risks. Keep details there.
4. Set `done` only when all requirements pass. If only real hardware, site or asset confirmation remains after implementation and automated checks, set `blocked` with `blocked_reason: user_acceptance`. Under a dated Notes heading write `- 確認手順: ...` then `- 期待結果: ...`, one line each. For other blockers set `blocked` and the applicable reason. Stop dependent work on missing decisions, authority, safe operation or prerequisites.
5. Re-audit after each change and continue with the next ready member. Never change all member statuses together.

**Pre-v1** Report the legacy mode and honor any explicit Git request separately. Check exit conditions, relevant regression and audit, then leave changes uncommitted with a concise handoff. Preserve the Master layout and refresh only stale current/next pointers. No automatic commit, push or v1 close.

## Close v1

For a first handoff require a clean audit, `ready_for_handoff`, Exit Conditions and evidence except for explicitly pending user checks. Resolve missing steps and expectations. For a partial or later handoff use the resume table instead.

1. Run [regression](references/git-workflow.md#引き渡し前の検証) and record results in the last Issue. A failed check stops closure until corrected and reverified.
2. For any required review, follow [independent review](references/assignments.md#independent-review) after regression and before commit, including work awaiting the user. Do not pass a mandatory gate without independent evidence.
3. Append completed Issues, migrations/contracts, verification, residual risks and next Entry Conditions to `issues/history/YYYY-MM.md`. Add a Japanese user-facing `## BUNDLE-NN ...` entry in `changelogs/YYYY-MM-DD.md`. Clear the finished selection. Leave [resumption instructions](references/acceptance-resume.md#master-pointer) in the Master that remain true after integration. Rerun the audit with `--update-master`. Stop on errors.
4. Enforce [identity and signing](references/git-workflow.md#メールアドレスの保護) before and after commit. Follow all [commit checks](references/git-workflow.md#commit-前の検査), including `check_git_scope.py --path` for every target, and the [message format](references/git-workflow.md#bundle-の-commit-メッセージ). No default-branch push at handoff.
5. Report completed Issues, checks, review, blocked items with elapsed days (ask 継続／wont_do for `needs_decision`) and each queued Issue's steps and expected result. Ask 「取り込んでOK？」.

## Integrate v1

On approval, repeat the resume checks and applicable Git preflight. Apply [identity and signing](references/git-workflow.md#メールアドレスの保護) before push. Only after 「取り込んでOK」, follow the chosen branch route and [push checks](references/git-workflow.md#push-前の検査) separately from commit checks. Require `check_git_scope.py --remote-tip` with independently approved IDs. Stop on scope changes or uncertainty. Skip completed delivery. Integration does not grant user acceptance.

Follow [post-integration verification](references/git-workflow.md#両経路の取り込み後). Any new commit requires covering approval. On rebase or push failure stop, report and follow [retry checks](references/git-workflow.md#中断再試行) before resuming.

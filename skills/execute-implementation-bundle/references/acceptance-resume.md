# Resuming a handoff

Start with a read-only audit of the selected Bundle and inspect its member Issues. Apply the table **per Issue and attempt**. A reply must identify the relevant check and revision unambiguously. If a message contains both a result and permission to integrate, evaluate each independently.

## Establish what has already happened

1. Match the pending steps, expected result, dated outcome and evidence to the current revision. Inspect the focused tests, full regression and any required independent review, including recorded gaps. A candidate flag cannot establish any of these.
2. Search only for this Bundle ID in `issues/history/YYYY-MM.md`, `changelogs/YYYY-MM-DD.md` and Git history. Compare the relevant entries and diff with the actual files, staged changes and commit contents. Check branch, destination and remote commit history to distinguish committed, sent and integrated work. Missing or stale local tracking data does not establish remote state.
3. If evidence is missing or inconsistent, report the specific gap. Recheck only what is necessary before proceeding. Stop the affected path on failed checks, unresolved ownership or uncertain approval. Preserve unrelated work and other pending checks.

## Master pointer

At handoff, replace the active pointer with a conditional next step. Keep the acceptance queue intact. Avoid a hardcoded reminder to push after approval. Use the latest audit and the actual delivery history on either side of integration.

- For implementation, resume the single active Issue first. With none active, validate the requested Bundle or the next ready candidate against its Entry Conditions. If none qualifies, report holds and pending checks. Never restart a completed Bundle from a stale pointer.
- For delivery, match the intended commit to the live destination branch. If already present, including as an ancestor of its tip, skip delivery and verify the audit. On uncertainty or divergence, stop. For outstanding commits require approval covering the full range and repeat the push checks.
- Never make a pointer-only commit because delivery succeeded. Verify and commit a real generated-region change separately, and obtain approval before sending it. Keep earlier records and other active work unchanged.

## Decision table

| Input for a handed-off Issue | Expected status and action | Records and Git |
|---|---|---|
| No result, ambiguous reply, or result for a different revision | Keep `blocked / user_acceptance`. Report the pending steps and expected result or ask for the missing detail. | No state, pointer, history, changelog or commit change. |
| Explicit pass for this check, e.g. 「ISSUE-0002 の再起動後も設定が残りました」 | Record the dated result and evidence once. Check only the satisfied criteria. When all pass, clear `blocked_reason` and set `done`. Keep any other pending checks blocked. | Re-audit. Record only the new acceptance delta. No implementation replay, second handoff or automatic push. |
| Failed check, e.g. 「再起動すると設定が消えます」 | Record the mismatch and affected scope. Clear the acceptance reason, reopen only that Issue as `open`, and check dependencies before activating it. Use the actual blocker if work cannot proceed. Reassess affected dependents without reopening unrelated work. | Re-audit. Verify the fix, repeat regression and required review, and record fresh steps and expected result if a new check is needed. Earlier approval does not cover a new fix. |
| Integration permission only, e.g. 「取り込んでOK」 | Leave the check pending and all acceptance fields unchanged. | For v1 only, integrate the approved outstanding changes after checking the entire outgoing range. Re-audit and report the remaining queue. |
| Same outcome or approval received twice | Keep the recorded outcome. A contradictory result requires clarification or a new failure record. | Skip entries, commits and pushes already accounted for. |
| Interrupted first handoff, e.g. history exists but changelog or commit is missing | Check that the evidence still applies. Resume at the first missing step, checking each later step for prior completion. | Retain matching history and changelog sections. Commit only verified changes still outstanding. |

## After a change

Update `updated_at` on each status change. Re-audit the selected Bundle and overall queue. For v1, refresh the generated Master region only after a successful audit. Move a stale pointer only if necessary. A late result must not displace a different active Bundle. Report the resulting queue and any newly eligible dependencies. Do not start a second Bundle.

For v1 follow the normal regression, risk review and scoped commit rules for any new delta. Append only new information, without repeating the original handoff or user-facing release entry. Never push an unapproved delta. For pre-v1 keep the existing non-commit workflow and Master layout unless explicitly authorized.

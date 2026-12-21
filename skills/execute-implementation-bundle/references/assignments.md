# Assignments for Bundle execution

Use this procedure for either role, including established repositories. Preserve project-specific role restrictions, Issue IDs, history and status. A role configuration never grants permission. Read-only requests stay in the parent.

## Selection and reservation

1. Check user, project and host restrictions. Read only relevant roles from `$BOCCHI_CONFIG` or, when unset, `~/.config/bocchi-for-loop/config.json`. Use the corresponding entries under `roles`. Keep settings and credentials private.
2. Apply [Codex](agent-codex.md) or [Claude Code](agent-claude-code.md) eligibility **before ranking**. Use the [offline checks](delegation.md) with verified inventory, canonical identities, permissions, overrides and supported efforts. Never probe a service to guess. Compare routine and harder supported efforts on identical synthetic inputs and count wrong decisions, corrections and lines reread. Report unsupported settings as untested.
3. For `implementation_helper` or `independent_reviewer`, take the first eligible entry in the role's ordered `models` with its configured `reasoning_effort` if specified, otherwise the host default effort. Distinguish missing or empty configuration, permission, override, inventory, availability and effort failures. Report a fallback and reason in Notes only if an earlier applicable candidate was skipped and a later one used. No unlisted/default model substitution. A failed dispatch is not completed work.
4. When review is required, before implementation and before every helper, identify the parent and **all** implementers across sessions. Reserve a selectable reviewer outside this set and any proposed helper. Aliases, sessions and effort levels never establish independence. If the helper would take the last option, keep implementation in the parent. If eligibility, identity, authority or fresh context is uncertain, keep it there and report the review gap. Recheck on capability or participant changes and before dispatch.

## Optional implementation help

During an authorized Bundle, the parent may assign a bounded task within the active Issue without a separate request if permitted. Delegate only when behavior, inputs, outputs, contracts, allowed files and checks are settled and the benefit exceeds review cost. Retain hard decisions, requirements, design, interfaces, permission and security boundaries, migration and recovery strategy, unexpected failures and integration.

- Check live diffs and ownership before dispatch. Give one writer each surface. Parallelize only independent inputs and outputs.
- Give a fresh, self-contained brief with repository and document roots, active Issue, applicable AGENTS and skill rules, relevant source sections, decisions, exact files, existing changes to preserve, deliverables, checks and permission limits. Require reading applicable sources first. No reselection, status edits, handoff or further delegation. Require stopping affected work and returning evidence for ambiguity, changes, conflicts, unmet dependencies, unexpected failures or expanded scope or authority.
- Require file and behavior summaries, commands, results, evidence paths, coverage and limitations. Inspect actual diffs and evidence, investigate mismatches and run remaining checks without duplicating valid tests. Record scope, model and verified results in Notes before changing status. The parent alone writes checklists, Notes, status, Master pointers and handoff records.

## Independent review

After regression and before commit, including for work awaiting user confirmation, recheck authorization and final participants. When required and permitted, dispatch a verified distinct configured reviewer in fresh context without implementation history.

Supply only Exit Conditions, all member Done Criteria, scoped staged and unstaged changes against the baseline, reviewed new files including untracked ones, and cited evidence. Exclude unrelated changes, settings, secrets and full history. Require read-only review, no delegation, and mismatches identifying criterion, evidence and reason.

Resolve each mismatch or document residual risk. In Issue Notes record role, identity, inspected scope, findings and resolutions. Where model names must stay private, use host and applicable preference position. For an unavailable, interrupted or non-independent review, record **not performed** in Notes and report why, unchecked criteria, risks and separate parent checks. Parent checks and reservations never count as review. Stop handoff on any unmet mandatory requirement.

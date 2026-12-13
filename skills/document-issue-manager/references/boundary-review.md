# Review Issue and Bundle boundaries

Use this before writing a mixed backlog or restructuring existing work. Keep inspection read-only. For authorized changes, record decisions in the existing review format. The steps below add no mandatory ledger fields.

## Start from evidence

- Pin the source revision and section or row. Read the relevant original text, shared constraints and current implementation for each user operation. Use the scan to locate evidence. Do not feed an earlier summary back as the sole input or reuse the last Issue as a model answer.
- Separate desired outcomes, shared design decisions, features and local fixes. List observable successes, prohibited side effects and conditions for lifting a hold. Mark unresolved assumptions. For a design choice, identify what evidence would select an option before scheduling its dependents.
- For a large collection, try contrasting scopes before writing the backlog. Include a failure or exception and a small case worth keeping intact. If the review misses a known omission, correct the evidence or question and retry the affected cases before expanding.

## Choose boundaries

Ask what could fail separately, what can be delivered together and what a rollback would affect. Keep a local change with its direct test. Split work when a separate contract, permission, migration, environment or recovery path needs its own evidence. A shared screen alone does not establish a shared release.

Group Issues whose outcome can be accepted and handed off together. A requirement may span Bundles. Related requirements can share a Bundle. Each Issue has exactly one Bundle. Name the owner of the end-to-end check, including when it crosses Bundles. Record actual producer and consumer dependencies. Keep independent work available when another path awaits access or a decision.

For example, a reader for a new file format can ship before its editor. Keep the legacy read test with the reader. Assign the no-overwrite check for unsupported files to the editor. Verify opening and saving a legacy file together on handoff. A nearby help link can remain a single fix with a destination check.

## Challenge the proposal before applying it

1. In a separate pass, derive a failure from the original before reading the proposed rationale. Can every checkbox pass while this failure still occurs? Map each condition to a test, an Issue and a final handoff. Trace proposed changes back to a source or a necessary technical prerequisite. Resolve gaps and duplicate ownership before writing.
2. If rationales are interchangeable across different operations, revisit a contrasting pair. Counts reveal patterns, never correctness. Equal lengths can be justified. For a disputed boundary, compare keeping it intact with the alternative using the same failure and rollback scenarios.
3. Preserve existing IDs, prior decisions and history. Record affected mappings, reasons, dependencies, verification and pending questions. Apply only reviewed differences. Recheck changed consumers and run the full scoped scan and membership audit. A clean structural audit alone cannot establish coverage.
4. On resumption compare versions, source evidence, implementation and pending decisions. Reuse verified work only while its inputs still match. If the same uncertainty remains with no new evidence, stop regenerating that part, name the missing evidence and the condition to resume, and continue independent work. Do not silently close, renumber or unblock anything.

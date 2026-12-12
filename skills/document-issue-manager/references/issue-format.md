## Issue Format

Use this frontmatter shape:

```yaml
---
id: ISSUE-0001
status: open
priority: A
area: operations
depends_on: []
source:
  - documents/planning/example-plan.md
created_at: 2026-06-03
updated_at: 2026-06-03
---
```

Then use these sections:

```markdown
# Title

## Background

## Scope

## Tasks

## Done Criteria

## Notes
```

Status values:

- `open`
- `in_progress`
- `blocked`
- `done`
- `wont_do`

`blocked` には `blocked_reason` を付ける。

| blocked_reason | 意味 | 監査・Master での扱い |
|---|---|---|
| `user_acceptance` | 実装と自動回帰は完了し、利用者の実機・実サイト確認だけが残る | 「利用者の確認キュー」に並ぶ。Notes に確認手順と期待結果を必ず書く |
| `external` | 外部サービス・資格情報・環境など外部要因で止まっている | blocked 一覧。期限を超えると継続／wont_do の判断対象 |
| `decision` | 製品・設計の判断待ち | 同上 |
| `dependency` | 前提作業（`depends_on` 以外を含む）待ち | 同上 |

`depends_on` は Issue ID の一覧（`[ISSUE-0001, ISSUE-0002]` またはブロック形式）。循環は監査エラーになる。`updated_at` は status を変えたときに更新する（blocked の経過日数の起点になる）。

For `blocked_reason: user_acceptance`, append a dated entry under `## Notes` with these two single-line bullets in order. State the action and observable result without private paths, credentials, or logs. Repeat both on a retry. Keep verification evidence separate.

```markdown
### YYYY-MM-DD

- 確認手順: 設定を保存して画面を開き直す。
- 期待結果: 保存した設定が表示される。
```

The audit reads only these labelled confirmation fields from Notes. Missing fields are unrecorded. Record an explicit outcome against the Issue before changing its acceptance status. Permission to integrate does not count as acceptance.

Priority values:

- `A`: bug fix, workflow blocker, or high-confidence next task
- `B`: important workflow expansion or operational improvement
- `C`: useful management/UI/automation improvement
- `D`: lower urgency refinement or exploratory item

Area values should match the top-level folders under `<doc-root>/` when possible, for example:

- `operations`
- `articles`
- `planning`
- `misc`

Each project defines its own area names; keep them consistent with its folders.

## Optional requirement reviews

Keep Issue `source` as a list of relative document paths, optionally with section fragments. For legacy backlogs, use the audit's `--details` Issue sources without requiring a ledger. A document link alone does not identify which candidate was accepted. Absent or unresolved references are unknown. Never infer zero outstanding work from them.

The optional file `<doc-root>/issues/_candidates/requirements.json` is separate from generated Markdown. Use UTF-8 JSON. After reviewing the evidence, copy the exact `source` and 64-character SHA-256 `fingerprint` from each candidate. Replace the illustrative fingerprint below.

```json
{
  "version": 1,
  "entries": [
    {
      "id": "REQ-01",
      "revision": 1,
      "decision": "accepted",
      "reason": "The same setting affects two screens. Verify each screen separately.",
      "sources": [
        {"source": "documents/planning/example-plan.md", "fingerprint": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"}
      ],
      "issues": ["ISSUE-0001", "ISSUE-0002"]
    }
  ]
}
```

- Assign the next unused `REQ-` number (at least two digits) after review, checking existing IDs in both the plan and ledger. Keep it stable across edits. Append a complete revision starting at 1 and increasing by one per ID. Retain earlier entries. Supply a reason for each decision, including deferral, exclusion, merging or splitting.
- Use `accepted`, `deferred` or `excluded`. Only accepted entries may link Issues. Use `[]` until issued. Combine multiple sources in one entry for a merge. For a split, link multiple Issues or reuse the source in separate reviewed requirements. Multiple requirements can share an Issue.
- The latest revision is reported in `requirements`. A candidate with no decision is `undecided`. Accepted requirements are `accepted_unissued` or `issued` according to linked Issue files. Check actual Issue identity and status against the audit. For a candidate with `mixed` decisions, inspect each linked requirement.
- Matching uses source, section, parent text, raw content, table columns and acceptance evidence. Line positions are descriptive. Recheck changed or removed content, missing files, duplicate matches, unverified scans, and unresolved Issue IDs. Do not assign an old ID to a possible replacement automatically. Resolve the evidence and append a revision. A source marked `out_of_scope` was not checked. A partial scan never establishes full coverage.
- A requirement with only some sources checked and matching is `partial`. Preserve the recorded decision and Issue links. Report the unchecked sources before counting the requirement as verified. If all sources are outside the scan, its state is `out_of_scope`. A detected mismatch takes precedence as `recheck`.

---
id: ISSUE-0006
status: done
priority: A
area: audit
depends_on: [ISSUE-0004]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0006 引き渡し候補と完了の状態判定を分ける

## Background

規則の「全件done」と、wont_doも完了に含める1.1.0の動作にずれがある。

参照要件　[REQ-05 引き渡し候補と受入完了](../planning/update-1.2.md#req-05)

所属　[BUNDLE-03](bundles/BUNDLE-03-handoff.md)

## Scope

audit_bundle.py の共通判定、rules/bundle-format.md、rules/master-rules.md、tests/test_audit.py。

## Tasks

- [x] 有効な所属について complete を維持し、状態だけを示す ready_for_handoff を追加する。
- [x] 確認待ちは blocked かつ blocked_reason が user_acceptance の場合に限定し、依存充足は done だけとする。

## Done Criteria

- [x] 全件done、全件wont_do、両者混在は両方真。利用者確認待ちだけが残る場合は候補のみ真。
- [x] open、in_progress、その他のblocked、未知状態を含む場合と所属不正は両方偽。実際の検証・レビュー・commit・push済みとは判定しない。

## Notes

### 2026-12-12

- `tests/test_audit.py` 32件が合格。`test_handoff_is_a_status_candidate_only` の10通りで完了・候補・確認キュー・後続の依存充足を照合した。`test_invalid_membership_never_allows_handoff` で0件・欠落・同一内重複・複数所属は両判定とも偽と確認した。
- `rules/bundle-format.md` と `rules/master-rules.md` に判定条件を明記。試験、照合、commit、push の実績は状態から推定しない。

---
id: ISSUE-0004
status: open
priority: A
area: audit
depends_on: [ISSUE-0002, ISSUE-0003]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0004 欠落した依存・所属を着手や完了の候補から外す

## Background

全体と個別の集計が存在しないIDを捨てるため、エラーと同時に着手や完了を誤って報告する。

参照要件　[REQ-03 着手と所属の整合](../planning/update-1.2.md#req-03)

所属　[BUNDLE-02](bundles/BUNDLE-02-audit.md)

## Scope

audit_bundle.py の ready、未充足理由、所属と完了の判定。全体・個別の回帰試験。

## Tasks

- [ ] open かつ全依存先が存在して done のときだけ着手可とし、未充足IDと理由を保持する。
- [ ] 所属の解決と整合性を先に確認し、欠落・重複・空のBundleを推薦や完了数に入れない。

## Done Criteria

- [ ] 欠落先、wont_do、確認待ち、不正な依存で ready、next_ready、has_ready、next_ready_bundle が矛盾しない。独立した正常系は保つ。
- [ ] done 1件と欠落1件の組合せで complete が偽。エラー時の --update-master は非0でファイルがバイト単位で不変。

## Notes

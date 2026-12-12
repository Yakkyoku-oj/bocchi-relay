---
id: ISSUE-0001
status: open
priority: A
area: tests
depends_on: []
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0001 変更前の回帰と不具合の再現条件を固定する

## Background

既存37件が成功しても欠落依存や所属の誤判定を検出できなかった。

参照要件　[REQ-01 基準と保護](../planning/update-1.2.md#req-01)

所属　[BUNDLE-01](bundles/BUNDLE-01-baseline.md)

## Scope

tests/ の合成データ・再現手順と事前検査。製品の挙動変更は各修正Issueで行う。

## Tasks

- [ ] 作業差分・実ソース・配布先との違いを確認し、正本外にバックアップしてリンクとメタデータを照合する。
- [ ] 全体回帰・公開検査・同期差分を取り、欠落依存、所属欠落、空Risk、候補消失、複数Issue初期化、未承認コミット混入の最小入力と期待値を用意する。

## Done Criteria

- [ ] 個人情報や実データを含めずに、観測された誤りと正しい結果を比較できる。
- [ ] 既存試験が通り、修正前の誤動作を正しい仕様として固定していない。実環境の同期や公開がない。

## Notes

---
id: ISSUE-0007
status: open
priority: B
area: audit
depends_on: [ISSUE-0005, ISSUE-0006]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0007 全体・個別・Masterで同じ監査結果を使う

## Background

完了分を含む一覧と参照情報を安全に再利用できなければ表示側に独自の集計が生じる。

参照要件　[REQ-05 引き渡し候補と受入完了](../planning/update-1.2.md#req-05)、[REQ-11 表示データと集計](../planning/update-1.2.md#req-11)

所属　[BUNDLE-03](bundles/BUNDLE-03-handoff.md)

## Scope

audit_bundle.py のJSON・読取処理・Master生成、rules/templates/MASTER-IMPLEMENTATION.md と対応する初期化関数。

## Tasks

- [ ] 全体・--bundle・Masterの候補、完了、確認キューを同じ判定から作る。従来の incomplete_bundles の範囲と done の集計を保つ。
- [ ] 必要時だけ全BundleとIssueの明細を取得可能にする。優先度・source・依存理由・確認手順・目的・リスク・所属を提供し、Notes全文やログを出さない。

## Done Criteria

- [ ] 従来CLI・JSONのキーと型、既定の読み取り専用動作を保ち、全状態で各表示の判定が一致する。
- [ ] 同じ基準日で2回目のMaster生成は無差分。生成領域外と改行を保持し、確認手順がない場合は未記録と区別する。

## Notes

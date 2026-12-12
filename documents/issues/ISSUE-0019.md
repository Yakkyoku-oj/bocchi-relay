---
id: ISSUE-0019
status: open
priority: B
area: dashboard
depends_on: [ISSUE-0018]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0019 概要・計画書・Issue・Bundleをオフラインで閲覧できるようにする

## Background

次の着手対象、依存停止、確認待ち、受入完了の違いを一覧から根拠まで確認する必要がある。

参照要件　[REQ-12 単一HTMLと公開範囲](../planning/update-1.2.md#req-12)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

generate_dashboard.py の表示と操作、HTMLの合成試験、ブラウザーでの確認表。

## Tasks

- [ ] 上部にプロジェクト・生成日時・計画書数・未着手／進行中／確認待ち数・完了／総Bundle数を表示し、件数から該当一覧へ移動できるようにする。
- [ ] 左ナビと4画面を作る。概要に着手候補・停止・確認・警告、計画書に題名・目的・原文・関連、Issueに状態・優先度・依存・所属・確認手順、Bundleに目的・リスク・状態別進捗・次のIssue・候補と完了を表示する。

## Done Criteria

- [ ] ID・件名検索と状態・リスクの絞り込みを詳細から戻っても保持し、関連する詳細間を移動できる。
- [ ] 単一ファイルをネットワークなしで直接開き、狭幅とキーボードで主要操作を確認する。未実施の環境は明記する。

## Notes

---
id: ISSUE-0014
status: open
priority: A
area: workflow
depends_on: [ISSUE-0008, ISSUE-0013]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0014 Bundleの検証・記録・取り込みの担当を統一する

## Background

READMEと実行・公開スキルの責務が食い違い、二重commitや未検証のクローズにつながる。

参照要件　[REQ-10 検証・記録・公開](../planning/update-1.2.md#req-10)

所属　[BUNDLE-05](bundles/BUNDLE-05-workflow.md)

## Scope

README.md、rules/git-workflow.md と複製、実行・公開スキル、公開スキルの agents/openai.yaml。

## Tasks

- [ ] v1 Bundleは実行スキルが検証・履歴・変更記録・対象限定commitを担当する。ローカルと作業ブランチ経由の手順、取り込み後の再監査をそろえる。
- [ ] 監査・候補検討・起票・実装・公開を区別する。regression を未設定・実行不能・実行失敗に分ける。

## Done Criteria

- [ ] 未設定と実行不能は代替試験と未検証範囲を残し、失敗はクローズを止める。既定ブランチへのpushは「取り込んでOK」の後に限る。
- [ ] pre-v1で自動commitせず、公開スキルでBundleを再commitしない。共通規則に特定ブランチ・端末・アプリを固定しない。

## Notes

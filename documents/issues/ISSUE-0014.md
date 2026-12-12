---
id: ISSUE-0014
status: done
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

- [x] v1 Bundleは実行スキルが検証・履歴・変更記録・対象限定commitを担当する。ローカルと作業ブランチ経由の手順、取り込み後の再監査をそろえる。
- [x] 監査・候補検討・起票・実装・公開を区別する。regression を未設定・実行不能・実行失敗に分ける。

## Done Criteria

- [x] 未設定と実行不能は代替試験と未検証範囲を残し、失敗はクローズを止める。既定ブランチへのpushは「取り込んでOK」の後に限る。
- [x] pre-v1で自動commitせず、公開スキルでBundleを再commitしない。共通規則に特定ブランチ・端末・アプリを固定しない。

## Notes

### 2026-12-12

- `README.md`、`rules/git-workflow.md`、両スキルと公開用UIを照合。v1の履歴・変更記録・commitは実行スキルだけが担当し、既定ブランチと作業ブランチの両方で取り込み後に再監査する。pre-v1の自動commitは行わない。
- 全体回帰の未設定・実行不能は理由、代替結果と未検証範囲を残し、実行失敗なら引き渡し停止と判断表で照合した。`tests/test_repository.py` 6件、`tests/test_audit.py` 38件合格。Git規則の正本と両スキルの複製をバイト単位で比較した。

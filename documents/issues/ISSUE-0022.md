---
id: ISSUE-0022
status: open
priority: B
area: release
depends_on: [ISSUE-0021]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0022 互換性に応じた版・変更履歴・導入案内を確定する

## Background

配布版と適用規則版を混同すると、既存の利用先に不要な移行を求めることになる。

参照要件　[REQ-13 互換性と版管理](../planning/update-1.2.md#req-13)

所属　[BUNDLE-07](bundles/BUNDLE-07-release.md)

## Scope

VERSION、CHANGELOG.md、README.md、config.example.json と最終検査。配布先への適用やpushは対象外。

## Tasks

- [ ] 互換性を確認した場合は配布版1.2.0を候補とし、rules_version は文字列の1を維持する。破壊的変更が必要なら先に影響と別の移行案を示す。
- [ ] 導入側の任意設定、旧スキル一式と設定の復元方法、台帳を巻き戻さない手順を記し、更新後に計画書の3検査を再実行する。

## Done Criteria

- [ ] 版・変更履歴・設定例が一致し、変更前後の版、結果、未実施範囲、同期の追加・変更・削除予定、復元手順を報告できる。
- [ ] 公開物に個人設定や利用先データを含めない。実環境への同期、push、公開は実行していない。

## Notes

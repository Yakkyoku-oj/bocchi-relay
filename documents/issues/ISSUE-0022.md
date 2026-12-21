---
id: ISSUE-0022
status: done
priority: B
area: release
depends_on: [ISSUE-0021]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-13
---

# ISSUE-0022 互換性に応じた版・変更履歴・導入案内を確定する

## Background

配布版と適用規則版を混同すると、既存の利用先に不要な移行を求めることになる。

参照要件　[REQ-13 互換性と版管理](../planning/update-1.2.md#req-13)

所属　[BUNDLE-07](bundles/BUNDLE-07-release.md)

## Scope

VERSION、CHANGELOG.md、README.md、config.example.json と最終検査。配布先への適用やpushは対象外。

## Tasks

- [x] 互換性を確認した場合は配布版1.2.0を候補とし、rules_version は文字列の1を維持する。破壊的変更が必要なら先に影響と別の移行案を示す。
- [x] 導入側の任意設定、旧スキル一式と設定の復元方法、台帳を巻き戻さない手順を記し、更新後に計画書の3検査を再実行する。

## Done Criteria

- [x] 版・変更履歴・設定例が一致し、変更前後の版、結果、未実施範囲、同期の追加・変更・削除予定、復元手順を報告できる。
- [x] 公開物に個人設定や利用先データを含めない。実環境への同期、push、公開は実行していない。

## Notes

### 2026-12-13

- 配布版を 1.1.0 から 1.2.0 に更新。`VERSION`・`CHANGELOG.md`・`README.md`・`config.example.json` の表記を照合し、雛形と本製品の `rules_version` は文字列の `1` を維持。既存の設定は継続利用可能で、[導入と復元](../../README.md#110-からの更新) に任意の開始番号と切り戻し手順を記載した。
- 一時領域で実際の 1.1.0（`d9eefc4`）から 1.2.0 の4スキルに更新し、旧版一式と設定例を復元。管理マーカーを含むファイル、旧設定、監査結果が更新前と一致し、合成台帳に変化なし。
- 更新後の `python -B -m unittest discover -s tests` は119件合格、`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は4スキルで追加13・変更13・削除0。対象別の追加／変更は起票2／3、実行5／5、初期化1／3、公開5／2。
- [確認表](../../tests/compatibility.md) に判断と未検証範囲を記録。利用者確認待ち0件。実環境への同期、実データの移行、push・公開は行っていない。リスク宣言は有効な「なし」で、変更範囲は試験・説明・版情報のため独立照合の対象外。
- 2026-12-21 [履歴移行に伴う参照訂正](ISSUE-0038.md)　更新・復元試験の基点（1.1.0）は署名済み履歴の `b895d36427ab` を参照する。旧版とのツリー一致を確認した。

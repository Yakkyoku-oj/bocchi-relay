---
id: ISSUE-0005
status: done
priority: A
area: governance
depends_on: [ISSUE-0004]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0005 新規初期化と既存台帳の移行を分ける

## Background

既存Issueが複数あると初期化後に未所属が残る。設定の生成関数は移行処理とも共有されている。

参照要件　[REQ-04 初期化と移行](../planning/update-1.2.md#req-04)

所属　[BUNDLE-03](bundles/BUNDLE-03-handoff.md)

## Scope

initialize_governance.py、migrate_to_v1.py、rules/templates/、初期化・起票スキル、tests/test_repository.py と tests/test_migrate.py。

## Tasks

- [x] 雛形と生成関数に depends_on: [] をそろえ、依存なしと Risk: なし を確認してから確定する手順を示す。
- [x] 新規の空台帳では開始番号1を候補にする。既存Issueや移行時は遡及を避け、未所属が残る計画は適用前に提示して誤った成功を防ぐ。

## Done Criteria

- [x] Issue 0件、1件、複数件、既存Bundle、既存v1、pre-v1移行を合成データで検証し、採番・履歴・状態を勝手に変えない。
- [x] README、TEMPLATE、Master、governance.json の雛形が適切な引数で生成結果と一致し、明示・検出した既定ブランチを尊重する。

## Notes

### 2026-12-12

- `tests/test_repository.py` 6件、`tests/test_migrate.py` 9件、`tests/test_baseline.py` 6件が合格。空台帳で開始番号1・明示した trunk・再適用時の無変更、移行で検出した master・既存v1の再移行拒否・履歴と改行の保持を確認した。
- `rules/templates/` の4ファイルを生成結果と照合。既存1件は依存やリスクを確認して初期Bundleを作成できる。複数件の未所属は dry-run と適用の両方で対象IDを示して書き込み前に停止し、既存Bundleの欠落・重複も検出する。`docs/` を含めて合成台帳のみ使用した。
- 一時領域に初期化・実行スキルを個別に複製し、別の合成プロジェクトから起動した。新規初期化、雛形から作ったIssueの個別監査、内容が異なる既存v1への再適用拒否と全ファイルの保持を確認した。

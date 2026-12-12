---
id: ISSUE-0005
status: open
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

- [ ] 雛形と生成関数に depends_on: [] をそろえ、依存なしと Risk: なし を確認してから確定する手順を示す。
- [ ] 新規の空台帳では開始番号1を候補にする。既存Issueや移行時は遡及を避け、未所属が残る計画は適用前に提示して誤った成功を防ぐ。

## Done Criteria

- [ ] Issue 0件、1件、複数件、既存Bundle、既存v1、pre-v1移行を合成データで検証し、採番・履歴・状態を勝手に変えない。
- [ ] README、TEMPLATE、Master、governance.json の雛形が適切な引数で生成結果と一致し、明示・検出した既定ブランチを尊重する。

## Notes

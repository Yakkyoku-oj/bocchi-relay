---
id: ISSUE-0037
status: done
priority: B
area: discovery
depends_on: [ISSUE-0036]
source:
  - documents/planning/issue-boundaries.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0037 順序変更と再開を検証し起票スキルを更新する

## Background

[検証と配布](../planning/issue-boundaries.md#検証と配布) ／ [BUNDLE-12](bundles/BUNDLE-12-issue-boundaries.md)

## Scope

合成入力での原文照合・監査と版の更新。実環境の同期は配布先で別に行う。

## Tasks

- [x] 読み直し、順序の入替、原文の一部変更の試験を追加する。
- [x] 保留を含む複数の所属構成で監査と着手判定を確認する。
- [x] 版と変更記録を更新し、同期対象と回帰結果を照合する。

## Done Criteria

- [x] 対応を保持する場合と再確認が必要な場合を区別でき、書き換えのない検査で実行順と保留を維持できる。

## Notes

2026-12-13　Windowsの既定文字コードでは既存の存在しないパスの試験で子プロセスのエラーを読めなかった。親子を PYTHONUTF8=1 に統一して再実行。test_document_issue_manager.py 18件、test_audit.py 39件合格。[原文の並べ替えと再開の判定](../planning/issue-boundaries.md#順序と再開の確認)を記録した。

- `python -B -m unittest discover -s tests` 全129件合格。`python -B scripts/check_public.py` 検出0件。既存の依存記載警告は維持。
- `scripts/sync_skills.py --target codex --diff` で全体と起票スキル単体を確認した。単体の差分は判断手順の追加とスキル本文の変更だけで削除なし。別のスキルは対象外。配布版1.2.1、運用規則v1を維持。

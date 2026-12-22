---
id: ISSUE-0023
status: done
priority: A
area: operations
depends_on: []
source:
  - README.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0023 コミットの個人メールを保護する

## Background

利用者依頼「bocchi-for-loop自体のコミットルールにもそれを適用する」。[公開前の検査](../../README.md#公開前の検査) はファイルだけを対象とする。

## Scope

Bundle 内外の Git 規則と配布用複製。既存履歴の置換は別の管理操作とする。

## Tasks

- commit 前後と push 前の確認手順を統一する。

## Done Criteria

- 作成者とコミッターの個人メールや未確認の送信履歴を検出したら停止し、個人設定を配布しない。

## Notes

- 依存なし。
- 2026-12-13 [Git 規則](../../rules/git-workflow.md#メールアドレスの保護) と両スキルの複製は同一。git var で両方の公開用アドレスを確認した。
- python -B -m unittest discover -s tests は初回に子プロセスの文字コードで1件失敗。PYTHONIOENCODING=utf-8、PYTHONUTF8=1 で119件合格。python -B scripts/check_public.py は検出0件。python -B scripts/sync_skills.py --target codex --diff はエラーなし。同期と既存履歴の変更は対象外。

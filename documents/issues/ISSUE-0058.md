---
id: ISSUE-0058
status: done
priority: A
area: operations
depends_on: [ISSUE-0052, ISSUE-0057]
source:
  - documents/issues/_candidates/review-post-bundle20.md#配布対象と公開検査
  - scripts/sync_skills.py
  - scripts/shared_files.py
  - scripts/check_public.py
  - tests/test_shared_sync.py
  - documents/guides/installation.md
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0058 配布対象を選別し、配置予定の内容を検査してから同期する

## Background

Git の無視対象と同期元の列挙条件が異なるため、検査外のログなどが配布物に混ざり得る。

## Scope

配布元の選別、正本から組み立てた配布内容の公開検査と同期。既存の同期先を一律に掃除しない。

## Tasks

- [x] Git の有無にかかわらず使える配布基準を定め、無視されたログ・一時ファイル・個人設定・リンク・未知の追加ファイルと必要な新規資材の扱いを明示する。
- [x] 共通ファイルの正本を反映した相対パスとバイト列を確定し、差分表示・公開検査・配置で共有する。除外理由を安全に案内し、検出・検査不能時は全対象の書込み前に停止する。

## Done Criteria

- [x] 合成した Git 管理下と Git なしの配布物で、除外物は配布されず必要な同梱物と単独利用を維持する。古いコピーと異なる正本にも検査が適用される。
- [x] 単体・全件・両環境で計画と配置が一致する。検査失敗時は同期先・退避先を変更せず、検出値を差分やエラーに露出しない。既存の所有判定・退避・復元試験も通す。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#配布対象と公開検査) に基づく。[BUNDLE-22](bundles/BUNDLE-22-sync-scope.md) で検証する。

- 2026-12-30 [同期処理](../../scripts/sync_skills.py) で登録資材と共通正本の内容を確定し、[公開検査](../../scripts/check_public.py) と配置で共有した。[配布試験](../../tests/test_shared_sync.py) で Git あり・なし、単体・全件、両環境、未登録資材、正本の禁止語、リンク、検査不能時の無変更を確認。UTF-8 で同期25件、公開検査19件合格。Codex 向け dry-run は追加1・変更5・削除0、適用なし。

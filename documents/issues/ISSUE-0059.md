---
id: ISSUE-0059
status: done
priority: A
area: operations
depends_on: [ISSUE-0050]
source:
  - documents/issues/_candidates/review-post-bundle20.md#同期先の重複
  - scripts/sync_skills.py
  - scripts/bocchi_config.py
  - tests/test_sync_skills.py
  - documents/guides/maintenance.md
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0059 同じ実体を指す同期先を計画段階で拒否する

## Background

複数の環境が同じ配置先を指すと、同じスキルの新規配置が2件計画され、適用途中で前提が変わる。

## Scope

同期先の解決と全対象の事前検査。配布元の選別とは独立して検証し、利用者設定は自動変更しない。

## Tasks

- [x] 設定の対象重複と別名で同じ場所を指すケースを、未作成と既存のパスで判定する。OS の大小文字・リンクの扱いと既存の配置先・復旧領域・退避先の保護を考慮する。
- [x] 重複時は dry-run でも適用時でも対象と対処を示して非0で停止し、正常な別々の同期先は従来どおり使えるようにする。

## Done Criteria

- [x] 同一パス、相対・絶対表記、重複指定、可能な環境での別名を合成し、先行先も含めファイル・マーカー・作業領域・退避先への書込みが0件と確認する。
- [x] 別々の両環境への適用、管理外・別所有の拒否、故障時の復旧と再実行を確認する。実行不能な OS 固有条件は明示する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#同期先の重複) に基づく。[BUNDLE-22](bundles/BUNDLE-22-sync-scope.md) で検証する。

- 2026-12-30 [同期先の検査](../../scripts/sync_skills.py) と [復旧手順](../guides/maintenance.md) を更新。[同期試験](../../tests/test_sync_skills.py) で既存・未作成、重複指定、相対・絶対、大文字小文字、Windows ジャンクションを確認。両環境の隔離配置・復元と再試行を含め27件合格。Windows のディレクトリシンボリックリンクは作成できず、ジャンクションで代替。ほかの OS は未実施。
- UTF-8 で `python -B -m unittest discover -s tests` 176件合格、`python -B scripts/check_public.py` 検出・検査不能0件。Codex 向け `--diff` は追加1・変更5・削除0。実環境への適用なし。
- 2026-12-30 独立照合（Codex の適用候補第1位）が両 Issue の完了条件、同期と公開検査の差分、試験と導入・復旧資料を確認。重複した CLI 指定で対象名が出ない指摘に対応し、dry-run と適用の試験を追加。全体回帰176件再合格、公開検査0件、再照合で解消を確認。

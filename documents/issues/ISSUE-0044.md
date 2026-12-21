---
id: ISSUE-0044
status: done
priority: A
area: operations
depends_on: [ISSUE-0043]
source:
  - documents/issues/bundles/BUNDLE-14-getting-started.md
  - README.md
  - scripts/sync_skills.py
  - config.example.json
  - skills/implementation-governance-init/SKILL.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0044 初めて使う人向けの導入手順を作る

## Background

[スキルの同期](../../README.md#スキルの同期) にコマンド例はあるが、配布元の取得から使える状態の確認までを順に追える案内が必要。

## Scope

現行版の取得、スキルの導入と動作確認を独立した Markdown にまとめる。利用先の初期化からは [チュートリアル](ISSUE-0045.md) で扱う。

## Tasks

- [x] Python 3.10 以上、Git、Codex または Claude Code の前提と、配布元を取得して実行する場所を示す。両環境の同期対象と設定先、必須操作と任意設定を区別する。
- [x] [同期スクリプト](../../scripts/sync_skills.py) の差分確認、対象を選んだ適用、再確認を順に示す。管理外の同名スキルや予期しない削除があれば適用前に止める方法を示す。

## Done Criteria

- [x] 空の一時同期先で手順を試し、確認だけでは書き込まず、適用後に必要なスキルがそろい、再確認で変更予定がないことを再現できる。
- [x] 導入完了の判断方法と次に開く利用先の作業場所が分かる。利用者の実環境への同期や個別設定の上書きを伴わずに検証した結果を残す。

## Notes

- [BUNDLE-14 の依頼と範囲](bundles/BUNDLE-14-getting-started.md#依頼と範囲) に基づく。
- 2026-12-21 [導入手順](../guides/installation.md) を追加。利用者設定と同期先を一時領域に分離し、Codex・Claude Code の各対象で `--diff` → `--apply` → `--diff` を実行。各5件が new から unchanged になり、確認時の書き込みは0件。管理外の同名スキルは unmanaged・終了2で無変更。実際のエージェント環境には適用していない。

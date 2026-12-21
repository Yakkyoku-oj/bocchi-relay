---
id: ISSUE-0047
status: done
priority: A
area: operations
depends_on: [ISSUE-0044, ISSUE-0045, ISSUE-0046]
source:
  - documents/issues/bundles/BUNDLE-14-getting-started.md
  - README.md
  - documents/issues/ISSUE-0022.md
  - documents/issues/ISSUE-0043.md
  - rules/git-privacy-signing.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0047 README から旧版の説明を除き、3文書へ案内する

## Background

[README](../../README.md) の冒頭、運用フロー、更新・復元、メール保護の各節に旧版向けの説明が分散している。初めて読む人が現行版の使い方を選べるようにする。

## Scope

README 全体の整理、案内先と既存参照の整合確認、導入から結果比較までの通し検証。過去の記録や互換機能を削除しない。

## Tasks

- [x] 旧版からの更新、切り戻し、pre-v1 の移行、旧構成の補足を README 全体から除く。現行の任意設定、実際に使う設定パスと管理用ファイル名、メール保護の選択肢と署名、公開前の注意を維持する。
- [x] README 冒頭から導入手順、チュートリアル、実行結果サンプルへ用途を添えた相対リンクを張る。各文書からも次の手順や対応する実行例に移れるようにする。
- [x] 削除する見出しへの参照元を検索する。過去の更新・復元手順は README の外で参照できるようにし、追記専用の記録を維持しながらリンク切れを防ぐ。

## Done Criteria

- [x] README の表示から旧版向け説明がなくなり、現行の導入に必要な情報を確認できる。3文書への直接リンク、文書間のリンク、既存の参照先を見出しまで検査する。
- [x] 新しい一時環境で README から順にたどり、導入、利用先への適用、結果比較まで追加の非公開資料なしで再現できる。通し検証の結果と参照元への対応を Notes に残す。

## Notes

- [BUNDLE-14 の依頼と範囲](bundles/BUNDLE-14-getting-started.md#依頼と範囲) に基づく。
- 2026-12-21 [README](../../README.md#はじめに) 冒頭に3文書を案内。更新・復元の説明を [運用資料](../guides/maintenance.md) に分離し、過去の記録4件が参照する位置に資料へのリンクを残した。README とガイド、台帳、README への参照を含む94件のローカルリンクと見出しを照合。リンク切れなし。
- 2026-12-21 新しい一時クローンに今回の文書を反映。README のリンクから導入手順を読み、両同期先を隔離してコマンドを実行。教材の初期ファイル、初期化、起票、監査、テスト、ローカル引き渡しを再現し、[実行例](../guides/results.md) と一致。エージェントへの依頼文は説明例で、実アカウントへの導入や外部送信は行っていない。
- 2026-12-21 `python -B -m unittest discover -s tests` は131件合格、`python -B scripts/check_public.py` は検出0件。既存の ISSUE-0023 の depends_on 未記載警告は対象外。文書のみでリスク区分なし。

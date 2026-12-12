# bocchi-for-loop マスター実装指示書

この文書は現在位置・共通規則・状況（自動生成）だけを置き、1万字以内に保つ。過去の経緯は `documents/issues/history/YYYY-MM.md` に追記する。

## 現在位置

- Current Bundle: [BUNDLE-01](bundles/BUNDLE-01-baseline.md)
- Current Issue: [ISSUE-0001](ISSUE-0001.md)
- 次の作業: [更新計画](../planning/update-1.2.md)と[要件対応表](_candidates/review-1.2.md)を確認し、実装指示後に変更前の検証を始める。

## ドキュメントルート

- 採用ルート: `documents`
- Issue 管理: `documents/issues/`（Bundle は `bundles/`、履歴は `history/`、設定は `governance.json`）
- Changelog: `documents/changelogs/`

`documents/` が存在する場合は標準ルートとして優先し、ない場合だけ `docs/` を互換ルートとして使用する。両方を混在させず、既存文書を自動移行しない。

## 共通規則

1. `ISSUE-*.md` を要件、依存関係、status、Done Criteria の正本とする。
2. Bundle は Issue の実装順序、Entry Conditions、Exit Conditions、handoff を定義する。
3. 着手時は対象 Issue だけを `in_progress` にし、検証結果を Notes に要点と証拠パスで追記する。
4. Issue 本文・Notes・`issues/history/` は追記のみとする。Master の「現在位置」と生成領域は置き換えて更新し、経緯を Master に書かない。
5. 1 Bundle の完了ごとに commit する。既定ブランチへの push と取り込みは、利用者の「取り込んでOK」の後だけ行う。
6. 実装と自動回帰が終わり、利用者の実機・実サイト確認だけが残る Issue は `status: blocked`・`blocked_reason: user_acceptance` とし、Notes に確認手順と期待結果を書く。
7. 件数と一覧は手で書かず、監査スクリプトの `--update-master` で生成する。

## 状況（自動生成）

<!-- bocchi:generated:start -->
- 適用版: v1
- Issue: 22件（open 22）
- Bundle: 7件（完了 0）
- 次の ready Bundle: BUNDLE-01

### 未完了 Bundle

| Bundle | 完了／所属 | リスク区分 |
|---|---|---|
| BUNDLE-01 変更前の基準と再現データを整える | 0/1 | recovery |
| BUNDLE-02 依存・所属・リスクの監査を修正する | 0/3 | — |
| BUNDLE-03 初期化・引き渡し・受入の判定を統一する | 0/4 | data-migration, storage |
| BUNDLE-04 原文から起票までの対応を保つ | 0/3 | storage |
| BUNDLE-05 委任・独立レビュー・Gitの責務を整える | 0/5 | permission |
| BUNDLE-06 オフライン開発ダッシュボードを生成する | 0/4 | storage, recovery, permission |
| BUNDLE-07 互換性を検証し次期版を整える | 0/2 | — |

### 利用者の確認キュー

- なし

### blocked

- なし
<!-- bocchi:generated:end -->

## 実行

Bundle の監査、実装、検証、Issue Notes の更新、commit は `execute-implementation-bundle` が行う。

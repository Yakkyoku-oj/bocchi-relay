---
id: ISSUE-0045
status: done
priority: A
area: operations
depends_on: [ISSUE-0044]
source:
  - documents/issues/bundles/BUNDLE-14-getting-started.md
  - README.md
  - skills/implementation-governance-init/SKILL.md
  - skills/document-issue-manager/SKILL.md
  - skills/execute-implementation-bundle/SKILL.md
  - rules/git-workflow.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0045 サンプルプロジェクトに適用するチュートリアルを作る

## Background

[運用フロー](../../README.md#運用フロー) を読んだ人が、何を依頼するとどのファイルが変わり、どこで自分が確認するかを体験できるようにする。

## Scope

[導入後](ISSUE-0044.md) のスキルを、配布元とは別の小さな Git プロジェクトに適用する Markdown 教材。ひとつの機能変更を最初から引き渡しまで追う。

## Tasks

- [x] 例として Python の小さな挨拶コマンドに名前指定を追加する。初期ファイル、開始時の動作、依頼文、受入条件、テスト方法を示し、外部サービスなしで例を用意できるようにする。
- [x] [初期化](../../skills/implementation-governance-init/SKILL.md) の計画確認と適用、要件からの Issue・Bundle 作成、監査、実行、テスト、引き渡しまで、作業場所・利用者の入力・エージェントの操作・確認箇所を対応付ける。
- [x] 実装依頼と取り込み承認の違いを示す。承認前の停止位置と、承認後に確認する送信先・差分を説明する。

## Done Criteria

- [x] 別の一時リポジトリで掲載手順を試し、指定した名前が反映され、名前を省略した場合の既存動作も保たれることをテストで確認できる。
- [x] 生成された台帳、変更箇所、検証と引き渡しの状態をたどれる。実際の外部送信なしで完走でき、[実行例](ISSUE-0046.md) に使う入力と確認時点が明確である。

## Notes

- [BUNDLE-14 の依頼と範囲](bundles/BUNDLE-14-getting-started.md#依頼と範囲) に基づく。
- 2026-12-21 [チュートリアル](../guides/tutorial.md) の初期ファイルとコマンドを一時 Git リポジトリで検証。初期化と監査は同梱モジュールの読込に必要なスクリプトの場所を残す `-E -s -X utf8 -B` で実行。初期化で生成されない AGENTS.md を教材に含め、警告なし。名前指定の失敗を確認後、変更して2件合格。引き渡し候補とローカル commit、作業ツリーの差分なしを確認。外部送信なし。

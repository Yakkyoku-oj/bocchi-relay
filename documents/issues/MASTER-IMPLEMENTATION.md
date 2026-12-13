# bocchi-for-loop マスター実装指示書

この文書は現在位置・共通規則・状況（自動生成）だけを置き、1万字以内に保つ。過去の経緯は `documents/issues/history/YYYY-MM.md` に追記する。

## 現在位置

- Current Bundle: `未選択`
- Current Issue: `なし`
- 次の作業: [BUNDLE-10](bundles/BUNDLE-10-email-signing.md) の実装依頼後に着手条件を確認する。取り込み後に [BUNDLE-11](bundles/BUNDLE-11-repository-privacy.md) で実環境への適用を扱う。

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
- Issue: 35件（open 10・done 25）
- Bundle: 11件（完了 9・引き渡し候補 9）
- 次の ready Bundle: BUNDLE-10

### 未完了 Bundle

| Bundle | 完了／所属 | 引き渡し候補 | リスク区分 |
|---|---|---|---|
| BUNDLE-10 メール保護の選択と GPG 署名・履歴移行 | 0/5 | いいえ | data-migration, recovery, permission |
| BUNDLE-11 このリポジトリのメール保護・GPG 署名と main の履歴移行 | 0/5 | いいえ | data-migration, storage, recovery, permission |

### 利用者の確認キュー

- なし

### blocked

- なし
<!-- bocchi:generated:end -->

## 実行

Bundle の監査、実装、検証、Issue Notes の更新、commit は `execute-implementation-bundle` が行う。

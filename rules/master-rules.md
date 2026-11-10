# Master の共通規則

`<doc-root>/issues/MASTER-IMPLEMENTATION.md` は、ローカル Issue を Bundle 単位で実装するための統括文書。

## ドキュメントルート

`<project-root>/documents` があれば標準ルートとして使い、ない場合だけ `docs` を互換ルートとして使う。両方を混在させず、既存文書を自動移行しない。

## 正本と更新規則

1. `ISSUE-*.md` を要件、依存関係、status、Done Criteria の正本とする。
2. Bundle は Issue の実装順序、Entry Conditions、Exit Conditions、handoff を定義する。
3. 着手時は対象 Issue だけを `in_progress` にし、検証結果を Notes に追記する。
4. 既存の Master、Issue、Bundle、README、テンプレートを上書きしない。
5. commit、push、公開は明示的に依頼された場合だけ行う。

## 実行

Bundle の監査、実装、検証、Issue Notes の更新は `execute-implementation-bundle` が行う。

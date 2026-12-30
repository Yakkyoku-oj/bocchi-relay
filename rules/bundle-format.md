# Bundle の形式

ファイル名は `<doc-root>/issues/bundles/BUNDLE-NN-<slug>.md`。`BUNDLE-NN` が Bundle ID になる。

```markdown
# BUNDLE-01 タイトル

Risk: なし

## 目的

## Issues

1. [ISSUE-0001](../ISSUE-0001.md) 概要
2. [ISSUE-0002](../ISSUE-0002.md) 概要

## Entry Conditions

## Exit Conditions

## Handoff
```

- 新規の Bundle では `Risk:` を1行だけ書く。`data-migration`、`storage`、`recovery`、`permission` から選び、複数は `,` で区切る。該当しないことを確認した場合だけ `Risk: なし` と書く。リスク区分のある Bundle は完了時に独立照合を行う。
- 旧表記の `リスク区分`、全角コロン、読点区切り、`none` と `-`（なし）も読み取る。省略・空欄・未知区分・重複・「なし」と区分の混在は [適用境界](master-rules.md) に従って診断する。監査の `risk_status` が `valid` 以外なら、`risk` が空でも独立照合を省けるとは判断しない。原文と作業範囲を確認する。
- Bundle ID は2桁以上（`BUNDLE-07`、`BUNDLE-113`）。
- 所属 Issue は `## Issues` の直下に番号付きリンク `N. [ISSUE-NNNN](../ISSUE-NNNN.md)` で書く。次の見出しまでを対象とし、他の節、コード例やコメント内のリンクを数えない。説明用のリンクは別の節に置く。
- 旧文書で所属を別の節に置いた場合は、所属先を確認して正式な節に移す。所属が0件、重複、参照先欠落のいずれかなら、開始番号を問わず監査エラーになる。監査は原文を自動修正しない。
- 1つの Issue は1つの Bundle だけに所属する。
- 所属リンクの表示 ID、リンク先のファイル名、先頭のメタデータの `id` は一致させる。旧台帳でも `../ISSUE-0001.md` に相当する相対表記（`./`、節への参照、URL エンコードを含む）を使える。別のファイルやリンク経由の参照は認めない。不一致が出たら指摘行を原文・履歴と照合し、正しい ID と参照先を確かめてから修正し、再監査する。自動改名や再採番は行わない。
- 所属に不整合がなく、全所属 Issue が `done` または `wont_do` なら完了と数える。後続の依存を満たすのは `done` だけ。
- 有効な所属で、完了または残る全件が利用者確認待ち（`blocked` かつ `blocked_reason: user_acceptance`）なら引き渡し候補とする。それ以外の未完了状態、未知の状態、所属不正があれば候補外とする。検証、独立照合、commit、push の実績は別途確認する。

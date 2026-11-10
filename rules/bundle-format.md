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

- `Risk:` にはリスク区分を書く（`data-migration`、`storage`、`recovery`、`permission` のいずれか。複数は `,` 区切り。なければ `なし`）。リスク区分のある Bundle だけ、完了時に独立照合を行う。
- Bundle ID は2桁以上（`BUNDLE-07`、`BUNDLE-113`）。
- 所属 Issue は `## Issues` の番号付きリスト `N. [ISSUE-NNNN]` で書く。監査スクリプトはこの行だけを所属として数える。
- 1つの Issue は1つの Bundle だけに所属する。
- Bundle の完了は文書の記述からではなく、所属 Issue の status がすべて `done` であることから判断する。

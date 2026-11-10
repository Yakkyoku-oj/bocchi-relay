# ローカル Issue 管理

このディレクトリは、GitHub Issues を使用しない実装タスクを Markdown で管理する。

## ステータス

- `open`: 未着手
- `in_progress`: 実装中
- `blocked`: 前提条件または意思決定待ち
- `done`: 完了
- `wont_do`: 実施しない

`blocked` には frontmatter の `blocked_reason` で理由を付ける（`user_acceptance`: 利用者の実機・実サイト確認待ち、`external`: 外部要因、`decision`: 判断待ち、`dependency`: 前提作業待ち）。

Issue の要件・依存関係・Done Criteria を正本とし、Bundle は実装順序と引き継ぎを定義する。件数と一覧は Master の生成領域にあり、手で書かない。過去の記録は `history/YYYY-MM.md` に追記する。

---
id: ISSUE-0036
status: done
priority: B
area: discovery
depends_on: [ISSUE-0011]
source:
  - documents/planning/issue-boundaries.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0036 異なる規模の要件を原文から検収先まで照合する

## Background

[起票時の判断](../planning/issue-boundaries.md#起票時の判断) ／ [BUNDLE-12](bundles/BUNDLE-12-issue-boundaries.md)

## Scope

起票スキルと付属のレビュー手順。候補検出と台帳形式は維持する。

## Tasks

- [x] 規模・依存・失敗の影響を調べてから境界を選ぶ手順を起票前に接続する。
- [x] 案の反証、中断後の再開、同じ未解決点が続く場合の対処を明記する。

## Done Criteria

- [x] 合成した依頼で維持・分割・集約の理由と、元の条件から実際の検収先までを説明できる。
- [x] 同じ項目数でも正当な案を残し、例外を落とした案は反映前に退けられる。

## Notes

2026-12-13　[合成例の判定表](../planning/issue-boundaries.md#起票案の照合)で本文の誤り、再開先の相違と不明形式の上書きを照合した。既存の台帳形式は維持。[判断手順](../../skills/document-issue-manager/references/boundary-review.md)へのリンク・構成を含む test_repository.py の6件が合格。

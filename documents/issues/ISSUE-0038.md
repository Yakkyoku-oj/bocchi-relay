---
id: ISSUE-0038
status: done
priority: A
area: operations
depends_on: [ISSUE-0033]
source:
  - documents/issues/bundles/BUNDLE-13-private-migration.md
  - documents/issues/ISSUE-0033.md
  - rules/master-rules.md
  - tests/compatibility.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0038 旧コミット参照を署名済み履歴に対応させる

## Background

[公開前監査](bundles/BUNDLE-13-private-migration.md#監査の根拠) で、旧版の比較元を示す短縮 ID が旧メールを含むコミットを指していた。

## Scope

現在の参照の訂正と過去版の調査。既存のコミットや署名は変更しない。

## Tasks

- [x] [ISSUE-0001](ISSUE-0001.md)、[ISSUE-0021](ISSUE-0021.md)、[ISSUE-0022](ISSUE-0022.md)、[互換性確認表](../../tests/compatibility.md) の4か所から調査を始め、全履歴の文書・本文にある同種の参照を洗い出す。
- [x] [非公開の対応表](ISSUE-0033.md#notes) と各時点のツリー・版・親子関係を照合する。Issue の Notes には対象箇所と正しい参照先を追記し、互換性確認表の比較元を訂正する。

## Done Criteria

- [x] 全参照について移行後の比較元が一意に解決し、同じ検証を再現できる。旧 ID を新たに記載せず、過去の作業意図と検証結果を維持する。
- [x] 不明な対応や衝突は推測で補わない。過去版を含む旧 ID の検査対象を非公開で確定し、[直接取得の検査](ISSUE-0041.md) に渡す。

## Notes

- 訂正は新しい変更として引き渡す。古い記録を消すための再署名・履歴置換は対象外。
- 2026-12-21 非公開の対応表17組について署名移行前後のツリーと親子関係を照合。全履歴の文書・本文から短縮参照2種を確認。1.1.0 の退避基点 `bb9174ca0e4a` と比較元 `b895d36427ab` は一意で、Notes 3件と [確認表](../../tests/compatibility.md) を訂正。完全17件と短縮2件を非公開の検査用一覧に保全。test_compatibility.py は6件合格。

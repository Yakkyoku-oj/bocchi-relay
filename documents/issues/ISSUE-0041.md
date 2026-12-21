---
id: ISSUE-0041
status: done
priority: A
area: operations
depends_on: [ISSUE-0040]
source:
  - documents/issues/bundles/BUNDLE-13-private-migration.md
  - documents/issues/ISSUE-0033.md
  - rules/git-privacy-signing.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0041 移行先で旧コミットを取得できないことを検証する

## Background

通常の clone に旧履歴が含まれなくても、[旧リポジトリでは直接指定で取得できた](bundles/BUNDLE-13-private-migration.md#監査の根拠)。

## Scope

新リポジトリの全 ref・到達可能な履歴と、既知の旧 ID による直接取得を分けて検証する。

## Tasks

- [x] 新しい作業場所に移行先から clone し、意図した main のみがあり、旧コミットと旧メールが到達可能な全オブジェクトに含まれないことを検査する。
- [x] 認証済みの同一条件で移行先の ID と新先端の取得を確認し、移行前の完全 ID 全件と文書に残る短縮 ID を移行先に対して個別照合する。API とコミット画面で旧情報が取得できないことを確認する。

## Done Criteria

- [x] 監査時の17件と短縮2種類を含め、対象数・検査数・旧コミット取得数・判定不能数を記録する。新先端は取得でき、対象に漏れがなく、旧コミット取得・判定不能ともに0件。
- [x] 認証失敗、権限不足、宛先違い、リダイレクト先の不明、制限・通信異常を「存在しない」と扱わない。旧情報の取得や判定不能があれば非公開で停止し、原因解消後に全件再検査する。

## Notes

- 旧リポジトリの管理者が旧リポジトリ自身から取得できることと区別する。旧情報の完全消去は保証しない。
- 2026-12-21 新規 clone は main のみで、全494オブジェクト一致・fsck 合格。署名18件有効、旧コミットと旧メールの混入0件。非公開先にアクセスできる認証で、完全17件・短縮2件の計19件を個別検査。GitHub API は全件 No commit found、コミット画面は全件 Page not found。各検査の前後で新先端の正常取得を確認し、旧情報取得0件・判定不能0件。未ログイン画面の応答は集計対象外。

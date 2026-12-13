---
id: ISSUE-0029
status: done
priority: A
area: operations
depends_on: [ISSUE-0028]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - rules/git-workflow.md
  - https://zenn.dev/airrnot1106/articles/aed5f156e508db
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0029 メール保護・GPG 署名・履歴移行の導入手順書を整備する

## Background

利用者が採用した専用手順書と専用スキルの構成に従い、[参考記事](https://zenn.dev/airrnot1106/articles/aed5f156e508db) を開かずに選択・移行できる手順を残す。

## Scope

`rules/git-privacy-signing.md` を手順の正本とする。[README](../../README.md) は選択と入口、[Git 規則](../../rules/git-workflow.md) は権限と禁止事項を担当する。

## Tasks

- [x] [ISSUE-0026](ISSUE-0026.md) から [ISSUE-0028](ISSUE-0028.md) で整備した案内を統合する。現状確認、GitHub アカウントの設定、リポジトリ単位の noreply、鍵作成・公開鍵登録、自動署名、検証を選択別に記載する。
- [x] 過去分の非公開退避・復元試験、隔離コピーでの置換、新旧照合、承認済み送信、再同期、通常運用への復帰、失敗時の復旧を順に示す。

## Done Criteria

- [x] README から保護なし、今後のみ、過去分も含める場合を選べる。署名だけの導入も可能で、各操作の影響範囲、期待結果、停止条件が分かる。
- [x] 事前作成した候補より既定ブランチが進んだ合成例で、古い候補による上書きを停止し、最新履歴から再作成・再検証して承認を取り直す手順を追える。
- [x] 外部リンクなしでも復旧手順に到達できる。実データ、秘密鍵、パスフレーズを文書・ログに含めない。

## Notes

- 先行 Issue は各機能の案内を整備し、本 Issue で統合と導線確認を行う。実環境の移行は対象外。
- 2026-12-13 [手順書](../../rules/git-privacy-signing.md) へ設定・退避・復元・通常送信への復帰を統合。test_relative_links 合格。合成例で旧先端 A から B に進んだ場合の停止・再作成・再承認、公開許可のみと署名のみの経路を手動照合。

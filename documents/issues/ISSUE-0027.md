---
id: ISSUE-0027
status: done
priority: A
area: operations
depends_on: [ISSUE-0024, ISSUE-0026]
source:
  - README.md
  - rules/git-workflow.md
  - https://zenn.dev/airrnot1106/articles/aed5f156e508db
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0027 GPG 署名と後からの履歴修正に対応する

## Background

利用者要件「後から履歴を書き換えることが可能とする」。[既存の例外](../../rules/git-workflow.md#個人情報を保護するための履歴修正) を拡張し、当初保護しなかった利用者も移行できるようにする。

## Scope

今後の Git 署名設定と、明示的に依頼された過去の本人コミットのメール置換・署名追加。リモート更新は [ISSUE-0028](ISSUE-0028.md) で扱う。

## Tasks

- [x] メール保護と GPG 署名を別々に選べるようにする。公開鍵の UID とコミッターのメールの一致、公開鍵登録、既定署名、ローカル検証と GitHub の Verified 確認を案内する。秘密鍵・パスフレーズを収集せず、公開鍵の他の UID からの露出にも注意する。
- [x] 対象 ref と本人の範囲を確認し、非公開バックアップの復元試験後に隔離コピーで置換する。新旧 ID 対応表、署名・タグ・参照への影響、再検査、停止・復元を手順化する。

## Done Criteria

- [x] メールのみ、署名のみ、両方、既に保護済みのケースを検証する。再署名は移行時点の署名であると明記し、他人の変更を本人名義で署名しない。
- [x] 許可した欄・署名と必然的な ID 変更以外は作者、日時、メッセージ、全ツリー、親子関係、変更順序、問題解決の経路と結果が一致する。漏れ、検証失敗、既存署名の喪失や帰属への影響が未解決なら反映しない。

## Notes

- [利用者指定の記事](https://zenn.dev/airrnot1106/articles/aed5f156e508db) を参照。実環境の変更はこの起票・実装の対象外。
- 2026-12-13 [署名設定](../../rules/git-privacy-signing.md) と [履歴検査](../../skills/git-privacy-signing/scripts/verify_history.py) を追加。[合成試験](../../tests/test_git_privacy.py) 3件合格。Git 同梱 GPG の一時鍵パスを変換後、メールのみ・署名のみ・両方・保護済み、異なる鍵・本文・親の拒否を確認。実際の Verified 表示は BUNDLE-11 で扱う。

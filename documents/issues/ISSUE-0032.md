---
id: ISSUE-0032
status: open
priority: A
area: operations
depends_on: [ISSUE-0031]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0032 本人用 GPG 鍵を作成・登録し、このリポジトリの自動署名を確認する

## Background

今後のコミットと移行対象の本人コミットに、本人が管理する鍵で署名する。

## Scope

GPG 鍵、GitHub への公開鍵登録、リポジトリ単位の署名設定。

## Tasks

- [ ] 既存鍵との重複を調べ、本人の管理下で noreply に対応する署名鍵を用意する。保管・失効時の対処を確認し、全 UID の公開範囲を点検して公開鍵だけを登録する。
- [ ] 対象の署名鍵と自動署名をローカル設定し、main を動かさず隔離環境で署名と検証を試す。

## Done Criteria

- [ ] 本人が選んだ鍵で署名でき、検証に成功する。登録鍵との一致を確認し、秘密鍵・パスフレーズ・失効証明書を台帳やログへ出さない。GitHub 上の Verified は反映後に別途確認する。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。

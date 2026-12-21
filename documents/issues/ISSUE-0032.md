---
id: ISSUE-0032
status: done
priority: A
area: operations
depends_on: [ISSUE-0031]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-21
---

# ISSUE-0032 本人用 GPG 鍵を作成・登録し、このリポジトリの自動署名を確認する

## Background

今後のコミットと移行対象の本人コミットに、本人が管理する鍵で署名する。

## Scope

GPG 鍵、GitHub への公開鍵登録、リポジトリ単位の署名設定。

## Tasks

- [x] 既存鍵との重複を調べ、本人の管理下で noreply に対応する署名鍵を用意する。保管・失効時の対処を確認し、全 UID の公開範囲を点検して公開鍵だけを登録する。
- [x] 対象の署名鍵と自動署名をローカル設定し、main を動かさず隔離環境で署名と検証を試す。

## Done Criteria

- [x] 本人が選んだ鍵で署名でき、検証に成功する。登録鍵との一致を確認し、秘密鍵・パスフレーズ・失効証明書を台帳やログへ出さない。GitHub 上の Verified は反映後に別途確認する。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。
- 2026-12-21 既存の登録鍵とローカルの重複なし。本人の承認後に署名鍵の作成を開始し、端末での保護用パスフレーズ入力待ち。再開時は生成結果を先に照合し、重複作成を避ける。CLI に公開鍵登録権限がないため、本人の設定画面で公開鍵のみ登録し、隔離署名試験後に設定を確認する。
- 2026-12-21 本人が保護用パスフレーズを設定し、GitHub で登録を認証。署名用 UID は本人の noreply のみ。失効証明書の生成を確認。公開鍵の完全な指紋、署名能力、メールとローカル設定を照合し、隔離コミットの自動署名と git verify-commit に成功。グローバル設定は不変。

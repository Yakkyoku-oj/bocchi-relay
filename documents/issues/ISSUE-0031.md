---
id: ISSUE-0031
status: done
priority: A
area: operations
depends_on: [ISSUE-0030]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-21
---

# ISSUE-0031 GitHub のメール保護を有効にして実効設定を確認する

## Background

このリポジトリで本人のメールを公開せず、Web とローカルの両方からコミットを継続する。

## Scope

本人の GitHub メール設定とこのリポジトリの Git 設定。グローバルな Git 設定は変更しない。

## Tasks

- [x] アカウント全体への影響と現状を本人に示し、承認範囲でメール非公開と個人メールを露出するコマンドライン送信のブロックを有効にする。既に有効なら維持する。
- [x] 本人の noreply とローカルの作成者・コミッターの実効値を照合し、必要な場合だけリポジトリ設定を修正する。

## Done Criteria

- [x] 両設定の有効状態と両メール欄の一致を確認でき、個人メールを記録しない。未確認の状態や本人操作が必要な箇所を完了扱いにしない。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。
- 2026-12-21 本人提供の設定画面でメール非公開と CLI 送信時の露出防止がともに有効。アカウント全体の設定は変更せず維持。[実効値検査](../../skills/git-privacy-signing/scripts/inspect_identity.py) で両欄と本人の noreply の一致を確認。

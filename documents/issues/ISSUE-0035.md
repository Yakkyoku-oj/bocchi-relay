---
id: ISSUE-0035
status: open
priority: A
area: operations
depends_on: [ISSUE-0034]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0035 移行後の main で署名付きコミットと通常 push の継続を確認する

## Background

移行後の開発で旧履歴を再導入せず、通常の Bundle 運用へ戻す。

## Scope

ローカル main と追跡先の整合、台帳の保全、通常の送信経路と旧クローンへの対応。

## Tasks

- [ ] 承認した先端を照合し、保全した台帳差分を失わずローカル main と追跡先を新履歴にそろえる。旧履歴をマージしない。旧クローンの再同期と残存コピーの扱いを案内する。
- [ ] 隔離したローカル送信先で移行後の先端から署名付きの通常 commit と fast-forward push を実証する。実リポジトリでは Bundle 引き渡しコミットを使い、試験用の空コミットを追加しない。

## Done Criteria

- [ ] ローカルの通常経路で noreply・自動署名・強制指定なしの送信を確認でき、台帳差分以外の取りこぼしがない。
- [ ] 実際の GitHub への通常 push は引き渡し後の取り込み工程で確認する。送信前の試験と実送信の結果を区別し、未送信を反映済みと報告しない。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。

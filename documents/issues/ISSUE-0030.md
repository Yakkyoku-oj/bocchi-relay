---
id: ISSUE-0030
status: open
priority: A
area: skills
depends_on: [ISSUE-0029]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0029.md
  - scripts/sync_skills.py
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0030 専用スキル git-privacy-signing を新設し、既存スキルと配布処理に連携する

## Background

利用者が採用した構成に従い、初期導入後も保護設定・署名・履歴移行を個別に依頼できるようにする。

## Scope

`skills/git-privacy-signing/` の SKILL.md、references、検査スクリプト、初期化・実行・公開スキルからの案内、配布と試験。

## Tasks

- [ ] [導入手順書](ISSUE-0029.md) の複製を同梱する。inspect_identity.py と verify_history.py で実効設定と新旧履歴を読み取り専用で検査し、出力を必要最小限にする。
- [ ] 診断、今後の設定、署名導入、過去分の修正、リモート置換を区別する。初期化時は選択肢を示し、通常の実行・公開時は選択方針を確認する。例外操作は専用スキルだけが扱う。
- [ ] [同期処理](../../scripts/sync_skills.py)、導入・更新・復元案内、スキル数に依存する試験を確認し、単体・一括配布を検証する。

## Done Criteria

- [ ] 調査依頼で設定・鍵・履歴を変更しない。ローカル修正とリモート置換を別々に承認し、通常の取り込み承認や送信失敗から移行を開始しない。
- [ ] 合成データでメールや鍵情報の漏えい防止、検証失敗時の停止、既存スキル単体でも例外権限が生じないことを確認する。
- [ ] 正本と同梱手順書が一致し、配布元がなくても専用スキルから手順を参照できる。新規・更新・復元と従来の CLI、JSON、pre-v1 動作を回帰確認する。

## Notes

- 実アカウントへの適用や利用環境への同期は含めない。

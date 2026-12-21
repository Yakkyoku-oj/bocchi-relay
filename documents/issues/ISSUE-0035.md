---
id: ISSUE-0035
status: done
priority: A
area: operations
depends_on: [ISSUE-0034]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-21
---

# ISSUE-0035 移行後の main で署名付きコミットと通常 push の継続を確認する

## Background

移行後の開発で旧履歴を再導入せず、通常の Bundle 運用へ戻す。

## Scope

ローカル main と追跡先の整合、台帳の保全、通常の送信経路と旧クローンへの対応。

## Tasks

- [x] 承認した先端を照合し、保全した台帳差分を失わずローカル main と追跡先を新履歴にそろえる。旧履歴をマージしない。旧クローンの再同期と残存コピーの扱いを案内する。
- [x] 隔離したローカル送信先で移行後の先端から署名付きの通常 commit と fast-forward push を実証する。実リポジトリでは Bundle 引き渡しコミットを使い、試験用の空コミットを追加しない。

## Done Criteria

- [x] ローカルの通常経路で noreply・自動署名・強制指定なしの送信を確認でき、台帳差分以外の取りこぼしがない。
- [x] 実際の GitHub への通常 push は引き渡し後の取り込み工程で確認する。送信前の試験と実送信の結果を区別し、未送信を反映済みと報告しない。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。
- 2026-12-21 GitHub と新先端を照合し、同一ツリーの main と追跡先を git update-ref で同時更新。保全した台帳6ファイルのハッシュはすべて一致。隔離 clone の自動署名コミットで親、両欄の noreply、署名鍵と git verify-commit を確認し、ローカルの bare リポジトリへの通常 push で1件の fast-forward を実証。旧クローンは作業を退避して新規 clone し、設定を再確認する。旧履歴はマージしない。バックアップやキャッシュには旧情報が残り得る。GitHub への通常 push は引き渡し後の取り込み承認待ち。
- 2026-12-21 移行後の正本で UTF-8 環境の python -B -m unittest discover -s tests は129件合格、python -B scripts/check_public.py は検出0件。[台帳監査](../../skills/execute-implementation-bundle/scripts/audit_bundle.py) はエラー・保留・利用者確認各0件、5件完了。
- 2026-12-21 回帰後に independent-reviewer（Codex の適用候補第1位）が全5件の受入条件・Exit Conditions と台帳差分・検証記録・監査結果を照合し、不一致なし。監査の既存警告1件は [ISSUE-0023](ISSUE-0023.md) の depends_on 欄の未記載で、同 Issue の存在と done を確認。

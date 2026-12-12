---
id: ISSUE-0016
status: open
priority: A
area: git
depends_on: [ISSUE-0015]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0016 commit対象とpush対象を別々に検査する

## Background

指定文書だけをcommitしても、その前の未承認コミットが同じpushで送られる可能性がある。

参照要件　[REQ-10 検証・記録・公開](../planning/update-1.2.md#req-10)

所属　[BUNDLE-05](bundles/BUNDLE-05-workflow.md)

## Scope

Git運用規則と複製、両スキルの事前確認・再試行手順、隔離したローカルGitでの合成試験。

## Tasks

- [ ] 信頼・ルート・ブランチ・既存ステージを確認する。対象ファイル内の別作業や既存ステージを取り込まず、解除もしない。
- [ ] 公開依頼と必要な承認、送信先、送信予定の全コミットを照合し、混入・確認不能なら送信を止める。再試行では既存履歴とcommitを確認する。

## Done Criteria

- [ ] 文書の対象差分と該当履歴だけをcommitでき、無関係なステージ、Issue、Bundle、Masterは不変。混在ファイルは安全に分離できなければ停止する。
- [ ] 先行する未承認Bundle、別作業、認証失敗後の再試行を外部送信なしで検証し、承認漏れと二重記録がない。

## Notes

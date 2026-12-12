---
id: ISSUE-0016
status: done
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

- [x] 信頼・ルート・ブランチ・既存ステージを確認する。対象ファイル内の別作業や既存ステージを取り込まず、解除もしない。
- [x] 公開依頼と必要な承認、送信先、送信予定の全コミットを照合し、混入・確認不能なら送信を止める。再試行では既存履歴とcommitを確認する。

## Done Criteria

- [x] 文書の対象差分と該当履歴だけをcommitでき、無関係なステージ、Issue、Bundle、Masterは不変。混在ファイルは安全に分離できなければ停止する。
- [x] 先行する未承認Bundle、別作業、認証失敗後の再試行を外部送信なしで検証し、承認漏れと二重記録がない。

## Notes

### 2026-12-12

- `tests/test_git_workflow.py` の合成Gitで、未追跡の文書と該当履歴のcommit、他のステージ・未ステージ・台帳の保持、対象の重複、正本やブランチの不一致、未承認Bundle・別作業・マージ元の混入、分岐と不明な先端の停止を確認した。
- `skills/execute-implementation-bundle/scripts/check_git_scope.py` と公開スキル側の複製は同一。送信先や承認の判断は担当者が行い、この補助はローカル履歴だけを照合する。認証失敗を模擬し、一時領域内のGitへの再試行で記録・commit・送信の重複なし。外部への送信や実際の認証障害の試験は行っていない。
- `python -B -m unittest discover -s tests` は変更前85件、変更後100件が合格。`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は過去のBundleを含む4スキルに差分、削除なし。実環境には同期していない。利用者確認待ちは0件。
- 実装に参加していない Codex の第一候補が独立照合を実施。5件の受入条件、対象差分、未追跡の新規8ファイルと証拠の記述を照合し、不一致なし。公開用の記録では個別モデル名を除いた。試験実行と実環境の権限・Git状態の確認は親が担当した。実サービスでのモデル選択や外部送信の検証は範囲外。

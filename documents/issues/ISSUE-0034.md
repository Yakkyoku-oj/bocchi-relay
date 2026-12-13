---
id: ISSUE-0034
status: open
priority: A
area: operations
depends_on: [ISSUE-0033]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0034 明示承認を得て GitHub の main を置換し反映結果を照合する

## Background

検証済みの履歴を既存の GitHub リポジトリに反映する。

## Scope

専用スキルによる main だけの例外送信と新旧先端の照合。公開設定は変更しない。

## Tasks

- [ ] 管理権限、関係者の合意、保護規則、復元手段と独立照合結果を確認する。送信先 URL、対象 ref、旧・新の完全な ID と置換範囲を提示し、通常の取り込み承認とは別に本人の明示承認を得る。
- [ ] 送信直前に全条件を再確認し、旧 ID を固定した --force-with-lease で検証済み先端だけを送る。既に反映済みなら再送しない。

## Done Criteria

- [ ] GitHub の main が承認済み新先端と一致し、他の ref を変更していない。対象のメールと GitHub 上の Verified を照合する。
- [ ] 競合、拒否、通信断、検証不一致では到達状況を調べて停止する。無条件の強制送信、保護解除、自動再試行は行わず、復元も別途承認と先端照合を経る。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。

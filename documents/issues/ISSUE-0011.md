---
id: ISSUE-0011
status: open
priority: B
area: discovery
depends_on: [ISSUE-0010]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0011 再抽出でも要件IDと採否の履歴を保つ

## Background

同日出力がレビュー内容を上書きし、行番号だけでは原文の移動と変更を区別できない。

参照要件　[REQ-08 採否と要件対応](../planning/update-1.2.md#req-08)

所属　[BUNDLE-04](bundles/BUNDLE-04-requirements.md)

## Scope

候補出力、任意の要件対応表、document-issue-manager/SKILL.md、rules/issue-format.md とスキル内複製。

## Tasks

- [ ] 候補と判断を分け、精査後に安定IDを採番する。統合・分割・保留・除外の理由、複数原文とIssueの関係を示す。
- [ ] 再出力を非破壊にし、未判断・採用済み未起票・起票済み・再確認を区別する。既存 source のみの台帳を読めるようにする。

## Done Criteria

- [ ] 同日再実行と見出し前の行追加で採否が残る。内容変更・消失・重複疑いは再確認となり、部分走査の範囲外を消失扱いしない。
- [ ] 多対多の対応、保留・除外の理由と未起票分を追跡でき、既存Issueを再採番・自動起票しない。

## Notes

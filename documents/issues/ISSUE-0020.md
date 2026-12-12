---
id: ISSUE-0020
status: open
priority: B
area: dashboard
depends_on: [ISSUE-0016, ISSUE-0019]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0020 公開スキルに生成手順を接続しHTMLの公開を選択制にする

## Background

生成したファイルを毎回ステージすると、ローカル情報や古い版が公開対象になる。

参照要件　[REQ-12 単一HTMLと公開範囲](../planning/update-1.2.md#req-12)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

repo-changelog-publish/SKILL.md、README.md、生成・抽出・公開の連携試験。

## Tasks

- [ ] 文書のみ・ループ外の両方で事前確認と履歴更新後、commit前に同じスクリプトを実行する。単独実行例と配布後の解決方法を示す。
- [ ] 生成先を次回の候補抽出から外す。既定はローカル用とし、明示的な公開対象だけを内容・差分確認後にステージする。

## Done Criteria

- [ ] 読み取り専用・作成のみの依頼で生成しない。文書だけの公開でIssue・Bundle・Masterが変化せず、追跡済みHTMLも勝手に含めない。
- [ ] 生成失敗を報告し、旧版を今回の成果として送らない。HTML必須の公開は失敗時に停止する。

## Notes

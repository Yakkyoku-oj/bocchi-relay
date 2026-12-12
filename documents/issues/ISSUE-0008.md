---
id: ISSUE-0008
status: open
priority: B
area: workflow
depends_on: [ISSUE-0007]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0008 利用者確認待ちを重複作業なしで再開する

## Background

引き渡し済みでも受入結果が未記録の場合があり、再実行すると履歴を重複させる可能性がある。

参照要件　[REQ-06 確認待ちからの再開](../planning/update-1.2.md#req-06)

所属　[BUNDLE-03](bundles/BUNDLE-03-handoff.md)

## Scope

execute-implementation-bundle/SKILL.md の確認待ち・再開・クローズ手順と確認表。

## Tasks

- [ ] Notesの確認手順・期待値、試験と照合の証拠、引き渡し履歴、変更記録、既存commitと送信状況を照合する。
- [ ] 未回答・合格・差戻し・取り込み承認だけのケースごとに、状態更新と再監査の手順を定める。

## Done Criteria

- [ ] 取り込み承認だけで確認待ちが消えず、受入結果を記録したときだけ対応する状態が変わる。
- [ ] 再開で実装・履歴・commitを重複せず、差戻しは影響範囲だけを再開することを判断表で確認できる。

## Notes

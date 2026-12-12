---
id: ISSUE-0008
status: done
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

- [x] Notesの確認手順・期待値、試験と照合の証拠、引き渡し履歴、変更記録、既存commitと送信状況を照合する。
- [x] 未回答・合格・差戻し・取り込み承認だけのケースごとに、状態更新と再監査の手順を定める。

## Done Criteria

- [x] 取り込み承認だけで確認待ちが消えず、受入結果を記録したときだけ対応する状態が変わる。
- [x] 再開で実装・履歴・commitを重複せず、差戻しは影響範囲だけを再開することを判断表で確認できる。

## Notes

### 2026-12-12

- `skills/execute-implementation-bundle/SKILL.md` と `skills/execute-implementation-bundle/references/acceptance-resume.md` で6通りを机上照合。未回答・取り込み許可だけでは受入状態を変えず、合格は該当分だけ反映し、差戻しは当該Issueだけ再開する。再送は重複処理せず、中断時は履歴・変更記録・commit・送信先を照合して不足分から続ける。
- `tests/test_audit.py` の合成台帳で確認待ち2件、一方の合格・同じ結果の再確認、他方の差戻し・修正後の合格を模擬し、キュー、引き渡し候補、完了と後続の依存を照合した。実環境での受入・配布・外部送信は行っていない。
- `python -B -m unittest discover -s tests` は変更前57件、変更後67件が合格。`python -B scripts/check_public.py` で合成テストの固定ドライブ絶対パス表記が1件検出され、合成値からパスを組み立てる形に直して回帰を再実行し、検出0件を確認した。
- 件名抽出の追加修正後、同じ全体回帰で68件合格・公開検査の検出0件。`python -B scripts/sync_skills.py --target codex --diff` は3スキルで追加3ファイル・変更7ファイル・削除なし。実環境への同期はしていない。
- 独立照合は実装に参加していない Codex の第一候補で実施。受入条件と変更差分・合成試験の記述を照合し、件名抽出の追加修正を含めて不一致なし。試験の実行、バックアップと同期差分の確認は親が担当した。個別モデル名は公開検査の対象となるため記載していない。利用者確認待ちは0件。

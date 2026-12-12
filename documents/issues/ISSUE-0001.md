---
id: ISSUE-0001
status: done
priority: A
area: tests
depends_on: []
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0001 変更前の回帰と不具合の再現条件を固定する

## Background

既存37件が成功しても欠落依存や所属の誤判定を検出できなかった。

参照要件　[REQ-01 基準と保護](../planning/update-1.2.md#req-01)

所属　[BUNDLE-01](bundles/BUNDLE-01-baseline.md)

## Scope

tests/ の合成データ・再現手順と事前検査。製品の挙動変更は各修正Issueで行う。

## Tasks

- [x] 作業差分・実ソース・配布先との違いを確認し、正本外にバックアップしてリンクとメタデータを照合する。
- [x] 全体回帰・公開検査・同期差分を取り、欠落依存、所属欠落、空Risk、候補消失、複数Issue初期化、未承認コミット混入の最小入力と期待値を用意する。

## Done Criteria

- [x] 個人情報や実データを含めずに、観測された誤りと正しい結果を比較できる。
- [x] 既存試験が通り、修正前の誤動作を正しい仕様として固定していない。実環境の同期や公開がない。

## Notes

### 2026-12-12

- 変更前は 1.1.0（9f0df3b）、作業差分なし。正本外に追跡対象78ファイルを退避。リンクなし。ハッシュ、日時、属性、アクセス権を照合した。権限の直接コピーが拒否されたため再コピーし、保存先ルートだけ異なる権限は元の情報を別途保存した。実環境への復元は未実施。
- `python -B scripts/sync_skills.py --target codex --diff` は管理下4件とも差分なし。適用・公開なし。
- [再現手順](../../tests/baseline.md)に従い `python -B tests/baseline_cases.py` で5件の判定差と未承認commit混入を再現。後者はローカルの履歴だけで確認し、外部送信は行っていない。
- Python 3.10.8 で `python -B -m unittest discover -s tests` は変更前37件、変更後43件成功。[追加試験](../../tests/test_baseline.py)は維持すべき挙動を検証する。`python -B scripts/check_public.py` は前後とも検出0件。
- 独立照合は第一候補を選択できず、実装に参加していない別モデルで実施。再現6件と全体回帰を確認し、受入条件との不一致なし。バックアップ・権限、変更前の回帰、公開検査、同期差分は親が確認し、独立照合の対象外とした。記録時にモデル名が公開検査に抵触したため、公開用の記録から除いた。

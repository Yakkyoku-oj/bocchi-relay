---
id: ISSUE-0011
status: done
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

- [x] 候補と判断を分け、精査後に安定IDを採番する。統合・分割・保留・除外の理由、複数原文とIssueの関係を示す。
- [x] 再出力を非破壊にし、未判断・採用済み未起票・起票済み・再確認を区別する。既存 source のみの台帳を読めるようにする。

## Done Criteria

- [x] 同日再実行と見出し前の行追加で採否が残る。内容変更・消失・重複疑いは再確認となり、部分走査の範囲外を消失扱いしない。
- [x] 多対多の対応、保留・除外の理由と未起票分を追跡でき、既存Issueを再採番・自動起票しない。

## Notes

### 2026-12-12

- `tests/test_document_issue_manager.py` 17件と `tests/test_baseline.py` 6件が合格。同日再実行の `rescan` は既存レビューを保持し新候補も取得。見出し前の行追加、内容変更、消失、重複、部分走査、破損した対応表、統合・分割、判断の改訂を合成データで確認した。
- `rules/issue-format.md` に任意の `issues/_candidates/requirements.json` の形式と判断例を記載。候補の識別には行番号を使わず、安定IDと採否は精査後に人または担当エージェントが記録する。既存 `docs/` の `source` を監査明細と照合し、対応表の自動作成・過去の判断の自動移行・自動起票をしないことを確認した。
- `python -B -m unittest discover -s tests` は変更前68件、変更後85件が合格。`python -B scripts/check_public.py` は検出0件。実際の利用先への同期、既存の採否の移行、外部送信は行っていない。
- 独立照合は実装に参加していない Codex の第一候補が差分と試験記述を確認した。公開検査の対象となる個別モデル名は除いた。複数原文の一部しか照合していない要件が起票済み等と表示される指摘を再現し、採否・Issue番号を残したまま `partial` とするよう修正した。再照合で不一致なし。親が全体回帰85件の合格と公開検査の検出0件を再確認した。利用者確認待ちは0件。
- 一時領域で単独配置したスキルを使い、別の作業ディレクトリからの旧CLI、日本語と空白を含むパス、同日4プロセスの出力が衝突しないことを確認した。`python -B scripts/sync_skills.py --target codex --diff` で起票スキルの追加2ファイル・変更3ファイル・削除なしを確認。独自のMarkdown拡張や既存の自由記述レビューの解釈は原文と手動で照合する。

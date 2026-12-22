---
id: ISSUE-0051
status: done
priority: B
area: skills
depends_on: []
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#同期と共通ファイル
  - rules/README.md
  - scripts/sync_skills.py
  - tests/test_repository.py
  - tests/test_git_workflow.py
  - tests/test_compatibility.py
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0051 共通ファイルの正本を決め、同梱物の再生成と差分検査を可能にする

## Background

同じ規則や補助スクリプトの複数箇所を手で直す必要がある。既存試験は不一致を検出できても同梱物を作り直せない。

## Scope

共通6組の正本、配布先と再生成方法。リポジトリからの直接利用と単独配布に必要な実ファイルを維持する。

## Tasks

- [x] 規則4種は rules 配下、共通 Python 2種は既存の実装から各1つの正本を明示し、正本と各同梱先の対応を一か所で管理する。出力先の重複・範囲外・リンク経由の書き込みを防ぐ。
- [x] 読み取り専用の差分検査と、明示時だけ同梱物を再生成する手順を用意する。正本の更新方法と生成対象を保守者向けに示す。

## Done Criteria

- [x] 合成コピーで正本だけを変更すると、検査が対応する全差分を報告して非0で終了し、ファイルは変わらない。再生成後は全6組がバイト一致し、再実行による差分がない。
- [x] 欠損した正本や不正な出力先を検出し、無関係なファイルを変更しない。同期前でも正本の CLI、スキルの参照と既存の一致試験が動く。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#同期と共通ファイル) に基づく。[BUNDLE-17](bundles/BUNDLE-17-shared-sources.md) で検証する。
- 2026-12-22 [対応表と再生成 CLI](../../scripts/shared_files.py) に規則4種と実行スキルの Python 2種、同梱先8か所を集約。[保守手順](../../rules/README.md#共通ファイルの保守) に編集元、差分検査と明示的な再生成を記載。配布元の実ファイルと既存の参照経路は維持した。
- 2026-12-22 `python -B scripts/shared_files.py` は差分0件。[合成コピー試験](../../tests/test_shared_files.py) で正本だけを変えた8件の差分、無変更の検査、再生成後のバイト一致、再実行、欠損、不正な対応とリンクの拒否を確認。Windows ではシンボリックリンク作成が制限されたためジャンクションで親のリンクを検証。`python -B -m unittest discover -s tests -p test_shared_files.py` は5件、`python -B -m unittest tests.test_repository tests.test_git_workflow` は14件合格。
- 2026-12-22 独立照合後、再生成の2件目で失敗しても反映済みを維持し、残りだけを再生成できる試験を追加。上記の合成コピー試験は計6件合格。[再照合結果](ISSUE-0052.md#notes) に記録した。

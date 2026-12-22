---
id: ISSUE-0054
status: done
priority: B
area: tests
depends_on: []
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#公開検査と自動実行
  - documents/issues/governance.json
  - scripts/check_public.py
  - README.md
  - tests/test_repository.py
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0054 GitHub Actions で push ごとにテストと公開検査を実行する

## Background

CodeQL は既に動作しているが、手元の全体回帰を送信後にも自動確認するワークフローがない。

## Scope

この配布元の push を対象とする CI と結果の読み方。既存の CodeQL、自動修正 PR、ブランチ保護や利用先のプロジェクト設定は変更しない。

## Tasks

- [x] [回帰設定](governance.json) に合わせて Python 3.10 以上で `python -B -m unittest discover -s tests` と `python -B scripts/check_public.py` を実行し、どちらが失敗しても識別できるようにする。
- [x] 権限を読み取りに絞り、個人設定や秘密情報を持ち込まない。検出値そのものが公開ログに出ないようにし、手元の禁止語設定や送信前の検査との違いを説明する。

## Done Criteria

- [x] 合成した成功・試験失敗・公開検査失敗を確認し、各コマンドの非0終了が CI 失敗として扱われる。検出値がログに残らず、書込み権限・実利用先への同期・自動 push を必要としない。
- [x] 取り込み前にワークフローの構文、起動条件、最小権限と2コマンドの実行結果を確認する。承認後の初回 push で実行先と結果を照合する手順を残し、未実行の GitHub 上の結果を合格に含めない。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#公開検査と自動実行) に基づく。[BUNDLE-19](bundles/BUNDLE-19-regression-ci.md) で検証する。
- 2026-12-22 GitHub API で Actions の有効化と既存の CodeQL（Python）を確認。重複する回帰ワークフローなし。既存の設定は変更していない。[Regression](../../.github/workflows/regression.yml) の YAML を解析し、push 起動、独立した2ジョブ、`contents: read`、認証情報の保存無効、利用者設定の除外、[回帰設定](governance.json) の2コマンドと出力抑止を照合。checkout と setup-python は公式のリリースタグに対応するコミットに固定した。
- 2026-12-22 `python -B -m unittest discover -s tests -p test_ci.py -v` は[2件](../../tests/test_ci.py)合格。Windows の Git Bash で合成した成功・試験失敗・公開検査失敗・両方失敗の終了コードは順に (0, 0)、(1, 0)、(0, 1)、(1, 1)。各コマンドの標準出力と標準エラー出力はすべて空。実環境への同期や自動送信なし。
- 2026-12-22 手元の `python -B -m unittest discover -s tests` は163件合格。`python -B scripts/check_public.py` は検出0件。GitHub 上の Ubuntu 24.04・Python 3.12 での実行は未確認。
- 2026-12-22 [確認手順](../../README.md#push-後の自動検査)を追加。取り込み承認後、通常 push した main の完全なコミット ID と push イベントを Regression の実行先と照合し、Unit tests・Public check の完了状態、成否と実行 URL を報告する。失敗時は原因と未確認範囲を伝え、無断で再送しない。
- 2026-12-22 independent_reviewer（Codex 適用候補第1位）が全体回帰後、ワークフロー、試験、README の差分と実装担当の検証結果を完了条件に照らして確認。失敗の伝播、権限、ログの抑制、初回 push の確認手順に指摘なし。

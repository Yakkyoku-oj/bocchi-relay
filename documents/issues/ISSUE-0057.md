---
id: ISSUE-0057
status: done
priority: A
area: tests
depends_on: [ISSUE-0056]
source:
  - documents/issues/_candidates/review-post-bundle20.md#ファイル名の検査
  - scripts/check_public.py
  - tests/test_check_public.py
  - tests/test_ci.py
  - rules/README.md
created_at: 2026-12-22
updated_at: 2026-12-22
---

# ISSUE-0057 内容の読取可否にかかわらず相対パスを検査する

## Background

ファイル名のメールは内容用の規則で検出されず、読めないファイルでは名前の禁止語検査も省かれる。

## Scope

相対パスの各要素と内容の判定。検査のために対象外の実ファイルを開かない。

## Tasks

- [x] 内容の読取前に親ディレクトリ名・ファイル名を検査し、メールと設定・明示禁止語を判定する。名前と内容の指摘は既存の行番号規約に沿って区別する。
- [x] 許可済みサンプルと noreply の境界を定め、内容側の許可コメントや LICENSE 特例でパスの指摘が消えないようにする。

## Done Criteria

- [x] 内容が正常、空、バイナリ、読込不能の各場合で、名前だけにある合成メールと禁止語を検出する。親ディレクトリ名、複数一致、通常名、許可例も照合する。
- [x] 担当者が ISSUE-0056 と合わせて CLI の出力・終了値と CI の成否・ログ非表示を確認する。読めないファイルでも名前の指摘と集計が両立する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#ファイル名の検査) に基づく。[BUNDLE-21](bundles/BUNDLE-21-public-check-coverage.md) で検証する。
- 2026-12-22 [検査処理](../../scripts/check_public.py)は内容を読む前に相対パスを検査する。行0でメール・禁止語の指摘を報告し、該当する名前は候補番号に置換した。[README](../../README.md#公開検査の結果の読み方)に許可ドメイン、候補の特定方法、混在時の判定とログ上の注意を記載。改修前の3件を再検査すると、検査済み1・検査不能2・名前の指摘2で終了1となった。
- 2026-12-22 `python -B -m unittest discover -s tests -p test_check_public.py` は[19件](../../tests/test_check_public.py)合格。許可例、親ディレクトリ名、複数一致、空・画像・読取不能、除外コメントと LICENSE の境界を照合した。`python -B -m unittest discover -s tests -p test_ci.py` は[2件](../../tests/test_ci.py)合格。Git Bash の合成8通りで正常0・検出1・検査不能2・混在1、標準出力・標準エラーとも空を確認した。
- 2026-12-22 初回の全体回帰では Windows 上でテストが環境変数全体を復元する際に空の Git 設定値が失われ、一時リポジトリの初期化が10件失敗した。設定読込関数だけを差し替え、試験前後とも Git 初期化が成功した。
- 2026-12-22 修正後の `python -B -m unittest discover -s tests` は171件合格。`python -B scripts/check_public.py` は作業ツリー192件すべて検査済み、対象外・検査不能・検出0件。一時 Git リポジトリで無視対象、追跡ファイル消失、除外画像の親のメールを順に確認し、終了0・2・1を確認した。
- 2026-12-22 independent_reviewer（Codex 適用候補第1位）が全体回帰後に実装・README・試験差分を照合し、完了記録と CI 相当の境界例の不足を指摘。完了記録を更新し、一時環境で [公開検査ステップ](../../.github/workflows/regression.yml) と同じコマンドを Git Bash で実行した。通常名、親のメール、親と子の複数一致、許可2種とドメインの末尾追加、読取不能との混在2種、画像、許可コメントの計10例で CLI と終了値が一致し、パスの指摘は行0、公開用出力はすべて空。GitHub 上の実行は承認後の push まで未確認。
- 2026-12-22 同じ独立照合担当が追加試験の結果と台帳を再確認し、両指摘の解消を確認した。未解決の指摘なし。

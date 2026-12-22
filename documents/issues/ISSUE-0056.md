---
id: ISSUE-0056
status: done
priority: A
area: tests
depends_on: [ISSUE-0053, ISSUE-0054]
source:
  - documents/issues/_candidates/review-post-bundle20.md#検査不能の扱い
  - scripts/check_public.py
  - tests/test_check_public.py
  - .github/workflows/regression.yml
  - README.md
created_at: 2026-12-22
updated_at: 2026-12-22
---

# ISSUE-0056 公開検査で検査不能と対象外を区別して報告する

## Background

読込エラーがあっても検出0件と表示される。検査できた範囲を送信前に判断できるようにする。

## Scope

候補の走査結果、CLI・JSON、CI の判定と利用案内。名前の検査は ISSUE-0057 が担当する。

## Tasks

- [x] 対象数、検査済み、明示的な除外、検査不能の集計単位を定め、必要な検査ができないときは非0で終了する。バイナリの扱いと未対応文字コードへの対処を決める。
- [x] 既存のキー・型と正常時の終了0、検出時の終了1を維持し、変更点と互換性への影響を先に示す。組み込み規則、設定禁止語、API キー等の秘密情報検査の範囲と限界を README に明記する。

## Done Criteria

- [x] UTF-8、空ファイル、CP932、バイナリ、消失、読取例外の合成例で件数が整合する。検出と検査不能の混在を識別でき、検査不能だけでも正常終了と誤認しない。
- [x] 利用者設定なしの CI にも失敗が伝わり、新しい診断や公開ログに検出値・個人パスが出ない。LICENSE の例外と明示禁止の優先を維持する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#検査不能の扱い) に基づく。[BUNDLE-21](bundles/BUNDLE-21-public-check-coverage.md) で検証する。
- 2026-12-22 改修前は合成した CP932 テキスト、名前だけにメールを含むファイル、名前に禁止語を含む非 UTF-8 ファイルの3件が検出0件・終了0だった。後者2件の名前の判定は [ISSUE-0057](ISSUE-0057.md) が担当する。
- 2026-12-22 [公開検査](../../scripts/check_public.py) に列挙の成否、検査済み・対象外・検査不能の件数、値やパスを含まない診断を追加した。[結果の読み方](../../README.md#公開検査の結果の読み方)に除外条件、秘密情報検査の限界、再検査手順を記載。既存の項目と終了0・1を維持し、検査不能のみは2、検出との混在は1とした。
- 2026-12-22 `python -B -m unittest discover -s tests -p test_check_public.py` は15件合格。CP932、空、画像、消失、読取例外、列挙失敗、リンク、LICENSE の例外を確認した。Windows で実リンクを作れなかったため親のリンク属性を模擬し、読み込む前に停止することを確認した。`python -B -m unittest discover -s tests -p test_ci.py` は2件合格。Git Bash で利用者設定を使わず、検査不能・混在を含む6通りで終了値と出力抑止を照合した。

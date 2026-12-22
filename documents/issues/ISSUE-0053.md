---
id: ISSUE-0053
status: done
priority: B
area: release
depends_on: []
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#公開検査と自動実行
  - scripts/check_public.py
  - tests/test_check_public.py
  - LICENSE
  - documents/issues/ISSUE-0025.md
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0053 著作権表示の許可条件を行番号と検査コードから切り離す

## Background

現在の公開検査は LICENSE の3行目と製品固有の定数を照合している。空行の変更で判定が変わる一方、単純な除外では別の情報を見逃す。

## Scope

承認済みの著作権表示の定義と照合処理。ライセンス本文や権利者、既存の利用者設定、他の検査項目は変更しない。

## Tasks

- [x] [承認済みの表示](ISSUE-0025.md) を検査ロジックとは別に固定する。検査対象の LICENSE 自体から自動承認せず、この配布元直下で承認済みの全文と一致する著作権行だけを対象にする。
- [x] 設定由来の権利者名にだけ例外を適用し、明示した --forbid と他の検出規則を優先する。許可情報の欠落・不正時に対象を無条件で除外しない。

## Done Criteria

- [x] 合成入力で空行による行番号のずれだけなら許可し、別ルート、別ファイル、余分な文字、異なる名義、明示禁止、同じファイルの別行は検出する。
- [x] [既存の公開検査試験](../../tests/test_check_public.py) と追加の境界試験が通り、実際の LICENSE は差分なし。JSON と終了コードの契約を保つ。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#公開検査と自動実行) に基づく。[BUNDLE-18](bundles/BUNDLE-18-license-check.md) で検証する。
- 2026-12-22 [承認済みの著作権行の照合値](../../rules/license-notice.sha256) を検査ロジックから分離した。[公開検査](../../scripts/check_public.py) はこの配布元の LICENSE の MIT 見出し直後の空行を読み飛ばし、全文一致時に権利者名の中だけで一致する設定禁止語を許可する。明示禁止と組み込み規則を維持し、この LICENSE で行全体の除外マーカーを無効にした。許可情報が欠けるか不正なら通常検査に戻る。[変更時の手順](../../rules/README.md#公開検査での著作権表示) に承認と再検査を記載。
- 2026-12-22 `python -B -m unittest discover -s tests -p test_check_public.py` は改修前5件、改修後[11件](../../tests/test_check_public.py)合格。合成例で空行の増減は許可し、別ファイル、別行、余分な文字、別名義、除外マーカーの追記と組み込み規則の一致は検出。CLI の通常時は終了0、別ルート・明示禁止・許可情報不正・欠落で設定禁止語が該当すると終了1、JSON の項目と検出行番号を確認。
- 2026-12-22 `python -B -m unittest discover -s tests` は161件合格。`python -B scripts/check_public.py` は検出0件。`git diff --exit-code HEAD -- LICENSE` とファイルの Git オブジェクト ID 照合で原文に変更なし。利用者設定も変更なし。
- 2026-12-22 independent_reviewer（Codex 適用候補第1位）が全体回帰後、実装・照合値・保守手順・試験差分と LICENSE を完了条件に照らして確認。許可範囲、明示禁止の優先、設定不備時の動作、JSON と終了コードに未解決の指摘なし。試験は実装担当の実行結果を使用。

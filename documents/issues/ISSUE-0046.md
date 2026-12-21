---
id: ISSUE-0046
status: done
priority: A
area: operations
depends_on: [ISSUE-0045]
source:
  - documents/issues/bundles/BUNDLE-14-getting-started.md
  - README.md
  - skills/execute-implementation-bundle/scripts/audit_bundle.py
  - rules/issue-format.md
  - rules/bundle-format.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0046 チュートリアルの実行結果を比較できるサンプルを作る

## Background

[チュートリアル](ISSUE-0045.md) を試した人が、生成物やテスト結果を見比べて、どの工程まで成功したか判断できるようにする。

## Scope

同じ入力を隔離環境で実際に実行し、代表的な出力と読み方を独立した Markdown にまとめる。

## Tasks

- [x] 実行条件と確認時点を示し、初期化後のファイル構成、起票した Issue と Bundle の対応、実行前後の監査結果、機能の入出力、テスト結果と引き渡し報告の要点を掲載する。
- [x] どのコマンドや依頼に対する結果かを示す。実測値、抜粋・伏せ字、説明用の文例を区別し、日時やコミット ID など実行ごとに変わる値を説明する。

## Done Criteria

- [x] チュートリアルと同じ手順で再実行し、ID の対応、件数・状態の推移、機能の出力、テストの成否が掲載例と整合する。未実施の送信を成功例に含めない。
- [x] 合成データの必要箇所だけを掲載し、実在する利用先の台帳、個人のパス・メール、認証情報、生ログを含めない。公開検査と目視で確認する。

## Notes

- [BUNDLE-14 の依頼と範囲](bundles/BUNDLE-14-getting-started.md#依頼と範囲) に基づく。
- 2026-12-21 [実行結果](../guides/results.md) と一時環境で再実行した初期化 JSON、3段階の監査、変更前後のテスト、引数なし・Sora・Kai の表示、引き渡し11ファイルを照合。例文と実測を区別し、掲載箇所を目視確認。公開検査で検出した導入手順の URL は配布元から取得する案内に変え、再検査で検出0件。

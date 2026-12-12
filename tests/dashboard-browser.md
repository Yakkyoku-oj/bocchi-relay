# オフラインダッシュボードの確認表

## 準備

Python 3.10 以上で正本ルートから次を実行する。空の一時領域に [合成試験](test_generate_dashboard.py) と同じ台帳を作る。HTML の場所が表示されたら、ブラウザーのネットワークをオフラインにし、ローカルファイルとして直接開く。確認後に Enter を押すと一時領域を閉じる。

```sh
python -B -c "import sys; sys.path.insert(0,'tests'); from test_generate_dashboard import DashboardTest,dashboard; t=DashboardTest(); t.setUp(); t.sample(); print(dashboard.generate(t.repo)['output']); input(); t.doCleanups()"
```

## 画面操作

| 入力・操作 | 期待結果 |
| --- | --- |
| 概要を開く | 次の候補は BUNDLE-03、次の Issue は ISSUE-0005。依存先の完了待ちと利用者の確認待ちが各1件、完了 Bundle は 1 / 3 |
| Tab で「計画書」に移動して Enter | 一覧へ切り替わる。幅360pxでも横スクロールなし |
| 「確認待ち」の件数から ISSUE-0003 を Enter で開く | 理由、手順「開き直す」、期待結果「値が残る」が表示される。関連する BUNDLE-02 は引き渡し候補 |
| 戻る、Esc、続いて「完了 Bundle」を開く | 元の行にフォーカスが戻る。完了一覧は BUNDLE-01 だけ |
| 「未着手」から `issue-0004` を検索しリスクを `permission` にする | 該当1件。詳細に「未充足」「対応しない」「参照不明」が出る。依存先の詳細へ移動して戻り、Esc を押しても検索語と両方の条件が残る |
| 計画書で「原文 A」を検索し詳細を開く | 原文のリンク先が `planning/group/a.md`。関連 Issue から計画書の詳細へ戻れる |
| 別の一時領域で `docs/planning/p.md` のみを作成して生成する | 計画書は閲覧可能。Issue と Bundle の件数は未確認。着手候補や達成率を表示しない |
| 開発者ツールの通信とエラーを確認する | ファイルを開く際に外部リクエストなし。スクリプト例外なし |

2026-12-13 に Windows 上の Chrome 159 と Edge 159 で確認。ヘッドレスでオフラインにし、1376×860 と 360×800 の表示、狭幅でのクリック・キー入力を検査した。操作用の合成台帳には終了タグとスクリプトを含む計画書も1件追加し、実行されないことを確認した。実機のタッチ操作、読み上げ、Firefox と Safari は未検証。

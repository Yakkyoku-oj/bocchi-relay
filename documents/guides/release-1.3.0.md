# ぼっち Relay 1.3.0 公開準備

タグ案は `v1.3.0`、GitHub Release のタイトル案は「ぼっち Relay 1.3.0」。これはリポジトリ内の原稿です。対象の完全なコミット ID と送信先は取り込み後に確定します。タグ作成・送信、GitHub Release の作成・公開は未実施です。

## Release 原稿

### ぼっち Relay 1.3.0

5スキルの配布用 Python ファイルを1本ずつ取り出して使えるようになりました。初期化と v1 移行、候補抽出、Bundle 監査、Git 履歴移行の検査、ダッシュボード生成に必要な処理を同期時に組み込みます。

ソースアーカイブの `skills/` は開発用に分割されています。Python 3.10 以上と Git を用意し、展開した配布元で次の手順を実行してください。例では配布元の外の新しいフォルダーに公開スキルだけを生成します。

```sh
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish --diff
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish --apply
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish
```

`unchanged` を確認し、`../relay-export/repo-changelog-publish/scripts/generate_dashboard.py` を1本だけコピーします。コピー先と対象プロジェクトの絶対パスを指定して実行してください。

```sh
python -I -B "<コピー先>/generate_dashboard.py" --repo "<対象プロジェクト>"
```

HTML と読み取り専用の監査・要件照合を内包しています。正常な台帳では件数・所属・確認待ちを表示し、監査できないときは「未確認」、要件対応表を照合できないときは「再確認」と表示します。生成した HTML は既定でローカルに保存します。

同期前の公開検査、重複した同期先の検出、配置失敗時の復旧を改善しました。監査と初期化では Issue のファイル名・内部 ID・所属リンクを照合します。エラーが出た場合は原文と履歴を確認してください。運用規則は v1 のままです。既存設定の移動や台帳の一括移行は不要です。

[導入](installation.md) · [更新・復元](maintenance.md) · [互換性の確認結果](../../tests/compatibility.md) · [変更履歴](../../CHANGELOG.md)

## 公開前の確認表

各段階で不足・重複・不一致・対象変更があれば停止し、差分を確認してから必要な承認を取り直します。既存タグの移動や同名 Release の上書きは行いません。

- [ ] **取り込みの承認**を確認する。[Git 運用](../../rules/git-workflow.md)に従い、送信先リポジトリ、対象ブランチ、送信予定の全コミットと署名、承認範囲を照合する。ブランチの取り込みだけを行い、タグを含めない。反映後は送信先の履歴を確認して再監査する。
- [ ] **対象の固定**を行う。既定ブランチに取り込まれた対象の完全なコミット ID を記録し、同じ ID の [Regression](../../.github/workflows/regression.yml) で `Unit tests` と `Public check` が両方成功したことを確認する。未実行・中断・別 ID の結果では進めない。
- [ ] **配布内容**を確認する。その ID のクリーンな取得物で VERSION・README・変更履歴・原稿が 1.3.0、運用規則が v1 であることを照合する。`python -B scripts/shared_files.py`、全体回帰、公開検査、履歴のある環境での [更新・復元試験](../../tests/compatibility.md)を再確認する。ソースアーカイブからも一時出力先に同期し、5スキルの管理マーカー、単独実行、添付予定の全ファイルと公開範囲を点検する。個人設定、台帳の持ち込み、生成 HTML、ログを添付しない。
- [ ] **重複の確認**を行う。ローカルと対象リモートの `refs/tags/v1.3.0`、GitHub Releases の同名・同タグの公開済み、プレリリース、下書きを調べる。原稿内の相対リンクは対象リポジトリの確定 ID を指す URL に差し替えて検査する。
- [ ] **外部公開の個別承認**を得る。送信先、対象 ID、タグ名、Release のタイトルと本文、添付物、公開範囲を提示し、タグ作成・送信と Release 作成・公開それぞれの許可を確認する。取り込みの承認と区別する。
- [ ] **公開結果**を検証する。承認済みの操作だけを行い、リモートのタグが指すコミット、タグ送信後の CI、Release の対象と公開状態・内容・リンクを照合する。中断時は実際の状態を確認し、完了した操作を繰り返さない。

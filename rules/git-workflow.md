# Git 操作（v1）

利用者の操作は「Bundle の実行を指示する」と「完了報告に『取り込んでOK』と答える」の2つだけ。それ以外の Git 操作はスキルが行い、利用者に Git の判断を求めない。

## 既定: 既定ブランチで直列に進める

ローカルで動くエージェント（Codex、ローカルの Claude Code）が担当する Bundle はブランチを作らない。1プロジェクトで同時に進める Bundle は1本。

1. 着手時: 既定ブランチ（`governance.json` の `default_branch`）にいること、作業ツリーに Bundle と無関係な未 commit 変更がないことを確かめる。無関係な変更があれば、それに触れずに続けられるか判断し、触れる必要があれば停止して報告する。
2. 完了時: 全体回帰を実行して結果を記録し、Bundle の変更だけを stage して commit する（push はしない）。
3. 利用者の「取り込んでOK」を受けたら既定ブランチを push する。

## ブランチを使う場合（クラウドで動くエージェント）

利用者の端末に届かないエージェントが担当する Bundle だけ `bundle/<番号>-<slug>`（例 `bundle/42-export-retry`）を使う。

1. 着手時: 既定ブランチの最新から切る。作業途中の受け渡しにはこのブランチを push してよい。
2. 完了時: commit してブランチを push し、受け渡し用の PR を作る。
3. 「取り込んでOK」の後: 既定ブランチの最新へ rebase し、fast-forward で取り込んで push する。ローカルとリモートのブランチを削除する。
4. 取り込み後に監査の `--update-master` を実行し、生成領域に差分があれば commit して push する。

## commit メッセージ

```
BUNDLE-42: <Bundle の要約>

Issues: ISSUE-0101, ISSUE-0102
Agent: <codex | claude>
```

1 Bundle につき 1 commit を基本とする。生成領域の再生成や取り込み後の修正は別 commit でよいが、メッセージに Bundle ID を含める。

## してはいけないこと

- 「取り込んでOK」の前に既定ブランチを push する。
- 既定ブランチと `bundle/*` 以外のブランチを push する。
- Bundle と無関係な変更を stage する、他の作業の変更を巻き戻す。
- force push、履歴の書き換え（取り込み前の自分の `bundle/*` の rebase を除く）。

# ぼっち Relay の導入手順

[README](../../README.md) / **1 導入** → [2 チュートリアル](tutorial.md) → [3 実行結果](results.md)

ここでは Codex または Claude Code に5つのスキルを入れます。完了の目印は、同期先に各スキルの `SKILL.md` があり、再確認で5件とも `unchanged` になることです。

## 1. 配布元を取得する

必要なものは Python 3.10 以上、Git、利用できる Codex または Claude Code です。追加の Python パッケージは不要です。作業用の親フォルダーで次を実行します。環境に応じて `python` は `python3` や `py -3` に読み替えてください。

```sh
python --version
git --version
```

[README](../../README.md) を掲載している GitHub のリポジトリで **Code → HTTPS** から URL をコピーし、次の `<URL>` を山括弧ごと置き換えます。

```sh
git clone "<URL>" bocchi-relay
cd bocchi-relay
```

すでに取得済みなら、その `bocchi-relay` フォルダーで次に進みます。**このページの残りのコマンドはすべて配布元で実行**します。開発するプロジェクトは別の場所に置きます。

## 2. インストール先と差分を確認する

使う環境を1つ選び、その行のコマンドを実行します。ここでは何も書き込みません。

| 環境 | 既定の同期先 | 確認コマンド |
|---|---|---|
| Codex | `~/.codex/skills` | `python -B scripts/sync_skills.py --target codex --diff` |
| Claude Code | `~/.claude/skills` | `python -B scripts/sync_skills.py --target claude --diff` |

`~` は利用者のホームです。設定ファイルの作成は任意です。[利用者ごとの設定](../../README.md#利用者ごとの設定) がある場合は、出力の `targets` 内の `dest` で実際の同期先を確認してください。

JSON の先頭の `mode` は `dry-run` です。各スキルの `state` と末尾の `errors` を見ます。

同期するのは `SKILL.md`、[配布一覧の ASSETS](../../scripts/sync_skills.py) に登録したファイル、[共通ファイルの正本](../../scripts/shared_files.py) から作る同梱物です。Git の有無にかかわらず、未登録のファイルやフォルダー（ログ、キャッシュ、一時ファイル、個人設定など）は読み込みません。新しい配布資材は一覧への登録と試験が必要です。

必要なファイルの欠落やリンク、配置予定の名前・内容の公開検査で検出や検査不能がある場合は全対象の適用を止めます。既存ファイルを安全に比較できない場合も差分を表示しません。配布元の `python -B scripts/check_public.py` と対象フォルダーを手元で確認してください。検査結果に含まれる値は共有しないでください。

| 表示 | 判断 |
|---|---|
| `new` | 新規追加。空の同期先では5件ともこの状態です。 |
| `update` | `added`・`changed`・`removed` と差分を確認します。自分の変更や意図しない削除があれば止めます。 |
| `unchanged` | 変更不要です。すべてこの状態なら適用を省略できます。 |
| `unmanaged`・`conflict` または `errors` に項目あり | 適用を止め、既存の同名フォルダーの所有者と設定を確認します。自動で引き取ったり削除したりしません。 |

## 3. 選んだ環境だけに適用する

差分に問題がなければ、同じ対象で `--diff` を `--apply` に替えます。続けてもう一度差分を確認します。

**Codex の場合**

```sh
python -B scripts/sync_skills.py --target codex --apply
python -B scripts/sync_skills.py --target codex --diff
```

**Claude Code の場合**

```sh
python -B scripts/sync_skills.py --target claude --apply
python -B scripts/sync_skills.py --target claude --diff
```

適用時の `state` は適用前の計画です。**最後の確認**で `errors` が空になり、次の5件がすべて `unchanged` なら同期完了です。

| スキル | 使うとき |
|---|---|
| `implementation-governance-init` | プロジェクトに管理用の文書を用意する |
| `document-issue-manager` | 要件を Issue に分け、Bundle にまとめる |
| `execute-implementation-bundle` | 監査、実装、検証と引き渡しを進める |
| `repo-changelog-publish` | Bundle 外の変更を記録する |
| `git-privacy-signing` | 希望に応じてメール保護や署名を確認する |

同期だけで Git のメールや署名設定は変わりません。[メール保護を推奨しています](../../README.md#コミットのメール保護と署名)。

## 4. 利用先に移る

次は配布元の隣に `hello-relay` を作り、そこをエージェントで開きます。新しいセッションでスキルを確認できない場合は、先ほどの `dest` とエージェントが参照する場所が一致し、各フォルダーに `SKILL.md` があるかを確認してください。

[次へ → 挨拶コマンドに名前を渡せるようにする](tutorial.md)

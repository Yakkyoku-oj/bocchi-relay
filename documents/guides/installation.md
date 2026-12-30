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

同期するのは `SKILL.md`、[配布一覧の ASSETS](../../scripts/sync_skills.py) に登録したファイル、[共通ファイルの正本](../../scripts/shared_files.py) から作る同梱物です。[同期時の生成処理](../../scripts/standalone.py) が必要な Python モジュールと HTML を組み込みます。Git の有無にかかわらず、未登録のファイルやフォルダー（ログ、キャッシュ、一時ファイル、個人設定など）は読み込みません。新しい配布資材は一覧への登録と試験が必要です。既存の環境では先に[更新と復元の手順](maintenance.md)を確認してください。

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

### 配布用ファイルを1本だけ使う

1.3.0 では、上で確認した同期先の `<スキル名>/scripts/` から使いたい `.py` を1本だけコピーできます。配布元の `skills/` やソースアーカイブには開発用の正本が分割されているため、先に同期して配布用ファイルを生成してください。

エージェントの導入先を変更せずに生成する場合は、配布元の外にある新しい空の場所を `--dest` に指定します。次の例はダッシュボードだけを使う場合です。

```sh
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish --diff
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish --apply
python -B scripts/sync_skills.py --dest "../relay-export" --skill repo-changelog-publish
```

`unchanged` を確認し、`../relay-export/repo-changelog-publish/scripts/generate_dashboard.py` を任意の場所にコピーします。次の2つのパスをコピー先と対象プロジェクトの絶対パスに置き換えてください。

```sh
python -I -B "<コピー先>/generate_dashboard.py" --repo "<対象プロジェクト>"
```

HTML と読み取り専用の監査・要件照合を内包しています。正常な台帳では件数・所属・確認待ちを表示します。監査不能なら「未確認」、要件対応表を照合できなければ「再確認」です。出力先は通常 `documents/dashboard/index.html`、互換ルートの場合は `docs/dashboard/index.html` です。生成した HTML はローカルに保ち、公開は明示したときだけ行います。

ほかのスクリプトも同じ手順で生成し、それぞれの CLI 引数と権限に従って実行します。Git を使う検査には Git が必要です。スキルとして使う場合は `SKILL.md` や参照資料を含む同期先一式を維持してください。

## 4. 利用先に移る

次は配布元の隣に `hello-relay` を作り、そこをエージェントで開きます。新しいセッションでスキルを確認できない場合は、先ほどの `dest` とエージェントが参照する場所が一致し、各フォルダーに `SKILL.md` があるかを確認してください。

[次へ → 挨拶コマンドに名前を渡せるようにする](tutorial.md)

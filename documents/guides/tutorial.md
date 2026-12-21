# 挨拶コマンドに名前を渡せるようにする

[README](../../README.md) / [1 導入](installation.md) → **2 チュートリアル** → [3 実行結果](results.md)

今は誰に対しても `Hello, world!` と表示するコマンドに、名前を渡せるようにします。目標は次の2通りです。

| 実行 | 表示 |
|---|---|
| `python -B hello.py` | `Hello, world!` |
| `python -B hello.py Sora` | `Hello, Sora!` |

要件と完了条件を記すカードが **Issue**、まとめて実装・検証し、引き渡す単位が **Bundle** です。今回は1件ずつ作ります。GitHub のリポジトリ作成や push は不要です。

## 1. 練習用のプロジェクトを作る

[導入](installation.md) を終えた `bocchi-relay` の**親フォルダー**で、まだ `hello-relay` がないことを確認して実行します。以降の作業場所はすべて `hello-relay` です。

```sh
git init -b main hello-relay
cd hello-relay
```

次の2ファイルを UTF-8 で保存します。1つ目がアプリ、2つ目がこのプロジェクトでのテストと送信のルールです。

**`hello.py`**

```python
def greet():
    return "Hello, world!"


if __name__ == "__main__":
    print(greet())
```

**`AGENTS.md`**

```markdown
# hello-relay

Use documents/issues/MASTER-IMPLEMENTATION.md for Bundle work.
Run python -B -m unittest -v before handoff. Do not push.
```

最初のコミットの前に、[Git に記録する名前とメール](../../README.md#コミットのメール保護と署名) を自分の端末で確認します。必要ならこのリポジトリだけに `git config --local user.name` と `git config --local user.email` で値を設定します。個人のメールをチャットに貼る必要はありません。

```sh
python -B hello.py
git add -- hello.py AGENTS.md
git commit -m "Add greeting command"
```

`Hello, world!` と表示され、最初のコミットができたら、ここを Codex または Claude Code で開きます。

## 2. 管理用の文書を初期化する

以下の引用はエージェントへの**依頼例**です。コマンド欄は自分で確認する場合の例です。エージェントが適用した操作を重ねて行う必要はありません。

> implementation-governance-init で hello-relay の初期化計画を見せてください。まだ書き込まないでください。

```sh
python -E -s -X utf8 -B ../bocchi-relay/skills/implementation-governance-init/scripts/initialize_governance.py --project-root . --project-name hello-relay
```

対象が `hello-relay`、作成先が `documents/issues/`、`conflicts` が空であることを確認します。実行場所が違ったり、既存ファイルと競合したりしたら止めます。

> 確認した計画を適用し、作成したファイルを教えてください。Git の設定は変更しないでください。

自分で適用する場合は上のコマンドの末尾に ` --apply` を付けます。[初期化後の構成](results.md#初期化直後) と見比べてください。まだ要件がないので、この時点で Bundle がないのは正常です。

## 3. 要件を伝えて起票する

> documents/planning/greeting.md に、挨拶の仕様を書いてください。引数なしなら従来どおり「Hello, world!」、最初の引数に Sora を渡せば「Hello, Sora!」と1行表示します。名前は固定せず引数を使います。両方をコマンド実行のテストで確認します。document-issue-manager でこの要件を Issue 1件と Bundle 1本にまとめ、台帳を監査してください。まだ実装やコミットはしないでください。

`documents/issues/ISSUE-0001.md` で両方の条件を、`documents/issues/bundles/` で BUNDLE-01 からその Issue へのリンクを確認します。ファイル名の末尾は説明に応じて変わります。

次の読み取り専用の監査は、ここでも引き渡し時にも使えます。

```sh
python -E -s -X utf8 -B ../bocchi-relay/skills/execute-implementation-bundle/scripts/audit_bundle.py --repo . --bundle BUNDLE-01
```

`errors` が空で `bundle.next_ready` が `ISSUE-0001` なら着手できます。違う場合は、Issue の状態・依存と Bundle の所属を確認します。

## 4. 実装を依頼する

> execute-implementation-bundle で BUNDLE-01 を実行してください。先に test_hello.py で引数なしと名前指定のテストを作り、今の挙動を確認してから hello.py を変更してください。今回作成した管理文書も含めて検証し、ローカルで引き渡しコミットを作って止めてください。push はしません。

エージェントは作業中の Issue を `in_progress` にします。まず名前を指定した場合だけテストが失敗し、実装後は両方が通ることを確認します。完了後は Issue の Notes に検証結果が残り、Master、引き渡し履歴、変更記録が更新されます。

## 5. 引き渡しを確認する

ターミナルで自分でも試します。

```sh
python -B hello.py
python -B hello.py Sora
python -B -m unittest -v
git show --stat -1
git status --short
```

冒頭の2つの出力、テスト2件の合格、最新コミットの変更範囲、作業ツリーに残る変更の有無を確認します。手順3の監査を再実行し、[実行前後の比較](results.md#監査の変化) と照合します。試しに `Sora` を自分で選んだ別の名前に変えても動きますか。

**この練習はここで完了です。** 取り込みを承認する必要はありません。実プロジェクトで取り込みを依頼するときは、対象コミットを確認して「取り込んでOK」と伝えます。担当者は送信先 URL、ブランチ、送信予定の全差分と承認範囲を再確認してから送信し、送信先の先端と台帳を再検査します。詳しくは [Git 運用](../../rules/git-workflow.md#push-前の検査) を参照してください。

[次へ → 実行結果と自分の出力を見比べる](results.md)

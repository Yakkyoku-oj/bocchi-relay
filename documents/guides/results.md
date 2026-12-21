# 実行結果のサンプル

[README](../../README.md) / [1 導入](installation.md) → [2 チュートリアル](tutorial.md) → **3 実行結果**

[挨拶コマンドのチュートリアル](tutorial.md) を Windows、Python 3.10.8、Git 2.45.1、ぼっち Relay 1.2.1 で試した結果です。空の同期先と新しいローカル Git リポジトリを使用しました。表は実測値の要約、コード欄は必要な項目の抜粋です。絶対パス、日時、コミット ID、実行時間は環境ごとに異なるため省きました。

## 導入後

[導入手順](installation.md) で `--target codex` と `--target claude` を別々の一時同期先に向けました。どちらも同じ結果です。

| 操作 | `mode` | 各スキルの `state` |
|---|---|---|
| 初回の `--diff` | `dry-run` | 5件とも `new` |
| `--apply` | `apply` | 5件とも `new` |
| 再度の `--diff` | `dry-run` | 5件とも `unchanged` |

## 初期化直後

`initialize_governance.py` の計画確認時は `status` が `dry-run` で、ファイルは増えません。適用後の JSON から3項目を抜き出しました。

```json
{
  "status": "applied",
  "initial_bundle": "deferred-until-issue-exists",
  "conflicts": []
}
```

```text
hello-relay/
├── AGENTS.md
├── hello.py
└── documents/
    └── issues/
        ├── README.md
        ├── TEMPLATE.md
        ├── MASTER-IMPLEMENTATION.md
        ├── governance.json
        └── bundles/
```

初期化で増えたのは `documents/` 以下です。Issue も Bundle も0件なので、`bundles/` は空のままです。

## 監査の変化

起票時に `documents/planning/greeting.md` の要件から `ISSUE-0001.md` を作り、`bundles/BUNDLE-01-greeting.md` にその1件を登録しました。次は [手順3の監査](tutorial.md#3-要件を伝えて起票する) が返した `bundle` の抜粋です。状態は `members[0].status`、完了数は `done / total` で読みます。

| 時点 | 状態 | 完了数 | `next_ready` | `active` | `complete` | `ready_for_handoff` |
|---|---|---|---|---|---|---|
| 起票直後 | `open` | 0 / 1 | `ISSUE-0001` | `null` | `false` | `false` |
| 実装中 | `in_progress` | 0 / 1 | `null` | `ISSUE-0001` | `false` | `false` |
| 検証・完了後 | `done` | 1 / 1 | `null` | `null` | `true` | `true` |

各回とも `errors` は空でした。実装中はすでに作業しているので、次の候補がなくても `active` に対象が出ます。`ready_for_handoff` は台帳上の判定です。実際のコミットと送信の有無は別に確認します。

## テストとコマンドの出力

`python -B -m unittest -v` を変更前に実行すると、名前を渡しても `Hello, world!` が返るため、新しいテストだけ失敗しました。

```text
test_default (test_hello.GreetingTests) ... ok
test_name (test_hello.GreetingTests) ... FAIL
FAILED (failures=1)
```

変更後に同じコマンドを実行した結果です。

```text
test_default (test_hello.GreetingTests) ... ok
test_name (test_hello.GreetingTests) ... ok
OK
```

```console
$ python -B hello.py
Hello, world!
$ python -B hello.py Sora
Hello, Sora!
$ python -B hello.py Kai
Hello, Kai!
```

テスト名や表示形式は実装や Python の版で変わります。名前を省略しても以前と同じ挨拶になり、異なる名前を渡せばその名前で挨拶することを確認してください。

## 引き渡し時

`git show --stat -1` でアプリ、テスト、計画、台帳、履歴、変更記録を含む11ファイルを確認しました。`git status --short` の出力は空でした。リモートは設定していません。

**報告文の例**（説明用）

> BUNDLE-01 の ISSUE-0001 が完了しました。名前を渡すと、その名前で挨拶します。省略時の挙動は変わりません。テストは2件合格し、監査エラーは0件でした。変更はローカルでコミット済みです。外部には送信していません。

[チュートリアルに戻る](tutorial.md) · [運用フローを確認する](../../README.md#運用フロー)

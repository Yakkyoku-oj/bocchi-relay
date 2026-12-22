# ぼっち Relay

**ひとり開発を、チームプレイに。**

ぼっち Relay（ぼっちリレー、英語名 Bocchi Relay）は、個人開発で Codex や Claude Code に実装・検証・レビューを引き継ぐためのスキルと運用ルールです。作業内容と進捗はローカルの Markdown で管理します。

配布元 `bocchi-relay` ／ 配布版 **1.2.1** ／ 運用規則 **v1** ／ Python 3.10 以上と Git

## はじめに

| やりたいこと | 開く文書 |
|---|---|
| Codex または Claude Code にスキルを入れる | [1. 導入手順](documents/guides/installation.md) |
| 小さな Python プロジェクトで、要件を伝えてから実装を受け取るまでを試す | [2. チュートリアル](documents/guides/tutorial.md) |
| 出力やテスト結果を見比べて、どこまで進んだか確認する | [3. 実行結果のサンプル](documents/guides/results.md) |

練習では、挨拶コマンドに名前を渡すと `Hello, Sora!` と返す機能を追加します。外部に送信せず、手元で変更を確認するところまで進められます。

## 運用フロー

複数の要望をまとめて起票するときは、[原文と検収単位の照合](skills/document-issue-manager/references/boundary-review.md)で、各条件をどの作業で確かめ、どこまで一緒に引き渡すかを確認します。

| # | 担当 | 工程 | スキル |
|---|---|---|---|
| 1 | 利用者 | 要件を定義する | — |
| 2 | エージェント | 候補検討は読み取り専用。起票依頼があれば Issue／Bundle を発行し再監査する | [document-issue-manager](skills/document-issue-manager/SKILL.md) |
| 3 | 利用者 | Bundle の実装を指示する | — |
| 4 | エージェント | Bundle を実装・検証し、必要な独立照合、引き渡し履歴、変更記録と対象限定の commit を行う | [execute-implementation-bundle](skills/execute-implementation-bundle/SKILL.md) |
| 5 | 利用者 | 引き渡し内容を確認し、取り込みを承認する | — |
| 6 | エージェント | 承認範囲と送信先を確認し、取り込み・push 後に再監査する | [execute-implementation-bundle](skills/execute-implementation-bundle/SKILL.md) |

Bundle は「取り込んでOK」の後に既定ブランチへ送信します。ローカルと作業ブランチの流れは [Git 運用](rules/git-workflow.md) にまとめています。利用者の実機確認は取り込み承認と別に扱います。監査のみの依頼では台帳を更新しません。

[repo-changelog-publish](skills/repo-changelog-publish/SKILL.md) は Bundle 外で対象となる変更の記録・公開を担当します。Bundle の変更記録や commit は実行スキルで完結します。

### Bundle 外の依頼例

| 依頼 | 扱い |
|---|---|
| 「企画書を作って」「検証手順案をレビューして」 | 作成・レビューのみ。履歴の追記、stage、commit、push は行いません |
| 「将来の受入例を含む計画書を変更履歴に記録して」 | 現行の受入判定に影響しなければ「文書のみ」に目的とリンクを記録。Issue ID は不要で、台帳は変更しません |
| 「既存 Issue の範囲内の表示不具合を直して公開して」 | 契約・スキーマ・画面構成が変わらなければ「ループ外」。検証後、履歴と commit に関連 Issue ID を記載し、送信範囲を確認します |

適用中の規則・指示を変える Markdown や Bundle の成果物は専用の手順で扱います。混在時は [判断表](rules/out-of-loop.md) に沿って対象を分け、送信は明示された範囲に限ります。

プロジェクトの初期化には [implementation-governance-init](skills/implementation-governance-init/SKILL.md) を使います。運用規則の本文は [rules/](rules/README.md) にあります。

## オフラインダッシュボード

正本ルートから隣のプロジェクトを指定する例です。Python 3.10 以上の標準ライブラリだけで生成できます。

```sh
python -B skills/repo-changelog-publish/scripts/generate_dashboard.py --repo "../sample-project"
```

配布後はインストールした `repo-changelog-publish` の `scripts/generate_dashboard.py` を絶対パスで指定します。同じ場所に `dashboard.html` が必要です。利用先で実行する場合は Python の `-I -B` を使います。

- `documents/` を優先し、なければ `docs/` を選びます。その下の `dashboard/index.html` をブラウザーで直接開くと、計画書、Issue、Bundle、依存先、確認待ちを検索できます。表示は生成時点の情報です。
- `--output .bocchi/dashboard/index.html` で出力先を変更できます。相対パスは `--repo` 基準です。既存の別用途の HTML、リンク経由の出力、台帳への書き込みは拒否します。失敗時は原因を表示して前のファイルを残します。
- 同じ配布先の監査スキルから明細を取得できない場合、計画書は閲覧でき、Issue と Bundle の件数は「未確認」になります。要件対応表があり、同じ配布先の起票スキルで照合できないときは再確認と表示します。
- 「文書のみ」と「ループ外」の commit では、対象の確定と変更履歴の更新後に同じ処理を実行します。閲覧、文書作成、履歴への記録だけの依頼では生成しません。HTML は追跡済みでも既定で公開対象外です。明示的に公開する際は、プロジェクト名・要約・確認手順・リンクなどの内容と差分を確認してください。生成失敗時は前回の HTML を送らず、HTML が必須なら公開を止めます。

## 構成

| パス | 内容 |
|---|---|
| `skills/` | スキル本体（エージェント非依存。Codex 用 UI メタデータは各 `agents/openai.yaml`、委譲の差分は `references/agent-*.md`） |
| `rules/` | 運用ルール（Master 規則、Issue／Bundle 形式、雛形） |
| `scripts/sync_skills.py` | スキルをエージェントのスキル置き場へ同期する |
| `scripts/check_public.py` | 個人環境・プロジェクト固有の情報が混入していないか検査する |
| `tests/` | 合成データだけを使う試験 |
| `skills/execute-implementation-bundle/scripts/audit_bundle.py` | 監査。件数・状態・blocked・確認キューを JSON で出し、`--update-master` で Master の生成領域を書く |
| `VERSION`, `CHANGELOG.md` | 版番号（semver）と変更履歴 |

## 利用者ごとの設定

設定は任意です。初めて設定する場合は [config.example.json](config.example.json) を `~/.config/bocchi-for-loop/config.json`（または環境変数 `BOCCHI_CONFIG` の指す場所）へコピーし、例示の値を置き換えます。既存の設定を例で上書きしないでください。

- `sync`: 同期先（`codex` → `~/.codex/skills`、`claude` → `~/.claude/skills`）とバックアップ先。
- `roles.implementation_helper.models` と `roles.independent_reviewer.models` には、利用可能なモデルを優先順に指定します。独立照合には実装に参加しない候補を確保します。`reasoning_effort` を省略すると実行環境の既定値を使います。共有設定の Claude モデルは Claude Code 側だけで扱います。Codex は両ロールとも該当候補を順位付けの前に除外し、指定・試行・予約を行いません。
- `public_check.forbidden`: 公開物に含めてはいけない語（プロジェクト名、利用者名など）。

### プロジェクトごとの任意設定

新しく初期化したプロジェクトでは、最初の Issue から依存先の宣言、最初の Bundle からリスクの宣言が必要です。適用開始番号と `governance.json` の設定は [Master の規則](rules/master-rules.md) を参照してください。

<a name="110-からの更新"></a>

[設定と復元の資料](documents/guides/maintenance.md) · [変更履歴](CHANGELOG.md) · [互換性の確認結果](tests/compatibility.md)

## スキルの同期

```sh
python scripts/sync_skills.py                       # dry-run（何も書かない）
python scripts/sync_skills.py --diff                # 差分も表示
python scripts/sync_skills.py --apply               # 同期する
python scripts/sync_skills.py --apply --adopt       # 手で置いた同名スキルを引き取る（先にバックアップ）
python scripts/sync_skills.py --target all --apply  # Codex と Claude Code の両方へ
```

同期したスキルには `.bocchi-for-loop.json`（出所と版）が置かれる。この印がない同名スキルは「管理外」として扱い、`--adopt` なしでは変更しない。上書きする前に、設定のバックアップ先へ複製する。同期先・バックアップ先がこのリポジトリ内を指す場合は停止する。

## コミットのメール保護と署名

[git-privacy-signing](skills/git-privacy-signing/SKILL.md) でメール保護と署名の設定を確認できます。単体導入の確認には `python -B scripts/sync_skills.py --target codex --skill git-privacy-signing --diff` を使います。全件同期でも追加されます。適用を希望する場合だけ、差分確認後に同じ対象で `--diff` を `--apply` に替えます。

例として「メールの公開状態を確認して」と依頼すると読み取りだけを行います。鍵の設定や履歴置換には個別の依頼が必要です。専用スキルを導入しなくても通常の commit と push は継続できます。

**メール保護を推奨します。** 未選択なら保護を維持します。GPG 署名はメール保護とは独立して選べます。

| 希望 | 手順 |
|---|---|
| 今後のメールを保護する | GitHub の Settings → Emails で Keep my email addresses private を選び、表示された noreply を `git config --local user.email "<noreply>"` に設定します。 |
| 保護しない | このリポジトリで本人が公開を認める値を明示し、同じコマンドで設定します。クローンにも記録が残ります。ファイル・本文・第三者の検査は継続します。 |
| 後から変更・署名する | [メールと署名の設定](rules/git-privacy-signing.md#初期設定) をやり直します。通常の新規コミットに履歴置換は不要です。 |
| 過去分も修正する | 設定だけでは過去のコミットは変わりません。[退避と履歴移行](rules/git-privacy-signing.md#過去の履歴) で対象を確認します。 |

アカウント全体の設定とローカル設定は別です。GitHub の [Block command line pushes that expose my email](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/blocking-command-line-pushes-that-expose-your-personal-email-address) は直近のコミットの作者メールを調べるため、全履歴の検査も必要です。拒否時に自動解除しません。

## 公開前の検査

過去の個人情報を修正するときは [履歴修正の条件](rules/git-workflow.md#個人情報を保護するための履歴修正) を確認する。通常の送信で分岐したら停止する。メール保護・署名移行のためのリモート置換は専用スキルで復元確認と個別承認を経た場合だけ許可する。

ファイル検査とは別に、[メールアドレスの保護](rules/git-workflow.md#メールアドレスの保護) に従って commit 前後と push 前に作成者・コミッター・本文を確認する。GitHub 用の noreply は各自のリポジトリ設定に保存する。公開範囲の変更前には既存履歴も確認する。

```sh
python scripts/check_public.py
python -B -m unittest discover -s tests
```

commit の前に両方を実行する。`check_public.py` は個人のホームディレクトリのパス、ドライブ文字付きの絶対パス、メールアドレス、設定の `forbidden` に挙げた語を検出する。

### push 後の自動検査

この配布元では push ごとに [Regression](.github/workflows/regression.yml) が上記の2つの検査を別々に実行します。GitHub の **Actions → Regression** で対象のブランチまたはタグとコミット ID を照合し、`Unit tests` と `Public check` の両方の結果を確認してください。CodeQL は別の検査です。

CI は利用者設定を読み込まないため、公開検査では組み込み規則だけが働きます。個人の禁止語も含めて送信前に手元で検査してください。push 後に検出された情報はすでに送信されています。

検出値や試験データを公開ログに残さないように、両コマンドの出力は表示しません。失敗したジョブのステップを確認し、同じコミットで該当するコマンドを手元で再実行してください。公開検査の結果を共有する場合は、検出値を伏せてください。

## リポジトリに置かないもの

- 個別プロジェクトの名前・パス・Issue・管理文書・実データ、利用者の個人環境の情報。
- 導入・移行で生成したパッチ・差分・適用記録。適用記録は対象プロジェクト側に残す。

Python 3.10 以上の標準ライブラリだけで動く。

## ライセンス

このリポジトリのコード、スキル、運用規則、文書には [MIT License](LICENSE) を適用します。

# 変更履歴

## 1.3.0 - 2026-12-30

- 5スキルの配布用 Python ファイルを1本ずつ実行できます。開発用の正本は分割して管理しています。[導入手順](documents/guides/installation.md#配布用ファイルを1本だけ使う)で同期後に必要な `.py` を取り出し、`python -I -B` で実行してください。
- ダッシュボード生成器に HTML と読み取り専用の監査・要件照合を組み込みました。公開スキルだけでも正常な台帳の件数を集計できます。監査不能時は「未確認」、要件を照合できないときは「再確認」です。
- 登録した正本から同期内容を生成し、公開検査と同期先の重複検査を配置前に行います。公開検査は読み取れないファイルも報告します。更新が中断した場合の復旧と再試行の手順を整えました。
- 監査・初期化で Issue のファイル名、内部 ID、所属リンクの不一致を検出します。実装スキルの参照先を工程ごとに整理し、取り込み前後の再開手順を統一しました。push 時の回帰と公開検査を別々に確認できます。
- 運用規則 v1、利用者設定の場所、管理マーカー、既存の CLI と JSON 形式は維持します。[更新と切り戻し](documents/guides/maintenance.md)・[互換性の確認結果](tests/compatibility.md)・[公開前の検査](README.md#公開前の検査)をご確認ください。

## 1.2.1 - 2026-12-13

- [起票前の確認](skills/document-issue-manager/references/boundary-review.md)に、異なる規模の要望を分ける判断、原文からの反証、中断後に再確認する範囲を追加しました。既存の台帳・CLI・JSON形式は変わりません。
- 1.2.0からこの変更だけを適用する場合は、同期先を確認し `python -B scripts/sync_skills.py --target codex --skill document-issue-manager --diff` で確認した範囲を同期します。復旧には同期時の同スキルの退避版を使います。

## 1.2.0 - 2026-12-13

配布版を 1.1.0 から更新しました。運用規則は v1（`"rules_version": "1"`）を維持します。既存台帳の一括移行や採番のやり直しは不要です。[導入と復元](documents/guides/maintenance.md#110-からの更新)と[互換性の確認結果](tests/compatibility.md)を参照してください。

- 監査で依存先や所属の欠落を検出し、誤った着手候補と完了判定を防ぎます。新規の空台帳では依存とリスクの宣言を最初から必須にします。既存の v1 では必須にする開始番号を個別に設定できます。
- 利用者の確認待ちが残る引き渡し候補と受入完了を区別します。監査の `--details` で完了分を含む明細、未充足理由、確認手順を参照できます。既定の監査は読み取り専用です。
- 計画書の指定範囲だけを `scan --read-only` で確認できます。同日の再走査で既存の判断を残し、要件対応表から原文と Issue の関係を追跡できます。
- 実装補助と独立照合の候補を実行環境ごとに選びます。共有設定の Claude モデルは Claude Code だけが使い、Codex は候補順を決める前に除外します。
- Bundle と文書のみの公開手順を分け、既存のステージとの重複、未承認の送信予定をそれぞれ検査します。
- オフラインで計画書・Issue・Bundle を検索できる単一 HTML を生成できます。監査できない場合は未確認と表示し、生成に失敗しても旧版を残します。HTML の公開には明示的な指定が必要です。

## 1.1.0 - 2026-11-11

- `implementation-governance-init` に `migrate_to_v1.py` を追加した。既存の pre-v1 プロジェクトの Master 全文を `issues/history/YYYY-MM.md` へ移し、`governance.json` と v1 の Master を作る。既定は dry-run で、Master に未 commit の変更があるときや移行済みのときは止まる。
- 監査の `--bundle` の `complete` を全体集計と同じ判定にした（`wont_do` を完了に数える）。Bundle を閉じる条件にも `wont_do` を加えた。
- 監査が、複数の Issue が同時に `in_progress` のとき、v1 プロジェクトの blocked Issue の `blocked_reason` が未設定または未知のときに警告する。`in_progress` が複数の Bundle にまたがるとき、スキルは Bundle を選ばず利用者に確認する。

## 1.0.1 - 2026-11-10

- 監査の `--update-master` 実行時、`master_chars` に更新後の Master の文字数を出す（従来は更新前の値）。導入先での手作業移行（P3）で見つかった不備。

## 1.0.0 - 2026-11-10

運用ルール v1。導入先プロジェクトでは `<doc-root>/issues/governance.json` の `rules_version: "1"` で有効になる。`governance.json` のないプロジェクト（pre-v1）では、スキルは従来どおり commit せずに動く。

- Master を「現在位置・共通規則・状況（自動生成）」に限定し、1万字以内に保つ。経緯は `issues/history/YYYY-MM.md` に追記する。件数・未完了 Bundle・blocked 一覧・利用者の確認キュー・適用版は監査スクリプトの `--update-master` が生成領域に書く。
- 読込範囲: Bundle 実行の開始時は Master の現在位置と共通規則、Bundle、所属 Issue、リンク先の該当節だけを読み、状態は監査 JSON で確認する。
- Git 操作をスキルが行う: Bundle 完了時に全体回帰を実行して commit し、「取り込んでOK」の後に push する。クラウドで動くエージェントだけ `bundle/<番号>-<slug>` ブランチと PR を使う（`rules/git-workflow.md`）。
- プロジェクト設定 `governance.json`（適用版、既定ブランチ、全体回帰コマンド、blocked 棚卸しの日数 14、Master の文字数上限）。
- 独立照合はリスク区分（`Risk:` 行）のある Bundle だけ、実装と別のモデルで差分と証拠に限って行う。
- `blocked_reason`（`user_acceptance`／`external`／`decision`／`dependency`）。利用者の確認待ちを確認キューとして分け、それ以外の blocked は 14 日を超えると継続／wont_do の判断を求める。
- 監査: Bundle ID の3桁以上対応、依存の循環検出、ブロック形式の `depends_on`、リンク検査、旧形式（docs ルート、AGENTS.md なし、まとめ形式の Bundle 文書、一枚物の CHANGELOG.md、Master の文字数）の警告。Windows でリダイレクトしても JSON を UTF-8 で出す。
- ループ外の小修正の記録範囲（`rules/out-of-loop.md`）。
- `implementation-governance-init` が v1 の Master と `governance.json` を作る。Master に絶対パスを書かない。

## 0.1.0 - 2026-11-10

既存の運用中スキルを独立リポジトリへ移した最初の版。スキルの動作（監査・初期化・候補抽出の結果）は移行前と同じ。

- `document-issue-manager`、`execute-implementation-bundle`、`implementation-governance-init`、`repo-changelog-publish` を移した。
- スキル本文から利用者固有のパスと特定プロジェクトのフォルダ名を除き、`<skill-dir>`・`<doc-root>` の相対表記と汎用の例にした。
- `execute-implementation-bundle` の委譲をモデル名固定からロール指定に変え、モデルの優先順は利用者設定（`roles.implementation_helper.models`）から読むようにした。Codex／Claude Code 固有の指定は付録に分けた。
- 運用ルール本文を `rules/` に置いた。
- `scripts/sync_skills.py`（dry-run、差分、所有確認、上書き前バックアップ）と `scripts/check_public.py`（公開前検査）を追加した。

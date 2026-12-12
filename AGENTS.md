# bocchi-for-loop 作業ガイド

このリポジトリは、ローカルの Markdown で Issue と Bundle を管理するスキルと運用規則の配布元です。この製品自身の開発には [運用規則 v1](rules/README.md) と [プロジェクト設定](documents/issues/governance.json) を使います。返答、計画、報告は原則として日本語で行います。

## 作業開始時の確認

1. 依頼が調査・レビュー、起票、実装、配布・公開のどれに当たるかを確認する。調査や監査だけの依頼では、台帳の更新やファイル生成を行わない。
2. `git rev-parse --show-toplevel` と `git status --short --branch` でルート、ブランチ、既存差分を確認する。未追跡ファイルとステージ済みの変更も確認し、自分の作業と区別する。
3. [README](README.md) で構成を把握し、対象の参照元、関連する規則、スキル、試験を確認する。計画書の提案と現行の動作を区別する。作業中に対象が変わった場合や所有が重なる場合は該当部分を止め、独立した作業を続ける。

## 工程別の参照先

| 工程 | 確認するもの |
|---|---|
| 要件整理・起票 | [document-issue-manager](skills/document-issue-manager/SKILL.md)、[台帳の説明](documents/issues/README.md)、[Issue雛形](documents/issues/TEMPLATE.md)、[Issue形式](rules/issue-format.md)、[Bundle形式](rules/bundle-format.md) |
| 監査・実装・再開 | [execute-implementation-bundle](skills/execute-implementation-bundle/SKILL.md)、[Master](documents/issues/MASTER-IMPLEMENTATION.md) の現在位置と共通規則、対象Bundleと全所属Issue |
| 初期化・移行 | [implementation-governance-init](skills/implementation-governance-init/SKILL.md)、[Master規則](rules/master-rules.md)、[雛形](rules/templates/) |
| 変更記録・取り込み | [Git運用](rules/git-workflow.md)、[ループ外の条件](rules/out-of-loop.md)、[repo-changelog-publish](skills/repo-changelog-publish/SKILL.md) |

## Issue と Bundle の運用

監査は正本ルートから読み取り専用で実行する。個別の監査では `--bundle` に対象IDを指定する。

```sh
python -B skills/execute-implementation-bundle/scripts/audit_bundle.py --repo .
```

- 起票前に既存ファイルの最大番号と重複候補を検索する。台帳を確認できない場合は番号を推測しない。既定ブランチで直列に採番し、原文の該当節、依存、受入条件、所属、リスクを確認する。
- 実装は一度に1本のBundleを扱う。監査エラーがある箇所では着手候補の表示だけで進めない。Entry Conditions と各依存先の存在・`done` を確認し、着手するIssueだけを `in_progress` にする。`wont_do` はBundle完了数に含めるが、依存を満たさない。
- 検証結果と証拠の所在を Issue の Notes に追記する。利用者の確認だけが残る場合は `blocked` と `blocked_reason: user_acceptance` を設定し、確認手順と期待結果を残す。取り込み承認だけで受入済みにしない。
- 起票・状態変更後に再監査する。Master の現在位置は必要に応じて置き換え、生成領域は監査に `--update-master` を付けて更新する。件数や一覧を手で修正しない。

## 正本の編集と互換性

- 必要な箇所だけを既存の書式に合わせて変更する。手編集は原則として `apply_patch` ツールを使い、UTF-8・LFを保つ。
- スキルの編集対象はこのリポジトリの `skills/`。配布先やプラグインキャッシュを直接編集しない。既存の `AGENTS.md` や `SKILL.md` の変更前にリンク先を確認し、実ソースをリポジトリ外にバックアップする。リンクやメタデータを保持できない場合は更新を止める。
- `rules/issue-format.md` と `rules/git-workflow.md` は各スキルの `references/` 内の複製と一致させる。`rules/templates/` を変更するときは初期化スクリプトの生成結果と移行処理への影響も確認する。
- 配布版の `VERSION` と運用規則の `rules_version` を別に扱う。既存CLI、JSONのキーと型、読み取り専用の既定動作、`docs/` 互換、pre-v1の非コミット運用を守る。互換性に影響する変更は先に対象と移行方法を示す。
- モデル名や同期先は利用者設定で管理する。

## サブエージェントのモデル選択

- 実装補助と独立レビューのどちらも、委任元の実行環境に適用する候補だけを設定順に扱う。同じワークスペースで Claude Code を並行利用するための Claude モデル指定は、Claude Code 側だけに適用する。
- Codex は Claude モデルを候補から先に除外し、指定・試行・予約を行わない。除外分は選択失敗や代替使用に数えない。残った先頭が Codex の第一候補となる。
- 委任前に権限と選択可否を確認する。該当候補がなければ実装補助は親が引き取る。リスクのあるBundleでは実装参加モデルと異なる独立レビュー候補を確保し、実施できなければ理由と未検証範囲を報告する。

## 検証と Git 運用

Python 3.10以上の標準ライブラリと合成データを使う。利用先の台帳・個人設定・認証情報・実行ログを正本に持ち込まない。変更に対応する試験を実行し、commit 前には `governance.json` の全体回帰を行う。

```sh
python -B -m unittest discover -s tests
python -B scripts/check_public.py
```

- スキルや同期処理の変更時は `python -B scripts/sync_skills.py --target codex --diff` で追加・変更・削除を確認する。実環境への同期は明示的な依頼がある場合だけ行う。
- 回帰失敗時はBundleを閉じない。実行できない検査は理由、代替検証、未検証範囲を記録する。
- Bundleの引き渡し、変更記録、対象限定のcommitは実行スキルが担当する。公開スキルで同じ変更を再度commitしない。既存のステージを勝手に含めたり解除したりしない。
- 既定ブランチへの取り込み・pushは利用者の「取り込んでOK」の後に限る。送信先と送信予定の全コミットを確認し、別作業や未承認の変更が混ざる場合は送信を止める。
- 作業後に差分を再確認し、変更点、検証結果、残る課題、実際に行ったGit操作を簡潔に報告する。レビューでは重要度順に該当ファイルと行番号を示す。

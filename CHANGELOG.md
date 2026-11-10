# 変更履歴

## 0.1.0 - 2026-11-10

既存の運用中スキルを独立リポジトリへ移した最初の版。スキルの動作（監査・初期化・候補抽出の結果）は移行前と同じ。

- `document-issue-manager`、`execute-implementation-bundle`、`implementation-governance-init`、`repo-changelog-publish` を移した。
- スキル本文から利用者固有のパスと特定プロジェクトのフォルダ名を除き、`<skill-dir>`・`<doc-root>` の相対表記と汎用の例にした。
- `execute-implementation-bundle` の委譲をモデル名固定からロール指定に変え、モデルの優先順は利用者設定（`roles.implementation_helper.models`）から読むようにした。Codex／Claude Code 固有の指定は付録に分けた。
- 運用ルール本文を `rules/` に置いた。
- `scripts/sync_skills.py`（dry-run、差分、所有確認、上書き前バックアップ）と `scripts/check_public.py`（公開前検査）を追加した。

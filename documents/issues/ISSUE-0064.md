---
id: ISSUE-0064
status: done
created_at: 2026-12-30
updated_at: 2026-12-30
priority: A
area: skills
depends_on: [ISSUE-0058, ISSUE-0060]
source:
  - documents/issues/_candidates/review-post-bundle20.md#配布時の依存モジュール統合
  - scripts/sync_skills.py
  - scripts/shared_files.py
  - skills/implementation-governance-init/scripts/initialize_governance.py
  - skills/implementation-governance-init/scripts/migrate_to_v1.py
  - skills/document-issue-manager/scripts/document_issue_manager.py
  - skills/execute-implementation-bundle/scripts/audit_bundle.py
  - skills/git-privacy-signing/scripts/check_migration.py
  - tests/test_shared_sync.py
---

# ISSUE-0064 配布時に Python の依存モジュールを統合し、各スクリプトを1本で実行可能にする

## Background

1.2.1 では補助ファイルを参照できない環境で、初期化・v1 移行・起票・監査・履歴移行検査の読み込みに失敗する。

## Scope

4スキルの上記5本を対象に、分割した正本と従来の直接実行を維持し、同期時に各配布用ファイルを生成する。ダッシュボードへの適用は [ISSUE-0065](ISSUE-0065.md) が担当する。

## Tasks

- [x] 初期化と監査の共通パーサー、v1 移行から初期化を経由する依存、起票の解析・照合、履歴の検証を正本から取り込む。対象外のコードや別の CLI の起動処理を実行せず、名前の衝突を防ぐ。
- [x] [配布前検査](ISSUE-0058.md) に生成処理を接続する。差分表示・公開検査・配置で同じ生成内容を使い、入力の欠落や統合失敗は書き込み前に報告する。

## Done Criteria

- [x] 各配布用ファイルが Python 3.10 以上の標準ライブラリと必要な Git コマンドで動作する。隣のファイルや検索パスの追加は不要で、正本と CLI 引数・JSON のキーと型・終了コード・書き込み条件が一致する。
- [x] [所属の同一性](ISSUE-0060.md) の検査を含む正本の変更が配布物に反映され、同じ入力で再同期すると `unchanged` になる。生成・検査失敗時は正本・同期先・退避先を変更せず、既存の所有判定と復旧試験が通る。

## Notes

- [追加要件](_candidates/review-post-bundle20.md#配布時の依存モジュール統合) に基づく。[BUNDLE-26](bundles/BUNDLE-26-standalone-scripts.md) で配布版 1.3.0 に向けて検証する。

- 2026-12-30 scripts/standalone.py と scripts/sync_skills.py で指定した依存だけを正本から静的に組み込み、別の起動処理を除外。同期計画に使うバイト列を検査し、同じ内容を配置する。正本の直接実行と同梱ファイルは維持。
- 2026-12-30 tests/test_shared_sync.py・test_sync_skills.py の28件と test_compatibility.py の6件合格。差分文字列を行単位で照合するよう試験を修正し再実行。共通パーサーの変更伝播、生成失敗時の無変更、所有判定、復旧、再同期時の unchanged を確認。5本を一時ディレクトリに個別配置し python -I -B -S で読み込み、合成データで正本と JSON・終了コード一致（初期化、起票、監査は正常、移行済み台帳と空の履歴移行指定は拒否）。正常移行を含む通し検証は ISSUE-0066 に記録する。

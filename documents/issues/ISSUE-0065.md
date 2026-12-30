---
id: ISSUE-0065
status: done
created_at: 2026-12-30
updated_at: 2026-12-30
priority: B
area: dashboard
depends_on: [ISSUE-0018, ISSUE-0064]
source:
  - documents/issues/_candidates/review-post-bundle20.md#ダッシュボードの単独生成
  - skills/repo-changelog-publish/scripts/generate_dashboard.py
  - skills/repo-changelog-publish/scripts/dashboard.html
  - skills/repo-changelog-publish/SKILL.md
  - skills/execute-implementation-bundle/scripts/audit_bundle.py
  - skills/document-issue-manager/scripts/document_issue_manager.py
  - tests/test_generate_dashboard.py
  - tests/test_compatibility.py
---

# ISSUE-0065 HTML と監査・要件照合を内包し、ダッシュボードを単独で生成する

## Background

1.2.1 の生成器は隣に HTML がないと失敗する。HTML を添えても監査スキルがなければ件数は未確認となり、起票スキルがなければ要件対応表を照合できない。

## Scope

配布する `generate_dashboard.py` だけで、計画書の閲覧、Issue・Bundle の集計、要件対応表がある場合の照合まで行えるようにする。開発用の HTML と判定処理は各正本で管理する。

## Tasks

- [x] [配布時の統合処理](ISSUE-0064.md) でテンプレートと読み取り専用の監査・照合処理を取り込む。単体同期でも他スキルの導入や対象プロジェクト内のコード探索を不要にする。
- [x] 配布版と開発用の実行条件を手順に明記する。従来の単体同期試験を、正常な入力で集計できる場合と、検証できない入力を扱う場合に分ける。

## Done Criteria

- [x] 外部 HTML・他スキル・ネットワークのない環境で生成できる。正常な合成台帳では正本一式と件数、所属、確認待ち、計画書と要件の対応が一致する。監査不能時は「未確認」、対応表の照合不能時は「再確認」となり、誤った0件や完了を表示しない。
- [x] 対象プロジェクトや `PYTHONPATH` にある同名コードを実行しない。台帳の変更、無関係なファイルの上書き、リンク経由の出力を防ぎ、生成失敗時は前回の正常な HTML を保持する。公開は引き続き明示時に限る。

## Notes

- [追加要件](_candidates/review-post-bundle20.md#ダッシュボードの単独生成) に基づく。[BUNDLE-26](bundles/BUNDLE-26-standalone-scripts.md) で配布版 1.3.0 に向けて検証する。

- 2026-12-30 scripts/standalone.py で正本の HTML、監査、計画書の要件照合を同期用の生成器に内包。開発時の隣接ファイル・スキルを使う条件は README と公開スキルに明記。出力先のハードリンクも拒否する。
- 2026-12-30 tests/test_generate_dashboard.py・test_shared_sync.py・test_compatibility.py 計32件合格。正本と単独版で件数・所属・確認待ち・要件の一致、不正な所属の未確認と要件照合失敗の再確認、同名コードの排除、台帳・別ファイル・旧 HTML の保護を確認。試験の環境変数を子プロセス限定にして再実行した。実サイトへの公開なし。

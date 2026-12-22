---
id: ISSUE-0055
status: done
priority: C
area: operations
depends_on: [ISSUE-0043, ISSUE-0047]
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#利用者向けの説明
  - README.md
  - scripts/bocchi_config.py
  - scripts/sync_skills.py
  - skills/repo-changelog-publish/scripts/generate_dashboard.py
  - documents/guides/installation.md
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0055 設定名を維持する理由を README に添え、文体を統一する

## Background

製品名と設定ディレクトリや管理用ファイルの名前が異なるため、利用者が自分で改名すべきか迷う。同期や公開前検査の説明には常体が混在している。

## Scope

README の現行案内と文体。設定の移行、識別子の変更、旧版向け手順の再掲は対象外。

## Tasks

- [x] [設定の案内](../../README.md#利用者ごとの設定) に、設定先・同期マーカー・生成 HTML の識別子は互換性のため維持し、利用者による改名は不要と短く明記する。
- [x] 同期、公開前の検査などの説明文を敬体に統一する。見出し、表の項目名、コード、コマンド、依頼の引用は役割に応じた表現を保つ。

## Done Criteria

- [x] 実装と照合し、設定先、BOCCHI_CONFIG、管理用の印と上書き保護が正しく案内されている。製品名と配布元の表記、旧版手順の分離が保たれる。
- [x] README の説明文を通読し、警告や承認条件の意味が変わらず、導入3文書と既存の見出しへのリンクが解決する。実行ファイルや利用者設定の変更はない。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#利用者向けの説明) に基づく。[BUNDLE-20](bundles/BUNDLE-20-readme-clarity.md) で検証する。
- 2026-12-22 [利用者ごとの設定](../../README.md#利用者ごとの設定)で、移行・改名が不要な理由を明記。[設定の読み込み](../../scripts/bocchi_config.py)の既定パスと環境変数の優先、[同期処理](../../scripts/sync_skills.py)の管理用ファイル・出所・退避条件、[ダッシュボード生成](../../skills/repo-changelog-publish/scripts/generate_dashboard.py)の文書型宣言とコメントによる上書き判定を照合した。実行ファイルや利用者設定の変更なし。
- 2026-12-22 README を通読し、運用フロー、設定、同期、公開前の検査などの説明を敬体に統一。製品名と配布元、旧版手順の分離、警告、取り込みと履歴置換の承認条件を維持。変更前との比較で見出し14件、既存アンカー、コードブロック3か所、依頼の引用、リンク先25件とコマンドの一致を確認。
- 2026-12-22 `python -B -m unittest discover -s tests -p test_repository.py -k test_relative_links_resolve` は1件合格。Python で README と[導入手順](../guides/installation.md)・[チュートリアル](../guides/tutorial.md)・[実行例](../guides/results.md)の相対リンクおよび README への参照を検査し、記録追記前の77件（うち見出し等の指定33件）がすべて解決した。README の外部リンクも GitHub Docs の該当ページを確認。
- 2026-12-22 `python -B -m unittest discover -s tests` は163件合格。`python -B scripts/check_public.py` は検出0件。

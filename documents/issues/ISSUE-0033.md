---
id: ISSUE-0033
status: done
priority: A
area: operations
depends_on: [ISSUE-0032]
source:
  - documents/issues/bundles/BUNDLE-10-email-signing.md
  - documents/issues/ISSUE-0030.md
  - rules/git-workflow.md
created_at: 2026-12-13
updated_at: 2026-12-21
---

# ISSUE-0033 最新の main からメール保護・署名済みの履歴を作成して検証する

## Background

既存の保護候補には後続の開発成果が含まれないため、移行時点の先端を基準にする。

## Scope

実履歴の非公開バックアップ、隔離コピーでの修正、復元と新旧照合。送信は含めない。

## Tasks

- [x] ローカルと送信先の main、署名、タグ、旧 ID 参照、共同作業を確認する。新規コミットを含む基点を確定し、台帳の作業差分を分離・保全する。非公開領域へ退避し、復元先の履歴と内容を照合する。
- [x] ローカル修正の明示承認後、専用スキルで隔離コピーの全履歴を検査し、本人の対象メールだけを置換して本人コミットに署名する。第三者の帰属や既存署名を損なう場合は停止する。

## Done Criteria

- [x] 新旧 ID 対応表を非公開で保持し、全ツリー・作者・日時・本文・親子関係と変更順序を照合する。許可した置換と署名、必然的な ID 変更以外に差分がなく、漏えい検査・署名検証・全体回帰に合格する。
- [x] 基点の進行や検証失敗時は候補を送信せず、最新の基点から再作成・再検証する。旧候補で後続コミットを失わない。

## Notes

- [専用スキルの導入](ISSUE-0030.md) と [BUNDLE-10 の引き渡し条件](bundles/BUNDLE-10-email-signing.md#handoff) を踏まえた実環境適用。確認結果は機密情報を除いて記録する。
- 2026-12-21 本人から全17件の帰属確認と隔離コピーでの修正承認を取得。台帳を分離し、非公開の before.bundle の復元と全オブジェクト一致、fsck を確認。本人メール12件の両欄を置換し、移行時点で17件に署名。新旧対応表と候補 bundle は非公開保管。[履歴照合](../../skills/git-privacy-signing/scripts/verify_history.py) は17件、変更24欄、署名17件で一致。到達可能な480オブジェクトに旧メールなし。復元先・候補とも UTF-8 環境で python -B -m unittest discover -s tests は129件合格、python -B scripts/check_public.py は検出0件。

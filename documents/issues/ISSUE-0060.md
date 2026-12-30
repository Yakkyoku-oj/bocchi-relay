---
id: ISSUE-0060
status: done
priority: A
area: audit
depends_on: [ISSUE-0004, ISSUE-0007, ISSUE-0051]
source:
  - documents/issues/_candidates/review-post-bundle20.md#所属の同一性
  - rules/issue-format.md
  - rules/bundle-format.md
  - skills/execute-implementation-bundle/scripts/audit_bundle.py
  - skills/execute-implementation-bundle/scripts/bocchi_markdown.py
  - tests/test_audit.py
  - tests/test_generate_dashboard.py
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0060 Issue のファイル名・内部 ID・所属リンクの一致を監査する

## Background

依存のない2件の内部 ID を交換した場合や、リンク先だけを別の実在 Issue に変えた場合に誤った所属が監査を通る。

## Scope

所属を定義する Issues 節、参照ファイルと監査結果の利用先。既存台帳の自動改名・採番・所属修正は行わない。

## Tasks

- [x] ファイル名、frontmatter の id、所属リンクの表示 ID、解決先の正規ファイルを照合し、不一致を位置と理由付きの監査エラーにする。既存の相対表記・旧台帳への影響を事前に整理する。
- [x] 全体・個別・詳細監査、Master 更新、初期化とダッシュボードで整合させる。共通パーサーを変更する場合は正本から再生成し、同梱先を検査する。

## Done Criteria

- [x] 内部 ID の交換、表示と実在の別ファイル、参照先欠落・重複を合成し、該当 Bundle を着手・完了・引き渡し候補にせず、エラー時は Master を変更しない。
- [x] 正常例、コード・コメント・所属節外のリンク、既存の docs 互換も試験する。全体と個別で結果が一致し、表示側で誤った所属を確定しない。配布元の台帳でも警告・エラーを再確認する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#所属の同一性) に基づく。[BUNDLE-23](bundles/BUNDLE-23-issue-identity.md) で検証する。

- 2026-12-30 [共通パーサー](../../skills/execute-implementation-bundle/scripts/bocchi_markdown.py) を初期化側へ再生成。ファイル名・宣言・リンクの不一致を検出し、自動修正せず [照合手順](../../rules/bundle-format.md) を案内する。[監査試験](../../tests/test_audit.py) で ID 交換・別の実在ファイル・欠落・重複・相対表記、全体と個別の一致、初期化と Master 更新拒否を確認。[表示試験](../../tests/test_generate_dashboard.py) で docs の誤った参照が未確認になることを確認。
- UTF-8 で `python -B -m unittest discover -s tests` 179件合格、`python -B scripts/check_public.py` 検出・検査不能0件。配布元の監査は警告・エラーなし。共通ファイル検査は差分なし、Codex 同期の差分は追加1・変更9・削除0。実環境への適用なし。
- 2026-12-30 独立照合（Codex の適用候補第1位）が監査・共通パーサー・初期化・規則と追加試験を完了条件に照合。不一致なし。

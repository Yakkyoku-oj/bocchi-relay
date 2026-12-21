---
id: ISSUE-0048
status: done
priority: A
area: workflow
depends_on: []
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#規則の読み取り
  - skills/execute-implementation-bundle/SKILL.md
  - rules/git-workflow.md
  - skills/execute-implementation-bundle/references/acceptance-resume.md
  - tests/test_delegation.py
  - tests/test_git_workflow.py
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0048 現行の読み取り量と工程別の判断例を記録する

## Background

実行スキルの全文量だけでは、どの工程でどの参照が負担になるか分からない。改訂後に安全条件の欠落も比較できる基準を作る。

## Scope

実行スキルと関連規則の読み取り経路、合成事例による判断表。現行規則の改訂は後続で行う。

## Tasks

- [x] 通常の着手、読取専用監査、確認待ちの再開、リスクありの引き渡し、承認後の送信について、必読の節・条件付きの節・重複箇所を整理する。
- [x] 各例の入力、参照する節、期待する操作と禁止される副作用を対応付ける。監査エラー、未完了依存、既存の stage、独立候補不足、送信範囲の不一致も含める。

## Done Criteria

- [x] 同じ版・範囲・単位で第三者が必読量と重複を再集計できる。トークン数を使う場合は計測方法を記し、推定値と実測値を区別する。
- [x] 各判断に根拠と確認方法がある。特に受入確認と取り込み承認の取り違え、pre-v1 での自動 commit、未承認の push を不合格と判定できる。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#規則の読み取り) に基づく。[BUNDLE-15](bundles/BUNDLE-15-simplify-rules.md) で検証する。
- 2026-12-21 [読み取り経路と13件の判断例](../../tests/bundle-reading.md) を固定。`python -B tests/measure_bundle_reading.py` と `--baseline` が全5経路で一致。通常着手は25,534バイト、本文は21,663バイト。Git 運用と詳細が重なる6組を行番号と節で記録した。

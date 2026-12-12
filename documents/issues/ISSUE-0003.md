---
id: ISSUE-0003
status: open
priority: A
area: audit
depends_on: [ISSUE-0002]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0003 Riskと所属Issueを文書の構造に沿って読む

## Background

空のRiskが次の見出しを取り込み、例示だけの番号付きリンクも所属と認識される。

参照要件　[REQ-02 依存とリスクの適用境界](../planning/update-1.2.md#req-02)、[REQ-03 着手と所属の整合](../planning/update-1.2.md#req-03)

所属　[BUNDLE-02](bundles/BUNDLE-02-audit.md)

## Scope

audit_bundle.py のBundle読取、rules/bundle-format.md、tests/test_audit.py。

## Tasks

- [ ] Riskを行内で解析し、なし、規定の4区分、複数区分、空欄、未知値、重複行、なしとの混在を判別する。
- [ ] 正式な Issues 節の番号付きリンクだけを所属とし、コード・例示を除外する。旧表記の互換読取と診断を規定する。

## Done Criteria

- [ ] 2桁と3桁のIDを数値比較し、境界前後の不足が期待した警告またはエラーになる。旧表記と区分の複数指定を試験する。
- [ ] 空欄が次行を消費せず、未知区分で独立照合不要と判断しない。所属0件・重複・欠落でエラーになる。

## Notes

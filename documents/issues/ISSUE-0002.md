---
id: ISSUE-0002
status: done
priority: A
area: audit
depends_on: [ISSUE-0001]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0002 依存の書式とv1の適用境界を検証する

## Background

現行のID抽出では壊れた配列と依存なしを区別できず、未知の規則版も通過する。

参照要件　[REQ-02 依存とリスクの適用境界](../planning/update-1.2.md#req-02)

所属　[BUNDLE-02](bundles/BUNDLE-02-audit.md)

## Scope

audit_bundle.py の frontmatter・設定読取、rules/master-rules.md、tests/test_audit.py。

## Tasks

- [x] 配列とブロックを要素単位で解釈し、省略・空値・空配列・不正ID・自己参照・循環を区別する。
- [x] IssueとBundleの開始番号を独立した任意設定とする。pre-v1、既存v1、未知版、破損設定を区別し、型不正や未知版の自動更新を防ぐ。

## Done Criteria

- [x] 各境界の直前・一致・直後と未設定を試し、旧v1の不足は集計警告、境界以降はエラーになる。
- [x] 空配列と正しい依存リストを受理し、欠落参照・循環は旧環境でもエラー。不正値を確認済みの依存なしにしない。

## Notes

### 2026-12-12

- `depends_on` を要素単位で検証し、旧v1の省略・不正は理由別に集計する。開始番号の2設定は任意で、既存の設定ファイルは変更しない。
- `python -B -m unittest discover -s tests -p test_audit.py` で20件成功。境界・配列・ブロック・不正値に加え、未知版や設定破損時にMasterが変化しないことを確認した。

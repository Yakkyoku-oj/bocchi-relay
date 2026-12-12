---
id: ISSUE-0013
status: open
priority: A
area: workflow
depends_on: [ISSUE-0012]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0013 実装参加者から独立したレビュー候補を確保する

## Background

補助に最後の別モデルを使うと、リスクのあるBundleの独立照合が成立しなくなる。

参照要件　[REQ-09 委任と独立性](../planning/update-1.2.md#req-09)

所属　[BUNDLE-05](bundles/BUNDLE-05-workflow.md)

## Scope

execute-implementation-bundle の割当て・独立レビュー手順、両エージェント付録と合成判断表。

## Tasks

- [ ] 実装前に親と補助を含む参加モデルを照合し、独立候補がなくなる場合は補助を使わず親が担当する。
- [ ] 履歴を継承せず、受入条件、対象差分、未追跡を含む新規ファイル、証拠だけを読み取り用に渡す。指摘と解決状況を記録する。

## Done Criteria

- [ ] 同一モデルの別セッション・別強度、複数の実装参加者、候補不足、権限なしを試し、独立性の成立を正確に報告する。
- [ ] 実施不能なら理由・未検証範囲・親の確認を記し、独立照合済みと数えない。導入先の必須条件を緩めない。

## Notes

---
id: ISSUE-0013
status: done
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

- [x] 実装前に親と補助を含む参加モデルを照合し、独立候補がなくなる場合は補助を使わず親が担当する。
- [x] 履歴を継承せず、受入条件、対象差分、未追跡を含む新規ファイル、証拠だけを読み取り用に渡す。指摘と解決状況を記録する。

## Done Criteria

- [x] 同一モデルの別セッション・別強度、複数の実装参加者、候補不足、権限なしを試し、独立性の成立を正確に報告する。
- [x] 実施不能なら理由・未検証範囲・親の確認を記し、独立照合済みと数えない。導入先の必須条件を緩めない。
- [x] Codex は Claude Code 専用候補を独立レビュー枠に数えない。除外後に実装参加モデルしか残らない場合、別のレビュー候補を確保できたと判定しない。

## Notes

### 2026-12-12

- `tests/test_delegation.py` 8件合格。`skills/execute-implementation-bundle/scripts/plan_delegation.py` の合成入力で実装者全員、別名・別強度、補助による候補枯渇、候補不足、権限なしを照合した。CodexではClaude専用候補を独立枠に含めない。
- `skills/execute-implementation-bundle/SKILL.md` と両付録に、履歴を継承しない照合、未追跡の新規ファイルの扱い、未実施時の親の検証と未検証範囲、必須条件が満たせない場合の停止を明記した。候補の確保は実施件数に含めない。

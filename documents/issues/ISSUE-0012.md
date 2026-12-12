---
id: ISSUE-0012
status: done
priority: B
area: workflow
depends_on: [ISSUE-0003, ISSUE-0008, ISSUE-0011]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0012 権限と利用可能なモデルに合わせて委任を判断する

## Background

候補にあるモデルでも実行環境によって選択や推論強度を指定できるとは限らない。

参照要件　[REQ-09 委任と独立性](../planning/update-1.2.md#req-09)

所属　[BUNDLE-05](bundles/BUNDLE-05-workflow.md)

## Scope

config.example.json、execute-implementation-bundle/SKILL.md、Codex・Claude Code両付録と合成判断表。

## Tasks

- [x] 利用者指示・実行権限・候補順・選択可能な強度を照合する。既存rolesの形式を保ち、未設定・一覧未取得・指定不可・利用不可を区別する。
- [x] 親は設計判断と状態更新を担い、定型作業だけを分離する。通常の強度と難しい判断での強度を比較できるよう、誤判定・手戻り・再読量を評価項目にする。

## Done Criteria

- [x] 候補0件、第一候補不可、強度非対応、委任不可、一覧取得不可で適切に代替・親担当・未確認を記録し、未登録モデルを選ばない。
- [x] モデルを本文に固定せず、外部サービス呼出しなしで両環境の判断例を確認できる。
- [x] 共有設定の先頭が Claude Code 用の Claude モデルでも、Codex は指定・試行せず、残る候補の順序を保つ。最初の対象候補を選んだときに代替使用と記録しない。
- [x] 同じ設定で Claude Code 側は当該候補を使える。Claude 専用候補しかない場合、Codex は実装補助を親に戻す。単一環境の既存設定も検証する。

## Notes

### 2026-12-12

- `tests/test_delegation.py` の4試験、`tests/test_repository.py` の6試験と公開検査が合格。両環境の共有設定、単一環境、別名、候補なし、指定不可、権限不足、一覧未確認、強度非対応、代替順位を合成入力で確認した。
- `skills/execute-implementation-bundle/references/delegation.md` に判断表と誤選択・修正・再読行数の比較方法を記載。実サービスへの試行やモデルの性能比較は行っていない。既存の役割設定のキーと型を維持した。

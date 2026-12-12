---
id: ISSUE-0015
status: done
priority: B
area: workflow
depends_on: [ISSUE-0011, ISSUE-0014]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0015 文書のみの変更とループ外の不具合修正を区別する

## Background

提案段階の文書にも既存Issueの指定を求めると、計画を先に共有できない。

参照要件　[REQ-10 検証・記録・公開](../planning/update-1.2.md#req-10)

所属　[BUNDLE-05](bundles/BUNDLE-05-workflow.md)

## Scope

rules/out-of-loop.md、rules/git-workflow.md と複製、repo-changelog-publish/SKILL.md、READMEの運用例。

## Tasks

- [x] 拡張子と実効性を確認し、未追跡を含む文書の本文・リンクを調べる。Bundle外の計画、調査、索引、提案と、適用中の規則・契約・受入・状態変更を分ける。
- [x] 記録依頼時は日付別の「文書のみ」に目的と参照先を記す。従来のループ外修正には変更履歴とcommitの両方に関連Issue IDを残す。

## Done Criteria

- [x] 文書の新規・更新、将来の受入例、動作を指示するMarkdown、混在、Bundle成果物、契約変更を判断表で検証する。
- [x] 文書のみではIssue ID不要で台帳は不変。作成・レビューのみの依頼では履歴・ステージ・commit・pushを追加しない。

## Notes

### 2026-12-12

- `rules/out-of-loop.md` の8例を `README.md` と `skills/repo-changelog-publish/SKILL.md` に照合。計画の新規作成・更新、将来の受入例は実効性を確認し、適用中の指示、契約・状態変更、Bundle成果物と分ける。混在で分離不能な範囲は停止する。
- 「文書のみ」はIssue ID不要・台帳不変、「ループ外」は変更履歴とcommitの両方に関連IDが必要。作成・レビューだけでは履歴・Git書き込みを行わない。`tests/test_repository.py` 6件合格、公開検査で検出なし。

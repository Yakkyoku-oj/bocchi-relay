---
id: ISSUE-0017
status: open
priority: B
area: dashboard
depends_on: [ISSUE-0007, ISSUE-0011, ISSUE-0016]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0017 監査と計画書を結び付けて表示データを作る

## Background

全体集計と文書別の関連付けを混同すると、複数の文書から参照されたIssueを重複計上する。

参照要件　[REQ-11 表示データと集計](../planning/update-1.2.md#req-11)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

skills/repo-changelog-publish/scripts/generate_dashboard.py の読取・集計、tests/test_generate_dashboard.py。

## Tasks

- [ ] 文書ルートを一つ選び planning/ を再帰走査する。監査の読取機能を再利用し、source・要件対応表・明示された所属を結ぶ。
- [ ] 正本・配布後の双方で監査を解決する。単体配布、旧版、破損時を扱い、利用先の任意コードを読み込まない。

## Done Criteria

- [ ] 未対応計画書、未起票、参照不明を識別し、複数文書にまたがる同一Issueを全体で1件と数える。完了分・確認キュー・依存理由が監査と一致する。
- [ ] 監査取得不能は未確認とし、0件・完了や着手可と誤表示しない。計画書だけでも閲覧に必要な情報が残る。

## Notes

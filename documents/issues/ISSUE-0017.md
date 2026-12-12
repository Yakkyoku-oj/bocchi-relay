---
id: ISSUE-0017
status: done
priority: B
area: dashboard
depends_on: [ISSUE-0007, ISSUE-0011, ISSUE-0016]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-13
---

# ISSUE-0017 監査と計画書を結び付けて表示データを作る

## Background

全体集計と文書別の関連付けを混同すると、複数の文書から参照されたIssueを重複計上する。

参照要件　[REQ-11 表示データと集計](../planning/update-1.2.md#req-11)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

skills/repo-changelog-publish/scripts/generate_dashboard.py の読取・集計、tests/test_generate_dashboard.py。

## Tasks

- [x] 文書ルートを一つ選び planning/ を再帰走査する。監査の読取機能を再利用し、source・要件対応表・明示された所属を結ぶ。
- [x] 正本・配布後の双方で監査を解決する。単体配布、旧版、破損時を扱い、利用先の任意コードを読み込まない。

## Done Criteria

- [x] 未対応計画書、未起票、参照不明を識別し、複数文書にまたがる同一Issueを全体で1件と数える。完了分・確認キュー・依存理由が監査と一致する。
- [x] 監査取得不能は未確認とし、0件・完了や着手可と誤表示しない。計画書だけでも閲覧に必要な情報が残る。

## Notes

### 2026-12-13

- `tests/test_generate_dashboard.py` の6件が合格。監査の `--details` と読取専用の要件照合を使い、複数文書と1件のIssue、未起票、参照不明、確認キュー、`wont_do` 依存の停止、所属と完了数を照合した。
- `documents/` 優先と `docs/` 単独、同一配布先の監査、欠落・旧形式・破損・所属異常時の未確認表示用データを確認。利用先に置いた模擬コードと環境変数の読み込みなし。

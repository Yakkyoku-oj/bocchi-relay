# 運用ルール（v1）

スキルから独立した運用ルールの本文。スキルはこの規則に従って動き、導入先プロジェクトの Master・Issue・Bundle はこの形式で書く。

| ファイル | 内容 |
|---|---|
| [master-rules.md](master-rules.md) | Master の構成と共通規則、プロジェクト設定 `governance.json` |
| [issue-format.md](issue-format.md) | Issue の frontmatter・節・status・priority |
| [bundle-format.md](bundle-format.md) | Bundle の節、所属 Issue、リスク区分 |
| [git-workflow.md](git-workflow.md) | ブランチ・commit・取り込み |
| [out-of-loop.md](out-of-loop.md) | Bundle に属さない小修正 |
| [templates/](templates/) | 新規導入時の雛形 |

`issue-format.md` は `skills/document-issue-manager/references/issue-format.md` と同一内容に保つ（`tests/` で検査する）。雛形の生成は `skills/implementation-governance-init/scripts/initialize_governance.py` が行い、`templates/` はその出力と同じ内容を置く。

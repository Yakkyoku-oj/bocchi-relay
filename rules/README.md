# 運用ルール

スキルから独立した運用ルールの本文。スキルはこの規則に従って動き、導入先プロジェクトの Master・Issue・Bundle はこの形式で書く。

| ファイル | 内容 |
|---|---|
| [master-rules.md](master-rules.md) | Master の共通規則（正本の分担、更新規則） |
| [issue-format.md](issue-format.md) | Issue の frontmatter・節・status・priority |
| [bundle-format.md](bundle-format.md) | Bundle の節と所属 Issue の書き方 |
| [templates/](templates/) | 新規導入時の雛形 |

`issue-format.md` は `skills/document-issue-manager/references/issue-format.md` と同一内容に保つ（`tests/` で検査する）。雛形の生成は `skills/implementation-governance-init/scripts/initialize_governance.py` が行い、`templates/` はその出力と同じ内容を置く。

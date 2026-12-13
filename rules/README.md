# 運用ルール（v1）

スキルから独立した運用ルールの本文。スキルはこの規則に従って動き、導入先プロジェクトの Master・Issue・Bundle はこの形式で書く。

| ファイル | 内容 |
|---|---|
| [master-rules.md](master-rules.md) | Master の構成と共通規則、プロジェクト設定 `governance.json` |
| [issue-format.md](issue-format.md) | Issue の frontmatter・節・status・priority |
| [bundle-format.md](bundle-format.md) | Bundle の節、所属 Issue、リスク区分 |
| [git-workflow.md](git-workflow.md) | ブランチ・commit・取り込み |
| [git-privacy-signing.md](git-privacy-signing.md) | メール保護・GPG 署名・既存履歴の移行と復旧 |
| [out-of-loop.md](out-of-loop.md) | Bundle 外の文書のみの変更と既存範囲の不具合修正 |
| [templates/](templates/) | 新規導入時の雛形 |

`issue-format.md` は起票スキル、`git-workflow.md` は実行・公開・署名スキル、`git-privacy-signing.md` は署名スキル、`out-of-loop.md` は公開スキルの `references/` と同一内容に保つ（`tests/` で検査する）。雛形の生成は `skills/implementation-governance-init/scripts/initialize_governance.py` が行い、`templates/` はその出力と同じ内容を置く。

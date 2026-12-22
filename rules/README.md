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

雛形の生成は `skills/implementation-governance-init/scripts/initialize_governance.py` が行い、`templates/` はその出力と同じ内容を置く。

## 共通ファイルの保守

規則4種はこのディレクトリの [issue-format.md](issue-format.md)、[git-workflow.md](git-workflow.md)、[git-privacy-signing.md](git-privacy-signing.md)、[out-of-loop.md](out-of-loop.md) を編集します。Python 2種は実行スキルの [check_git_scope.py](../skills/execute-implementation-bundle/scripts/check_git_scope.py) と [bocchi_markdown.py](../skills/execute-implementation-bundle/scripts/bocchi_markdown.py) が正本です。

同梱先は [shared_files.py](../scripts/shared_files.py) の `SHARED` にまとめています。規則は各スキルの `references/`、Python は `scripts/` に同名で生成します。単体導入と配布元からの直接実行のため、生成した実ファイルも正本と一緒にコミットします。

1. 配布元のルートで `python -B scripts/shared_files.py` を実行します。書き込みは行わず、内容の異なる同梱先と欠けているファイルを `changed` に列挙します。一致は終了コード 0、差分ありは 1、検査不能は 2 です。
2. 同梱先の独自変更がないか確認し、必要な編集を正本に反映してから `python -B scripts/shared_files.py --apply` を実行します。変更対象をファイル単位で置き換えます。出力先の親ディレクトリは事前に用意し、リンクは使わないでください。
3. 検査を再実行して `changed` が空であることと、Git の差分を確認します。

再生成中に書き込みが失敗すると、置き換え済みのファイルはそのまま残り、新旧の同梱物が混在することがあります。配布元のスキルの直接利用とコミットをいったん止め、原因を解消します。手順1で未反映の一覧を確認し、手順2と3を繰り返して差分がなくなってから再開してください。

[同期処理](../scripts/sync_skills.py) は、同梱ファイルの再生成前でも正本の内容で計画・差分表示・配置を行います。配布元には書き込みません。同期先には実ファイルが残り、元のリポジトリや他のスキルがなくても使用できます。

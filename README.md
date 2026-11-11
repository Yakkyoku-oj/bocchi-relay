# bocchi-for-loop

個人開発プロジェクトで、ローカル Markdown の Issue／Bundle を正本にしてエージェント（Codex、Claude Code）に実装ループを回させるためのスキルと運用ルール。

## 運用フロー

| # | 担当 | 工程 | スキル |
|---|---|---|---|
| 1 | 利用者 | 要件を定義する | — |
| 2 | エージェント | Issue／Bundle を発行する | [document-issue-manager](skills/document-issue-manager/SKILL.md) |
| 3 | 利用者 | Bundle の実装を指示する | — |
| 4 | エージェント | Bundle を実装・検証・引き継ぐ | [execute-implementation-bundle](skills/execute-implementation-bundle/SKILL.md) |
| 5 | エージェント | 変更履歴を書いて commit・push する | [repo-changelog-publish](skills/repo-changelog-publish/SKILL.md) |

利用者の操作は「Bundle の実行を指示する」と「完了報告に『取り込んでOK』と答える」の2つだけ。ブランチ・commit・push・取り込みはスキルが行う（運用ルール v1）。

管理文書がまだないプロジェクトは [implementation-governance-init](skills/implementation-governance-init/SKILL.md) で初期化する。管理文書はあるが v1 より前のプロジェクトは、同じスキルの `migrate_to_v1.py` で移行する。規則の本文は [rules/](rules/README.md) にある。

## 構成

| パス | 内容 |
|---|---|
| `skills/` | スキル本体（エージェント非依存。Codex 用 UI メタデータは各 `agents/openai.yaml`、委譲の差分は `references/agent-*.md`） |
| `rules/` | 運用ルール（Master 規則、Issue／Bundle 形式、雛形） |
| `scripts/sync_skills.py` | スキルをエージェントのスキル置き場へ同期する |
| `scripts/check_public.py` | 個人環境・プロジェクト固有の情報が混入していないか検査する |
| `tests/` | 合成データだけを使う試験 |
| `skills/execute-implementation-bundle/scripts/audit_bundle.py` | 監査。件数・状態・blocked・確認キューを JSON で出し、`--update-master` で Master の生成領域を書く |
| `VERSION`, `CHANGELOG.md` | 版番号（semver）と変更履歴 |

## 利用者ごとの設定

設定はリポジトリの外に置く。[config.example.json](config.example.json) を `~/.config/bocchi-for-loop/config.json`（または環境変数 `BOCCHI_CONFIG` の指す場所）へコピーして編集する。

- `sync`: 同期先（`codex` → `~/.codex/skills`、`claude` → `~/.claude/skills`）とバックアップ先。
- `roles`: 委譲ロール（実装補助、独立照合）ごとのモデルの優先順。スキル本文はモデル名を持たない。
- `public_check.forbidden`: 公開物に含めてはいけない語（プロジェクト名、利用者名など）。

## スキルの同期

```sh
python scripts/sync_skills.py                       # dry-run（何も書かない）
python scripts/sync_skills.py --diff                # 差分も表示
python scripts/sync_skills.py --apply               # 同期する
python scripts/sync_skills.py --apply --adopt       # 手で置いた同名スキルを引き取る（先にバックアップ）
python scripts/sync_skills.py --target all --apply  # Codex と Claude Code の両方へ
```

同期したスキルには `.bocchi-for-loop.json`（出所と版）が置かれる。この印がない同名スキルは「管理外」として扱い、`--adopt` なしでは変更しない。上書きする前に、設定のバックアップ先へ複製する。同期先・バックアップ先がこのリポジトリ内を指す場合は停止する。

## 公開前の検査

```sh
python scripts/check_public.py
python -B -m unittest discover -s tests
```

commit の前に両方を実行する。`check_public.py` は個人のホームディレクトリのパス、ドライブ文字付きの絶対パス、メールアドレス、設定の `forbidden` に挙げた語を検出する。

## リポジトリに置かないもの

- 個別プロジェクトの名前・パス・Issue・管理文書・実データ、利用者の個人環境の情報。
- 導入・移行で生成したパッチ・差分・適用記録。適用記録は対象プロジェクト側に残す。

Python 3.10 以上の標準ライブラリだけで動く。

---
id: ISSUE-0052
status: done
priority: B
area: skills
depends_on: [ISSUE-0051, ISSUE-0050]
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#同期と共通ファイル
  - scripts/sync_skills.py
  - tests/test_sync_skills.py
  - tests/test_compatibility.py
  - skills/execute-implementation-bundle/scripts/check_git_scope.py
  - skills/execute-implementation-bundle/scripts/bocchi_markdown.py
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0052 共通ファイルを同期計画と実際の配布内容に反映する

## Background

同梱物の生成手順だけでは、正本の更新後に古いコピーを配布する余地が残る。

## Scope

[正本の対応表](ISSUE-0051.md) から決めたファイルを同期計画と [復旧可能な配置処理](ISSUE-0050.md) の双方で使う。

## Tasks

- [x] 正本の内容から配布対象を組み立て、通常の計画・差分表示・実際の配置で同じ内容を使う。正本の欠落や対応先の衝突は適用前に止める。配布元へは書き込まない。
- [x] 一時同期先で単体と全件、Codex と Claude Code の各対象を確認する。配布元を参照できない状態で同梱規則の参照、監査、初期化と Git 範囲検査を試す。

## Done Criteria

- [x] 正本だけを変えた合成例で対象スキルの差分に現れ、適用後のバイト列と一致する。再確認は unchanged。故障時も前の配布内容を復元できる。
- [x] 単体配布で他のスキルやリポジトリへのリンクを必要としない。CLI・JSON・管理マーカー・既定の読み取り専用動作に互換性があり、開発用の正本を変更しない。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#同期と共通ファイル) に基づく。[BUNDLE-17](bundles/BUNDLE-17-shared-sources.md) で検証する。
- 2026-12-22 [同期処理](../../scripts/sync_skills.py) は選択対象の正本と配布内容を読み取り、同じバイト列を計画・差分表示・両同期先の配置と検証に使用。管理マーカー、既定の読み取り専用動作、CLI と JSON の形式を維持。欠損した正本や出力先の重複は適用前に停止する。
- 2026-12-22 [一時環境での試験](../../tests/test_shared_sync.py) で正本だけの変更、両対象への単体・全件配布、計画後の変更、再実行での unchanged、配置失敗時の旧版復旧を確認。生成先のコピーを除いた合成配布元から5スキルを別々に導入し、配布元を移動後も規則参照・初期化・監査・両スキルの Git 範囲検査が成功。配布元の内容に変更なし。`python -B -m unittest discover -s tests -p test_shared_sync.py` は5件、既存の同期試験は17件合格。
- 2026-12-22 初回の公開検査で試験用の固定絶対パスを検出。一時ディレクトリから生成する方法に直し、公開検査の条件は維持した。独立照合後の追加試験を含め `python -B -m unittest discover -s tests` は155件合格、`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は既存の配布差分が追加1・変更5・削除0。実環境への同期なし。
- 2026-12-22 independent_reviewer（Codex 適用候補第1位）が全体回帰後に両 Issue の実装差分、新規ファイル、試験結果、完了条件を照合。再生成中の書き込み失敗で先行ファイルが更新済みになる点を[保守手順](../../rules/README.md#共通ファイルの保守)に明記し、[再実行試験](../../tests/test_shared_files.py)を追加。再回帰後に同担当が再照合し、未解決の不一致なし。実行結果は実装担当のものを使用。

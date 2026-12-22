# 配布版 1.2.1 の監査指摘と起票判断

2026-12-21、利用者が提示した外部レビューの「気になった点」を、公開版 `75741b1` と照合した。外部レビューは静的な読解による。実行時の障害や読込トークン数は未実測のため、下記の試験で判定する。進捗と完了条件は各 Issue が正本。

| 原文の項目 | 判断と分割理由 | 対応 Issue | 所属 |
|---|---|---|---|
| 1 規則の量と優先度 | 改訂前の読み取り量と判断例を固定し、その基準で統合後の規則を検証する。 | [ISSUE-0048](../ISSUE-0048.md)、[ISSUE-0049](../ISSUE-0049.md) | [BUNDLE-15](../bundles/BUNDLE-15-simplify-rules.md) |
| 5 同期中の失敗 | 配布内容の共通化とは別に、配置に失敗したときの復旧を扱う。 | [ISSUE-0050](../ISSUE-0050.md) | [BUNDLE-16](../bundles/BUNDLE-16-sync-recovery.md) |
| 2 複製 | 正本から同じ内容を再生成する作業と、同期先で単独利用できることの確認を分ける。 | [ISSUE-0051](../ISSUE-0051.md)、[ISSUE-0052](../ISSUE-0052.md) | [BUNDLE-17](../bundles/BUNDLE-17-shared-sources.md) |
| 5 LICENSE の例外 | 著作権表示の承認範囲を保ちながら、行番号と製品固有の定数への依存を解消する。 | [ISSUE-0053](../ISSUE-0053.md) | [BUNDLE-18](../bundles/BUNDLE-18-license-check.md) |
| 4 CI | CodeQL は既に有効。ローカルの全体回帰を push 時にも実行し、失敗を確認できるようにする。 | [ISSUE-0054](../ISSUE-0054.md) | [BUNDLE-19](../bundles/BUNDLE-19-regression-ci.md) |
| 3 設定名・5 文体 | どちらも README の現行案内を対象にし、同じ読み合わせで確認する。 | [ISSUE-0055](../ISSUE-0055.md) | [BUNDLE-20](../bundles/BUNDLE-20-readme-clarity.md) |

## 規則の読み取り

[実行スキル](../../../skills/execute-implementation-bundle/SKILL.md) は 21,663 バイト、[Git 運用](../../../rules/git-workflow.md) は 16,261 バイト。ファイル全体の大きさと各工程で必ず読む範囲を分けて測る。単なる別ファイルへの移動や、承認・拒否条件の省略では短縮と判定しない。

## 同期と共通ファイル

[同期処理](../../../scripts/sync_skills.py) の install は退避・新しい内容の準備後、既存ディレクトリを削除してから新しいものを配置する。配置失敗時の復旧を先に検証する。

完全に一致した複製は [規則](../../../rules/README.md) の git-workflow.md、issue-format.md、git-privacy-signing.md、out-of-loop.md と、check_git_scope.py、bocchi_markdown.py の6組。既存の [一致試験](../../../tests/test_repository.py) と [単体配布試験](../../../tests/test_compatibility.py) を維持する。単独インストールと正本上の直接実行があるため、配布先に依存する参照や単純な複製削除は採用しない。

## 公開検査と自動実行

[公開検査](../../../scripts/check_public.py) の例外はルート、行番号、承認済み全文、禁止語の由来を照合している。[既存試験](../../../tests/test_check_public.py) が守る明示指定の優先を維持する。[全体回帰の設定](../governance.json) の2コマンドはリポジトリ内のワークフローで自動実行されていない。push 後の CI だけで送信前の情報漏えいは防げないため、ローカルの検査も残す。

## 利用者向けの説明

[README](../../../README.md#利用者ごとの設定) の実際の識別子は [改名時の互換性要件](../ISSUE-0043.md) に従い維持する。[導入案内の整理](../ISSUE-0047.md) で除いた旧版向けの説明は戻さない。外部レビューの評価や他プロジェクトの例は起票対象外とした。

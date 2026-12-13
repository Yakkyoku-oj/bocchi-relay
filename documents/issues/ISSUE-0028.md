---
id: ISSUE-0028
status: done
priority: A
area: operations
depends_on: [ISSUE-0027]
source:
  - README.md
  - rules/git-workflow.md
  - https://zenn.dev/airrnot1106/articles/aed5f156e508db
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0028 承認した履歴移行に限り送信先の旧 ID を指定して置換する

## Background

利用者要件「記事の方式を採用し、例外ルールの追加」。現行の [禁止事項](../../rules/git-workflow.md#禁止事項) と [通常の送信検査](../../skills/execute-implementation-bundle/scripts/check_git_scope.py) は分岐した履歴を送信できない。

## Scope

Git 規則と配布用複製、実行・公開スキルの責務、移行専用の事前検査、README と試験。通常の Bundle 取り込みや送信失敗時の再試行と区別する。

## Tasks

- [x] 共有先の管理権限、関係者の合意、ブランチ保護、復元可能性、対象 URL・単一 ref・実測した旧先端・検証済み新先端・全変更の対応を確認する。通常の取り込み承認と別に当該置換への明示承認を得る。
- [x] 後日のメール保護・署名移行だけに、完全な旧 ID を固定した `--force-with-lease=<ref>:<旧ID>` と明示的な `<新ID>:<ref>` の組み合わせを認める。通常の分岐拒否、無条件の強制送信禁止、既存 CLI・JSON と読み取り専用の既定動作を維持する。
- [x] 反映後の先端、署名とメール、他の参照、旧クローンの再同期、残存コピーの限界を確認する。失敗時の到達確認と復元にも同じ権限・競合検査を適用する。

## Done Criteria

- [x] 隔離したローカルの合成リモートで承認済み置換と、その後の通常 push が成功する。旧先端の並行更新、誤送信先、未承認変更、通常の取り込み承認だけの場合は送信せず、別 ref を変更しない。
- [x] 旧 ID 省略、無条件の強制送信、保護設定の自動解除、失敗後の自動強制再試行を許可しない。既に反映済みなら再送しない。規則とスキルに矛盾がなく単体配布でも同じ制約が働く。

## Notes

- [利用者指定の記事](https://zenn.dev/airrnot1106/articles/aed5f156e508db) を参照。実環境の変更はこの起票・実装の対象外。
- 2026-12-13 [専用事前検査](../../skills/git-privacy-signing/scripts/check_migration.py) を追加。通常の check_git_scope.py は変更なし。[隔離試験](../../tests/test_git_privacy.py) 4件合格。宛先・承認・署名・旧 ID の不一致を拒否し、単一 ref の置換、再送抑止、通常送信と競合時の Git 側の拒否を確認。規則3部のハッシュ一致。

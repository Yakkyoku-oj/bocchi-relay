---
id: ISSUE-0043
status: done
priority: A
area: operations
depends_on: []
source:
  - documents/issues/bundles/BUNDLE-13-private-migration.md
  - README.md
  - skills/repo-changelog-publish/scripts/dashboard.html
  - scripts/bocchi_config.py
  - scripts/sync_skills.py
  - skills/repo-changelog-publish/scripts/generate_dashboard.py
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0043 プロダクト名を「ぼっち Relay」に変更し、配布案内を bocchi-relay にそろえる

## Background

[移行時の名称](bundles/BUNDLE-13-private-migration.md#移行時の名称) に合わせ、利用者が新しい配布元を識別でき、既存の設定と導入済みスキルをそのまま使えるようにする。

## Scope

正本の案内、配布物と生成画面の表示、互換性の検証。GitHub 上の作成は [ISSUE-0039](ISSUE-0039.md)、実際の取得・送信先との照合は [ISSUE-0042](ISSUE-0042.md) が担当する。

## Tasks

- [x] [README](../../README.md)、作業ガイド、Master の表題、[ダッシュボード](../../skills/repo-changelog-publish/scripts/dashboard.html) の画面表示・ページタイトルを点検し、現行の製品名を「ぼっち Relay」に統一する。配布元の表記には `bocchi-relay` を使い、所有者や URL を推測しない。
- [x] 旧名の使用箇所を表示・互換用の識別子・過去の記録に分ける。既存の設定先、バックアップ先、同期管理用の印と生成 HTML の判定条件を維持し、旧名の設定を引き続き使えることを README に明記する。
- [x] 合成データで表示と更新の回帰試験を追加する。正本で同期差分を確認し、利用者の環境へは同期しない。

## Done Criteria

- [x] README と生成した HTML のタイトル・画面で、ひらがなと英字の間に半角空白を1つ置いた正式名を確認できる。現行の配布案内に旧リポジトリへの誘導がない。
- [x] 旧設定の読み込み、管理済みスキルの更新、旧版 HTML の再生成が成功し、管理外のスキル・HTML の誤上書きを防げる。旧名の残存理由を説明でき、過去の依頼原文や署名済み履歴を変更していない。

## Notes

- 表示の改修と合成試験は GitHub の作成前から実施できる。作業ガイドの編集前に実ソースを退避し、リンクとメタデータを維持する。
- 互換対象には `.bocchi/`、`BOCCHI_CONFIG`、`~/.config/bocchi-for-loop/`、`.bocchi-for-loop.json`、[同期元の識別子](../../scripts/sync_skills.py) と [HTML の管理用コメント](../../skills/repo-changelog-publish/scripts/generate_dashboard.py) を含む。
- 2026-12-21 [README](../../README.md)、作業ガイド、Master、[ダッシュボード](../../skills/repo-changelog-publish/scripts/dashboard.html) の表題と表示を更新。作業ガイドは退避後に編集し、属性・作成日時・アクセス権を照合。旧名は互換用の設定・管理用の印と試験・過去の記録に限定。test_sync_skills.py 6件・test_generate_dashboard.py 15件合格。旧版設定の読込、管理済みスキル・HTML の更新、管理外ファイル保護を確認した。python -B scripts/sync_skills.py --target codex --diff は HTML 変更1件、追加・削除なし。実環境への同期なし。

---
id: ISSUE-0063
status: done
priority: B
area: release
depends_on: [ISSUE-0062]
source:
  - documents/issues/_candidates/review-post-bundle20.md#配布と公開準備
  - documents/issues/_candidates/review-post-bundle20.md#単独ファイルの回帰試験
  - VERSION
  - README.md
  - CHANGELOG.md
  - tests/compatibility.md
  - scripts/sync_skills.py
  - rules/git-workflow.md
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0063 配布版 1.3.0 の版表記・変更履歴と公開手順を整える

## Background

配布内容と更新手順を、導入者が版番号と変更履歴から特定できるようにする。

## Scope

配布版、利用者向け案内、Git タグと GitHub Releases の準備。実際のタグ作成・送信、Release 作成・公開、実環境への同期は別途承認後の操作とする。

## Tasks

- [x] 互換性確認後に VERSION と README の配布版を 1.3.0 にそろえる。CHANGELOG.md に前版以降の主要な改善、利用者への影響、更新・確認・復旧手順へのリンクを追加し、既存履歴と規則 v1 を維持する。
- [x] Release 原稿とタグ案を用意する。取り込み済みの対象コミット、CI、既存タグ・同名 Release、配布物の内容と送信先を照合し、重複や不一致では停止する手順を残す。
- [x] 1.3.0 の変更履歴・導入案内・Release 原稿に、配布用スクリプトを1本だけ取り出す手順、ダッシュボードの集計条件、分割した開発用正本との違いを記載する。

## Done Criteria

- [x] 最終候補の版表示と一時同期のマーカー、共通ファイル、導入案内、リンク、全体回帰と公開検査が整合する。新旧版からの更新を再確認し、手順に利用先の非公開情報を含めない。
- [x] 取り込み承認と外部公開の承認を区別したチェックリスト、タグ名、Release 原稿、確認方法、未実施範囲を提示できる。未実施の公開や CI を成功として記録しない。
- [x] 版表記を反映した最終候補で [単独ファイルの回帰試験](ISSUE-0066.md) が通り、配布内容と案内が一致する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#配布と公開準備) に基づく。[BUNDLE-25](bundles/BUNDLE-25-release-1-3-0.md) で検証する。

- 2026-12-30 VERSION、README、CHANGELOG と導入・復元資料を 1.3.0 に合わせ、documents/guides/release-1.3.0.md にタグ案 v1.3.0、Release 原稿と取り込み・外部公開の別々の確認表を作成。ソース配布から必要な1本を生成する手順を一時配置で実行し、版マーカー、再同期、単独での HTML 集計に成功。配布案内・資料の相対リンク80件と共通ファイルの一致を確認。
- 2026-12-30 Windows、Python 3.10.8、Git 2.45.1 で最終候補の tests/compare_121.py を再実行し、3時点から両対象への更新、障害復旧、切り戻し、旧項目と型、単独実行を確認。全体回帰185件合格。check_public.py は201件すべて検査し指摘なし。Codex の差分表示は追加1・変更15・削除0。実環境への適用、取り込み、CI、リモートでのタグ・同名 Release の照合、タグ作成・送信、外部公開は未実施。
- 2026-12-30 独立照合（Codex の適用候補第1位）が2件の完了条件と版表示、比較試験・検証記録、導入・復旧手順、変更履歴、Release 原稿と承認範囲を確認。明確な不一致なし。

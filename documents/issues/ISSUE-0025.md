---
id: ISSUE-0025
status: done
priority: A
area: release
depends_on: []
source:
  - README.md
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0025 リポジトリ直下に LICENSE を作成する

## Background

利用者要件「LICENSEファイルの作成」。[README](../../README.md) から配布物の利用条件を確認できるようにする。

## Scope

ルートの LICENSE と README の案内。公開設定の変更は含めない。

## Tasks

- [x] 利用者が希望するライセンス、対象範囲、公開用の著作権者表記と年を確認する。第三者由来の成果物や既存の権利表示との整合を確認する。
- [x] 選定したライセンスの公式原文に従って LICENSE を作成し、README から相対リンクを張る。

## Done Criteria

- [x] 選定根拠と原文の参照先を記録し、必要な表示を含む本文を原文と照合できる。未置換の雛形や非公開の個人情報を残さない。
- [x] README のリンクが実ファイルを指し、記載した条件と適用範囲に矛盾がない。

## Notes

- 他の Issue への依存なし。MIT は提案段階。種類や権利者表記が未確定なら推測で適用せず、判断待ちとする。
- BUNDLE-09 全体回帰は UTF-8 環境で python -B -m unittest discover -s tests が121件合格。python -B scripts/check_public.py は初回に公開名義を3件検出。重複記載を除き、正本 LICENSE の承認済み著作権行に限定した設定禁止語の例外を設け、再検査0件。python -B scripts/sync_skills.py --target codex --diff は Git 規則2件変更、追加・削除なし。
- 独立照合（Codex の適用候補第1位）で MIT 本文、適用範囲と公開検査を確認。大小文字違いの明示禁止は実際の CLI でも検出し、[回帰試験](../../tests/test_check_public.py) を追加。再照合で不一致なし。
- 2026-12-13 利用者が自身の権利を持つリポジトリ全体に MIT と公開用の名義・年を指定。追跡ファイルの権利表示と同梱物を確認し、競合する表示は見つからなかった。[OSI 原文](https://opensource.org/license/mit) を参照し、[GitHub の MIT 雛形](https://api.github.com/licenses/mit) の年と名義を置換して [LICENSE](../../LICENSE) と全文一致を確認。[案内](../../README.md#ライセンス) から参照できる。

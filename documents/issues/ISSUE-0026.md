---
id: ISSUE-0026
status: done
priority: A
area: operations
depends_on: [ISSUE-0023]
source:
  - README.md
  - rules/git-workflow.md
  - https://zenn.dev/airrnot1106/articles/aed5f156e508db
created_at: 2026-12-13
updated_at: 2026-12-13
---

# ISSUE-0026 メール保護を推奨し、利用者が選べるようにする

## Background

利用者要件「メールアドレスの保護（推奨）についてREADMEに明記。保護しない選択も可能」。[メールアドレスの保護](../../rules/git-workflow.md#メールアドレスの保護) は現在、本人の個人メールでも停止する。

## Scope

[README](../../README.md#公開前の検査)、Git 規則と両配布用複製、Bundle 内外の commit・push 前後の判定。

## Tasks

- [x] GitHub のメール非公開設定、漏えい防止の push 制限、リポジトリ単位の noreply 設定と実効値の確認方法を案内する。サービス側の制限や公開範囲を説明する。
- [x] 保護を推奨し、本人が対象リポジトリで公開を許容するアドレスを明示した場合は保護なしでも運用できるようにする。選択の確認・変更方法を定め、実アドレスを共有設定や台帳に残さない。

## Done Criteria

- [x] 未選択時は従来の保護を維持する。保護あり、本人の明示的な保護なし、未確認の上書き、第三者のメール混入を合成例で判定できる。保護なしでも本文・ファイルの漏えい検査を一括解除しない。
- [x] README から初期設定、後日の切り替え、過去履歴の移行手順に到達できる。設定変更だけでは旧履歴は変わらず、通常の新規 commit に履歴置換は不要と分かる。

## Notes

- [利用者指定の記事](https://zenn.dev/airrnot1106/articles/aed5f156e508db) を参照。実環境の変更はこの起票・実装の対象外。
- 2026-12-13 [README](../../README.md#コミットのメール保護と署名) と Git 規則に選択条件を追加。[合成試験](../../tests/test_git_privacy.py) の test_identity_requires_exact_choice で既定保護、明示許可、両欄の上書き拒否を確認。本文・ファイルの検査は継続する。

---
id: ISSUE-0042
status: done
priority: A
area: operations
depends_on: [ISSUE-0041, ISSUE-0043]
source:
  - documents/issues/bundles/BUNDLE-13-private-migration.md
  - README.md
  - documents/issues/ISSUE-0035.md
  - documents/issues/governance.json
  - rules/git-workflow.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0042 新しい正本での開発継続と公開前の最終監査を行う

## Background

新しい main で署名付きの開発を継続し、[公開の判断材料](bundles/BUNDLE-13-private-migration.md#handoff) をそろえる。

## Scope

移行後の作業コピー、公開前の総合検査と引き渡し。Public 化は取り込み後の個別承認を要する。

## Tasks

- [x] 本人と正本・切替先を確認し、退避した台帳と参照訂正を保全して新しい main に引き継ぐ。取得・送信先と追跡先、両メール欄、GPG 自動署名を確認し、隔離先で通常の fast-forward を試す。
- [x] [公開前の検査](../../README.md#公開前の検査) と台帳監査を実行する。全履歴の個人情報・秘密情報、LICENSE、GitHub 上の全 ref・署名、Actions のログ・成果物、Issue・PR・リリース等の公開対象を再確認する。

## Done Criteria

- [x] 全体回帰と公開検査に合格し、台帳エラーがない。検査対象・結果・警告・未検証範囲と代替検査を記録し、重大な不明点や未解決の漏えいがあれば公開を保留する。
- [x] 独立照合に必要な証拠を準備する。引き渡し後の通常送信、最終先端での再検査、公開承認、公開後の再確認と異常時の連絡・復旧方針を区別し、未実施の操作を完了扱いにしない。
- [x] [改名差分](ISSUE-0043.md) を落とさず引き継ぎ、README・生成画面の「ぼっち Relay」と取得・送信先の `bocchi-relay` を照合する。取り込み後も移行先の最終先端で表示と配布案内を再確認する。

## Notes

- 旧 clone の作業は退避して必要な変更だけを移し、旧履歴をマージしない。通常の取り込み承認だけで公開しない。
- 2026-12-21 本人の承認と [旧履歴検査](ISSUE-0041.md#notes) の合格後に、既存作業コピーを維持して origin を bocchi-relay に変更。取得・送信先と追跡先、台帳・改名等17ファイルの切替前後のハッシュ一致を確認。移行先は MIT、非公開、管理者本人のみ。全 ref は main のみ。Actions の実行・成果物・ワークフロー、Issue・PR・コメント・リリース・デプロイ・タグ・fork は0件。Wiki・Pages・Discussions なし。
- 2026-12-21 GitHub のルールセットと Dependabot 警告は権限エラー、シークレットスキャン警告は取得不可。これらは検出0件に含めない。代替として main の保護状態・権限、全履歴と名称・本文の個人情報、鍵・認証情報のパターン、配布物を直接検査した。サービス側の検査結果は未確認。公開前に最終先端で再照合する。
- 2026-12-21 切替後の正本で python -B -m unittest discover -s tests は131件合格、python -B scripts/check_public.py は検出0件。README と生成画面の正式名とリポジトリ名、実効両メール欄と自動署名設定を確認。GitHub への引き渡しコミット送信は「取り込みOK」の後に通常 push で行い、公開は [Handoff](bundles/BUNDLE-13-private-migration.md#handoff) に従い再監査と別途承認を経る。
- 2026-12-21 回帰後の independent-reviewer（Codex の適用候補第1位）が全6件の条件と台帳・改名・互換試験・参照訂正の差分を照合。検証済み5件に不一致なし。隔離先での署名試験は本人入力待ちで、完了後に再照合する。既存の監査警告は [ISSUE-0023](ISSUE-0023.md) の depends_on 欄が未記載のためで、同 Issue は done。
- 2026-12-21 本人による端末入力後、移行先の新規 clone から隔離したローカルの bare リポジトリへ、署名付きコミット1件を通常 push。親が移行先の先端、両欄が noreply、設定した鍵での自動署名と git verify-commit 成功、送信先が同一コミットへ fast-forward したことを確認。正本の差分17ファイルは入力前後で一致。試験用コミットは GitHub・正本には追加していない。
- 2026-12-21 署名試験後に independent-reviewer（Codex の適用候補第1位）が親、署名、隔離先の先端、受入条件と台帳監査を再照合。全6件完了、引き渡し可能。既存の警告を除き不一致なし。

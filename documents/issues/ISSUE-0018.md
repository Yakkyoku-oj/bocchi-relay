---
id: ISSUE-0018
status: open
priority: A
area: dashboard
depends_on: [ISSUE-0017]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0018 単一HTMLを安全に生成し失敗時に正常版を保つ

## Background

ローカル表示用の監査データには絶対パスや文書由来の文字列が混じり、書込み中断による破損も起こり得る。

参照要件　[REQ-12 単一HTMLと公開範囲](../planning/update-1.2.md#req-12)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

generate_dashboard.py のCLI・データ整形・HTML出力、tests/test_generate_dashboard.py。

## Tasks

- [ ] --repo と --output を用意し、既定を選択ルートの dashboard/index.html にする。出力先を基準に相対リンクを作り、一時ファイルの生成・検査後に置換する。
- [ ] 表示項目を限定し文字列とリンクを安全に扱う。CSS・JavaScript・データを単一HTMLに収め、外部APIを使わない。

## Done Criteria

- [ ] 成功時は終了0、出力先・件数・警告を返す。書込み失敗は非0と原因を返し、旧版を保持する。出力以外の文書、index、HEAD、Git設定は不変。
- [ ] HTML終了タグ、危険なリンク、個人パス、認証情報、ログを模した合成データでコード実行や情報混入がなく、出力先指定で台帳を上書きしない。

## Notes

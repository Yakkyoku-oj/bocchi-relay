---
id: ISSUE-0021
status: open
priority: A
area: tests
depends_on: [ISSUE-0005, ISSUE-0008, ISSUE-0011, ISSUE-0013, ISSUE-0016, ISSUE-0020]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0021 旧構成と新構成の互換性を通しで検証する

## Background

各機能単体の成功だけでは配布後の読み取りや既存台帳への影響を確認できない。

参照要件　[REQ-13 互換性と版管理](../planning/update-1.2.md#req-13)

所属　[BUNDLE-07](bundles/BUNDLE-07-release.md)

## Scope

tests/ の全体回帰、手順確認表、規則の複製と雛形の一致検査。

## Tasks

- [ ] pre-v1、既存v1、境界有効、新規、docsのみ、両ルート併存、単体・一括配布を合成データで比較する。
- [ ] 初期化・移行・抽出・監査・表示・公開判断・同期を確認し、規則とスキルの複製、4雛形の一致を検証する。

## Done Criteria

- [ ] Python 3.10以上の標準ライブラリで既存・追加試験が通る。CLI、既存キーと型、読み取り専用動作、非コミット運用、旧台帳が維持される。
- [ ] 手順項目は期待判断と結果を記録し、未検証を区別する。公開前検査と同期の差分確認で意図しない消失がない。

## Notes

---
id: ISSUE-0021
status: done
priority: A
area: tests
depends_on: [ISSUE-0005, ISSUE-0008, ISSUE-0011, ISSUE-0013, ISSUE-0016, ISSUE-0020]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-13
---

# ISSUE-0021 旧構成と新構成の互換性を通しで検証する

## Background

各機能単体の成功だけでは配布後の読み取りや既存台帳への影響を確認できない。

参照要件　[REQ-13 互換性と版管理](../planning/update-1.2.md#req-13)

所属　[BUNDLE-07](bundles/BUNDLE-07-release.md)

## Scope

tests/ の全体回帰、手順確認表、規則の複製と雛形の一致検査。

## Tasks

- [x] pre-v1、既存v1、境界有効、新規、docsのみ、両ルート併存、単体・一括配布を合成データで比較する。
- [x] 初期化・移行・抽出・監査・表示・公開判断・同期を確認し、規則とスキルの複製、4雛形の一致を検証する。

## Done Criteria

- [x] Python 3.10以上の標準ライブラリで既存・追加試験が通る。CLI、既存キーと型、読み取り専用動作、非コミット運用、旧台帳が維持される。
- [x] 手順項目は期待判断と結果を記録し、未検証を区別する。公開前検査と同期の差分確認で意図しない消失がない。

## Notes

### 2026-12-13

- `tests/test_compatibility.py` の5件と [互換性確認表](../../tests/compatibility.md) で旧構成、新規、必須化の境界、文書ルート、単体・一括配布を照合。1.1.0 の `d9eefc4` と同じ合成入力で既存 CLI・JSON のキーと型を確認。規則の複製と4雛形は配布・初期化後もバイト単位で一致した。
- 合成環境で旧版4スキル・設定の復元後に旧版の監査結果と台帳が元のままのことを確認した。`python -B tests/baseline_cases.py` は5件とも修正目標に一致し、未承認の先行commitを含む例は送信停止と判定した。
- Python 3.10.8 で `python -B -m unittest discover -s tests` は変更前114件、追加後119件合格。`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は4スキルで追加13・変更13・削除0。実環境への適用・外部送信なし。
- 2026-12-21 [履歴移行に伴う参照訂正](ISSUE-0038.md)　既存 CLI と JSON の比較元（1.1.0）は署名済み履歴の `b895d36427ab` を参照する。旧版とのツリー一致を確認した。

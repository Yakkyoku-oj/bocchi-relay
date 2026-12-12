---
id: ISSUE-0010
status: done
priority: B
area: discovery
depends_on: [ISSUE-0009]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0010 表・番号・入れ子から原文と受入条件を抽出する

## Background

キーワード付き見出しや箇条書きだけでは工程や受入条件が候補から抜け落ちる。

参照要件　[REQ-07 抽出の範囲と精度](../planning/update-1.2.md#req-07)

所属　[BUNDLE-04](bundles/BUNDLE-04-requirements.md)

## Scope

document_issue_manager.py の候補解析と出力、合成Markdown・テキストの抽出試験。

## Tasks

- [x] 見出し・箇条書きに加えて表の列、番号付き手順、子項目、複数行、キーワードなしの文を前後関係付きで抽出する。
- [x] ファイル、節階層、親手順、行範囲、内容、受入条件を保持し、コード・目次・区切り・例示を要件に自動確定しない。

## Done Criteria

- [x] 6工程の表で親要件と各工程に戻れ、表だけの受入条件、エスケープした縦棒、番号の子項目を復元できる。
- [x] 長文を表示用に省略しても全文との対応が残る。不明な構文や壊れた入力を無言で落とさない。

## Notes

### 2026-12-12

- `tests/test_document_issue_manager.py` 10件合格。6工程表の各行からファイル・親見出し・見出し行・表頭・原文・受入条件を復元した。番号の子、段落、複数行、エスケープした縦棒、長文の表示省略と全文保持も検証した。
- `skills/document-issue-manager/scripts/candidate_parser.py` でコード、目次、例示と区切りを除外。壊れた表、重複列、閉じていないコード、NUL混入の対象と行を診断した。受入条件だけの1列表で値が重複するケースも修正した。

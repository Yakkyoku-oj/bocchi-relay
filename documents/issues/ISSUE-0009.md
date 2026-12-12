---
id: ISSUE-0009
status: done
priority: A
area: discovery
depends_on: [ISSUE-0007]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-12
---

# ISSUE-0009 抽出対象を限定し読み取り専用で候補を返す

## Background

docs 指定時に別ルートが作られ、不正UTF-8が通知なしに読み飛ばされる。

参照要件　[REQ-07 抽出の範囲と精度](../planning/update-1.2.md#req-07)

所属　[BUNDLE-04](bundles/BUNDLE-04-requirements.md)

## Scope

document_issue_manager.py のCLI・対象解決・エラー報告、document-issue-manager/SKILL.md、抽出試験。

## Tasks

- [x] 既存scanを保ち、ルート内のファイル・ディレクトリ指定と書込みなしの構造化出力を追加する。既定の出力先は選択ルートに従う。
- [x] documents 優先、docs 互換、除外対象と dashboard、リンク解決後の境界を検査する。指定失敗時に全走査へ切り替えない。

## Done Criteria

- [x] 両ルート併存・片方だけ・指定外・外部リンク・不正文字コード・読取不能を試し、対象と原因を識別できる。
- [x] 読取専用時はディレクトリも作らず、docs 選択で documents に書き込まない。部分抽出を全件成功と報告しない。

## Notes

### 2026-12-12

- `tests/test_document_issue_manager.py` 5件、`tests/test_baseline.py` 6件合格。両ルート・片方だけ・ルートなし、明示したファイルとディレクトリ、除外対象、空指定、範囲外、ジャンクション、不正UTF-8と模擬した権限エラーを検証した。
- `skills/document-issue-manager/SKILL.md` に `scan --target … --read-only` の仕様を記録。読取時は生成なし、不完全な走査は原因を示し終了2。旧 `docs/` の出力先と既存の scan コマンドを確認した。

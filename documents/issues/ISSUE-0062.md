---
id: ISSUE-0062
status: done
priority: B
area: release
depends_on: [ISSUE-0022, ISSUE-0055, ISSUE-0058, ISSUE-0059, ISSUE-0060, ISSUE-0061, ISSUE-0064, ISSUE-0065, ISSUE-0066]
source:
  - documents/issues/_candidates/review-post-bundle20.md#互換性の確認
  - documents/issues/_candidates/review-post-bundle20.md#単独ファイルの回帰試験
  - tests/compatibility.md
  - tests/test_compatibility.py
  - documents/guides/maintenance.md
  - documents/guides/installation.md
  - rules/master-rules.md
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0062 1.2.1 からの更新・復旧と既存台帳の互換性を検証する

## Background

同じ配布版 1.2.1 に複数の改修段階があり、版文字列だけでは導入済みの内容を特定できない。

## Scope

合成台帳・一時同期先での検証、更新・復元資料。利用中のスキル、実プロジェクトと個人設定は変更しない。

## Tasks

- [x] 改修前の 75741b1 と再監査時の a902f4e を版番号とは別に識別し、既存の設定先・管理マーカー・生成 HTML、CLI と JSON、v1 と pre-v1、documents と docs の期待結果を決める。
- [x] 新規導入、単体・全件の更新、再適用、失敗後の復旧と切り戻しを隔離環境で確認する。旧台帳で新たに検出される不整合を区別し、対処と任意移行の条件を記載する。
- [x] [単独ファイルの回帰試験](ISSUE-0066.md) を更新後の配布物でも行う。旧版の補助ファイルが残っていなくても動作することと、切り戻し時に旧版が必要とする一式を復元できることを確かめる。

## Done Criteria

- [x] Codex と Claude Code 相当の一時配置で、版文字列が同じでも内容差分が出る。更新後の再計画は unchanged となり、復元時に台帳や設定を巻き戻さない。
- [x] 既存の正しい ID・状態・確認待ちを維持し、pre-v1 では自動 commit・push しない。互換性確認表に検証環境・対象版・結果・未確認範囲を記録し、破壊的変更があれば影響と移行案を示して版確定を保留する。
- [x] 互換性確認表に5スキルの単独実行結果を追記する。正常な台帳を使い、公開スキルだけを導入した旧版の「未確認」と、1.3.0 候補の単独生成で得られる監査結果を区別する。旧 HTML の識別と生成失敗時の保全を確認する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#互換性の確認) に基づく。[BUNDLE-25](bundles/BUNDLE-25-release-1-3-0.md) で検証する。
- 2026-12-30 [BUNDLE-26](bundles/BUNDLE-26-standalone-scripts.md) の3件を配布版 1.3.0 の前提に追加した。

- 2026-12-30 tests/compare_121.py で 75741b1・a902f4e・eba9d32 から版変更前の 9735079 へ更新。両対象で同じ 1.2.1 でも内容差分を検出し、単体・全件の更新、再計画、障害からの復旧、旧版一式の復元に成功。既存 CLI の JSON キー・型、確認待ち、旧 HTML の認識、pre-v1 と旧 v1 の台帳、切り戻し時の設定と追記を確認した。
- 2026-12-30 更新後の各配置で単独実行と実処理も合格。公開スキルのみでの正常な入力は未確認から集計可能に変わる。tests/compatibility.md に結果と未検証範囲、documents/guides/maintenance.md と installation.md に対処を記載。強制移行が必要な変更なし。版確定後の再実行は ISSUE-0063。

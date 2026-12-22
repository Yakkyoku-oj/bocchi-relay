---
id: ISSUE-0050
status: done
priority: A
area: skills
depends_on: []
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#同期と共通ファイル
  - scripts/sync_skills.py
  - tests/test_sync_skills.py
  - tests/test_compatibility.py
  - documents/guides/maintenance.md
created_at: 2026-12-21
updated_at: 2026-12-22
---

# ISSUE-0050 同期の配置失敗時に直前のスキルを復元する

## Background

install は新しい内容を準備してから既存の配置を削除する。最後の rename に失敗すると利用中のスキルがその場所から消える。

## Scope

1スキルごとの準備、切替、失敗回復、再実行。複数対象の結果は区別して伝え、全対象の一括巻き戻しを前提にしない。

## Tasks

- [x] 現行の失敗を一時同期先の疑似障害で再現する。利用中の一式を戻せる状態で新しい一式と管理マーカーを準備し、配置成功を確認してから自分の一時領域だけを片付ける。
- [x] 退避・コピー・切替・復元の失敗と途中終了を扱う。直後の復元ができないときは復元可能な一式を残し、再実行時の競合、復旧手順と処理済みの範囲を報告する。

## Done Criteria

- [x] 更新時の配置失敗で元の内容とマーカーが戻る。復元自体の失敗時も直前の一式を消さず非0で停止し、手順に沿って復旧できる。新規配置の失敗では不完全なスキルを残さない。
- [x] 一時環境で管理外・別所有・同名の一時領域・複数対象の部分失敗・再試行を検証する。dry-run 無変更、計画全体の事前検査、既存バックアップ、正常時の再適用で unchanged を維持する。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#同期と共通ファイル) に基づく。[BUNDLE-16](bundles/BUNDLE-16-sync-recovery.md) で検証する。
- 2026-12-22 改訂前の同期試験6件に合格。一時領域で最後の rename に OSError を注入すると、バックアップを残して利用中の配置が消えることを再現した。
- 2026-12-22 [同期処理](../../scripts/sync_skills.py) で新旧を同一同期先に保持し、内容とマーカーを検証してから旧版を片付ける。配置失敗時は旧版を戻す。復元不能時は一式を保全し、[手動復旧](../guides/maintenance.md#手動で復旧する手順) まで再適用を止める。複数対象では成功済みを維持し後続を止める。移動間の一時的な不在と強制終了時の手動確認は残る。
- 2026-12-22 [一時環境の試験](../../tests/test_sync_skills.py) でバックアップ、コピー、マーカー、移動前後の中断、復元失敗と手順に沿った復旧、再適用、別所有、同名領域、複数対象を確認。復旧関数と例外変数の同名による失敗を修正後、`python -B -m unittest discover -s tests -p test_sync_skills.py` は17件合格。OS の電源断は模擬していない。
- 2026-12-22 `python -B -m unittest discover -s tests` は[互換試験](../../tests/test_compatibility.py) を含む144件合格。`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は既存の配布差分が追加1・変更5・削除0。実環境への同期なし。
- 2026-12-22 independent_reviewer（Codex 適用候補第1位）が全体回帰後、実装・試験・復旧ガイドの差分、上記の証拠と完了条件を読み取り専用で照合。未解決の指摘なし。試験は実装担当の実行結果を使用。

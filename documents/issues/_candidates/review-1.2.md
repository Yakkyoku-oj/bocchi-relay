# 1.2 更新の起票レビュー

2026-12-12 ｜ 更新指示書と再検証結果を照合。採用した要件に固定IDを付与した。対応先は計画時点の割当てであり、実装の進捗は各Issueで管理する。

| 要件 | 原典の節 | 判断と分割理由 | 対応Issue | 所属 |
|---|---|---|---|---|
| [REQ-01 基準と保護](../../planning/update-1.2.md#req-01) | 守る範囲・完了条件／再検証 §1・§4 | 採用。既存の成功条件と不具合の再現を先に分ける。修正時に期待値を回帰試験にする。 | [ISSUE-0001](../ISSUE-0001.md) | [BUNDLE-01](../bundles/BUNDLE-01-baseline.md) |
| [REQ-02 依存とリスクの適用境界](../../planning/update-1.2.md#req-02) | 指示書 §2／再検証 §2 依存・リスク | 採用。書式と適用境界をIssue側・Bundle側に分割する。 | [ISSUE-0002](../ISSUE-0002.md)、[ISSUE-0003](../ISSUE-0003.md) | [BUNDLE-02](../bundles/BUNDLE-02-audit.md) |
| [REQ-03 着手と所属の整合](../../planning/update-1.2.md#req-03) | 指示書 §2–3／再検証 §1 | 採用。再現した所属の誤認と欠落による完了誤判定を追加する。 | [ISSUE-0003](../ISSUE-0003.md)、[ISSUE-0004](../ISSUE-0004.md) | [BUNDLE-02](../bundles/BUNDLE-02-audit.md) |
| [REQ-04 初期化と移行](../../planning/update-1.2.md#req-04) | 指示書 §2／再検証 §2 互換性 | 採用。初期化と移行が同じ設定生成関数を使うためまとめて検証する。 | [ISSUE-0005](../ISSUE-0005.md) | [BUNDLE-03](../bundles/BUNDLE-03-handoff.md) |
| [REQ-05 引き渡し候補と受入完了](../../planning/update-1.2.md#req-05) | 指示書 §3／再検証 §2 引き渡し | 採用。判定ロジックと全体・個別・Masterへの出力を分ける。 | [ISSUE-0006](../ISSUE-0006.md)、[ISSUE-0007](../ISSUE-0007.md) | [BUNDLE-03](../bundles/BUNDLE-03-handoff.md) |
| [REQ-06 確認待ちからの再開](../../planning/update-1.2.md#req-06) | 指示書 §3・§5／再検証 §2 | 採用。状態判定と実行時の証拠を切り分ける。 | [ISSUE-0008](../ISSUE-0008.md) | [BUNDLE-03](../bundles/BUNDLE-03-handoff.md) |
| [REQ-07 抽出の範囲と精度](../../planning/update-1.2.md#req-07) | 指示書 §1／再検証 §1・§2 文書抽出 | 採用。走査と構文解釈を分けて失敗原因を特定可能にする。 | [ISSUE-0009](../ISSUE-0009.md)、[ISSUE-0010](../ISSUE-0010.md) | [BUNDLE-04](../bundles/BUNDLE-04-requirements.md) |
| [REQ-08 採否と要件対応](../../planning/update-1.2.md#req-08) | 指示書 §1・ダッシュボード／再検証 §2 | 採用。対応表は任意とし、既存の source だけでも参照を保つ。 | [ISSUE-0011](../ISSUE-0011.md) | [BUNDLE-04](../bundles/BUNDLE-04-requirements.md) |
| [REQ-09 委任と独立性](../../planning/update-1.2.md#req-09) | 指示書 §4／再検証 §3 | 採用。モデル選択とレビューの実施証拠を分離し、特定モデルに依存しない。 | [ISSUE-0012](../ISSUE-0012.md)、[ISSUE-0013](../ISSUE-0013.md) | [BUNDLE-05](../bundles/BUNDLE-05-workflow.md) |
| [REQ-10 検証・記録・公開](../../planning/update-1.2.md#req-10) | 指示書 §5／再検証 §2 Git | 採用。責務、変更区分、Git操作の順に分け、未承認コミット混入を再現試験に含める。 | [ISSUE-0014](../ISSUE-0014.md)、[ISSUE-0015](../ISSUE-0015.md)、[ISSUE-0016](../ISSUE-0016.md) | [BUNDLE-05](../bundles/BUNDLE-05-workflow.md) |
| [REQ-11 表示データと集計](../../planning/update-1.2.md#req-11) | 指示書 ダッシュボード 集計と画面／再検証 §2 | 採用。Issueごとの集計と複数文書との関連を別々に管理する。 | [ISSUE-0007](../ISSUE-0007.md)、[ISSUE-0017](../ISSUE-0017.md) | [BUNDLE-03](../bundles/BUNDLE-03-handoff.md)、[BUNDLE-06](../bundles/BUNDLE-06-dashboard.md) |
| [REQ-12 単一HTMLと公開範囲](../../planning/update-1.2.md#req-12) | 指示書 ダッシュボード 実行方法・画面／再検証 §2 | 採用。生成の安全性、画面操作、運用への接続を分けて検証する。 | [ISSUE-0018](../ISSUE-0018.md)、[ISSUE-0019](../ISSUE-0019.md)、[ISSUE-0020](../ISSUE-0020.md) | [BUNDLE-06](../bundles/BUNDLE-06-dashboard.md) |
| [REQ-13 互換性と版管理](../../planning/update-1.2.md#req-13) | 指示書 完了条件と報告／再検証 §4 | 採用。検証完了を版決定の前提にする。配布の実行は含めない。 | [ISSUE-0021](../ISSUE-0021.md)、[ISSUE-0022](../ISSUE-0022.md) | [BUNDLE-07](../bundles/BUNDLE-07-release.md) |

## 対象に含めない作業

- 利用先の実データ変更、外部への公開、実環境への同期は指示書の範囲外。起票しない。
- モデルの実サービス比較は将来の評価候補。今回は割当ての合成試験と評価方法を扱い、個別のモデル設定変更や課金を伴う実験は行わない。
- v1と両立しない変更は影響・移行案を独立して検討する。既存記録を自動移行するIssueは設けない。

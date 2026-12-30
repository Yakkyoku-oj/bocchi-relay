# Master の共通規則（v1）

`<doc-root>/issues/MASTER-IMPLEMENTATION.md` は、ローカル Issue を Bundle 単位で実装するための統括文書。現在位置・共通規則・状況（自動生成）だけを置き、1万字以内に保つ。

## ドキュメントルート

`<project-root>/documents` があれば標準ルートとして使い、ない場合だけ `docs` を互換ルートとして使う。両方を混在させず、既存文書を自動移行しない。

## Master の構成

| 節 | 更新方法 |
|---|---|
| 現在位置（Current Bundle／Current Issue／次の作業） | 置き換え。経緯を書き足さない |
| ドキュメントルート、共通規則 | 規則の版を上げるときだけ変更 |
| 状況（自動生成） | `<!-- bocchi:generated:start -->` と `<!-- bocchi:generated:end -->` の間を `audit_bundle.py --update-master` が生成。手で書かない |
| 実行 | 変更しない |

件数・一覧表・blocked 一覧・利用者の確認キュー・適用版は生成領域にだけ現れる。

## 正本と更新規則

1. `ISSUE-*.md` を要件、依存関係、status、Done Criteria の正本とする。
2. Bundle は Issue の実装順序、Entry Conditions、Exit Conditions、handoff を定義する。
3. 着手時は対象 Issue だけを `in_progress` にし、検証結果を Notes に要点と証拠パスで追記する。同じ内容を Master・README・Bundle に重複して書かない。
4. Issue 本文・Notes・`issues/history/` は追記のみ。Master の現在位置と生成領域は置き換える。
5. Bundle の handoff と経緯は `issues/history/YYYY-MM.md`（完了月）に追記する。
6. commit と取り込みは [git-workflow.md](git-workflow.md) に従う。
7. 実装と自動回帰が終わり利用者の確認だけが残る Issue は `blocked`・`blocked_reason: user_acceptance` とする（[issue-format.md](issue-format.md)）。
8. Bundle に属さない小修正は [out-of-loop.md](out-of-loop.md) に従う。

### 現在位置と再開

着手時に Current Bundle と Current Issue を選択した作業に合わせる。引き渡し時は完了分の選択を解除し、次の作業には最新の監査と履歴を照合する手順を残す。「次は push」など、送信すると古くなる記述を残さない。

| 照合結果 | 次の操作 |
|---|---|
| 進行中 | 所属と依存を確認して同じ作業を再開する。複数なら選択を止める。 |
| 利用者確認待ち | 対象の版、手順と期待結果を提示する。取り込みの承認だけでは状態を変えない。 |
| 進行中の作業なし | 実行依頼の対象か監査の候補の着手条件を確認する。候補がなければ停止理由を報告し、完了済みの作業を再実行しない。 |
| 引き渡しの途中・未送信 | 履歴・変更記録・commit を照合し、不足工程だけを再開する。承認前や送信範囲が不明な場合は送らない。 |
| 送信済み・中断後 | [取り込み後の確認](git-workflow.md#両経路の取り込み後) に従う。反映を確認した分は再送せず、確認できなければ送信を保留する。 |

## 完了と引き渡し

所属が1件以上で欠落も重複もない Bundle について、監査は次の状態を集計する。

| 所属 Issue の状態 | 完了 `complete` | 引き渡し候補 `ready_for_handoff` |
|---|---|---|
| 全件が `done` または `wont_do` | はい | はい |
| 残る全件が `blocked` かつ `blocked_reason: user_acceptance` | いいえ | はい |
| その他（未知状態を含む） | いいえ | いいえ |

所属不正は両方とも偽で監査エラー。`bundles_ready_for_handoff` は `bundles_complete` を含む。後続の依存を満たすのは `done` だけ。候補でも監査エラーや未解決の条件があれば引き渡さず、試験・独立照合の証拠、利用者の受入結果、commit と push の有無を個別に照合する。

### 読み取り専用の監査明細

`audit_bundle.py --repo . --details` を指定したときだけ、全件の `details` を追加する。`--bundle` と併用しても明細は全件を含む。Master への書き込みは明示した `--update-master` だけで行う。

- `details.bundles` は完了分を含み、個別監査の `bundle` と同じ内容からローカルの `path` を除く。`purpose` は「目的」または「Purpose」の最初の段落。リスク、所属、着手候補、完了、引き渡し候補、所属分の確認キューを含む。従来の `incomplete_bundles` は未完了分に限る。
- `details.issues` は未所属を含めて各 Issue 1行。ID、件名、状態、優先度、`source`、所属先 `bundles`、依存先 `depends_on` と未充足理由、停止理由を返す。`source` は相対参照の配列。ブロック、インライン配列、旧来の単一値から読み、空白と節への参照を保つ。参照先を開かず、絶対パスと外部URLは含めない。空配列は参照不明として扱う。
- 確認待ちの `confirmation_steps` と `expected_result` は [Notes の記法](issue-format.md) から最新の組だけを読む。全角コロンと「期待値」も受け付ける。未記録や対象外は `null`。確認キューは `steps_recorded` と `expected_recorded` で記録の有無を示す。未記録時は原文と利用者に確認し、補完を推測しない。
- 明細は表示用の未検証の文字列として扱う。表示先でエスケープし、参照先は選択した文書ルート内で検証する。監査エラーや明細の欠落がある場合は影響範囲の集計や着手可否を未確認とする。

## プロジェクト設定

`<doc-root>/issues/governance.json`（commit する）。

```json
{
  "rules_version": "1",
  "default_branch": "main",
  "regression": ["<全体回帰のコマンド>"],
  "blocked_review_days": 14,
  "master_char_limit": 10000
}
```

- `rules_version`: v1 は文字列の `"1"`。設定ファイル自体がない場合だけ pre-v1 とし、移行は `implementation-governance-init` の `migrate_to_v1.py` で行う。ファイルの破損、版の欠落・未対応、既知の設定の型不正は監査エラーで、Master を更新しない。
- `regression`: Bundle 完了時に commit 前に必ず実行する全体回帰。
- `blocked_review_days`: これを超えて更新のない blocked（利用者確認待ちを除く）は、継続／wont_do の判断を利用者に求める。
- `master_char_limit`: Master の文字数上限。超えると監査が警告する。

### 依存とリスクの必須化（v1、任意）

既存環境ではまず読み取り専用の監査で警告対象を確認する。新しく採番するものから必須にする場合、次の番号を正の整数で設定する。2つの設定は独立しており、IDの数字部分が指定番号以上なら適用する。

| 設定 | 例 | 適用対象 |
|---|---:|---|
| `require_depends_on_from_issue` | 42 | ISSUE-0042 以降の `depends_on` |
| `require_risk_from_bundle` | 100 | BUNDLE-100 以降の `Risk` |

未設定または開始番号より前の不足・不正は理由ごとにIDをまとめて警告し、適用後はエラーとする。番号や過去の記録は自動変更しない。設定を外すと警告に戻る。参照先の欠落、自己参照、循環、所属の不整合は設定にかかわらずエラーになる。

`depends_on` は確認済みの依存なしなら `[]`、依存ありなら [Issue形式](issue-format.md) の配列またはブロック形式で書く。各要素は単一のIssue IDとする。旧台帳の省略は従来どおり読み取る。空欄・不正な記述は確認済みの空配列として扱わず、原文で依存関係を確認して修正する。

着手候補は `open` で、すべての依存先が存在し `done` の Issue に限る。循環や所属の不整合がある場合は該当する作業を推薦しない。個別監査の `depends_on_status` は宣言の状態、`unmet_dependencies` は未充足ID、`unmet_dependency_reasons` は各IDの理由を示す。欠落は `missing`、循環は `cycle`、未完了は状態または停止理由で区別する。

## 実行

Bundle の監査、実装、検証、Issue Notes の更新、commit は `execute-implementation-bundle` が行う。

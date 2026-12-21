---
id: ISSUE-0049
status: done
priority: A
area: workflow
depends_on: [ISSUE-0048]
source:
  - documents/issues/_candidates/review-1.2.1-audit.md#規則の読み取り
  - skills/execute-implementation-bundle/SKILL.md
  - rules/git-workflow.md
  - rules/README.md
  - tests/test_git_workflow.py
  - tests/test_repository.py
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0049 実行スキルの重複を統合し、条件付きの手順を分ける

## Background

通常作業と例外処理の説明が混在しており、次に行う操作や必ず停止する条件が埋もれやすい。

## Scope

実行スキルの本文と必要な参照、Git 規則の重複部分。承認、権限、検証の要件自体は変更しない。

## Tasks

- [x] [判断表](ISSUE-0048.md) を使い、各工程の開始条件・実行内容・停止条件をまとめる。再開、委任、独立照合等の詳細は必要な時点で開けるようにし、参照を開く条件は本文に残す。
- [x] 規則の重複記述を集約し、根拠となる節へのリンクを統一する。スキル単独配布でも参照できるようにし、同梱規則と正本の一致を保つ。

## Done Criteria

- [x] 同一条件で通常着手時の本文と必読参照の合計が減り、他の工程についても増減と理由が分かる。削除・統合した各条件を改訂後の根拠まで追跡できる。
- [x] 新規と再開を含む全事例で期待判断が一致する。保護・署名、独立性、受入、対象限定 commit、送信承認を省略できず、監査のみの依頼では無変更。参照と既存試験も合格する。

## Notes

- [監査指摘と起票判断](_candidates/review-1.2.1-audit.md#規則の読み取り) に基づく。[BUNDLE-15](bundles/BUNDLE-15-simplify-rules.md) で検証する。
- 2026-12-21 [実行手順](../../skills/execute-implementation-bundle/SKILL.md) を整理し、[担当選択・独立照合](../../skills/execute-implementation-bundle/references/assignments.md) を条件付きの参照に分離。Git 規則と同梱3件を一致させ、通常の署名条件をメール保護の節に移した。実ソースを正本外に退避し、リンク状態・属性・作成時刻・アクセス権を確認。
- 2026-12-21 [比較表](../../tests/bundle-reading.md) の5経路を同じ基準で再集計。通常着手は25,534から12,578バイトに減少。承認後の送信は変更前確認も含む条件に両版をそろえた。単体で一時同期し参照先と見出しを確認。Windows 既定文字コードでの出力エラーを解消し、`python -B scripts/sync_skills.py --target codex --diff` で追加1・変更5・削除0を確認。変更のうち既存のダッシュボード差分1件は今回の対象外。実環境への同期なし。
- 2026-12-21 independent-reviewer（Codex の適用候補第1位）が実装差分・新規参照・測定と判断例・単体配布試験を照合。テストを直接起動した場合の import 失敗を指摘し、起動方法に応じた読込に修正。`python -B -m unittest tests.test_bundle_reading` と `python -B -m unittest discover -s tests -p test_bundle_reading.py` は各2件合格。再回帰後に同担当が両方式と13判断例を再照合し、不一致なし。
- 2026-12-21 `python -B -m unittest discover -s tests` は修正後に133件合格。`python -B scripts/check_public.py` は検出0件。判断例の確認は文面の照合と合成試験で、実際のモデルのトークン消費や送信は測っていない。

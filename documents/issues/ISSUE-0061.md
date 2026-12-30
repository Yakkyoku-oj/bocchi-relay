---
id: ISSUE-0061
status: done
priority: B
area: operations
depends_on: [ISSUE-0014, ISSUE-0049]
source:
  - documents/issues/_candidates/review-post-bundle20.md#現在位置の整合
  - documents/issues/MASTER-IMPLEMENTATION.md
  - rules/master-rules.md
  - rules/git-workflow.md
  - skills/execute-implementation-bundle/SKILL.md
  - skills/execute-implementation-bundle/references/acceptance-resume.md
  - tests/test_git_workflow.py
created_at: 2026-12-22
updated_at: 2026-12-30
---

# ISSUE-0061 取り込み前後で Master の次の作業が矛盾しないようにする

## Background

取り込み後も手書き欄に承認待ちの案内が残り、生成領域と実際の Git 状態に食い違いが生じる。

## Scope

現在位置の記述、引き渡し・再開手順、必要な雛形と配布元の記載。取り込み権限や利用者受入の条件は維持する。

## Tasks

- [x] 送信済みかどうかを固定文で断定せず、履歴・送信先と現在の状態から次の操作を判断できる案内にする。未着手、承認待ち、失敗後の再開、反映済みを区別する。
- [x] 配布元の現在位置と関連する手順・雛形を照合し、生成欄は監査に任せる。再監査で実差分が出た場合の検証と個別承認を維持する。

## Done Criteria

- [x] 合成した取り込み前・後・中断・承認範囲外の先行変更で、承認前の送信、二重送信、二重記録、現在位置だけを直す追加 commit が発生しないことを確認する。
- [x] 次の候補あり・なし、進行中、利用者確認待ちで正しい再開先を示し、受入状態や別作業を変えない。Master の文字数上限、再監査の冪等性、必要な複製の一致を確認する。

## Notes

- [監査結果と起票判断](_candidates/review-post-bundle20.md#現在位置の整合) に基づく。[BUNDLE-24](bundles/BUNDLE-24-master-next-step.md) で検証する。

- 2026-12-30 BUNDLE-20 の手書き欄とローカルの追跡履歴を照合。送信後に古くなる案内を、監査・承認範囲・送信先を再確認する条件付きの手順に変更。規則、雛形、初期化と再開手順を合わせ、受入と送信の権限は維持した。
- 2026-12-30 tests/test_git_workflow.py 9件合格。合成台帳の4状態、別作業の保持、承認不足、認証失敗後の再試行、再送と二重記録の防止、1万字以内と再生成の冪等性を確認。全体回帰180件合格、check_public.py と台帳監査の指摘0件、shared_files.py 差分なし。Codex 同期の差分確認のみ。実際の送信先の照合と送信後の再監査は取り込み承認後に行う。
- 2026-12-30 独立照合（Codex の適用候補第1位）で規則、雛形、初期化、再開手順、Git 試験と受入条件を照合し、不一致なし。引き渡し時に Master の選択解除と再監査を実施する。

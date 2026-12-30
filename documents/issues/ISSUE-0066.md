---
id: ISSUE-0066
status: done
created_at: 2026-12-30
updated_at: 2026-12-30
priority: B
area: tests
depends_on: [ISSUE-0064, ISSUE-0065]
source:
  - documents/issues/_candidates/review-post-bundle20.md#単独ファイルの回帰試験
  - tests/test_shared_sync.py
  - tests/test_compatibility.py
  - tests/test_git_privacy.py
  - tests/test_generate_dashboard.py
  - documents/issues/governance.json
---

# ISSUE-0066 配布した Python ファイルを1本ずつ隔離して自動回帰試験を行う

## Background

スキル一式が動いても、同じフォルダーの補助ファイルや既に読み込まれたモジュールが、単独実行時の欠落を隠すことがある。

## Scope

5スキルの単体・全件同期で得た配布物を一時環境で検証する。既存のフォルダー単位の試験を維持し、版をまたぐ更新・復元の判定は [ISSUE-0062](ISSUE-0062.md) に引き継ぐ。

## Tasks

- [x] 各配布用 `.py` を1本ずつ空のディレクトリへ取り出す。別の作業ディレクトリから新規プロセスで `python -I -B` を使い、配布元・他スキル・同梱物なしでの個別読み込みと、CLI があるものの直接実行を試す。
- [x] [5本の処理](ISSUE-0064.md) と [ダッシュボード生成](ISSUE-0065.md) を合成データで通す。初期化・v1 移行の dry-run、候補抽出と照合、正常・不正な所属の監査、履歴移行検査の許可条件と拒否、生成 HTML の内容を検証する。

## Done Criteria

- [x] 通常の `python -B -m unittest discover -s tests` で実行される。1.2.1 相当の外部依存を残した合成例で欠落を検出でき、依存を統合した配布物で実処理の結果・終了コード・JSON のキーと型を確認できる。
- [x] `documents/` と `docs/` の選択、既定の読み取り専用動作、移行検査の不一致時の `blocked` と終了コード 2、監査不能時の未確認表示を確認する。実環境や外部サービスに触れず、対象ファイル、実行条件、結果と未検証範囲を残す。

## Notes

- [追加要件](_candidates/review-post-bundle20.md#単独ファイルの回帰試験) に基づく。[BUNDLE-26](bundles/BUNDLE-26-standalone-scripts.md) の通し検証を担当し、配布版 1.3.0 の互換性確認へ結果を渡す。

- 2026-12-30 tests/test_standalone.py を全体回帰に追加。Windows、Python 3.10.8、Git 2.45.1 の一時環境で5スキルの単体・全件同期結果が一致。各方式で15本（同名の配布先別コピーを含む）を1本ずつ隔離し、別の作業場所から python -I -B -S -X utf8 で個別読み込み、CLI 10本を直接起動。旧版相当の合成例は補助モジュール欠落を検出。
- 2026-12-30 初期化と旧台帳の移行計画、候補・要件照合、両文書ルート、確認待ち、所属不備での更新拒否、生成 HTML の対応と未確認、履歴移行の matched・already_current・blocked（終了2）を確認。既定の読み取りで台帳の差分なし。全体回帰185件合格、check_public.py は199件を検査し指摘0件、shared_files.py は差分なし、台帳監査正常。Codex の実配置は差分確認のみ（追加1・変更15・削除0）。他 OS と他の Python 版、実環境の更新は未検証。
- 2026-12-30 独立照合（Codex の適用候補第1位）が3件の完了条件と同期・生成処理、公開スキルの案内、各試験および検証記録を確認し、明確な不一致なし。

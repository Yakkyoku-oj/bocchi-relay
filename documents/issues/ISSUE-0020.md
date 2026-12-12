---
id: ISSUE-0020
status: done
priority: B
area: dashboard
depends_on: [ISSUE-0016, ISSUE-0019]
source:
  - documents/planning/update-1.2.md
created_at: 2026-12-12
updated_at: 2026-12-13
---

# ISSUE-0020 公開スキルに生成手順を接続しHTMLの公開を選択制にする

## Background

生成したファイルを毎回ステージすると、ローカル情報や古い版が公開対象になる。

参照要件　[REQ-12 単一HTMLと公開範囲](../planning/update-1.2.md#req-12)

所属　[BUNDLE-06](bundles/BUNDLE-06-dashboard.md)

## Scope

repo-changelog-publish/SKILL.md、README.md、生成・抽出・公開の連携試験。

## Tasks

- [x] 文書のみ・ループ外の両方で事前確認と履歴更新後、commit前に同じスクリプトを実行する。単独実行例と配布後の解決方法を示す。
- [x] 生成先を次回の候補抽出から外す。既定はローカル用とし、明示的な公開対象だけを内容・差分確認後にステージする。

## Done Criteria

- [x] 読み取り専用・作成のみの依頼で生成しない。文書だけの公開でIssue・Bundle・Masterが変化せず、追跡済みHTMLも勝手に含めない。
- [x] 生成失敗を報告し、旧版を今回の成果として送らない。HTML必須の公開は失敗時に停止する。

## Notes

### 2026-12-13

- `skills/repo-changelog-publish/SKILL.md` と `README.md` に、正本・配布後の生成手順、生成しない依頼、公開前の確認、失敗時の除外・停止条件を記載した。
- `tests/test_generate_dashboard.py` の14件が合格。合成Gitで文書のみ・ループ外の両方について生成前後の候補抽出が一致し、台帳、別作業のステージ、追跡済みHTMLを対象commitに含めなかった。Windowsのアクセス時刻更新による競合の誤判定を修正した。
- `python -B -m unittest discover -s tests` は変更前100件、変更後114件合格。初回回帰で判明した Windows の環境変数の復元と一時出力先の干渉を解消し、全件再実行した。`python -B scripts/check_public.py` は検出0件。`python -B scripts/sync_skills.py --target codex --diff` は先行分を含め4スキルに更新あり、削除なし。実環境への同期・外部公開は行っていない。
- 実装に参加していない Codex の第一候補が、4件の受入条件、Exit Conditions、変更7ファイルの差分、新規4ファイルの全体と証拠を読み取り専用で独立照合し、不一致なし。試験とブラウザー操作は親が実行した。利用者の確認待ちは0件。公開スキルの判断は記述・手順と合成Gitで検証し、実サービスへの送信は試していない。

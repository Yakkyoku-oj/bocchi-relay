# ループ外の小修正

Bundle に属さない変更の扱い。

## changelog への記録だけでよいもの

既存 Issue の受入範囲内の不具合修正で、契約・schema・画面構成を変えないもの。

- `<doc-root>/changelogs/YYYY-MM-DD.md` に「ループ外」の節を作り、修正内容と関係する Issue ID を書く。
- commit メッセージに関係する Issue ID を含める（例 `fix(ISSUE-0101): ...`）。
- `repo-changelog-publish` で記録・commit・push する。

## Issue 化が必要なもの

上の条件に当てはまらない変更（新機能、契約・schema・画面構成の変更、受入条件の追加）は Issue を発行し、Bundle で扱う。

作業中の Bundle がある間は、その Bundle の変更と混ぜない。

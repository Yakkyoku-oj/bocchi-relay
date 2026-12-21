---
id: ISSUE-0039
status: done
priority: A
area: operations
depends_on: [ISSUE-0035]
source:
  - documents/issues/bundles/BUNDLE-13-private-migration.md
  - documents/issues/ISSUE-0035.md
  - rules/git-privacy-signing.md
created_at: 2026-12-21
updated_at: 2026-12-21
---

# ISSUE-0039 移行元を保全し、独立した非公開の移行先を用意する

## Background

[B案](bundles/BUNDLE-13-private-migration.md#目的) では旧リポジトリの非公開を維持し、履歴を共有しない空の送信先を用意する。

## Scope

復元試験と GitHub のリポジトリ作成。旧リポジトリの改名・削除・公開・アーカイブ設定変更は含めない。

## Tasks

- [x] 最新の確定済み main と作業差分を分けて非公開で退避し、隔離先で復元して先端と内容を照合する。旧リポジトリの識別子・公開範囲・権限・全 ref を控える。
- [x] 所有者・名前・非公開設定を本人と確定し、作成承認後に fork、テンプレート、インポート、初期ファイルなしで作成する。再開時は作成結果を先に確認する。

## Done Criteria

- [x] 新旧のリポジトリ ID が異なり、双方とも Private。移行先は独立した非 fork で、所有者・管理権限・実送信 URL と全 ref の空状態を確認できる。
- [x] 名前の衝突、既存データ、権限不足、復元失敗では送信しない。旧リポジトリと元の作業差分が保全されている。
- [x] [決定済みの名称](bundles/BUNDLE-13-private-migration.md#移行時の名称) に従い、作成先が承認済み所有者の `bocchi-relay` と一致する。旧リポジトリ名は変更せず、衝突時は別名で作成しない。

## Notes

- 作成承認と履歴の送信承認を分ける。既存の同名リポジトリを流用しない。
- 2026-12-21 非公開の main.bundle を隔離先で復元し、先端・494オブジェクト・git fsck --full --strict に合格。作業差分12ファイルも別途保全しハッシュ一致。本人の作成承認後に新規作成し、GitHub API と git ls-remote で新旧 ID の相違、両方の非公開、管理権限、所有者と指定名、非 fork、送信先と空の ref を確認。旧リポジトリを維持。

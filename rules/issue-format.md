## Issue Format

Use this frontmatter shape:

```yaml
---
id: ISSUE-0001
status: open
priority: A
area: operations
source:
  - documents/planning/example-plan.md
created_at: 2026-06-03
updated_at: 2026-06-03
---
```

Then use these sections:

```markdown
# Title

## Background

## Scope

## Tasks

## Done Criteria

## Notes
```

Status values:

- `open`
- `in_progress`
- `blocked`
- `done`
- `wont_do`

Priority values:

- `A`: bug fix, workflow blocker, or high-confidence next task
- `B`: important workflow expansion or operational improvement
- `C`: useful management/UI/automation improvement
- `D`: lower urgency refinement or exploratory item

Area values should match the top-level folders under `<doc-root>/` when possible, for example:

- `operations`
- `articles`
- `planning`
- `misc`

Each project defines its own area names; keep them consistent with its folders.

# Appendix: Claude Code

Read only when delegating from Claude Code.

- Use the Agent tool with a fresh (non-fork) subagent and a self-contained brief.
- Pass the first selectable entry of `roles.implementation_helper.models` as the model override when the tool accepts it. If it does not, or the model is unavailable, try the next listed model or keep the task in the parent.
- Claude Code reads `CLAUDE.md`, or `AGENTS.md` when no `CLAUDE.md` exists. Keep repository rules in `AGENTS.md`.

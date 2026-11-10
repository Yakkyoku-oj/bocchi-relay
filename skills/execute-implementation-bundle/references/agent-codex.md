# Appendix: Codex

Read only when delegating from Codex.

- Use the subagent tool the harness exposes (for example `collaboration.spawn_agent`).
- Set the model to the first selectable entry of `roles.implementation_helper.models`. When the tool supports a reasoning setting, use `roles.implementation_helper.reasoning_effort` if configured; the setting does not broaden delegation eligibility.
- With `collaboration.spawn_agent`, set `fork_turns: "none"` and provide a self-contained brief; a full-history fork cannot override the model.
- Do not assume API-only settings are supported by the local harness. If the model or reasoning setting cannot be selected, try the next listed model or keep the task in the parent.
- `agents/openai.yaml` in each skill folder is Codex UI metadata only; other agents ignore it.

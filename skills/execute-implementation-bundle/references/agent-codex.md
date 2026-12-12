# Appendix: Codex

Read only when delegating from Codex.

- Use the subagent tool the harness exposes (for example `collaboration.spawn_agent`).
- For both helper and reviewer, remove Claude models (including provider aliases) before ranking the shared configuration. Never specify, probe, or reserve them from Codex. The first remaining applicable entry is the first choice. A Claude-only list yields no Codex candidate.
- Check permission, the available-model list and supported reasoning efforts. Use only the first eligible configured entry for the requested role. Record unavailable inventory as unverified. Keep help in the parent when selection is impossible.
- With `collaboration.spawn_agent`, set `fork_turns: "none"` and provide a self-contained brief; a full-history fork cannot override the model.
- Before assigning helpers, reserve an eligible reviewer outside the entire implementation set. Exclude Claude entries from that reservation too. If only participants remain, report no independent candidate. Verify actual model identity and require a read-only review with the scoped diff, new files, acceptance criteria and evidence only.
- Do not assume API-only settings are supported by the local harness. If the model or reasoning setting cannot be selected, try the next listed model or keep the task in the parent.
- `agents/openai.yaml` in each skill folder is Codex UI metadata only; other agents ignore it.

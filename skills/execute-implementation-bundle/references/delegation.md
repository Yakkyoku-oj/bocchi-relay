# Offline delegation checks

Use the same decision procedure for both roles before any assignment. Compare the relevant role to host observations using `select(role, host)` in [plan_delegation.py](../scripts/plan_delegation.py). It is a local calculation. It never discovers models, reads configuration, grants permission or dispatches an agent.

The role is the existing object with an ordered `models` array and optional `reasoning_effort`. Construct the host from verified facts for the current call. The example is synthetic.

```json
{
  "runtime": "codex",
  "permitted": true,
  "model_override": true,
  "inventory": {
    "local": {"identity": "A", "efforts": ["medium", "high"]},
    "other": {"identity": "B", "efforts": ["medium"]}
  }
}
```

- Use `codex` or `claude-code` for the calling host. Set `permitted` only when user, project and host all allow that specific work. Use `model_override` only when the role's model can be selected.
- Pass a verified inventory keyed by configured names. Use `null` if unavailable. Resolve aliases to the same canonical `identity`. Identify Claude-family aliases with `family` set to `claude`. Mark other host-inapplicable names with `applicable: false`, even for absent aliases, before ranking. Do not guess an unresolved identity. An unavailable name is absent from a verified list.
- List only efforts the tool can actually set. Unknown support is distinct from an empty list. Omit a model override only by declining delegation. Keep local host observations out of project files.

| Synthetic case | Expected selection |
|---|---|
| Shared list with a Claude entry followed by A and B | Codex starts with A, no substitution. Claude Code can select the first entry when supported. |
| Only a Claude entry on Codex | No eligible candidate, no attempt. |
| Existing single-runtime list containing A | Select A when authorized and available. |
| Missing role, empty array, permission denied or override impossible | Distinct reason for each, no dispatch. |
| Inventory unavailable | Unverified, no trial request. |
| First applicable candidate unavailable, second available | Select the second and report the applicable fallback if used. |
| B then A with a requested higher effort only A supports | Skip B and select A. If no candidate supports the requested setting, stop delegation. |

For a repeatable effort comparison, hold the input set, tools, acceptance checks and task boundary constant. For each supported effort, record cases attempted, incorrect selections, corrections and lines reread. Use the same expected decisions for both runs. A simulated decision table cannot establish a real model's performance.

## Independent review

Use `plan(roles, host, participants=["A"], risk=True)` for a proposed assignment. Supply the configured roles, the current host facts above and two further verified booleans, `review_permitted` and `fresh_review`. The latter requires an isolated, read-only review brief. Include all actual implementation identities in `participants`. Set `risk` if any category or a project rule requires review. Recheck with the final participant set before review.

| Synthetic case | Expected plan |
|---|---|
| Parent A, helper B, sole independent reviewer B | Parent performs the work, reserve B. |
| Parent A, helper B, independent options B then C | Use B for help only if C is selectable for review. |
| Participants A and B, review aliases resolving to A or B | No independent candidate, even in a fresh session or at another effort. |
| Codex, parent A, reviewers Claude and A | No independent candidate. Claude Code evaluates its own eligible entries. |
| Unknown identity, no review permission, unavailable list or inherited history | No verified reservation. Record why, what remains unchecked and what the parent checked. |

The result contains a proposed helper and reviewer only. A missing helper model means parent implementation. A missing required reviewer model cannot satisfy a mandatory review gate.

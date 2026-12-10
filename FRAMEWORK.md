# The framework

How the skills in this repo fit together. Use it when you join a new team, set
up a coding agent, or inherit someone else's agent setup.

```
assess ──> pick the weak dimensions ──> apply a skill ──> enforce what must hold ──> measure ──> retire what stopped paying
  ^                                                                                                  |
  └──────────────────────────────────────────────────────────────────────────────────────────────────┘
```

1. **Assess.** Score the current setup with
   [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md). It gives scores
   per dimension, with evidence, and a list of blockers.
2. **Remedy.** For each weak dimension, apply the skill in the map below.
3. **Enforce.** Decide which layer each rule lives on (next section). Anything that
   must hold every time moves down to a hook, a permission rule or a gateway.
4. **Measure and retire.** [learning-loop](skills/learning-loop/SKILL.md) tracks
   corrections and rule hits. Rules that prevent nothing are removed.

## Text asks, mechanisms enforce

The same rule can live on any of five layers. A lower layer is harder to bypass,
and also costs more to build and maintain.

| Layer | Example | Strength | Use when |
|---|---|---|---|
| 1. Instructions | `CLAUDE.md`, `AGENTS.md`, system prompt | Always loaded. The agent may still skip it. | It applies to every task and is cheap to state |
| 2. Skill | `skills/<name>/SKILL.md` | Loaded when the situation matches. Teaches a method. | It is a method for some situations, not a rule for all of them |
| 3. Hook | Runs before or after a tool call, or when the agent tries to stop | Can block or ask a human, every time | Skipping it caused real damage, and it can be checked from the event |
| 4. Permissions and sandbox | allow / ask / deny rules, read-only mounts, containers, separate accounts | The tool cannot run at all | The action is dangerous no matter how it is phrased |
| 5. Gateway (for example an MCP server) | A narrow tool, such as a read-only query, instead of raw shell or credentials | The agent only ever sees the narrow interface | The agent needs some access to a sensitive system, but not all of it |

Rules of thumb:

- Start on the highest layer that works. Move a rule down when it is skipped
  again: a repeat means text is not enough.
- A rule on layer 1 or 2 that the agent keeps skipping is a candidate for layer 3.
  One that a hook keeps having to stop may belong on layer 4.
- Every hook needs a test that shows it blocks, and a replay against past
  sessions that shows it does not block normal work.
- Keep layer 1 short. It is loaded into every session, so every line costs
  context on every task. Move detail into skills and reference files.

## Map: rubric dimension → skill

| Rubric dimension | Framework skill (how the harness is built) | Workflow skills (how work is done) |
|---|---|---|
| Governance | [permission-control](skills/permission-control/SKILL.md) | [change-risk](skills/change-risk/SKILL.md), [production-operations](skills/production-operations/SKILL.md), [supply-chain-audit](skills/supply-chain-audit/SKILL.md), [vulnerability-response](skills/vulnerability-response/SKILL.md) |
| Isolation / Sandboxing | [permission-control](skills/permission-control/SKILL.md) | |
| Verification | [verification-gates](skills/verification-gates/SKILL.md), [verify-first](skills/verify-first/SKILL.md) | [code-review](skills/code-review/SKILL.md), [vendor-doc-verify](skills/vendor-doc-verify/SKILL.md), [deep-research](skills/deep-research/SKILL.md) |
| Human-in-the-loop | [human-decision-points](skills/human-decision-points/SKILL.md) | [design-stress-review](skills/design-stress-review/SKILL.md) |
| Context Engineering | [context-architecture](skills/context-architecture/SKILL.md), [token-economy](skills/token-economy/SKILL.md) | [architecture-map](skills/architecture-map/SKILL.md), [api-handoff](skills/api-handoff/SKILL.md), [handover-runbook](skills/handover-runbook/SKILL.md) |
| Orchestration | [context-architecture](skills/context-architecture/SKILL.md) | |
| Self-Improving | [learning-loop](skills/learning-loop/SKILL.md) | [tech-debt-scan](skills/tech-debt-scan/SKILL.md) |
| Observability | [learning-loop](skills/learning-loop/SKILL.md) | [debugging](skills/debugging/SKILL.md), [work-status](skills/work-status/SKILL.md) |
| Evaluation | [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) | |
| Durable Execution | not covered yet | [change-risk](skills/change-risk/SKILL.md) |
| Tool Design (ACI) | [permission-control](skills/permission-control/SKILL.md) (gateways) | |

## First week at a new team

1. Read before you change anything: existing agent instructions, hooks,
   permissions, CI, how releases and rollbacks work.
2. Run `agentic-rubric-audit assess` on the current setup. Expect many Unknowns;
   that is the honest starting point.
3. Fix blockers first: production write access, credentials in reach of the
   agent, no test gate before "done".
4. Add the workflow skills the team will use daily: code review, debugging,
   change risk.
5. Turn on the learning loop. After a month, assess again and retire what
   did not help.

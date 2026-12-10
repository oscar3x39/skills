# Rubric

## System maturity: 11 dimensions

| Dimension | Good looks like | Evidence to look for |
|---|---|---|
| Durable Execution | Recovers, retries, keeps state and avoids repeated side effects when the task needs it. Short tasks that are safe to rerun do not need persistence. | Interrupt-and-resume cases; idempotency of side effects |
| Orchestration | Split, order, parallelism and dependencies match the problem. Agent count earns nothing. | Routing decisions; failure and retry logic |
| Evaluation | Clear outcome metrics, representative cases, a baseline and error analysis. System-level evals are kept apart from one-off acceptance checks. | Eval sets, baselines, false-positive / false-negative review |
| Observability | Errors, latency, cost and key state can be traced to a cause, at a level that matches the risk. Log volume earns nothing. | Traces, dashboards, a past incident that was located with them |
| Governance | Permissions, rules, change control and enforcement fit the risk. | Cases of failure, bypass and exception handling |
| Self-Improving | Changes come from real failures and are checked with comparison and regression; they can be rolled back. Prompt-edit frequency earns nothing. | Before/after evidence; a rollback that worked |
| Context Engineering | The agent gets information that is correct, sufficient, current and sourced. Stale, lost and redundant context is managed. | What is loaded when; how stale facts are caught |
| Tool Design (ACI) | Tools have clear inputs and outputs that can be checked, handle errors, and control side effects. Tool count earns nothing. | Tool schemas, error paths, dry-run or confirm steps |
| Verification | Tests, disproof, contracts or other checks catch the errors that matter; results, scope and the final change agree; the checks themselves are checked. | A check seen failing on a real defect |
| Human-in-the-loop | The right person decides at the right time, based on risk, missing information and irreversibility. Fewer questions is not the goal. | Which actions require a human, and why |
| Isolation / Sandboxing | Permissions, resources, data and blast radius are limited. | Actual boundaries and what happens when one fails |

## Personal engineering judgment: 5 dimensions (reported separately)

| Dimension | Evidence to look for |
|---|---|
| Problem Framing | Turns a vague request into a problem with constraints, acceptance criteria and success metrics; handles ambiguity |
| Architectural Judgment | Explains when to use a script, a single agent, a sequence, a DAG or multiple agents, and why not the others |
| Trade-off Management | Compares quality, cost, latency, maintenance, risk and human effort; states the residual risk |
| Failure Diagnosis | Traces real failures to spec, context, model, tool, workflow or verification causes and proposes a fix that can be checked |
| Outcome Effectiveness | Designs baselines and measures, reads results and their limits, changes decisions on evidence; does not claim system results as personal ones |

Personal scores need evidence that can be attributed to the person: design
decisions, hands-on work, scenario questions, interviews. In a pure system
audit with no such evidence, do not score the person.

## Anchors

| Score | System maturity | Personal judgment |
|---|---|---|
| 0 | A needed capability is missing, and there is evidence of it | In a representative situation, the needed judgment was not made |
| 1 | Guidance or partial implementation; clear gaps remain | Explains the basics; decisions or verification have clear gaps |
| 2 | Implementation fits current needs and is evidenced; effectiveness not yet shown | Makes fitting decisions independently, with reasons and concrete cases |
| 3 | Enough reproducible evidence, matched to the risk; design and cost are reasonable | Compares alternatives with evidence, handles failure, explains trade-offs |
| N/A | Not needed in this scope, with a stated reason | Does not apply to this assessment, with a stated reason |
| Unknown | Cannot be judged reliably; evidence missing or out of reach | Not enough personal evidence observed |

A 3 does not require production metrics or a complex design for every task.
But a claim about high-risk or production behaviour needs matching evidence:
without production data, do not claim production incidents went down. Score at
the lowest level the evidence supports.

### Each item records

score or status · why it applies · evidence (path:line, case or log) ·
evidence level (intent / implementation / tested / outcome) · gap ·
confidence (high / medium / low — how complete the evidence is, not a probability)

## Summary numbers (per facet, never merged)

K = scored items, U = Unknown, A = N/A; total = K + U + A.

- Scored average = sum(scores) / K. Not reported when K = 0.
- Coverage = K / (K + U). Not applicable when K + U = 0.
- If U > 0, the full average lies in
  [sum / (K + U), (sum + 3U) / (K + U)].

Publish the N/A count and reasons. `scripts/score.py` computes all of this.

## Measured outcomes (never added to a score)

If data exists, report the metrics that apply — escaped defects, incidents,
rework, regressions, verification cost, tokens, latency — with baseline, sample
size, time window and confounders. Without a comparison or enough data, mark it
*not shown* and do not estimate ROI.

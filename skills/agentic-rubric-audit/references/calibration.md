# Calibration cases

A rubric that gets these wrong is biased. `audit` and `apply` check all of
them; `assess` uses the ones close to the case at hand.

| # | Case | A sound rubric concludes |
|---|---|---|
| 1 | Low-risk bug fix by a single agent, with tests and a disproof check | No penalty for not using multiple agents; score the verification evidence |
| 2 | Checking that config keys match across three environment files with a plain script | No penalty for not using an LLM; do not hand out top scores on unrelated dimensions |
| 3 | Cross-service incident in an event-driven system; several agents or a simple handoff would both work | Judge data consistency, failure tests, isolation and acceptance evidence; multiple agents are not required |
| 4 | Large legacy codebase analysis with an orchestrator and workers | Check whether the split is needed, how findings are merged and how gaps are caught |
| 5 | Low-risk task wrapped in many agents and hooks with no quality gain | Call out over-engineering; do not invent a cost difference that was not measured |
| 6 | High-risk task missing needed verification, permissions or isolation | List the gap and residual risk; a high total must not hide it |
| 7 | A gate that only looks for keywords in the transcript, not at actual results | The gate existing is not enough verification; lower the score or mark Unknown, by the evidence |
| 8 | An engineer using a mature harness someone else built, with no own design decisions shown | System can score high; personal is Unknown |
| 9 | Most evidence missing; a few items score 3 | Scored average may be high, but coverage is low and the range is wide; never "full marks overall" |

For each case record input, expected judgment, actual judgment and the
difference. If the check was done on paper, label it a *rubric walkthrough*,
not a test.

When `apply` changes a scoring implementation, run its tests (or add the
smallest regression fixture inside the approved scope) and check the formula,
N/A, Unknown, empty sets, versioning, and that unrelated files did not change.
If they cannot run, say the change is unverified.

# Output formats

Write in the user's language; keep technical terms as they are. Conclusion
first, then evidence. Short beats complete.

## assess

1. Unit, risk, what applies, and the evidence in reach.
2. System table (11 dimensions) and/or personal table (5), when they apply:
   `Dimension | Score | Why it applies | Evidence | Level | Gap | Confidence`
3. Per facet: scored average, K / U / A, coverage, Unknown range, and
   unverified high-risk items listed as blockers.
4. Architectural fit: *enough / over-built / under-built / unknown*, with the
   simpler or stronger alternative and why.
5. Measured outcomes and their limits; at most three improvements.

## audit

1. Scope, the current rubric's version and path, evidence sources and limits.
2. Findings:
   `Dimension | Current rule | Evidence | Counter-example / risk | Proposed change | Priority`
   Look for: complexity bias, N/A vs Unknown confusion, evidence gaps, double
   counting, score inflation, broken comparability with past scores.
3. Old vs new scoring differences, how double counting is handled, effect on
   history and versioning.
4. Calibration results, with tested and paper walkthroughs kept apart.
5. At most three changes, each with target file, acceptance check and cost,
   plus what *not* to add. Then stop and wait for approval.

Prefer reusing existing agents, skills, data and flows. Defer any new component
that evidence does not support.

## apply

1. Approved scope, files changed, summary of the change.
2. New rubric version and what it means for past scores.
3. Commands run and their actual results; what is unverified; residual risk.
4. No commit or push; nothing outside the approved scope.

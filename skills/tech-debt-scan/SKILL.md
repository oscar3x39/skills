---
name: tech-debt-scan
description: Scan one or more repos for technical debt by category, back every finding with file and line, rank by risk times change frequency, and propose small backward-compatible refactors instead of rewrites. Use when asked to assess code health, find tech debt, plan a refactor or cleanup, judge a legacy or inherited codebase, or decide what to fix before the next release.
---

# Tech debt scan

A debt list is useful only if it changes what the team fixes next. Long lists
of style complaints get ignored; a vague "this module is messy" cannot be
planned. **List only debt you can point to with a file and line, rank it by
how much damage it can do times how often that code changes, and fix it in
small steps that never break callers.** The scan is read-only; fixing is
separate work.

## Method

### 1. Set the scope

- Name the repos or directories, and exclude generated and third-party code
  (dependency folders, build output, minified files, caches).
- One repo: scan it directly. Several: run one read-only agent per repo in
  parallel, each with the same category list and output format, then merge.
- Read the existing debt register first, if there is one, so known items are
  marked rather than found again.

### 2. Look for signals by category

| Category | Examples of signals |
|---|---|
| Hidden failure | Jobs without a retry limit or failure handler; retries without an idempotency key; check-then-act without a lock; multi-table writes without a transaction; outbound HTTP without a timeout; scheduled jobs that can overlap |
| Security | Hard-coded secrets; commented-out auth or signature checks; string-built SQL; debug endpoints; wide-open CORS |
| Personal data | Personal fields stored in plain text or written to logs; exports with no access log or size limit; weak password hashing; no login rate limit |
| Observability | Money or balance changes with no log; failures with no alert; no request id across services; errors logged without context |
| Data consistency | Cross-service events with no retry record; two stores of the same data with no reconciliation; caches with no invalidation; event payloads with no version |
| Leftovers | Old or "v1" classes still present; unused config keys; controllers with no route; tables with no migration |
| Dependencies | Runtime or framework past end of life; known advisories; lock file untouched for a year |
| Branch hygiene | Main line far behind the development branch; urgent fixes never merged back; many stale branches |
| Danger markers | Files with several FIXME or HACK markers (not TODO, which is too common) |

The full signal list, with example search patterns and per-category steps,
is in [references/categories.md](references/categories.md). Paste the
relevant part into each agent's prompt.

### 3. Keep only findings you can prove

Each finding has: severity, category, `file:line`, a snippet of at most about
80 characters, and one sentence on why it is debt.

- Uncertain means not listed. "Might be an N+1" needs the actual query in a
  loop.
- Same file, same category: one finding.
- Do not list matters of taste: file length, naming, formatting, missing type
  hints, test coverage, style differences between repos. Linters and other
  reviews own those.
- Every high-severity finding needs a `file:line`. No exceptions.

### 4. Rate severity

| Severity | Meaning |
|---|---|
| High | Wrong results, a production failure, a direct security or privacy hole, or a trap a new developer will fall into |
| Medium | Risk that needs a second condition to bite; inconsistency across services; a functional limit |
| Low | Maintenance cost only |

Hidden failure, observability and data consistency findings start at high:
they rarely show up in development and stay hidden in production for months.

### 5. Rank by risk times change frequency

Severity says how bad; change frequency says how soon it bites and how much
each change costs. Count commits per file over the last six to twelve months
(for example `git log --since=12.months --name-only --format=`), and place
each finding:

| | Changes often | Rarely changes |
|---|---|---|
| **High severity** | Fix first: it is being touched and can break | Fix soon, or guard with a test and an alert |
| **Low severity** | Fix when you are already in the file | Leave it; record it |

Do the counting and any scoring in a script or shell pipeline, not by hand.
If you report a health score per repo, state the formula (for example
`10 - (2 x high + 1 x medium + 0.3 x low)`, kept between 1 and 10) so two
scans can be compared.

### 6. Propose incremental refactors

For the top three items, propose a fix that ships in small, reversible steps:

1. **Add** before you change: a test that pins current behaviour, a log or
   alert on the failing path, the new code path beside the old one.
2. **Modify** callers one at a time behind the new path, keeping the old
   interface working.
3. **Delete** the old path last, after a release shows nothing still uses it.

- Keep every step backward compatible: no renamed fields, removed endpoints
  or changed message formats without a migration period.
- Say what each step reduces (which findings, which severity) and how to
  verify it.
- Refuse big-bang rewrites. If the honest answer is "replace this module",
  write it as a sequence of these steps anyway.

### 7. Report and register

Report: scope and date; per repo the counts by severity (and score, if used);
high findings in full; medium findings in full; low findings folded if there
are more than about twenty; the top three refactors; and the number of new,
unregistered findings.

Ask before adding new findings to the register. Each register entry has:
location, category, severity, problem, why it happened, impact, ideal fix,
first incremental step, status. Mark findings already in the register
instead of counting them twice.

## Anti-patterns

- A 300-item list where security holes sit next to naming nits. Nobody acts
  on it; filter to what you can prove matters.
- Ranking by severity alone. A high finding in code untouched for three years
  can wait behind a medium one in a file changed every week.
- "Rewrite the service" as the recommendation. It stops feature work, breaks
  callers and usually reintroduces the same debt.
- Counting TODO comments as debt. They are too common to carry signal.
- Re-reporting known items as new, which makes the debt look like it grows.
- Fixing findings during the scan, which mixes an assessment with unreviewed
  changes.

## Rubric link

Raises **Self-Improving** and the personal dimension **Trade-off
Management**. Evidence for a 3: a register where every entry has a
`file:line` and an incremental first step; a priority order that uses change
frequency, not severity alone; two scans with the same formula showing a
trend; and at least one refactor shipped in add, modify, delete steps without
breaking a caller.

## Checklist

- [ ] Scope and exclusions are stated; the scan made no changes
- [ ] Every high finding has a `file:line` and a snippet
- [ ] Uncertain and taste-only items were left out
- [ ] Known register items are marked, not re-counted
- [ ] Priority combines severity with measured change frequency
- [ ] Counts and scores came from a script, with the formula stated
- [ ] The top three fixes are add, modify, delete steps that keep callers working
- [ ] New findings go into the register only after the owner agrees

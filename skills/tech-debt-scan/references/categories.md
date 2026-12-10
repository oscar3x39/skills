# Debt categories and signals

Search patterns are examples for a typical web backend. Adapt the syntax to
the language and framework in front of you. A pattern match is a lead, not a
finding: read the code before you list it.

## Hidden failure (default: high)

| Signal | How to find it |
|---|---|
| Job with no retry limit or no failure handler | List job classes; check each for a max-attempts setting and a failure callback |
| Retries with no idempotency key | Jobs that retry, whose write has no unique constraint or idempotency key |
| Check-then-act with no lock | An "exists" check followed by create or update, outside a transaction with a row lock |
| Cache used as a lock | A "has" check followed by "put", instead of an atomic lock call |
| Multi-table write with no transaction | Two or more model writes in one method with no transaction |
| Outbound HTTP with no timeout | HTTP client calls with no timeout option |
| External call with no fallback | A third-party call that throws with no catch or fallback |
| Scheduled job that can overlap | Scheduler entries without a no-overlap guard |
| Scheduled job with no failure hook | Scheduler entries with no on-failure notification |
| Large-table migration done in one statement | Index or column added to a large table with no online or batched approach |
| Synchronous queue in production | Production config that sets the queue driver to synchronous |
| Dangerous cache scans | Pattern scans of all keys without a count limit |

## Security (default: high)

| Signal | Example pattern |
|---|---|
| Hard-coded secret | `(api_key|secret|password|token)\s*=\s*['"][A-Za-z0-9]{8,}` |
| Commented-out auth or signature check | `^\s*//.*\b(auth|permission|verify|csrf|sign)` |
| Dangerous functions on input | `eval`, unsafe deserialisation, `assert` on variables |
| String-built SQL | Raw query helpers with a variable inside the string |
| Debug output in request paths | Dump or info functions in controllers or routes |
| Mass assignment open | Models with no allow-list or deny-list of fields |
| Wide-open CORS | `Access-Control-Allow-Origin: *` on authenticated routes |

## Personal data

| Signal | Severity |
|---|---|
| Personal fields (phone, national id, address, email) stored without encryption | High |
| Personal fields or whole request bodies written to logs or error reports | High |
| Encryption keys hard-coded | High |
| Passwords hashed with a fast hash | High |
| Environment file or secrets in git, now or in history | High |
| API responses return personal fields unmasked | Medium |
| No rate limit on login | Medium |
| Exports with no access log, no size limit, or files kept forever | Medium |
| Staff views of personal records with no audit log | Medium |
| Very long or unlimited session lifetime | Medium |
| No retention limit or deletion path for closed accounts | Low |

## Observability (default: high)

| Signal | Severity |
|---|---|
| Money, balance or status changes with no log line | High |
| Admin actions on critical data with no audit record | High |
| Failed jobs and schedules with no alert channel | High |
| No shared request or trace id across services | Medium |
| Error logs with a message but no context | Medium |
| Error tracker configured with no user or request context | Medium |

## Data consistency (default: high)

| Signal | Severity |
|---|---|
| Cross-service events with no delivery record or retry | High |
| Two stores of the same data with no reconciliation job | High |
| A copy of data written locally with no sync back to the owner | High |
| Event payloads with no schema version | Medium |
| Cache writes with no invalidation on model change | Medium |

## Leftovers

| Signal | How to find it |
|---|---|
| Old classes kept "for now" | Class names with Old, V1, Legacy, Backup, Deprecated |
| Comments promising removal | "remove later", "unused", "temporary" |
| Model with no table | Model's table not created by any migration, or renamed |
| Unused config key | Key in the example env file with no reference in code |
| Controller with no route | Controller files compared with route files |
| Copied helpers | The same helper in five or more places (fewer is often fine) |

## Dependencies

Only what affects production: runtime and framework past end of life (check
the vendor's published dates, do not rely on memory), open advisories from the
package manager's audit command, and a lock file not updated for over a year.

## Branch hygiene (git commands, no file scan)

| Signal | Threshold | Severity |
|---|---|---|
| Development branch ahead of the release branch | Over about 50 commits, or over 30 days since the last merge | High |
| Urgent fixes on the release branch not merged back | Any | High |
| Days since last release tag | Over 30 | Medium |
| Open feature branches | Over 10 | Medium |
| Branches with no commit in 90 days | Any | Medium |
| WIP or temp commits on the main line | Any | Medium |

## Danger markers

Count FIXME, HACK, XXX and deprecated annotations per file (not TODO). Three
or more in one file is low; five or more is medium.

## Do not list

File or function length, naming, formatting, missing type hints, test
coverage, and style differences between repos. Linters, coverage reports and
architecture reviews own those.

## Agent prompt template

```
Scan <repo path> for technical debt. Read-only: change nothing.

Scope: <paths>. Exclude: <dependency, build, cache, minified paths>.

Find these (paste the relevant category tables). For each finding give:
severity | category | file:line | snippet (max 80 chars) | why it is debt (one sentence)

Also run: <per-category commands, for example git branch checks,
dependency audit, list of job classes>.

Do not list: <the "do not list" items>.
If unsure, leave it out.

Reply format:
Totals: high <n> medium <n> low <n>
[H1] <category> | <file>:<line>
  <snippet>
  <why>
```

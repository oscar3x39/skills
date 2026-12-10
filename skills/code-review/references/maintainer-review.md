# Maintainer review: design questions and defect checklist

## Design questions (answer before reading the diff)

| Question | Warning sign |
|---|---|
| 1. Who owns each piece of data? Who writes, who only reads? | Two services write the same state; it will drift |
| 2. Where does the business rule live? | The rule sits in a caller, not with the data owner; another entry point gets a different result |
| 3. Which steps have someone waiting? | Three or more synchronous hops, or a third party at the end. Timeouts that do not add up are a symptom of this, not a separate bug |
| 4. What happens if the same action arrives twice? | Duplicates detected by comparing whole payloads; the system's own writes break the comparison |
| 5. Who repairs a failure halfway through? | "An admin button to retry" moves error handling onto people. Retry with backoff first; people only after N failures |
| 6. What does "done" mean, and how many definitions exist? | Two paths with their own criteria, or status derived from several booleans |
| 7. Does one customer's need leak into shared code? | A branch for customer A in a class customer B also runs |

Also check: the same business rule implemented in two repos (format checks may
repeat; business rules need one owner), and a change that needs three or more
repos to be correct (a boundary signal; name it even if not fixed now).

A direction comment must carry its cost: which PRs change, where the cut is.
"Should be async" moves nobody; "one listener in the orders service, the other
four PRs stay" does.

## Defect checklist

**Idempotency and concurrency** (money, credits, coupons, stock)
- Can a retry, a double click or a redelivered message apply the effect twice?
- Is check-then-act guarded by a lock, a unique key or a conditional update
  that checks the affected row count?
- Can a final state (refunded, used) be flipped back?

**Migrations**
- Is there a down path? Does it lock a large table? Count rows in the largest
  real environment, not in dev.
- Data fixes in batches? Unique constraint added only after checking all rows,
  not a sample?

**Cross-service compatibility**
- Every caller and consumer listed, by searching other repos for the route,
  event name or class name.
- Payloads only add fields. Deploy order stated. What happens while producer is
  new and consumer is old? What does rolling back only one side do?
- Timeout, retry and idempotency on every remote call. Does the timeout budget
  add up across the whole chain, top to bottom? The caller's limit must exceed
  the sum below it, or it records failure while the work completes.

**Errors and observability**
- Empty catch, or an exception logged and swallowed where it should fail.
- Can on-call find this failure from logs or metrics? Anomalies that do not stop
  the flow still raise an alert.

**Sensitive data**: secrets, tokens, full URLs or response bodies in logs,
errors or alert messages.

**Configuration**: new config keys documented in the example file with a safe
default; cache clear or worker restart needed; feature flags tested in both
states, with "off" equal to old behaviour, and a date to remove the flag.

**Tests**: the change ships with tests covering the normal path, boundaries,
a repeat call and the existing guards. Missing tests are the first finding;
name the cases.

## Implicit state machines

When a change touches a status field, booleans or nullable timestamps:
- Find every write to the field across code, jobs, consumers and admin tools.
  Draw the from-to table. A write outside the table is a hidden transition.
- Do transitions check their start state in the write itself?
- How many readers compute "active" or "expired", and do they agree?
- When a new state value is added, does every switch or filter handle it?

## Did it actually fix it

- Behaviour changed for new data: who handles the data already stored? "No
  migration needed" needs a reason that covers rows nobody touches again.
- How many owners does this rule have (proxy and framework, DB default and
  model, client and server)? Changing one leaves the other in force.
- Does the fallback path return to the original bug?
- Is the try/catch scoped by what failure should mean, not by which lines are new?
- For every new marker or expiry: who writes it, who clears it, who restores it,
  and what happens if it cannot be restored?
- On a parse error or exception, does the default allow or deny? Justify
  fail-open in writing.
- Who runs a new command or job, on which scope? Test data should look like
  production, including rows already processed by your own tool.

## Self-review specifics

- **List-type tickets** (N items to fix): before coding, write one acceptance
  line per item, copied from the ticket, with the command whose output proves
  it. After coding, a fresh reviewer gets only the original N items and the
  head id, and marks each "effective / changed but not effective / not changed".
- **Before every push**: a fresh reviewer gets the worktree, base and head ids
  and one paragraph of intent. Not your justification. It returns a verdict and
  P0/P1/P2 items with location, problem, reason and fix, plus what it could not
  confirm.
- **Independent tests** for medium risk and above: the reviewer writes its own
  throwaway tests from the ticket and the diff, with different inputs from yours
  and expected values from the ticket or hand calculation, never by re-running
  the code's own formula.
- **Converge**: the reviewer lists every location of a problem class at once.
  From round two it sees only the new diff and the previous list. If round three
  still has P0 or P1 items, stop patching and rethink the approach.

## Common false positives (check before writing)

| You think | It may be |
|---|---|
| "No validation here" | It is in middleware, a request object or the layer above |
| "Null is not handled" | The caller guarantees it, or the column is NOT NULL |
| "Nobody consumes this event" | The consumer is in another repo |
| "This query is N+1" | The caller already eager-loads it |
| "There are no tests" | They live under another name or in another repo |

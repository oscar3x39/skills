# Investigation guides

Read the section that matches the situation. Each one replaces guessing with a
fixed order of checks.

## Silent failures: "everything is configured but nothing happened"

The defining trait: no error code, no failed job, the admin screen shows the
right settings, the log is clean. The reward was not granted, the record was
not written, the screen did not update. People often notice weeks later.

Rules:

1. Correct configuration is where the search starts, not where it ends. Follow
   the data past the config: what did the request actually carry, which
   record did it attach to, did the downstream step run?
2. A missing error is not evidence. Find the step that should have left a
   trace and confirm whether it ran.
3. A negative result (empty grep, no row) only counts after you confirm you
   searched the right service, repo, tenant and time zone.
4. After the fix, ask the second question: what was already lost, and how
   will it be repaired? These failures almost never backfill themselves.

Common shapes, each with the check that settles it:

| Shape | Check that settles it |
|---|---|
| Upstream sends a code the receiver does not know, and the receiver drops it quietly | Compare the code in the raw request with the receiver's lookup table |
| Success reported optimistically: a batch marked "done" when some items failed | Count delivered items in the per-item table, not the batch status |
| Reads come from a cache that is filled but never refreshed | Compare the cache entry and its write time with the database row |
| An exception is classified by its message text, and a library upgrade changed the text, so a retryable error is dropped | Search for code that matches on exception messages; check the error log for dropped events |
| A route points at a process or host that does not have the code | Request the route directly and read the status and which backend answered |
| A mapping code differs between two systems, so the step returns success but exits early | Read the mapping on both sides for the failing record |

Closing a silent failure:

- **Backfill**: list the affected records and the time window, and repair
  them separately from the fix.
- **External evidence**: give numbers the requester can check themselves:
  first affected record, break date, a comparison with a working case.
- **Observability gap**: the failure hid because the failing path had no log
  or alert. Propose one.
- **New alerts**: run them once against an environment with real existing
  data. If it fires on things that are not real failures, fix it before it
  ships.

## Log sources checklist

Before you say "the logs are gone", record a result for each:

- [ ] Each per-process log for that date (web workers and background workers
      often write to different files with the same date)
- [ ] Worker or supervisor stdout logs; these are often not rotated and keep
      a line per job processed
- [ ] Dedicated channel logs (events, exceptions, integrations); small and
      kept for months
- [ ] Rotated and compressed access and error logs
- [ ] The failed-jobs table or dead-letter queue
- [ ] Database "done" columns and timestamps, which act as a permanent record
      of whether a step ran

Also check the log's time zone and file naming before you search by date.

## Structured or encoded logs

1. Grep for a literal that must be in the raw line (an endpoint path) and
   print one or two lines.
2. Decode layer by layer (unescape, base64, JSON) and print the structure:
   which level holds the identifier, what success looks like.
3. Run the pipeline on that one line and confirm it decodes and matches.
4. Only then run the full search.
5. Compare decoded values, not encrypted or encoded ones: an encoded match is
   sensitive to keys and types and fails silently.

## Resource exhaustion: CPU, memory, disk, IO

Measure first, explain second. Before any story (crash loop, cold starts,
one bad worker), rank what consumed the resource in the window.

1. Attribute to the job or command, not the container or a single process id.
   The fix is made per job.
2. Include short-lived processes. One snapshot misses jobs that start and end
   inside the window. Combine absolute CPU time of short-lived processes with
   the difference between samples for long-running ones.
3. Sanity check: load times cores times window seconds should roughly equal
   the total CPU seconds you attributed. If not, sampling missed something.
4. Compare the running code and config with the repo before proposing a code
   change.
5. Change one thing, then compare before and after with a time-averaged
   indicator (load average, credit balance, p95 latency, queue depth), not an
   instant reading.

Signals worth knowing:

- A process whose CPU time is close to its elapsed time is busy-polling.
- "Running" in a process supervisor does not mean idle. Check parent uptime
  (seconds means it keeps crashing) and when its log was last written.
- A worker that restarts the whole application per poll burns CPU on an
  empty queue. High CPU with an empty queue is a worker design problem, not
  load.

Classify the root cause, because the fix differs:

| Type | Form | Fix |
|---|---|---|
| Real load | The business grew | Scale, rate-limit or redesign; the only case where more hardware is justified, with numbers |
| Waste in code | N+1 queries, full scans, no limit | Change the code, after confirming the repo has not already fixed it |
| Waste in config | Sleep too short, too many processes | Change config; check which file the host really mounts |
| Error loop | Crash loop, retry storm | Fix the error itself |
| Deploy drift | Repo is right, host did not get it | Sync, then fix the deploy process |

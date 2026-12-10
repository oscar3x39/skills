---
name: debugging
description: Find the root cause of a bug, data anomaly or production incident, backed by a command and its output. Use when something is broken, slow or wrong; when someone draws a conclusion from one log search or one check and asks you to confirm it or close the ticket; when logs or failed jobs need reading; when a call or event chain must be traced across services; when a machine runs out of CPU, memory or disk; or when "everything is configured correctly but nothing happened".
---

# Debugging

Debugging fails most often by telling a plausible story too early: the first
reasonable cause becomes the answer, a clean log becomes "no problem", and a
grep that returned zero becomes "it never happened". **No conclusion without a
command you ran that shows it, on the symptom the user reported.** Everything
else is a hypothesis and is labelled as one. The general rules for checking
before you claim are in [verify-first](../verify-first/SKILL.md); this skill
applies them to investigations.

## Method

### 1. Pin the symptom and its identifiers

Write one line: who saw what, where, and when. Then get the identifiers that
let you find the exact case: an order id, user id, request id, timestamp with
time zone, environment.

- If the identifiers are missing, stop and ask for them. Do not reconstruct an
  identity from weak signals ("the user has a popular phone model, so it is
  probably this account"). A guessed record proves nothing about the real one.
- Name the service and repo you will search before you search. If you do not
  know which one owns the symptom, ask instead of searching the wrong one.
- Answer only the question asked. Side findings go to a list (step 9), not
  into the main line.

Done when the symptom, identifiers and owning service are written down.

### 2. Check the present before the past

Look at the current state before you read history. Logs say what happened;
status and current values say what is happening.

| Present state | What it tells you |
|---|---|
| Still wrong now | The bug is live and can be sampled. If it is still wrong days later, nothing heals it: no expiry, no invalidation. That is a second defect |
| Correct now | Find out whether it healed by itself or someone fixed it by hand, before you call it a delay |
| Cannot tell | Say which tool or data is missing. Do not skip the question |

Resample before you continue an analysis from yesterday. Jobs finish, stuck
processes die and limits refill.

### 3. Build a failing check before you theorise

Before you read code to build a theory, have one command that you have run and
that fails on this bug. It must:

- exercise the path that actually breaks and assert the reported symptom, not
  just "it runs without error";
- give the same result every time, and finish in seconds;
- be something you can run yourself: a test, a request, a read-only query.

If a test can be written, write it first and see it fail. If the problem is in
config, environment or data, write a read-only query and say where it runs.
If you cannot run anything, say what you need ("the request log for 10:02 to
10:05 on the payments host") instead of reasoning from architecture.

### 4. List hypotheses, each with the command that would disprove it

| Hypothesis | Disproving command | Result that kills it |
|---|---|---|
| The worker never received the event | Search the worker log for the event id | The id appears with "processed" |
| The deployed build is older than the fix | Read the running version on the host | Running version contains the fix commit |

- List every plausible cause, not just the first. Run the disproofs first,
  cheapest first. The last one standing is the candidate, not the answer.
- Two anomalies seen together are not a cause and effect. Show they are
  related before you argue which way the arrow points.
- Knowledge of the design ("it polls, so it must be the device") is
  background, not evidence.
- If the user gives evidence that contradicts your hypothesis, drop the
  hypothesis. Do not argue around the evidence.

### 5. Trace the chain and check what is really running

Trace from entry point to the place the data is written: entry, service,
handler, store, with `file:line` at each hop and every service boundary
(HTTP call, queue message, event payload) marked.

- Assume production differs from the repo until shown otherwise. Read the
  running version, build date and mounted config on the host, and read the
  code at that version, not at the branch tip.
- Check the runtime and library versions actually installed (the lock file,
  the image tag). The same code can retry, swallow or crash depending on the
  version.
- For a "wrong value" in an integration, compare against the authoritative
  spec and the change history before saying "we set it wrong". A value that
  looks wrong may have been changed on purpose.
- When the chain spans several repos, search them in parallel, one agent per
  repo, then compare the boundary formats for mismatches.

### 6. Read logs and stores without fooling yourself

- **Zero results means suspect the filter first.** Before you search
  structured or encoded logs, pull one raw line that must exist, decode it,
  and confirm where the field lives. Then run your pipeline on a line you know
  should match. Only then is zero a finding.
- **"The log rotated" is not the end.** Before you say the trail is gone, list
  every source and its result: per-process logs (web and worker often write to
  different files), worker stdout logs that never rotate, dedicated channel
  logs, compressed rotated files, the failed-jobs table, and "done" flags or
  timestamps in the database.
- Use the identifier the log actually contains, not the one someone quoted.

For silent failures, resource exhaustion and the full source checklist, read
[references/investigation-guides.md](references/investigation-guides.md).

### 7. Ask "why" until you reach a fact that cannot be chased further

Symptom, mechanism, design, architecture: none of these is the root cause
until you reach code behaviour, a config value or an external constraint.

- "The network was unstable" or "the data was dirty" is not a root cause.
  Those are normal; the root cause is why the system did not cope.
- Numbers must add up: count times cost per item should equal the observed
  total. If not, something is still missing.
- When several things got worse at once, find the shared trigger on the
  timeline: the same schedule, deploy or event.

### 8. In a production incident, stabilise first and stay read-only

1. Stabilise: stop the bleeding with the least risky reversible step a human
   approves (roll back, disable a flag, pause a job).
2. Investigate with read-only access only. Do not open your own shell to a
   production host to get around a read-only tool.
3. Any write, restart or data change is prepared as a command for a human to
   run. Each one says which host, what it does, what output to expect, how to
   verify, and how to roll back. See [handover-runbook](../handover-runbook/SKILL.md).
4. Before rerunning a failed job, read why it failed. A rerun can repeat a
   side effect.

### 9. Report fix, patch and what is still open

Close with these blocks, in this order:

- **Problem**: one line, who saw what and when.
- **Chain**: entry to store, `file:line` per hop, boundaries marked.
- **Root cause**: the fact you reached, with the command, where it ran and
  the output line that shows it.
- **Fix**: removes the root cause. List fixes not yet done too: missing
  alert, missing reconciliation, the same pattern elsewhere.
- **Patch**: hides the symptom. Give its cost and when the real fix lands.
  If none is needed, say so.
- **Backfill**: a fix only corrects the future. How long did it fail, how many
  records were affected, and how will they be repaired?
- **Open items**: side findings and anything not verified, each with how to
  check it. Unverified means unknown, not fine.

## Anti-patterns

- Reading code and building a theory before any command has failed on the
  bug. The theory then shapes what you look for.
- Treating a grep with zero hits as proof of absence, when the filter, the
  decoding or the file set was wrong.
- "Upgrade the machine" or "add a cache" as the fix. Both accept the root
  cause; find what does the waste and stop it.
- Proposing a code change for a bug the repo already fixed, because nobody
  compared the running version to the repo.
- Running a chain of commands down one hypothesis without saying what each
  result would prove or disprove.
- Closing at "fixed" without asking how many records were already lost.

## Rubric link

Raises **Observability** and **Verification**, and the personal dimension
**Failure Diagnosis**. Evidence for a 3: incident reports where every root
cause cites a command, its host and the output line; a hypothesis table with
at least one hypothesis killed by its disproof; a failing test or query that
passed after the fix; and a backfill and observability item for each silent
failure.

## Checklist

- [ ] The symptom, identifiers and owning service are written down
- [ ] Present state was checked before history
- [ ] A check that fails on the reported symptom was run before theorising
- [ ] Every hypothesis has a disproving command, and disproofs ran first
- [ ] The running version was compared with the repo
- [ ] Every zero result was validated against a line known to match
- [ ] The root cause names a command, where it ran and the output line
- [ ] Fix, patch, backfill and open items are listed separately

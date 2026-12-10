---
name: production-operations
description: Run commands and data changes on production safely - reads through a narrow read-only path, writes prepared by the agent and run by a person, each with host, expected effect, verification and rollback written first. Use when asked to SSH into, query, fix, restart or clean up anything on a production or customer system; when writing SQL, a backfill or a data fix for production; when handing someone commands to paste on a server; or when storing a credential the agent will need.
---

# Production operations

A command on production is the shortest path from a good intention to an
outage: a missing `WHERE`, the right command on the wrong host, a "quick read"
over a shell that could also write. **Every production write names its host,
its expected effect, how to check it worked and how to undo it, before it
runs, and a person runs it.** The agent reads through paths that cannot write,
and prepares writes so that a person can check them at a glance.

## Method

### 1. Classify the action

| Kind | Examples | Who runs it |
|---|---|---|
| Read | Tail a log, `SELECT ... LIMIT`, show config, check a queue length | The agent, through a read-only path (step 2) |
| Reversible write | Restart a service, flip a feature flag, change config that is kept in version control | A person, from the block in step 3 |
| Irreversible write | `UPDATE`/`DELETE` on data, schema changes with no down path, purging a queue, rotating a key | A person, after a backup is confirmed and a second person has read the block |

Unsure which kind: treat it as the more dangerous one. Done when the kind is
written next to the action.

### 2. Read through a path that cannot write

- Use a read-only database user, or a gateway (for example an MCP server)
  that exposes only queries and log reads.
- Do not open a general shell to read, even for `whoami`. A shell can also
  write; the limit is the path, not the command you meant to type.
- Bound every read: a time range on logs, `LIMIT` on queries, `SCAN` instead
  of `KEYS *`, no full scan of a large table at peak.

No read-only path exists: say so, give the read command to a person as in
step 5, and propose adding the path.

To catch the common mistakes in this step and step 4 in Claude Code, wire
[scripts/guard_prod.py](scripts/guard_prod.py) as a pre-tool hook; see
[references/claude-code.md](references/claude-code.md).

### 3. Write the block before the command

Every write is delivered as one block per host:

| Field | Example |
|---|---|
| Where | `orders-db-primary` (an alias, not an IP), production |
| What | The exact command, copy-pasteable |
| Expect | "Updates 42 rows", "service back in about 20 s" |
| Verify | The command that shows it worked, and the output that means yes |
| Rollback | The command or restore that undoes it, and how long it takes |

Done when all five are filled. No rollback exists: say so in the block and get
an explicit yes for that, separately from the yes for the change.

### 4. Make data changes safe

1. Count first: run a `SELECT count(*)` with the same `WHERE` and compare it
   with what you expect.
2. Back up the rows you will touch (a copy table or an export), and check the
   backup can be read.
3. Dry-run: inside a transaction ended with `ROLLBACK`, or with the tool's
   dry-run flag.
4. Batch: a fixed `LIMIT` per run with a pause, so locks and replication lag
   stay small.
5. Make it rerunnable: the second run changes nothing (filter on the state you
   are moving away from).
6. Log the ids you changed.

### 5. Hand it to a person

- Start with one plain sentence: "Your turn: on `<host>`, `<what>`, because
  `<why the agent is not running it>`."
- Put the commands last in the message, one block per host, so they can be
  copied without scrolling back.
- A command that is silent for long: print a progress line first and say
  "do not interrupt".
- Credentials never pass through the chat. The person stores them in a
  secret store; the agent reads them by name at run time.

### 6. Verify and record

Run or ask for the Verify command and compare the output with Expect. Record
what ran, where, when, by whom and the result, in the ticket or incident log.
Output differs from Expect: stop, and hand the rollback decision to the person.

## Anti-patterns

- "It is only a read" over an open shell - the same session can write, and the
  next command might.
- `UPDATE` without counting first - a wrong `WHERE` changes the whole table
  and the count would have shown it.
- "Rollback: restore from backup" with no backup checked - the plan fails at
  the moment it is needed.
- Commands for several hosts in one block - the person runs part of it on the
  wrong machine.
- A secret pasted into the chat "just this once" - it is now in logs and
  history you do not control.
- One large batch to save time - long locks and lag turn a data fix into an
  incident.

## Rubric link

Raises **Governance** and **Human-in-the-loop**. Evidence for a 3: agent reads
go through a read-only path the agent cannot widen, every production write in
the record has a filled Where/What/Expect/Verify/Rollback block, and at least
one data fix shows count, backup and dry-run before the run.

## Checklist

- [ ] The action is classified as read, reversible or irreversible
- [ ] Reads went through a read-only path and were bounded
- [ ] Each write has Where, What, Expect, Verify and Rollback filled
- [ ] Data changes were counted, backed up and dry-run, and run in batches
- [ ] Commands were handed over one block per host, last in the message
- [ ] No credential passed through the chat
- [ ] Verify output matched Expect, and the run was recorded

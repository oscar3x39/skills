---
name: token-economy
description: Spend fewer tokens per task without losing accuracy - read narrowly with fixed tools, keep logs and large outputs out of the context, turn repeated lookups into scripts that return only what matters, and let sub-agents condense wide searches. Use when a session feels slow or expensive, a command prints a wall of output, logs or test runs flood the context, or the agent keeps re-reading the same files.
---

# Token economy

Every tool output stays in the context and is sent again with every later
call, so a 5,000-line log read once is paid for on every step after it. **Put
only conclusions into the context: locate before reading, filter before
printing, write bulk output to files, and let a script or sub-agent do the
condensing.** This prevents sessions that slow down, cost many times what the
task needs, and lose track of the goal under their own output.

For what is loaded before work starts (instructions, skills, handoffs), see
[context-architecture](../context-architecture/SKILL.md). This skill is about
the calls made during the work.

## Method

### 1. Know where the tokens go

Cost is roughly **number of calls × context size at each call**. A long
session with many small calls costs more than one large read early on. Check
it with what your tool exposes (context meter, usage report, transcript size),
and look for the three usual causes: whole-file reads, unfiltered command
output, and many calls late in a long session.

### 2. Locate first, then read the part you need

| Instead of | Do |
|---|---|
| Reading a whole file | Search with line numbers and a little context (`grep -n -C3 pattern file`), then read that range only |
| Listing a whole tree | Search by name or pattern; list one level |
| Printing a full diff | `git diff --stat` first, then the files that matter |
| Printing all rows or records | Count first (`wc -l`, `grep -c`, `SELECT COUNT(*)`), then a sample with a limit |
| Printing a whole JSON response | Select the fields (`jq '.data[] | {id, status}'`) |
| History | `git log --oneline -20 -- path` |

Do not re-read a file you just wrote or edited; you already know what is in it.

### 3. Keep logs and big outputs out of the context

- **Redirect, then summarise.** Send build, test and log output to a file;
  bring back only the part that answers the question:
  ```bash
  make test > /tmp/test.log 2>&1; echo "exit=$?"; grep -E "FAIL|Error" /tmp/test.log | head -20
  ```
- **Ask tools for less.** Quiet flags, failures only, short tracebacks
  (`pytest -q --tb=short`, `--silent`, `--format`).
- **Filter logs by question.** Time window, level and request id first;
  `tail -n 200 | grep -E 'ERROR|WARN'` before anything wider.
- **Write generated content to files.** Reports, migrations and long drafts go
  to a file; the reply gives the path and a short summary.

### 4. Turn repeated lookups into fixed tools

When the same kind of lookup happens more than twice, write a small script or
command that always returns the same compact shape:

- A status script that prints the ten lines that matter (version, health,
  queue depth, last error) instead of three commands with full output.
- A log summariser that groups errors by type with counts and one example each.
- A narrow gateway (for example an MCP tool) that returns filtered, paginated
  JSON instead of raw query results.

A fixed tool is cheaper on every run, gives the same answer shape every time,
and can be tested. Cap its output (line or row limit) in the tool itself.

### 5. Let sub-agents do the condensing

- Wide searches, log triage, reading many files, comparing repos: delegate.
  The sub-agent reads everything; the main context receives the conclusion.
- Say the report format and size in the brief: "under 300 words; conclusion,
  then file:line evidence; no file dumps".
- Use a cheaper, faster model for scanning, the stronger one for judgment.
- Do not repeat the sub-agent's reading yourself; check a claim only at the
  line it cites.

### 6. Batch and stop early

- Merge independent read-only queries into one call instead of five.
- Stop searching when the evidence answers the question.
- One task per session. When the context is large and the task changes, write
  a handoff file and start fresh.

## Enforcement

| Rule | Layer |
|---|---|
| Delegate after many reads in one turn | Hook after each read-type tool call: count per user message; remind on the Nth |
| Hand off when the context is large | Hook after each call: remind once past a context threshold, again every further step |
| Large outputs go to files | Hook on prompt submit: when the request implies a big output, remind to write to a file |
| Output caps | Inside fixed tools and gateways: hard line, row or byte limits |
| Narrow reads | Instructions and this skill; hard to enforce from events, so measure instead |

## Anti-patterns

- `cat` on a large file "to get a feel for it" — search first.
- Pasting full logs or stack traces into the conversation — filter, or send to
  a sub-agent.
- Running the same three-command check every few minutes instead of writing
  one script.
- Delegating, then reading the same files again in the main context.
- Truncating output so hard that the evidence is gone — keep the lines that
  prove the conclusion.

## Rubric link

Raises **Context Engineering**, **Orchestration** and **Tool Design**. Evidence
for a 3: measured tokens or context size per task before and after; fixed tools
with output caps and tests; delegation briefs with report-size limits; hooks
that remind at measured thresholds.

## Checklist

- [ ] No whole-file or whole-log read where a search would do
- [ ] Long command output went to a file; only the relevant lines came back
- [ ] Repeated lookups have a fixed tool with a capped output
- [ ] Wide reading was delegated with a report-size limit
- [ ] Independent read-only queries were batched
- [ ] Conclusions still cite the evidence lines they rest on

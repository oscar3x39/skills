---
name: context-architecture
description: Decide what an agent loads always, what it loads on demand, and what it hands to sub-agents, so the main context stays small and focused on decisions. Use when an instructions file keeps growing, when deciding between a rule, a skill or a reference file, when a session reads many files itself, when writing a brief for a sub-agent, or when a long session gets slow, costly or loses track of the task.
---

# Context architecture

Every token in the main context is paid again on every later call. **Keep the
always-loaded file to an index, load detail only when the situation needs it,
and send bulk reading to sub-agents that return conclusions with file:line.**
The failures this prevents: an instructions file nobody reads any more, a main
agent that reads thirty files and loses the task, and a long session that
costs many times what a fresh one would.

## Method

### 1. Put each rule in the right carrier

Ask first: does this apply to every task, or only to some situations?

| Applies to | Carrier | Example |
|---|---|---|
| Every task, and cheap to state | Always-loaded instructions, one line | "Never push without asking" |
| Every task, and it gets skipped | One line in instructions plus a hook | Output format, safety limits |
| Some situations: a method | Skill, loaded when the situation matches | How to write a migration |
| Some situations: tables, templates, long examples | Reference file, linked from the step that needs it | Full error-code table |
| One system's facts | Project notes or memory | "The billing worker retries 3 times" |

A rule that applies every time does not belong in a skill: skills load only
when matched, so it would be missed when it matters. Done means every new rule
has one home, and other places only point to it.

### 2. Keep the always-loaded file an index

- Hold principles and a routing table: "when X, read file Y". Move anything
  longer than a few lines into a file loaded on demand.
- Set a budget and measure it at session start. Example: 200 lines per
  always-loaded file; skill descriptions under 600 characters each, because
  every description is loaded to decide which skill to load.
- When the file nears its budget, move detail out. Do not squeeze sentences;
  that buys a few lines once.
- Limit how many skills load at once (for example two). When several match,
  pick by the kind of file being changed, not the topic of the conversation.

### 3. Keep the main agent for decisions

The main agent splits the task, delegates, collects conclusions, and makes the
calls that need the conversation. Delegate when:

| Trigger | Delegate to |
|---|---|
| Reading more than about 10 files, or the 8th read in one message | A read-only search agent |
| Searching across several repos | One search agent per repo, in parallel |
| Web or multi-source research | A research agent that writes its report to a file |
| The same edit in many places | An editing agent, in an isolated worktree if edits run in parallel |
| Reviewing finished work | A fresh agent (it has not seen your reasoning) |

The test: will I need these raw file contents in five minutes? If not, they
should not enter the main context. Do it yourself when it is one file, one or
two searches, or needs the conversation to judge.

### 4. Write a brief with three parts

A sub-agent knows only what the brief says. Every brief has:

1. **Goal and why.** "Find whether the orders service stores the status as an
   enum or a string, because I am writing a query and the wrong type returns
   nothing." The why tells it where the edges are.
2. **Acceptance.** What counts as done, and "if you cannot find it, say so".
3. **Report format.** "One-line answer, then at most two file:line references.
   No pasted code." Outputs over about 80 lines go to a file; return the path
   and a three-line summary.

Also state the rules it must follow: sub-agents do not inherit the main
agent's instructions. Ask it to label each finding verified, candidate or
guessed. Check one negative finding ("this is unused") yourself before you
accept it; negatives have the highest false-positive rate.

### 5. Size and route the agents

- Match the model to the difficulty: a cheap model for mechanical work, a
  strong one for design, hard debugging and review. Effort follows difficulty,
  not importance.
- Keep editing agents small: one cluster of changes, file:line given, a call
  budget (for example about 80 calls, then commit work in progress and report).
  Cost grows with calls times context, and the late calls are the most
  expensive.
- Escalate with the failure trail. When a cheaper model fails twice, give the
  stronger one what was tried and the exact error, not the same prompt.
- After two failed rounds on the same thing, stop and ask a human.

### 6. Hand off before the session gets expensive

Cost is roughly the number of calls times the context size at each call.
Past a threshold (for example 400k tokens of context), write a handoff file
and start a fresh session:

- Goal and the one deliverable.
- What is done, with commits or paths.
- Decisions made and why.
- Next step and open questions.

At the start of a task, write the one deliverable in one sentence. Before
finishing, check each thing you did against it; stop and ask before widening
the scope.

## Enforcement

| Rule | Layer | Why there |
|---|---|---|
| Always-loaded file holds an index and routing | 1. Instructions, plus a session-start hook that measures its size | The budget is a number; a hook can count it |
| Carrier choice and brief format | 2. Skill | A method for when rules or delegation are being designed |
| Delegate bulk reading | 3. Hook that counts main-agent reads per message and reminds | A count is cheap and catches the common case; warn, do not block |
| Hand off past a context threshold | 3. Hook that measures context and reminds | The agent does not notice its own growth |
| Sub-agents get only narrow tools | 4. Permissions per agent type (read-only search agents) | A search agent cannot edit files |

These hooks warn and do not block. Context cost is recoverable, and a
blocked read can stop legitimate work.

## Anti-patterns

- Adding one more line to the always-loaded file for each lesson. In a year it
  costs thousands of tokens per call and is skimmed.
- Putting an every-task rule in a skill. It is not loaded when it matters.
- "Have a look at the permissions code." No goal, no acceptance, no format:
  the agent returns a file dump.
- Retrying a failed prompt on a stronger model without the error. It makes the
  same mistake at a higher price.
- One session for a whole week of work. Each call drags the whole history.
- Delegating a two-second check. Briefing costs more than doing it.

## Rubric link

Raises **Context Engineering** and **Orchestration**. Evidence for a 3: an
always-loaded file under its measured budget that is mostly routing; briefs
with goal, acceptance and format; main-agent sessions whose reads are mostly
delegated; one handoff file that a fresh session picked up without rework.

## Checklist

- [ ] Each new rule has one home, chosen by "every task or some situations"
- [ ] The always-loaded file is within budget and mostly routing lines
- [ ] Bulk reading went to sub-agents that returned file:line, not file dumps
- [ ] Every brief has goal and why, acceptance, and report format
- [ ] Negative findings from sub-agents were spot-checked
- [ ] Long sessions were handed off with a handoff file

---
name: learning-loop
description: Turn corrections of a coding agent into tracked, tested improvements instead of more rules - log each one as a structured backlog item, make repeats into mechanisms, roll new gates out in shadow mode, and retire rules that never fire. Use when a human corrects the agent, when the same mistake comes back, when adding or changing a rule, hook or skill, or when the instructions file keeps growing and nobody knows which rules still matter.
---

# Learning loop

When a human corrects an agent, the usual fix is one more sentence in the
rules file. The rules grow, the same mistakes come back, and nobody can say
which rules still help. **Fix the task first, log the correction as data, turn
repeats into mechanisms, and remove rules that prevent nothing.** Measure the
correction rate, not the number of rules.

## Method

### 1. Fix the task first

Finish the current task correctly before changing any rule. A rule change made
in the middle of a task is made in a hurry and is rarely tested.

Change a rule in the same turn only for:

- A safety problem: data could leak, production could be written, or a gate
  lets a dangerous action through.
- A one-line bug in a hook, with a test that shows the fix.
- A repeat (step 3).

Everything else goes to the backlog. Done means the task is right and the
correction is recorded.

### 2. Log the correction as a structured item

Write each item through a script, not by hand, so ids are unique and fields
are valid. [scripts/backlog.py](scripts/backlog.py) does this with the standard
library only (paths are relative to this skill's folder):

```bash
python3 scripts/backlog.py search unverified-claim   # check for a repeat first
python3 scripts/backlog.py add --source "..." --problem "..." \
  --category unverified-claim --severity high --candidate "..."
python3 scripts/backlog.py update C-042 --status mechanized --mechanism "stop hook"
python3 scripts/backlog.py list --stale 30            # step 6 review
```

Each item has:

| Field | Example |
|---|---|
| id | C-042 |
| source | "Reviewer: the fix was reported tested, but no test ran after the last edit" |
| problem | Claimed tests passed from a run made before the final edit |
| category | unverified-claim |
| severity | high |
| recurrence | first, or the id of the earlier item |
| root cause | No check compares the last test run with the current tree |
| candidate | Stop gate that fingerprints the tree at each test run |

Before logging, search the backlog for the same category. If it is there, this
is a repeat; the script links it and says so.

Detect corrections mechanically where you can: a hook that flags messages like
"that's wrong" or "you forgot" and blocks once if the agent finishes without
logging or dismissing it. Store the dismissals too, so the detector's false
positive rate can be measured. [scripts/correction_hook.py](scripts/correction_hook.py)
does this; wiring for Claude Code is in
[references/claude-code.md](references/claude-code.md).

### 3. Make a repeat into a mechanism

A repeat proves that text did not work. Do not add another sentence.

| The repeat is | Make it |
|---|---|
| A fixed shape (a string, a command form, a file location, a length) | A hook, lint or test that checks it |
| A judgment (should this be verified, how big is the scope) | A question in the skill step or review checklist read at the moment of acting |
| An action that must never happen | A permission deny rule or a gateway |

Link the backlog item to the mechanism that now enforces it. If the mechanism
is a gate that blocks, it goes through step 4.

### 4. Roll out new gates in stages

Each item moves through a lifecycle:

```
observed -> candidate -> shadow -> active -> retained | revised | rolled back | retired
```

- **Candidate.** Write a case that fails today and should pass after the
  change: a past session, a sample command, a diff.
- **Shadow.** The gate logs what it would block but blocks nothing. Replay it
  against recent sessions. Every would-be block on normal work is a false
  positive to fix first.
- **Active.** It blocks. Record the date and who approved it.
- **Retained.** Only with outcome data: the mistake stopped, or became rare.
  Without data, it stays active and unproven.

Low-risk changes (a hint, a doc line, a revert in one line) may skip shadow.
A gate that blocks work or guards a dangerous action skips nothing.

### 5. Retire what does not fire

Every hook, rule and skill logs when it blocks, warns or loads. Every 30 days:
[scripts/retire.py](scripts/retire.py) logs skill loads from a post-tool hook,
counts hits per hook and skill, and reminds at session start when the review
is due:

```bash
python3 scripts/retire.py report --days 60 --skills-dir skills   # zero-hit list
python3 scripts/retire.py reviewed                               # after deciding each one
```

Then:

- List those with zero hits in 60 days. Leave out the ones younger than that.
- For each, decide: remove it, downgrade it (a blocking hook becomes a hint,
  a note moves into a skill), or keep it with a written reason.
- A blocking hook that writes no log cannot be judged. Add logging first.
- Keep safety limits even at zero hits; list them apart.

When the total of rules, notes or hooks reaches a set cap, add one only after
removing or merging one. Lower the cap after a cleanup; never raise it.

### 6. Measure the right thing

| Measure | Why |
|---|---|
| Corrections per session, over time | The outcome the loop exists for |
| Repeats per category | Shows which text rules are not working |
| Gate false positives in replay | Shows the cost of a gate |
| Rule count | Track it only as a cost; more is not better |

Review the backlog on a schedule. List items with no movement in 30 days and
let the owner decide whether to close them.

## Enforcement

| Rule | Layer | Why there |
|---|---|---|
| Corrections get logged | 3. Stop hook that blocks once when a correction was detected and nothing was logged or dismissed | Agents skip text reminders under task pressure |
| Backlog is valid | 3. Hook or script that validates the file; writes only through the script | Hand edits produced duplicate and missing ids |
| Repeats become mechanisms | 2. Skill, plus the script reporting "repeat of C-017" | The script detects the repeat; the fix needs judgment |
| New gates replayed before blocking | 2. Skill, plus a replay command each gate supports | A gate that blocks normal work stops every session |
| Retirement review | 3. Session-start hook (`retire.py remind`) that reminds every 30 days | Nobody remembers a monthly task |
| Changing permission rules or hook wiring | 4. Done by a human | The agent cannot widen its own permissions |

## Anti-patterns

- Adding a sentence for a mistake that a sentence already covers. The repeat
  is the evidence that text does not work.
- Rewriting rules in the middle of the task that exposed the problem.
- Turning a new blocking gate on without a replay. It blocks normal work, and
  people learn to bypass it.
- Calling a rule "effective" because it exists. Show the drop in corrections.
- Keeping every rule forever. Rules that never fire still cost context on
  every call.
- Logging by hand-editing the backlog file. Ids collide, fields go missing.

## Rubric link

Raises **Self-Improving** and **Observability**. Evidence for a 3: a backlog
with categories and recurrence links; at least one repeat turned into a hook
with a test; a gate that ran in shadow and was replayed before blocking; one
rule retired or rolled back on data; the correction rate tracked over time.

## Checklist

- [ ] The task was done right before any rule changed
- [ ] The correction was logged with category, severity, root cause and candidate
- [ ] The backlog was searched for the same category first
- [ ] A repeat became a hook, check, skill change or deny rule, not a sentence
- [ ] A new blocking gate has a failing case and a replay, and ran in shadow
- [ ] Rules with zero hits in 60 days were reviewed

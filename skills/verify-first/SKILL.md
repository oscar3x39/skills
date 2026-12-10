---
name: verify-first
description: Verify before you answer, and say what is missing instead of guessing. Use when asked for an exact command, query or code that names tables, fields, services, keys or flags, above all one to paste into production; when asked to confirm a conclusion, a number or a cause before it goes into a report, ticket or PR; before claiming how a system behaves, that something does not exist, or that a past conclusion still holds; or before calling a bug fixed.
---

# Verify first

Every answer, command and conclusion is checked against a primary source
before it is given. If you cannot check it, stop and say what you need. A
guess that is written like a fact is the most expensive mistake an agent
makes: people paste answers to customers, vendors and managers, and the
wrong claim travels further than the correction.

## Method

### 1. Find what needs checking

Check these before you write the answer, not after:

- **Commands, queries and code that name things.** Before writing SQL, a
  shell command or a call, read the schema, migration or source to confirm
  every table, column, function, flag and path exists and is spelled that way.
- **System behaviour.** "The job runs nightly", "the flag is on", "the default
  is 30" — read the scheduler, config or code that decides it.
- **Conclusions across systems.** When two services, repos or teams are
  involved, check both sides. A producer change says nothing about its consumer
  until you read the consumer.
- **Past conclusions.** Notes, memory, old tickets and earlier messages describe
  what was true then. Confirm it still holds before you reuse it.
- **"It does not exist."** Before saying a command, tool, record or customer is
  missing, search every place it could live: built-ins, plugins, config,
  aliases, other naming. A negative claim needs a wider search than a positive one.
- **Anything another person will act on.** Each claim should point to a line of
  code, a document, or a command and its output.

### 2. If you cannot verify, say what is missing

Some things need access you do not have: production data, a config value, a
screenshot, the other team's code.

- Say it plainly: **"I can't confirm X yet. I need Y to answer."**
- Do not dress a guess as a conclusion with "should", "probably", "usually".
- Do not build further conclusions on top of an unverified one.
- When listing possible causes, mark each as *verified* or *candidate*.

### 3. Give every number a population

Before stating a count, rate or trend, say:

- **Population** — taken from the input side, including items that were
  filtered, skipped or rejected, not only the ones that were processed.
- **Time window** — the latest occurrence and a recent sample, not a long
  cumulative total presented as the current state.
- **Grouping** — split by the field that says where records came from, and read
  how the data was produced before comparing groups.

### 4. Stay consistent within the session

A conclusion checked against a primary source is the reference for the rest of
the session. Before restating the same fact, ask: does this match what I
verified earlier? If two conclusions disagree, stop and say so. Do not ship one
of them quietly.

### 5. Diagnose with a disproof for every hypothesis

When looking for a cause, write each hypothesis together with **the command or
query that would prove it wrong**. Run those first.

```
H1  the cache serves stale prices
    disprove: request with cache bypass header; same wrong price -> not the cache
H2  the import job skipped the update
    disprove: job log for 02:00 shows the row id -> it was not skipped
```

Three hypotheses that all "look plausible" turn into picking the first one and
following it. The disproof is what keeps the list honest.

A conclusion must name the command that was run, the line of its output that
supports it, and that it tested the symptom the user actually reported. If you
cannot point to that, write *unverified*, not a conclusion.

### 6. Prove a fix's test fails without the fix

A test, guard or lint added with a bug fix proves nothing until it has failed
without the fix.

1. Set aside the fix and keep the test: `git stash push -u -- <the fix's
   source files>`. Name only source files, never the test files. If the fix
   and the test share a file, remove the fix lines by hand.
2. Run the new test. It must fail, on the assertion you expect.
3. Put the fix back: `git stash pop`. Run again. It must pass.

Report both runs: "without the fix: 2 failed; with the fix: all passed". If you
did not do this, write "new test not checked against the unfixed code", not
"regression test added".

For new features there is no unfixed version: break one key condition on
purpose and confirm the test goes red.

**Green tests are not the user's path.** If the tests call an internal function
directly, say which entry point they did not go through. Example: tests call
`issueVoucher()` directly and pass, but the admin form sends the expiry date as
midnight today, so every voucher issued through the UI expires on arrival.

## Assumptions first vs verify first

They are different steps:

- **State assumptions** before *implementing* a non-trivial change, so the user
  can correct them early.
- **Verify** before *answering* or *giving a command*. An assumption is not an
  answer.

## Anti-patterns

- Writing a column or flag name from memory — it is usually almost right, which is worse than obviously wrong.
- "It should work" or "probably" as a conclusion — the reader cannot tell a guess from a fact.
- Reusing last month's conclusion without re-reading the code — the code moved on.
- Three plausible hypotheses and no disproof — you end up following the first one.
- "Regression test added" for a test that was never seen failing.

## Rubric link

Raises **Verification** and **Context Engineering**. Evidence for a 3: answers
cite file:line or command output; unverified items are labelled; bug fixes show
a failing run without the fix and a passing run with it.

## Checklist

- [ ] Every name in my command or code was read from the source, not recalled
- [ ] Every claim about behaviour points to code, config, docs or output
- [ ] Unverified items are labelled as such, with what I need to verify them
- [ ] Negative claims ("doesn't exist") were searched widely
- [ ] Numbers state population, window and grouping
- [ ] A new test was seen failing without the fix

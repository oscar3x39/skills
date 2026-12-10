---
name: work-status
description: Report where a work item stands, what it is blocked on and who has the ball, by walking fixed stages from request to confirmation and marking each with evidence. Use when asked "where is this ticket now", "is it live yet", "what are we waiting for", "did they answer", "can we close this", or before writing a status update on a ticket, pull request or release.
---

# Work status

A status answer is only useful if each part of it can be checked. "Nearly
done" and "should be deployed" hide the question that matters: which step is
missing, and who must take it. **Place the item on one fixed stage, show the
evidence for every stage before it, and name who holds the ball.** If a stage
cannot be checked, write "not checked", never "probably".

## Method

### 1. Collect every source in one read-only pass

Pull everything fresh, in parallel. Do not reuse what an earlier conversation
said.

| Source | What to read |
|---|---|
| The ticket | Status, scope, acceptance criteria, every comment to the last one |
| Linked items | Release, deployment or follow-up tickets; search for the ticket key elsewhere |
| Version control | Branches and commits that mention the item; whether it reached the main line |
| Pull requests | Base branch, review state, merged or not, commit count compared with local |
| Running systems | The version actually deployed in each environment |
| Release notes | Which release lists it, and any config changes it needs |
| Local notes | Decisions already made; do not ask them again |

If a source needs access you do not have, mark it "not checked" and say what
access would settle it.

### 2. Walk the stages in order

An item is in exactly one stage at a time. Use the same stage names every
time, in reports and in the ticket.

| # | Stage | Done when |
|---|---|---|
| 1 | Requested | The ticket exists and names the problem |
| 2 | Clarified | Scope, out of scope and acceptance criteria are written; open decisions answered |
| 3 | Designed | The approach is agreed where it is not obvious; risky choices recorded |
| 4 | Implemented | Code and tests are pushed; the change was run for real, not only unit tests |
| 5 | Reviewed | The pull request is approved |
| 6 | Merged | The change is on the branch the release is cut from |
| 7 | Released | A release or tag contains the commit, and the release notes list it |
| 8 | Deployed | The running version in the target environment contains the commit |
| 9 | Confirmed | The requester checked it in that environment and said so on the ticket |

Each stage gets one status: `not started`, `in progress`, `blocked` (waiting
on someone else or on missing input) or `done`. Each `done` needs a piece of
evidence: a link, commit, pull request, deploy record, command output or
comment.

- Items with nothing to deploy (an investigation, a document) skip 6 to 8.
  Write "not applicable" and why, rather than leaving them blank.
- "Deployed" is read from the running system, never inferred from a merged
  branch or a message saying "it is out".
- New commits after review or after testing reopen that stage.

### 3. Check the route to production

Name the route and check that it is complete.

| Route | Watch for |
|---|---|
| Normal release | The item waits for the release that contains it; check that release is planned and the item is in its notes |
| Urgent fix from the deployed version | The same fix must also reach the main line, or the next release overwrites it |

When asked "when will it be live", say when it will be ready and which
release it goes into. The date is set by whoever owns the schedule; do not
invent one.

### 4. Find who has the ball

The ball is with whoever must take the next action.

- Read the last comment and the last action on the pull request. Not your
  own to-do list.
- If the ticket and your notes disagree, the ticket and the repository win;
  update the notes.
- Record since when the ball has been there. Waiting a day is normal; waiting
  three weeks is a finding.

### 5. List questions and answers

Go through the description and every comment, and list each question,
request or hand-off as its own row. Split a comment that asks two things into
two rows.

| Asked by | Asked of | Question | Answered? | Complete? |
|---|---|---|---|---|
| Requester | Us | Does the fix also cover refunds? | Yes, in chat only | No: move the answer onto the ticket |

- An answer given only in chat does not count until it is on the ticket.
- A draft reply that was never posted does not count.
- Check the reverse too: every scope and acceptance line should have a
  matching statement from us.

### 6. Report

1. The stage line, for example: `Requested done, Clarified done, Implemented
   done, Reviewed in progress, Merged not started ...`
2. One sentence: "The item is in <stage> (<status>); the ball is with <who>,
   waiting on <what>."
3. The stage table with status, evidence and owner for every stage.
4. The questions and answers table, open rows only if it is long.
5. Three short lists, at most five lines each: **what to ask** (whom, what,
   where), **what we owe** (in order), **what blocks it** (who, since when).

Report gaps; do not fix them inside this skill. Writing the reply, merging or
deploying is separate work.

### 7. Close only when nothing is owed

Close the item only when every acceptance line has evidence and every promise
made in the comments ("I will confirm here once it is done") has been kept.
If one is still open, the next step is "waiting for <person> to report
<what> on this ticket".

## Anti-patterns

- Inferring "deployed" from a merged branch. Branches are intent; the running
  version is the fact.
- Reading the ball from your own to-do list instead of the last comment. The
  other side may have already answered, or already asked again.
- Treating a green unit test run as "tested". Running the real flow is a
  separate step.
- Shipping an urgent fix that never reaches the main line, so the next
  release silently removes it.
- Inventing new stage names in each update, so nobody can compare two
  updates.
- Closing a ticket while a promised follow-up is still unanswered.

## Rubric link

Raises **Observability** and **Human-in-the-loop**. Evidence for a 3: status
reports where every `done` stage links to evidence, "deployed" is backed by a
read of the running version, an open question was caught by the questions
table before the requester chased it, and urgent fixes are shown to have
reached the main line.

## Checklist

- [ ] All sources were read fresh in this session, or marked "not checked"
- [ ] The item sits on exactly one stage, with the fixed stage names
- [ ] Every `done` stage has a link, commit, record or output
- [ ] "Deployed" was read from the running system
- [ ] An urgent fix is shown to also be on the main line
- [ ] The ball holder comes from the last comment or pull request action
- [ ] Every question in the thread has a row and an answer status
- [ ] Closing waits for every promised follow-up

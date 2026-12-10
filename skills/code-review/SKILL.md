---
name: code-review
description: Review a change at the three points where review pays - the contract before code is written, your own diff before you hand it over, and someone else's pull request as the maintainer, including sets of pull requests across repos. Use when asked to review a PR, a diff or code pasted into the chat, or a spec; before pushing or opening your own PR; when a request or response adds, renames or removes fields; or when you must decide whether a cross-repo change can merge and in what order it deploys.
argument-hint: "[contract | self | pr] <target>"
---

# Code review

**A finding counts only if you can name the input, the moment and the damage,
and point to the line that causes it.** Review fails in two ways: it misses
the real defect because it read the diff in the author's frame, or it buries
the author in confident claims that turn out to be false. This skill fixes the
order (intent, your own design, the diff, a run, a refutation) so neither
happens. It has three stages; run the one that matches where the change is.

## Modes

| Mode | When | Output |
|---|---|---|
| `contract` | A spec or ticket changes a request, response or event before any code exists | Verdict: can this be built and integrated as written, plus must-fix, should-fix and open questions |
| `self` | You changed code and are about to push or hand it over | A list of problems to fix, or "review passed", from a reviewer that did not write the code |
| `pr` | You are the reviewer or maintainer of someone else's change | One decision (merge, merge after changes, do not merge), findings by severity, and the merge and deploy order |

## Method

### 1. Pin what you are reviewing

- Record the base and head commit ids. Read every line from the head id, not
  from a checkout that may move. A line number from a previous round is not
  evidence; reread it.
- Check what actually runs in production: language, framework and key library
  versions from the running system, not only from the dependency file. The
  same code can be fine, deprecated or fatal depending on the version.

Done when the review notes name base, head and runtime versions.

### 2. State the intent in three sentences before opening the diff

Read the ticket, then the PR description, then the tests. Write what the
change does for a user, in plain words. If you cannot, ask the author and stop.
Reviewing a change you do not understand produces only style comments.

### 3. Design it yourself first

Before reading the implementation, answer the design questions in
[references/maintainer-review.md](references/maintainer-review.md) (data owner,
where the rule lives, who waits, what a retry does, who repairs a failure,
what "done" means, whether one customer's need leaks into shared code). Then
read the diff and fill in the author's answers next to yours. Only the
differences are review material.

- For a set of PRs across repos, review direction first: responsibilities,
  synchronous boundaries, data ownership. If the direction is wrong, send one
  "align on direction" note and hold line comments; they would be rewritten.
- If the direction is fine, say so in one line and move on.

### 4. Compare against the rest of the repo

"Is this written correctly" is answered by the ten similar files already in the
repo, not by the diff. Before calling something odd, find the house pattern and
cite it. Flag a deviation from the pattern, not the pattern itself.

### 5. Walk the checklist for the stage

- `contract`: [references/contract-review.md](references/contract-review.md),
  in order; stop at the first item that fails (no point naming a field nobody
  needs).
- `self` and `pr`: the defect checklist in
  [references/maintainer-review.md](references/maintainer-review.md), plus the
  "did it actually fix it" questions. The first asks "will this break
  something"; the second asks "is the bug gone on every path".
- `self` and `pr`, when the diff takes outside input, touches auth, secrets
  or crypto, or adds a dependency: also run
  [references/security.md](references/security.md). It traces each input to
  its sink and asks who can reach it.

Name the safety premise first: the one fact the change depends on (for example
"old and new code give the same output for every input"). Mark how it is
proven: claimed, line cited, reasoned step by step, run as a test, reproduced
on a running system. Below "run as a test" it is unproven; say so.

### 6. Run it

A review without a run is an impression.

- Run the tests the change touches and record the real numbers. Compare with
  what the author reported.
- If something is red, run the same tests on the base commit. Do not charge the
  author for debt that was already there.
- Remove the fix and rerun the new tests. If they still pass, they test
  nothing; that is a finding.
- If the change touches an entry point or a call across services, run one
  end-to-end path; unit tests usually stub the wiring.
- If you cannot run it, write which step failed and which layer you verified.

### 7. Find, then refute, with fresh reviewers

The context that found the problems shares the author's or your own blind
spots. For `self` and for any `pr` above docs or config:

1. **Find.** Give a fresh reviewer only facts: intent, head and base ids,
   versions, the checklist, run output. Not your findings, not the author's
   reasoning. Ask for every suspect with location and trigger.
2. **Merge** its list with yours.
3. **Refute.** Give another fresh reviewer only location, claim and trigger per
   item. It returns one of: refuted (cite the guard), house pattern, pre-existing,
   not a defect, holds (cite the path), cannot tell (say what is missing).
4. Only "holds" is graded. Check one refutation yourself before trusting it.

For `self`, also follow "Self-review specifics" in
[references/maintainer-review.md](references/maintainer-review.md): acceptance
lines for list-type tickets, independent tests, and when to stop patching.

### 8. Grade by impact, not by taste

Ask three questions per finding:

| Question | Answers |
|---|---|
| Does real traffic trigger it? | Normal traffic / only on retry, concurrency or timeout / not today |
| Does rolling back the code undo it? | Yes / no (data written, money moved, message sent, irreversible migration) |
| Does it reach other services? | No / yes (route, event payload, shared table, external caller) |

- Normal traffic triggers it: **blocking**.
- Only under conditions: blocking if it cannot be rolled back or spreads;
  otherwise **should fix**.
- Not today: should fix if it hides failures or leaves debt; otherwise
  **optional**, listed last and labelled optional.
- An input that used to succeed is now rejected (broken compatibility): at
  least should fix, with a way forward.
- More than five blocking items: stop listing and ask to align on direction.

### 9. Write it so the author can act

- One decision line first, then findings grouped by layer: direction, then
  code. Do not mix a wrong service boundary into a list of error-message nits.
- Each finding: location at head, trigger, damage, severity. Give direction,
  not a rewrite; the author should see two or three ways to fix it.
- Uncertain claims are questions: "When both calls time out, which path runs?
  I could not find it." A wrong question costs less than a wrong assertion.
- For cross-repo changes, state merge order, deploy order, what happens when
  only one side is deployed, and what rolling back one side does.

## Anti-patterns

- Opening the diff before you can state the intent. You end up checking the
  author's design for typos instead of asking whether it is the right design.
- "This is missing a timeout" without listing every caller. A suggestion gets
  applied; one aimed at the wrong paths costs more to retract than to check.
- Trusting green tests. Tests that still pass with the fix removed prove nothing.
- Re-checking last round's findings on a second pass without redoing the design
  questions. Line numbers become correct; the judgment does not.
- Reviewing your own change in the same context that wrote it. The same
  assumptions that wrote the bug approve it.
- Padding the review with style comments. "No blocking comments" is a valid
  review.

## Rubric link

Raises **Verification** and **Governance**, and personal **Failure Diagnosis**.
Evidence for a 3: reviews that record head ids and run output, a fresh-context
review before every push, at least one finding that a run caught and the diff
did not, and refuted findings that were dropped rather than sent.

## Checklist

- [ ] Base and head ids pinned; runtime versions taken from the running system
- [ ] Intent written in three sentences before the diff was read
- [ ] Own design answers written before the author's were compared
- [ ] Tests run; new tests fail with the fix removed
- [ ] Every sent finding has location, trigger and damage, and survived refutation
- [ ] Security pass run, or "not triggered" written, for diffs that take input or touch auth
- [ ] Contract changes add only; consumers of changed contracts are listed
- [ ] Cross-repo changes state merge order, deploy order and one-sided rollback

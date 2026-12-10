---
name: career-compass
description: Career planning loop - take a public-domain Big Five test (IPIP-50), set a target (next job or internal promotion), find the gaps between today's behaviour and the target, plan adjustments and check in on them. Use when someone asks about their personality profile, career direction, preparing for a promotion or a new role, or wants regular reminders on what to work on.
argument-hint: "[assess|target|gap|check-in]"
---

# Career compass

Career advice fails when it is generic ("be more visible") or when it treats a
personality score as a verdict. **Traits explain why a gap is hard; behaviours
close it; evidence shows it closed.** The loop runs: know your tendencies, name
a concrete target, pick at most three gaps, practise specific behaviours, and
check them on a schedule.

Keep the person's data out of shared repos. Results, targets and check-ins live
in one private file the person chooses (for example `career/profile.md` in
their own notes). Ask where it is before the first write.

## Method

### 1. Assess tendencies (`assess`)

Run the IPIP 50-item Big Five markers, which are in the public domain, with
[scripts/big_five.py](scripts/big_five.py):

```bash
python3 scripts/big_five.py questions          # show the 50 items and the 1-5 scale
python3 scripts/big_five.py score answers.json # {"1": 4, "2": 2, ... "50": 5}
```

Paths are relative to this skill's folder. Ask the person to answer as they
generally are now, not as they wish to be. Never score by hand.

Report each trait's raw score (10–50) and mean (1–5). There are no population
norms here: say "above the scale midpoint", never a percentile or "top 20%".
Read [references/traits-at-work.md](references/traits-at-work.md) to explain what
each end makes easier and harder. Offer a peer rating with the same items as a
second view. Retake every 6–12 months, not more often.

### 2. Set a target (`target`)

Ask which path: **next job** (a job description, a company, a role) or
**internal promotion** (the company's leveling document, the next level).
Build 5–8 observable behaviours with what "meets the bar" looks like, each
quoting its source, using [references/role-targets.md](references/role-targets.md).
If no source exists, use the generic ladder and mark each line as a guess.

### 3. Find the gaps (`gap`)

For each target behaviour, ask for recent **evidence**: a doc, a review, a
decision, feedback. Rate it *meets*, *partly*, *not yet*, or *no evidence*.
Then use the trait profile to say why a gap is easy or hard to close.

Pick **at most three** gaps: the ones that matter most for the target and that
the person can practise in the next quarter. Write each as
situation → behaviour → evidence, for example "In each design review I state
one recommendation in the first 5 minutes → review notes".

### 4. Check in (`check-in`)

On the agreed rhythm (weekly or every two weeks), ask for each of the three
behaviours: did the situation come up, what was done, what evidence exists.
Record it in the private file with the date. After four check-ins with no
progress, change the behaviour, not the target. When a gap reaches *meets* with
evidence, replace it with the next one.

If the agent can schedule tasks, offer a recurring reminder. If not, end each
session with the date of the next check-in.

### 5. Re-tune when the target changes

A new job, a new manager or a new leveling document resets step 2. Keep the
old target and check-ins; they are the record of what was learned.

## Limits

- Self-report shows self-image. Peer views and actual evidence outrank it.
- This is not a clinical, hiring or screening tool. Do not use it to judge,
  rank or select other people, and rate others only with their consent.
- A trait is not a weakness. Say "harder for you", never "your weakness is
  low Agreeableness".

## Anti-patterns

- Turning scores into labels ("you are an introvert, avoid leadership") — traits
  shape effort, not ceilings.
- Inventing percentiles from raw scores — there are no norms here.
- Targets copied from a generic ladder when the company has its own document.
- Ten gaps at once — nothing gets practised.
- Check-ins that ask "how is it going" instead of "what evidence exists".
- Storing personal results in a shared or public repository.

## Rubric link

Raises the personal dimensions of the rubric in
[agentic-rubric-audit](../agentic-rubric-audit/SKILL.md), mainly **Problem
Framing** and **Outcome Effectiveness**, by turning a vague goal into
measurable behaviours. Evidence for a 3: a sourced target, gaps tied to
evidence, and dated check-ins that show a behaviour changing.

## Checklist

- [ ] Scores came from [scripts/big_five.py](scripts/big_five.py), reported as raw and mean, no percentiles
- [ ] The target has 5–8 behaviours, each with a source or marked as a guess
- [ ] At most three gaps, each written as situation → behaviour → evidence
- [ ] The next check-in date is set
- [ ] All personal data went to the person's private file, not a shared repo

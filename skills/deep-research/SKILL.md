---
name: deep-research
description: Research a question across many sources and write a cited report, where every claim carries its source and a confidence label, conflicts are shown rather than averaged, and indirect evidence is never stated as fact. Use when asked to research, compare options, survey a market or field, evaluate a company, tool or vendor, review what is known about a topic, or "find out everything about X" before a decision.
argument-hint: "<question>"
---

# Deep research

A research report fails quietly: a guess from indirect evidence reads like a
finding, a signal that contradicts the conclusion is left out, or one blog post
gets repeated by three others and counts as three sources. **Every claim in the
report carries its source and a label for how strongly it is known, and the
evidence against the conclusion is in the report, not left out of it.** The
reader should be able to check any sentence and see where the answer is weak.

## Method

### 1. Pin the question and the decision

Write the question, the decision it feeds, and what would change that
decision. "Is this company good to join?" becomes "Does this team build its
own product, and would I work on it? Deciding whether to apply; a contract or
outsourcing team would change the answer." Ask the person when the decision is
unclear: it decides what is worth looking up.

### 2. Split it into sub-questions

List three to eight sub-questions, each answerable on its own. For each, write
what kind of source could answer it directly. A sub-question with no possible
direct source is marked now, so it is not answered later from guesswork.

### 3. Gather, in parallel where you can

Give each sub-question to a separate research worker when the agent supports
them (see [context-architecture](../context-architecture/SKILL.md) for the
brief). Otherwise take them in turn. Each worker returns, per finding: the
claim, a word-for-word quote, the final URL, the date of the source, and the
source type from the table below. Ask before using a paid source or an action
that contacts someone.

| Rank | Source | Proves |
|---|---|---|
| A | Primary: the organization's own statement, official data, filings, the product itself, a run you did | What they say or what happens |
| B | Independent first-hand: reviews by people who were there, measured benchmarks with method | Experience at one time and place |
| C | Secondary: news, analyst summaries, aggregators | That someone reported it |
| D | Indirect: ownership, funding, size, address, job titles | Context only; never what the work is |

### 4. Check that sources are independent

Two sources that copy the same press release or each other are one source.
Trace repeated claims back to where they started before counting them.

### 5. Separate direct from indirect evidence

Direct evidence answers the sub-question itself. Indirect evidence makes an
answer more or less likely. Write indirect evidence as a hypothesis to check,
in hedged words, never as a finding. Example: "Owned by a large foreign group"
does not show that the local team builds that group's product.

### 6. Show conflicts and contrary signals

When sources disagree, put both in the report with their dates and ranks, and
say which you weigh more and why. Look on purpose for one signal against the
emerging conclusion (a registered business type that does not match, a recent
layoff, a deprecated product) and report it, whichever way it points.

### 7. Try to break the conclusion

List two ways the main conclusion could be wrong and search for each. For a
"none found" claim, run the same search on something known to exist; if the
method does not find the control, the absence means nothing.

### 8. Label and write the report

| Label | Meaning |
|---|---|
| Confirmed | Two or more independent sources, at least one rank A or B, agree |
| Single source | One quoted source |
| Inferred | Reasoned from indirect evidence; written as a hypothesis |
| Conflicting | Sources disagree; both shown |
| Not found | Searched in named places with a method that found a control |

Write the report from [references/report-template.md](references/report-template.md):
the answer first, then the findings table, the conflicts, and the open
questions. Turn each open question into something the person can check
directly (a question to ask in an interview, a test to run, a person to ask).
Do not fill the gap with your own guess.

### 9. Re-check before it travels

Before the report goes into a decision, a ticket or a message, open the
sources behind the main conclusion again and confirm the quotes still stand.

## Anti-patterns

- Concluding what a team does from who owns or funds it. Ownership is rank D;
  it cannot tell an in-house product team from an outsourcing unit.
- Leaving out a signal because it weakens the conclusion. The reader needs it
  most.
- Counting three articles that repeat one press release as three sources.
- A long narrative with sources listed at the end, so no sentence can be
  traced to its source.
- Filling an unanswerable sub-question with a plausible guess instead of
  turning it into a question the person can ask.
- Averaging two conflicting numbers into one.

## Rubric link

Raises **Verification** and **Context Engineering**. Evidence for a 3: research
reports where every claim has a quote, URL, date and label; indirect evidence
written as hypotheses; at least one contrary signal reported; and open
questions handed back as checks the person can run.

## Checklist

- [ ] Question, decision and what would change it are written down
- [ ] Sub-questions listed, each with the kind of source that could answer it
- [ ] Each claim has a quote, final URL, date and source rank
- [ ] Repeated claims traced to their origin; copies counted once
- [ ] Indirect evidence written as hypotheses, not findings
- [ ] Conflicts and at least one contrary signal are in the report
- [ ] Each claim labeled; "not found" backed by a control search
- [ ] Open questions turned into checks the person can run

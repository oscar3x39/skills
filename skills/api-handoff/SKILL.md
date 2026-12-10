---
name: api-handoff
description: Write the document a frontend or API consumer needs to integrate a backend change - an API spec or an integration to-do list - built from what the deployed backend actually serves minus what the consumer already uses. Use when the backend changed an API, added fields, error codes or permissions, and someone else must wire it up; or when asked "what does the frontend still need to do".
---

# API handoff

Integration docs fail in three ways: they describe the backend's git branch
instead of what is deployed, they list changes without checking what the
consumer already handles, and they bury the three things to do under pages of
prose. **The to-do list is what the backend actually serves minus what the
consumer already uses; check both sides, and put the answer on the first
screen.**

## Method

### 1. Pick the document type

| Type | Use when | Template |
|---|---|---|
| A. API spec | New endpoints, contract changes, docs for a partner or vendor | [references/templates.md](references/templates.md#a-api-spec) |
| B. Integration to-do list | "The backend is done; what does the frontend still have to wire up?" | [references/templates.md](references/templates.md#b-integration-to-do-list) |

Not sure: use A. Both can live in one file, A first. Skip the doc entirely for
internal refactors that do not change anything a consumer sees.

### 2. Find what the backend serves — the deployed version

- Identify the version actually running in each environment (deploy record,
  image tag, release directory), not the latest commit in a checkout. A
  server's git directory can be ahead of the release it runs.
- Call the API, do not only read the code. A `401` means the endpoint exists
  behind auth; a `404` means it does not. Call a path that certainly does not
  exist as a control.
- Every example in the doc must match code or a real response. Never invent
  a field or an error code.

### 3. Find what the consumer already uses — on its latest branch

- Fetch first, then find which remote branch is ahead (main or a development
  branch); check that one, not the local checkout. Record the branch and
  commit you checked in the doc header.
- The consumer's type definitions show which fields it knows about.
- Look for **hard-coded parallel tables**: constants, config files or
  translation keys that duplicate what an API already provides (limits, model
  lists, error messages). Grepping for the field name will not find them, and
  they are the most common missed integration.
- Check error handling: does the consumer read the error code and message, or
  only the HTTP status?

### 4. Write it skim-first

- First screen: a **TL;DR table** of the N things to do, each with priority and
  a one-line acceptance check.
- One section per item: what to do, the rule behind it, a real example
  (request and response JSON), how to verify, and boundaries (what must not
  break).
- Imperative voice: "Add X to Y". Not "currently the frontend does not...".
- List every enum, range and error code in the doc. A link to generated API
  docs is a supplement, never a substitute.
- End with the deploy order (which side ships first, what is backward
  compatible meanwhile) and the environments or permissions needed.

### 5. Keep it a living document

- One doc per consumer, edited in place, not a new file each time.
- Before every update, re-check each open item against the consumer's latest
  branch; teams fix things without telling you.
- Done items stay in the summary table marked done; their detail is removed.
  Partly done items say "done: … / still missing: …".

## Anti-patterns

- Writing from the backend diff alone — the consumer may have done half of it
  already, or never done an older part.
- Describing the git branch instead of the deployed release.
- Quoting the consumer's code to show they did it wrong — write what it should
  be, not an audit of them.
- Explaining why the backend was designed this way — that belongs in the PR.
- Internal ticket numbers, branch names or private file paths the reader
  cannot open.
- "See the API docs" in place of the enum list or the error table.

## Rubric link

Raises **Context Engineering** (the consumer gets correct, sufficient, current
information) and **Verification** (every example matches the deployed API).
Evidence for a 3: each item was checked against the deployed backend and the
consumer's latest branch, with both recorded in the header, and the consumer
integrated without opening backend code.

## Checklist

- [ ] The header names the backend version and consumer branch/commit checked
- [ ] Every example is a real request and response, not a type description
- [ ] Every enum, range and error code is listed in the doc
- [ ] The first screen is a TL;DR table with acceptance checks
- [ ] Hard-coded parallel tables in the consumer were searched for
- [ ] No ticket numbers, branch names or internal paths
- [ ] Deploy order and backward compatibility are stated

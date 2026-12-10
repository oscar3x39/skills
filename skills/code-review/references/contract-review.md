# Contract review (before code)

Review the contract, not an implementation. The usual problem with a spec is
not that it is wrong but that it is incomplete: a field on the wrong level, a
name that does not match the repo, no answer for an empty result, a second
caller nobody noticed. Review one endpoint or event at a time. Stop at the
first item that fails; later items depend on it.

## The items, in order

1. **Need.** Who uses this field, on which screen or job? No consumer, no field.
2. **Existing capability.** Can an existing field or endpoint already give it?
3. **Naming.** Dump the names already used in the repo for the same concept and
   reuse the most common one. A near match matters more than an exact miss:
   `image_size` is unused, but `resolution` is used three times for the same idea.
4. **Shape and placement.** Does the field fit the existing envelope and level?
   Pagination, errors and ids follow the repo's existing shape.
5. **Reach.** How many entry points call this method? List every caller, in
   every repo, with the search you ran.
6. **Compatibility.** Responses and events only add. Never rename, retype,
   move or remove. An old consumer must survive the new payload; a new consumer
   must survive the old one.
7. **Validation and error codes.** Which inputs are rejected, with which code?
   Does anything that used to succeed now fail?
8. **Empty and edge.** Empty list, null, missing, zero, maximum, time zone and
   date boundaries. Write the expected response for each.
9. **Pagination** (lists). Stable order, total count, last page, page beyond end.
10. **Performance and cache.** Query cost at the largest tenant's volume; who
    invalidates the cache.
11. **Data exposure and trust.** Internal ids, database column names, third-party
    raw field names, personal data. Never trust a client-supplied owner id.
12. **Feasibility.** For each field, the data source as a file and line. Mark
    found, uncertain, or not available.

## Naming rules

- Do not copy a provider's field names into your own API. Translate at the
  boundary; their wire format stays theirs.
- Do not repeat the resource in the field (`/images` with `image_count`).
- Drop invented prefixes (`source_`, `input_`, `reference_`) unless removing
  them creates ambiguity.
- One name per concept across the product. Plural follows the singular already
  in use.

## Renaming after release

- Search consumers first. None: rename in one change with an old-to-new table.
- Consumers exist: add the new name beside the old, notify, agree a removal
  date. Requests may accept either name; responses only add.
- When renaming in code, do not rename strings sent to an external API or
  imported from a library. Grep old and new names after the change, and add one
  test that asserts the outgoing payload uses the external name.

## Ask a human vs decide yourself

| Ask | Decide and state |
|---|---|
| The spec reads two ways (and/or, inclusive bounds, which side is compared) | Field names and internal structure that are yours to own |
| Nobody owns the requirement | Limits that follow from a technical constraint ("because X, it is Y") |
| Two tickets describe the same thing differently | Anything you already verified as feasible |
| How wide to open an enum or field on an API without versioning | Implementation details that do not change the contract |
| Data exists but its meaning is unclear (null, which of several rows) | |

For each question, write the problem, why it changes the design, and what each
answer would lead to. A question without its consequences gets no useful answer.

## Output

```
Verdict: <can be integrated and built as written / not yet, missing X>
Must fix: <item> - <why> - <evidence file:line>
Should fix: <item> - <cost> - <alternative>
Feasibility: <field> -> <source file:line> -> found | uncertain | missing
Open questions (requester answers): <question> - <design impact> - <outcomes>
To verify (our side): <item> - <how far it is checked> - <who checks how>
```

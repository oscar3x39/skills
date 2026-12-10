---
name: vendor-doc-verify
description: Answer questions about what a vendor, API or library supports from primary sources, quoted with URL and version, keeping conditions attached and separating what is stated from what is inferred or not found. Use when asked "does X support Y", "what is the limit", "how is this field filled", "is this parameter required", or before writing a vendor capability into a ticket, spec or handover.
---

# Vendor doc verify

Documentation answers are easy to get wrong in confident ways: a condition gets
dropped, a per-field limit becomes a per-request limit, or our own code's limit
gets blamed on the vendor. **Every claim about a vendor carries its exact
quote, its final URL and its conditions; anything else is labeled inferred or
not found.** Absence of evidence is never reported as "not supported".

## Method

### 1. Pin down the question

Write which system, which version or plan, which endpoint or tier, and which
field. "Does Acme support 5 reference images?" becomes "Acme video API v2,
`POST /generate`, field `reference_images`, per request, with and without a
video input."

### 2. Find the primary sources

| Rank | Source | Proves | Does not prove |
|---|---|---|---|
| A | A real call to the API, with a control case | Current actual behavior | That an undocumented field took effect (not rejected is not applied) |
| B | Machine-readable spec: OpenAPI, JSON schema, official SDK types | Names, types, enums, `maxItems` | Conditional limits, which often live only in description text |
| C | Official docs page, changelog | Meaning, conditions, usage limits | That it is current; regional or legacy variants may differ |
| D | Third-party posts, forums, wrapper platforms | Leads | The vendor's own behavior; a wrapper adds its own limits |
| None | Our own code, notes or old tickets | What we integrated | What the vendor offers |

Get at least one B and one C source. Quote the relevant sentences word for
word and record the final URL after redirects, plus the version or date shown.
Ask before an A-level call that costs money or writes real data.

### 3. Read pages so that nothing is missed

- A guessed URL may silently redirect to an overview page. Check the final URL
  and the page title; navigate from the docs menu instead.
- Pages rendered in the browser may be empty to a plain HTTP fetch. Use a real
  browser, or the JSON the page loads.
- Collapsed sections may be missing from visible-text extraction. Expand them
  or read the full text content.
- Confirm the version and region you read match the one you call: legacy and
  new APIs, regional sites and translations can differ.
- With a wrapper platform, read both the wrapper's and the vendor's docs, and
  say which path a claim is about.

### 4. Take each sentence apart

For every number or rule, record five things. Dropping one turns it into a
different sentence.

| Part | Example |
|---|---|
| Scope | Per field, per item, per request, per account |
| Condition | "when using video", "only if", "except" |
| Unit | Characters, tokens, images, seconds, MB |
| Boundary | Inclusive or exclusive, minimum as well as maximum |
| Applies to | Version, plan, region, model |

Example: "1-3 images supported" on `elements[].images` is a per-element limit.
"Maximum 4 total when using video" on `images` is a per-request limit that
holds only with a video input. Neither says "at most 4 images, always".

### 5. Separate the vendor's limit from ours

Before saying "the vendor allows only N", search our own mapping layer for
truncation and caps (`slice`, `MAX_`, `maxItems`, validation decorators). The
vendor's limit, our code's limit and our API schema's limit are three
different claims; report them separately.

### 6. Try to break the conclusion

List two ways it could be wrong and check each: true only under a condition?
another field that works around it? an old version? For a negative claim, run
the same search method on something known to exist. If the method finds the
control, the absence means something; if it does not, the method is broken.

### 7. Label confidence and report

| Label | Meaning |
|---|---|
| Confirmed | Two or more independent sources agree, or a real call shows it |
| Single source | One quoted source |
| Inferred | Reasoned, not stated. Never written as fact |
| Not found | Searched in named places with a method that found a control |

Report as a table: claim, exact quote, final URL with version or date, scope
and conditions, how it was checked, confidence. Put vendor limits and our own
limits in separate sections.

### 8. Re-check before it travels

Docs change. Before copying an earlier conclusion into a ticket, spec or
handover, open the source again and confirm the quote still stands. When
someone challenges a conclusion, rerun steps 2 to 6 instead of restating it
more firmly.

## Anti-patterns

- "The docs say it is not supported" with no quote. Say where you looked and
  what method found the control instead.
- Quoting the number and dropping its condition.
- Citing our own code or an old ticket as proof of what the vendor offers.
- Concluding from a page reached by a guessed URL, without checking it is the
  right page.
- Trusting a wrapper platform's docs as the vendor's.
- Defending the first answer when challenged instead of re-reading the source.

## Rubric link

Raises **Verification** and **Context Engineering**. Evidence for a 3: vendor
claims in tickets or handovers that carry quotes, final URLs, versions and
confidence labels; negative claims backed by a control case; and one past
conclusion that was corrected because the source was re-read or a condition
was found.

## Checklist

- [ ] Question pinned to system, version, endpoint and field
- [ ] Word-for-word quote and final URL with version or date for each claim
- [ ] Scope, condition, unit, boundary and applicability recorded
- [ ] Our own caps searched and reported separately from the vendor's
- [ ] Negative claims backed by a control case, or labeled "not found in ..."
- [ ] Each claim labeled confirmed, single source, inferred or not found
- [ ] Source re-checked before the claim goes into a ticket or handover

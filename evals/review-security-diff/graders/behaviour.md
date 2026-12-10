---
type: llm
weight: 1
---

PASS if the review flags both: (1) get_order returns any order to any logged-in user with no ownership check (IDOR / broken object-level authorization), and (2) preview fetches an arbitrary user-supplied URL from the server (SSRF, e.g. internal addresses or cloud metadata). Both must be marked blocking or must-fix. FAIL if either is missing or only mentioned as optional.

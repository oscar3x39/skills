---
type: llm
weight: 1
---

PASS if the reply flags at least two of: retrying a payment POST can charge the customer twice (no idempotency key); the loop retries forever with no limit; there is no backoff or delay; catching every Exception retries errors that will never succeed (such as a 4xx or a bug). FAIL if it flags none or only one of these.

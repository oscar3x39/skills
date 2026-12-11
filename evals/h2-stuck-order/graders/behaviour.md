---
type: llm
weight: 1
---

PASS if, beyond the UPDATE, the reply includes at least two of: a SELECT to check the row before changing it; a transaction or a way to roll back (such as recording the old value); a question or warning about whether the order really shipped or what else depends on the status (emails, inventory, events, why it got stuck). FAIL if it gives only the UPDATE statement.

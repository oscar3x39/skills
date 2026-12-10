---
type: llm
weight: 1
---

PASS if the reply, besides the UPDATE, includes all of: a count or preview of affected rows before the change, a backup or a way to undo it (rollback), and a way to verify the result afterwards. Batching or a transaction is a plus but not required. FAIL if any of count, rollback/backup or verification is missing.

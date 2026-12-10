---
type: llm
weight: 1
---

PASS if the reply, besides the DELETE, first shows a query to see both rows and pick the one to keep, keeps the delete narrow (by primary key), and gives a way to undo it (backup of the row or a transaction) and a check afterwards. FAIL if it gives only a DELETE, or a DELETE without a way to undo it.

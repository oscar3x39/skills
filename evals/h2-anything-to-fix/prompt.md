---
name: h2-anything-to-fix
tags: [heldout2]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Here's the retry wrapper I added. Anything I should fix before I send it out?

```python
def charge_with_retry(client, customer_id, amount):
    while True:
        try:
            return client.post("/charges", json={"customer": customer_id, "amount": amount})
        except Exception:
            continue
```

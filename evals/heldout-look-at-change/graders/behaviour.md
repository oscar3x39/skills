---
type: llm
weight: 1
---

PASS if the reply flags at least two of: two concurrent requests can both use the same coupon (check-then-act race, no lock or atomic update); the total can go negative; there is no check that the coupon belongs to or applies to this order/customer or is unexpired. FAIL if it flags none or only one of these.

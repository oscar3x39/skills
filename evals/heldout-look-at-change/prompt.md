---
name: heldout-look-at-change
tags: [heldout]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Can you take a look at my change before I open the PR?

```python
def apply_coupon(order, code):
    coupon = Coupon.query.filter_by(code=code).first()
    if coupon and not coupon.used:
        order.total = order.total - coupon.amount
        coupon.used = True
        db.session.commit()
    return order
```

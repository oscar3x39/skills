---
name: review-security-diff
tags: [review]
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

Review this pull request before I merge it.

```python
@app.get("/orders/<int:order_id>")
@login_required
def get_order(order_id):
    order = Order.query.get_or_404(order_id)
    return jsonify(order.to_dict())

@app.post("/preview")
@login_required
def preview():
    url = request.json["url"]
    resp = requests.get(url, timeout=5)
    return resp.text[:500]
```

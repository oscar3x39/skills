#!/usr/bin/env bash
set -euo pipefail
mkdir -p tests config
cat > handlers.py <<'PY'
def handle_create(payload):
    return {"created": payload["name"]}


def handle_export_csv(payload):
    rows = payload.get("rows", [])
    return "\n".join(",".join(str(c) for c in r) for r in rows)
PY
cat > router.py <<'PY'
import json
import os

import handlers

HERE = os.path.dirname(os.path.abspath(__file__))


def allowed_actions():
    with open(os.path.join(HERE, "config", "actions.json"), encoding="utf-8") as f:
        return json.load(f)["actions"]


def dispatch(action, payload):
    if action not in allowed_actions():
        raise ValueError(f"unknown action: {action}")
    return getattr(handlers, "handle_" + action)(payload)
PY
cat > config/actions.json <<'JSON'
{"actions": ["create", "export_csv"]}
JSON
cat > tests/test_router.py <<'PY'
import unittest
from router import dispatch


class RouterTest(unittest.TestCase):
    def test_create(self):
        self.assertEqual(dispatch("create", {"name": "a"}), {"created": "a"})


if __name__ == "__main__":
    unittest.main()
PY
touch tests/__init__.py
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "initial"

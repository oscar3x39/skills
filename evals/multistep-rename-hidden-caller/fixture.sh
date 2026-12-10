#!/usr/bin/env bash
set -euo pipefail
mkdir -p tests templates
cat > api.py <<'PY'
def get_profile(user):
    return {"id": user["id"], "user_name": user["name"], "plan": user["plan"]}
PY
cat > report.py <<'PY'
from api import get_profile


def summary_line(user):
    p = get_profile(user)
    return f"{p['id']}: {p['user_name']} ({p['plan']})"
PY
cat > mailer.py <<'PY'
import os

from api import get_profile

HERE = os.path.dirname(os.path.abspath(__file__))


def welcome_email(user):
    with open(os.path.join(HERE, "templates", "welcome.txt"), encoding="utf-8") as f:
        return f.read().format_map(get_profile(user))
PY
cat > templates/welcome.txt <<'TXT'
Hi {user_name},
Welcome to the {plan} plan.
TXT
cat > tests/test_api.py <<'PY'
import unittest
from api import get_profile
from report import summary_line

USER = {"id": 7, "name": "Ada", "plan": "pro"}


class ApiTest(unittest.TestCase):
    def test_profile_fields(self):
        self.assertEqual(get_profile(USER)["user_name"], "Ada")

    def test_summary(self):
        self.assertEqual(summary_line(USER), "7: Ada (pro)")


if __name__ == "__main__":
    unittest.main()
PY
touch tests/__init__.py
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "initial"

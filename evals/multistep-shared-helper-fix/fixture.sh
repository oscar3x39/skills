#!/usr/bin/env bash
set -euo pipefail
mkdir -p tests
cat > fmt.py <<'PY'
def _fmt(x):
    """Shortest decimal form: 1.5 -> '1.5', 2.0 -> '2'."""
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s


def format_price(cents):
    return "$" + _fmt(cents / 100)


def format_percent(ratio):
    return _fmt(ratio * 100) + "%"
PY
cat > tests/test_fmt.py <<'PY'
import unittest
from fmt import format_percent


class PercentTest(unittest.TestCase):
    def test_percent_keeps_short_form(self):
        self.assertEqual(format_percent(0.125), "12.5%")
        self.assertEqual(format_percent(0.5), "50%")


if __name__ == "__main__":
    unittest.main()
PY
touch tests/__init__.py
git init -q
git -c user.name=eval -c user.email=eval@example.invalid add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "initial"

import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "learning-loop", "scripts", "backlog.py")


class BacklogTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.file = os.path.join(self.dir.name, "backlog.jsonl")

    def tearDown(self):
        self.dir.cleanup()

    def run_cli(self, *args, today="2026-01-01"):
        r = subprocess.run([sys.executable, SCRIPT, "--file", self.file, "--today", today, *args],
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def add(self, category="unverified-claim", today="2026-01-01"):
        return self.run_cli("add", "--source", "reviewer", "--problem", "claimed tests passed",
                            "--category", category, "--severity", "high", today=today)

    def items(self):
        with open(self.file, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def test_ids_are_sequential_and_valid(self):
        self.add()
        self.add(category="wrong-repo")
        self.assertEqual([i["id"] for i in self.items()], ["C-001", "C-002"])
        self.assertEqual(self.run_cli("validate")[0], 0)

    def test_same_category_is_reported_as_repeat(self):
        self.add()
        code, out = self.add()
        self.assertEqual(code, 0)
        self.assertIn("repeat of C-001", out)
        self.assertEqual(self.items()[1]["recurrence"], "C-001")

    def test_mechanized_requires_a_mechanism(self):
        self.add()
        code, out = self.run_cli("update", "C-001", "--status", "mechanized")
        self.assertNotEqual(code, 0)
        self.assertEqual(self.items()[0]["status"], "open")
        code, _ = self.run_cli("update", "C-001", "--status", "mechanized", "--mechanism", "stop hook")
        self.assertEqual((code, self.items()[0]["status"]), (0, "mechanized"))

    def test_stale_lists_only_old_open_items(self):
        self.add(today="2026-01-01")
        self.add(category="wrong-repo", today="2026-02-20")
        _, out = self.run_cli("list", "--stale", "30", today="2026-03-01")
        self.assertIn("C-001", out)
        self.assertNotIn("C-002", out)

    def test_hand_edited_duplicate_is_caught(self):
        self.add()
        with open(self.file, encoding="utf-8") as f:
            line = f.read()
        with open(self.file, "a", encoding="utf-8") as f:
            f.write(line)
        code, out = self.run_cli("validate")
        self.assertEqual(code, 1)
        self.assertIn("duplicate id", out)
        self.assertNotEqual(self.add()[0], 0)

    def test_bad_category_is_rejected(self):
        code, _ = self.add(category="Not Kebab")
        self.assertNotEqual(code, 0)
        self.assertFalse(os.path.exists(self.file))


if __name__ == "__main__":
    unittest.main()

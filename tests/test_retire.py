import datetime
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RETIRE = os.path.join(ROOT, "skills", "learning-loop", "scripts", "retire.py")
COST = os.path.join(ROOT, "scripts", "eval_cost.py")


def ago(days):
    return (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).isoformat()


class RetireTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.env = {k: v for k, v in os.environ.items() if k not in ("HOOK_LOG", "RETIRE_STATE")}
        self.log = os.path.join(self.dir, ".agent", "hook-log.jsonl")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *args, stdin=None):
        r = subprocess.run([sys.executable, RETIRE, *args], input=stdin, cwd=self.dir,
                           env=self.env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def write_log(self, entries):
        os.makedirs(os.path.dirname(self.log), exist_ok=True)
        with open(self.log, "w", encoding="utf-8") as f:
            for e in entries:
                f.write(json.dumps(e) + "\n")

    def make_skill(self, name):
        path = os.path.join(self.dir, "skills", name)
        os.makedirs(path)
        open(os.path.join(path, "SKILL.md"), "w").close()

    def test_skill_load_is_logged_and_other_tools_are_not(self):
        self.run_cli("skill", stdin=json.dumps({"tool_name": "Skill", "tool_input": {"skill": "skills:verify-first"}}))
        self.run_cli("skill", stdin=json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}}))
        self.run_cli("skill", stdin="not json")
        with open(self.log, encoding="utf-8") as f:
            entries = [json.loads(line) for line in f]
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["hook"], "skill-load")
        self.assertEqual(entries[0]["skill"], "verify-first")

    def test_report_lists_zero_hit_skills_and_hooks(self):
        self.make_skill("used")
        self.make_skill("never")
        self.write_log([
            {"hook": "old-gate", "at": ago(90)},
            {"hook": "busy-gate", "at": ago(5)},
            {"hook": "skill-load", "skill": "used", "at": ago(3)},
        ])
        code, out = self.run_cli("report", "--skills-dir", "skills")
        self.assertEqual(code, 0, out)
        zero = out.split("Zero hits")[1]
        self.assertIn("skill never", zero)
        self.assertIn("hook old-gate", zero)
        self.assertNotIn("busy-gate", zero)
        self.assertNotIn("skill used", zero)

    def test_report_refuses_a_young_log(self):
        self.write_log([{"hook": "gate", "at": ago(10)}])
        code, out = self.run_cli("report")
        self.assertEqual(code, 1)
        self.assertIn("too young", out)

    def test_report_without_a_log_says_so(self):
        code, out = self.run_cli("report")
        self.assertEqual(code, 1)
        self.assertIn("No hook log", out)

    def test_no_reminder_while_the_log_is_too_young(self):
        self.assertEqual(self.run_cli("remind"), (0, ""))
        self.write_log([{"hook": "skill-load", "skill": "a", "at": ago(10)}])
        self.assertEqual(self.run_cli("remind"), (0, ""))

    def test_remind_until_reviewed(self):
        self.write_log([{"hook": "skill-load", "skill": "a", "at": ago(61)}])
        code, out = self.run_cli("remind")
        self.assertEqual(code, 0)
        self.assertIn("never been done", out)
        self.assertIn("not a task", out)
        self.assertIn("Do not run it unless asked", out)
        self.run_cli("reviewed")
        code, out = self.run_cli("remind")
        self.assertEqual(out.strip(), "")

    def test_remind_when_review_is_old(self):
        self.write_log([{"hook": "skill-load", "skill": "a", "at": ago(90)}])
        with open(os.path.join(self.dir, ".agent", "retire-review.json"), "w") as f:
            json.dump({"reviewed_at": ago(31)}, f)
        code, out = self.run_cli("remind")
        self.assertIn("31 days ago", out)

class EvalCostTest(unittest.TestCase):
    def test_means_and_delta_per_case(self):
        result = {"cases": [{"name": "c1", "arms": {
            "with": [{"turns": 3, "costUsd": 0.06, "durationSeconds": 10},
                     {"turns": 5, "costUsd": 0.04, "durationSeconds": 20}],
            "without": [{"turns": 2, "costUsd": 0.03, "durationSeconds": 12}]}}]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(result, f)
        try:
            r = subprocess.run([sys.executable, COST, f.name], capture_output=True, text=True)
        finally:
            os.unlink(f.name)
        self.assertEqual(r.returncode, 0, r.stderr)
        row = r.stdout.splitlines()[1].split("\t")
        self.assertEqual(row[:4], ["c1", "4.0", "2.0", "+2.0"])
        self.assertEqual(row[4:7], ["0.050", "0.030", "+0.020"])
        self.assertEqual(row[7:10], ["15.0", "12.0", "+3.0"])


if __name__ == "__main__":
    unittest.main()

import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "agentic-rubric-audit", "scripts", "score.py")


def run(payload):
    r = subprocess.run([sys.executable, SCRIPT], input=json.dumps(payload),
                       capture_output=True, text=True)
    return r.returncode, (json.loads(r.stdout) if r.returncode == 0 else r.stderr)


class ScoreTest(unittest.TestCase):
    def test_unknown_is_neither_zero_nor_full(self):
        code, out = run({"system": {"a": 3, "b": 3, "c": "Unknown", "d": "N/A"}})
        s = out["system"]
        self.assertEqual((code, s["K"], s["U"], s["A"]), (0, 2, 1, 1))
        self.assertEqual(s["scored_average"], 3.0)
        self.assertEqual(s["coverage"], 0.67)
        self.assertEqual(s["range_if_unknown"], [2.0, 3.0])

    def test_no_scores_reports_no_average(self):
        _, out = run({"personal": {"a": "Unknown"}})
        self.assertIsNone(out["personal"]["scored_average"])
        self.assertEqual(out["personal"]["coverage"], 0.0)

    def test_all_na_has_no_coverage(self):
        _, out = run({"system": {"a": "N/A"}})
        self.assertIsNone(out["system"]["coverage"])
        self.assertIsNone(out["system"]["range_if_unknown"])

    def test_facets_are_not_merged(self):
        _, out = run({"system": {"a": 1}, "personal": {"b": 3}})
        self.assertEqual(out["system"]["scored_average"], 1.0)
        self.assertEqual(out["personal"]["scored_average"], 3.0)

    def test_rejects_invented_precision_and_out_of_range(self):
        for bad in (2.5, 4, -1, True, "high"):
            code, err = run({"system": {"a": bad}})
            self.assertEqual(code, 1, bad)
            self.assertIn("expected 0-3", err)


if __name__ == "__main__":
    unittest.main()

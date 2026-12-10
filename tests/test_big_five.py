import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "career-compass", "scripts", "big_five.py")


def run(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


def score(answers):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(answers, f)
    try:
        return run("score", f.name)
    finally:
        os.unlink(f.name)


class BigFiveTest(unittest.TestCase):
    def test_questions_lists_all_items_with_scale(self):
        out = run("questions").stdout
        self.assertIn("1. Am the life of the party.", out)
        self.assertIn("50. Am full of ideas.", out)
        self.assertIn("5. Very Accurate", out)

    def test_all_neutral_scores_midpoint(self):
        r = score({str(n): 3 for n in range(1, 51)})
        for trait in json.loads(r.stdout).values():
            self.assertEqual(trait, {"raw": 30, "mean": 3.0})

    def test_reverse_keying(self):
        # Extraversion: plus items 1,11,21,31,41; minus 6,16,26,36,46.
        answers = {str(n): 3 for n in range(1, 51)}
        for n in (1, 11, 21, 31, 41):
            answers[str(n)] = 5
        for n in (6, 16, 26, 36, 46):
            answers[str(n)] = 1
        out = json.loads(score(answers).stdout)
        self.assertEqual(out["Extraversion"], {"raw": 50, "mean": 5.0})
        self.assertEqual(out["Agreeableness"]["raw"], 30)

    def test_emotional_stability_is_mostly_minus_keyed(self):
        # Agreeing with every item: S has 2 plus and 8 minus items -> 2*5 + 8*1 = 18.
        out = json.loads(score({str(n): 5 for n in range(1, 51)}).stdout)
        self.assertEqual(out["Emotional Stability"]["raw"], 18)
        self.assertEqual(out["Intellect / Imagination"]["raw"], 38)

    def test_rejects_missing_and_out_of_range(self):
        r = score({str(n): 3 for n in range(1, 50)})
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing answers for items [50]", r.stderr)
        bad = {str(n): 3 for n in range(1, 51)}
        bad["7"] = 6
        self.assertIn("item 7", score(bad).stderr)

    def test_never_claims_percentile(self):
        out = score({str(n): 4 for n in range(1, 51)}).stdout.lower()
        self.assertNotIn("percentile", out)


if __name__ == "__main__":
    unittest.main()

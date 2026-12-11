import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINT = os.path.join(ROOT, "scripts", "lint_skills.py")
TEMPLATE = open(os.path.join(ROOT, "templates", "SKILL.md"), encoding="utf-8").read()


class LintTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def skill(self, name, text):
        d = os.path.join(self.root, "skills", name)
        os.makedirs(os.path.join(d, "references"), exist_ok=True)
        open(os.path.join(d, "references", "detail.md"), "w").write("x")
        open(os.path.join(d, "SKILL.md"), "w").write(text)

    def lint(self):
        r = subprocess.run([sys.executable, LINT, self.root], capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_template_passes(self):
        self.skill("practice-name", TEMPLATE)
        self.assertEqual(self.lint(), (0, ""))

    def test_name_mismatch(self):
        self.skill("other-name", TEMPLATE)
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("frontmatter name", out)

    def test_missing_section_and_order(self):
        self.skill("practice-name", TEMPLATE.replace("## Anti-patterns", "## Pitfalls"))
        self.assertIn("missing sections ['Anti-patterns']", self.lint()[1])
        swapped = TEMPLATE.replace("## Rubric link", "## TMP").replace("## Checklist", "## Rubric link").replace("## TMP", "## Checklist")
        self.skill("practice-name", swapped)
        self.assertIn("out of order", self.lint()[1])

    def test_unquoted_colon_in_frontmatter(self):
        self.skill("practice-name", TEMPLATE.replace("description: ", "description: Rules: ", 1))
        self.assertIn("unquoted", self.lint()[1])
        self.skill("practice-name", TEMPLATE.replace("description: ", "description: Rules - ", 1))
        self.assertEqual(self.lint(), (0, ""))

    def test_description_rules(self):
        self.skill("practice-name", TEMPLATE.replace("Use when", "For"))
        self.assertIn("lacks 'Use when'", self.lint()[1])
        self.skill("practice-name", TEMPLATE.replace("One sentence", "x" * 400))
        self.assertIn("chars (max 300)", self.lint()[1])

    def test_description_total(self):
        for i in range(30):
            name = f"practice-{chr(97 + i % 26)}{i}"
            self.skill(name, TEMPLATE.replace("practice-name", name).replace("One sentence", "x" * 200))
        self.assertIn("descriptions total", self.lint()[1])

    def test_broken_reference_link(self):
        self.skill("practice-name", TEMPLATE.replace("references/detail.md)", "references/gone.md)"))
        self.assertIn("broken link references/gone.md", self.lint()[1])

    def test_too_long(self):
        self.skill("practice-name", TEMPLATE + "\nfiller\n" * 200)
        self.assertIn("lines (max 200)", self.lint()[1])

    def test_denylist(self):
        self.skill("practice-name", TEMPLATE.replace("Second step", "Second step at Initech"))
        open(os.path.join(self.root, ".isolation-denylist"), "w").write("# employers\ninitech\n")
        code, out = self.lint()
        self.assertEqual(code, 1)
        self.assertIn("denylisted term", out)
        self.assertNotIn("initech", out.lower())


if __name__ == "__main__":
    unittest.main()

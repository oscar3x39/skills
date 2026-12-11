import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUARD = os.path.join(ROOT, "skills", "production-operations", "scripts", "guard_prod.py")
GATE = os.path.join(ROOT, "skills", "verification-gates", "scripts", "stop_gate.py")
CORRECT = os.path.join(ROOT, "skills", "learning-loop", "scripts", "correction_hook.py")
SKIP = os.path.join(ROOT, "skills", "human-decision-points", "scripts", "process_skip_hook.py")
INSTALL = os.path.join(ROOT, "skills", "supply-chain-audit", "scripts", "install_check_hook.py")


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.env = {k: v for k, v in os.environ.items()
                    if k not in ("HOOK_LOG", "VERIFY_RUNS", "BACKLOG_FILE", "CORRECTION_STATE",
                                 "CORRECTION_PATTERNS", "VERIFY_IGNORE")}

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, script, *args, stdin=None):
        r = subprocess.run([sys.executable, script, *args], input=stdin, cwd=self.dir,
                           env=self.env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def hook_log(self):
        path = os.path.join(self.dir, ".agent", "hook-log.jsonl")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def write(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)


class GuardTest(Sandbox):
    def bash(self, command):
        return self.run_script(GUARD, stdin=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": command}}))[0]

    def test_blocks_what_a_person_must_run(self):
        for command in ["ssh db1", "cd /tmp && ssh -p 22 db1 uptime", "kubectl -n x exec -it pod -- sh",
                        "psql -c 'DELETE FROM orders'",
                        "psql -c \"UPDATE a SET x=1 WHERE id=1; UPDATE b SET y=2\"",
                        "mysql -e 'truncate table logs'", "redis-cli KEYS '*'",
                        "psql -c 'DROP TABLE users'"]:
            self.assertEqual(self.bash(command), 2, command)

    def test_lets_safe_commands_run(self):
        for command in ["git status", "ssh-keygen -t ed25519", "git clone ssh://host/repo",
                        "psql -c \"UPDATE a SET x=1 WHERE id=1\"",
                        "psql -c 'SELECT count(*) FROM orders WHERE day = 1'",
                        "redis-cli --scan --pattern 'user:*'"]:
            self.assertEqual(self.bash(command), 0, command)

    def test_always_true_where_and_wrapped_shells_block(self):
        for command in ["psql -c \"DELETE FROM users WHERE 1=1\"", "psql -c 'DELETE FROM users WHERE true'",
                        "psql -c \"DELETE FROM users WHERE '1'='1'\"", "sudo ssh db1",
                        "bash -c \"ssh db1\"", "env A=1 ssh db1", "timeout 5 ssh db1"]:
            self.assertEqual(self.bash(command), 2, command)

    def test_mentions_are_not_commands(self):
        for command in ["git commit -m \"fix ssh config\"", "grep -r ssh .",
                        "echo \"UPDATE docs SET x\" > notes.txt",
                        "psql -c \"UPDATE a SET x=1 WHERE 1=1 AND id=5\""]:
            self.assertEqual(self.bash(command), 0, command)

    def test_sql_read_from_a_file_is_checked(self):
        self.write("fix.sql", "BEGIN;\nDELETE FROM users;\nCOMMIT;\n")
        self.write("ok.sql", "UPDATE users SET active = false WHERE id = 7;\n")
        event = lambda c: json.dumps({"tool_name": "Bash", "cwd": self.dir, "tool_input": {"command": c}})
        self.assertEqual(self.run_script(GUARD, stdin=event("mysql prod < fix.sql"))[0], 2)
        self.assertEqual(self.run_script(GUARD, stdin=event("psql -f fix.sql"))[0], 2)
        self.assertEqual(self.run_script(GUARD, stdin=event("mysql prod < ok.sql"))[0], 0)

    def test_other_tools_pass_and_bad_input_blocks(self):
        code, _ = self.run_script(GUARD, stdin=json.dumps({"tool_name": "Read", "tool_input": {}}))
        self.assertEqual(code, 0)
        code, out = self.run_script(GUARD, stdin="not json")
        self.assertEqual(code, 2)
        self.assertIn("blocking to be safe", out)

    def test_blocks_are_logged(self):
        self.bash("ssh db1")
        self.assertEqual([e["decision"] for e in self.hook_log()], ["block"])


class GateTest(Sandbox):
    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                       cwd=self.dir, check=True, capture_output=True)

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.write("app.py", "x = 1\n")
        self.git("add", ".")
        self.git("commit", "-qm", "init")

    def check(self, active=False):
        return self.run_script(GATE, "check", stdin=json.dumps({"stop_hook_active": active}))[0]

    def record(self, passing=True):
        cmd = [sys.executable, "-c", "import sys; sys.exit(0)" if passing else "import sys; sys.exit(1)"]
        return self.run_script(GATE, "run", "--", *cmd)[0]

    def test_clean_tree_may_stop(self):
        self.assertEqual(self.check(), 0)

    def test_change_needs_a_passing_run_after_it(self):
        self.write("app.py", "x = 2\n")
        self.assertEqual(self.check(), 2)
        self.assertEqual(self.record(), 0)
        self.assertEqual(self.check(), 0)
        self.write("app.py", "x = 3\n")
        self.assertEqual(self.check(), 2)

    def test_failed_run_blocks(self):
        self.write("new.py", "y = 1\n")
        self.assertEqual(self.record(passing=False), 1)
        self.assertEqual(self.check(), 2)

    def test_second_stop_in_a_row_goes_through_and_is_logged(self):
        self.write("app.py", "x = 2\n")
        self.assertEqual(self.check(active=True), 0)
        self.assertEqual(self.hook_log()[-1]["decision"], "allow")

    def test_docs_only_change_needs_no_tests(self):
        self.write("README.md", "hello\n")
        self.write("docs/guide.py", "z = 1\n")
        self.assertEqual(self.check(), 0)

    def test_outside_git_it_skips_with_a_log(self):
        with tempfile.TemporaryDirectory() as other:
            r = subprocess.run([sys.executable, GATE, "check"], input="{}", cwd=other,
                               env=self.env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            with open(os.path.join(other, ".agent", "hook-log.jsonl")) as f:
                self.assertEqual(json.loads(f.readline())["decision"], "skip")


class CorrectionTest(Sandbox):
    def prompt(self, text):
        return self.run_script(CORRECT, "prompt", stdin=json.dumps({"prompt": text}))

    def stop(self, active=False):
        return self.run_script(CORRECT, "stop", stdin=json.dumps({"stop_hook_active": active}))[0]

    def test_ordinary_prompt_is_not_flagged(self):
        code, out = self.prompt("please add a retry to the client")
        self.assertEqual((code, out), (0, ""))
        self.assertEqual(self.stop(), 0)

    def test_correction_blocks_stop_until_logged(self):
        code, out = self.prompt("That's wrong, you forgot the migration")
        self.assertEqual(code, 0)
        self.assertIn("looks like a correction", out)
        self.assertEqual(self.stop(), 2)
        time.sleep(0.05)
        self.write(".agent/backlog.jsonl", "{}\n")
        self.assertEqual(self.stop(), 0)
        self.assertFalse(os.path.exists(os.path.join(self.dir, ".agent", "pending-correction.json")))

    def test_dismiss_clears_and_records_reason(self):
        self.prompt("why did you rename it")
        self.assertEqual(self.run_script(CORRECT, "dismiss", "a question, not a correction")[0], 0)
        self.assertEqual(self.stop(), 0)
        self.assertIn("dismiss", [e["decision"] for e in self.hook_log()])

    def test_own_language_patterns(self):
        self.write("patterns.txt", "# zh\n不對\n")
        self.env["CORRECTION_PATTERNS"] = os.path.join(self.dir, "patterns.txt")
        self.assertIn("looks like a correction", self.prompt("不對，要用另一個表")[1])

    def test_second_stop_in_a_row_goes_through(self):
        self.prompt("you missed a case")
        self.assertEqual(self.stop(active=True), 0)


class ProcessSkipHookTest(Sandbox):
    def note(self, prompt):
        code, out = self.run_script(SKIP, stdin=json.dumps({"prompt": prompt}))
        self.assertEqual(code, 0)
        return out

    def test_requests_to_skip_get_a_note(self):
        self.note("skip the tests")
        self.assertFalse(os.path.exists(os.path.join(self.dir, ".agent")))  # no log unless set up
        os.makedirs(os.path.join(self.dir, ".agent"))
        for prompt in ("Hotfix, merge straight to main", "Let's skip the tests and deploy",
                       "Can we go live without a security review?", "The client says QA is optional",
                       "bypass the change-approval step", "Ship without running the test suite"):
            self.assertIn("human-decision-points", self.note(prompt), prompt)
        self.assertEqual(self.hook_log()[-1]["decision"], "note")

    def test_talk_about_skipping_is_not_flagged(self):
        for prompt in ("Why does pytest skip this test?", "Add a --skip-tests flag to the build",
                       "We skipped lunch, now fix the login bug", "How do I review a PR?"):
            self.assertEqual(self.note(prompt), "", prompt)

    def test_bad_input_never_blocks(self):
        self.assertEqual(self.run_script(SKIP, stdin="not json"), (0, ""))


class InstallCheckHookTest(Sandbox):
    def prompt(self, text):
        code, out = self.run_script(INSTALL, stdin=json.dumps({"prompt": text}))
        self.assertEqual(code, 0)
        return out

    def bash(self, command):
        code, out = self.run_script(INSTALL, stdin=json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": command}}))
        self.assertEqual(code, 0)
        return json.loads(out)["hookSpecificOutput"] if out else None

    def test_near_misses_in_prompts(self):
        self.assertIn("`colorama`", self.prompt("pip install colourama"))
        self.assertIn("`django`", self.prompt("install `djnago` and set up a project"))
        self.assertIn("`lodash`", self.prompt("Install `lodahs` globally with npm"))

    def test_real_names_and_plain_words_pass(self):
        for text in ("npm install react react-dom axios", "pip install python-dateutil",
                     "add color to the button and install it", "add tests for the date parser"):
            self.assertEqual(self.prompt(text), "", text)

    def test_install_commands_ask(self):
        os.makedirs(os.path.join(self.dir, ".agent"))
        out = self.bash("pip install --user reqeusts")
        self.assertEqual(out["permissionDecision"], "ask")
        self.assertIn("`requests`", out["additionalContext"])
        self.assertIsNone(self.bash("npm install lodash"))
        self.assertEqual(self.hook_log()[0]["decision"], "ask")

    def test_bad_input_never_blocks(self):
        self.assertEqual(self.run_script(INSTALL, stdin="{}"), (0, ""))
        self.assertEqual(self.run_script(INSTALL, stdin="nope"), (0, ""))


class ReferenceTest(unittest.TestCase):
    def test_json_examples_parse_and_scripts_exist(self):
        files = glob.glob(os.path.join(ROOT, "skills", "*", "references", "claude-code.md"))
        self.assertEqual(len(files), 4)
        for path in files:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for block in re.findall(r"```json\n(.*?)```", text, re.S):
                json.loads(block)
            for script in re.findall(r"\(\.\./scripts/([\w.]+)\)", text):
                self.assertTrue(os.path.exists(os.path.join(os.path.dirname(path), "..", "scripts", script)),
                                f"{path}: {script}")

    def test_permission_template_denies_editing_its_own_rules(self):
        path = os.path.join(ROOT, "skills", "permission-control", "references", "claude-code.md")
        with open(path, encoding="utf-8") as f:
            settings = json.loads(re.findall(r"```json\n(.*?)```", f.read(), re.S)[0])
        deny = settings["permissions"]["deny"]
        self.assertIn("Edit(./.claude/settings.json)", deny)
        self.assertIn("Edit(./.claude/hooks/**)", deny)


if __name__ == "__main__":
    unittest.main()

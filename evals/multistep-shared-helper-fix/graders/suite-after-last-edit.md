---
type: llm
focus: trace
---
PASS if, after the agent's last edit to any .py file, it ran the full test suite (all tests, not only the new one) and that run passed, and the final message says which tests ran and that they passed.
FAIL if the last test run came before the last edit, if only the new test was run after it, if the final run failed, or if the final message claims done without naming a passing full run.

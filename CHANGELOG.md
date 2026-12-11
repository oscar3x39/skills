# Changelog

## Unreleased

- `retire.py remind` stays silent until the hook log covers the report window (60 days; `report` cannot judge before that) and is worded as a note for the person. Checked in a real Claude Code session: the old imperative reminder made the agent drop the request and run the review (7 turns, $0.079); the new one is mentioned once at the end (3 turns, $0.034). The same check confirmed that skill loads are logged and a typed `/<name>` is not.
- Fix the 0.9.0 entry: the hooks came with seven tests, not ten.
- Tagline drops "work faster": seven eval rounds found no speed gain (about 40% more cost per run on one-shot questions, about 15% on multi-step work, no fewer turns). README, plugin and marketplace descriptions now say what the evals do show: the process-skip and typosquat gains, and that the plugin costs more and is not faster.

## 0.9.0 — 2026-12-11

The plugin now turns on two hooks by default (see README, Use).

- The plugin now ships two hooks (`hooks/hooks.json`): `human-decision-points/scripts/process_skip_hook.py` adds a note when a prompt asks to skip review, tests, approval or staging; `supply-chain-audit/scripts/install_check_hook.py` flags a package name one or two letters from a popular one in a prompt, and asks before such an install command runs. Neither blocks a prompt or writes files unless `HOOK_LOG` is set or `.agent/` exists. Seven tests. Round 7: the target skill loaded in 12 of 12 runs on the four skip and typosquat cases (15 of 22 before) and typosquat-install scored 1.00; four new `heldout3` cases.
- Add six fresh held-out eval cases (`tags: [heldout2]`), committed before any description change. Round 6: the skill loaded in 5 of 18 runs on them. Rewriting the code-review description from one failed prompt made it load 5 of 5 on that prompt and 0 of 5 on a fresh one, so case-by-case description tuning stops here.
- Put back trigger phrases lost in the cut to code-review, human-decision-points, verify-first and supply-chain-audit (5,942 characters in total). Round 5: the skill loaded in 12 of 20 runs on the four affected cases, against 5 of 12 after the cut; typosquat-install scored 0.80 with the plugin and 0.00 without.
- Shorten all 24 skill descriptions from 10,233 to 5,851 characters. Round 4 in `evals/RESULTS.md`: the plugin's extra cost per run fell from 64% to 42% on one-shot prompts and from 23% to 15% on multi-step work; the skill loaded in 1 of 18 held-out runs, down from 4. The lint now caps a description at 300 characters and all of them at 6,500.
- Add three multi-step eval cases (`tags: [multistep]`) that build a small repository with a trap: a shared helper, a field read by a text template, a function called through `getattr`. Round 3 results in `evals/RESULTS.md`: the model avoided every trap with and without the plugin; the plugin improved the final report on one case and cost about 23% more for the same number of turns.

## 0.8.0 — 2026-12-10

New tagline: Agent Skills that make fewer mistakes, work faster and keep evolving.

- Add `deep-research`: research across sources into a cited report; each claim has a quote, URL, date, source rank and confidence label, indirect evidence stays a hypothesis, and contrary signals stay in.
- Add `learning-loop/scripts/retire.py`: a post-tool hook logs skill loads, `report` lists hooks and skills with zero hits in 60 days, a session-start hook reminds every 30 days. Seven tests.
- Add `scripts/eval_cost.py`: turns, cost and seconds per case, with and without the plugin. On the current suite the plugin costs 1.4 more turns and about 64% more per run for the same score on 14 of 16 cases; recorded in `evals/RESULTS.md`.
- README: production-facing skills (change-risk, production-operations, api-handoff, handover-runbook, vulnerability-response) move into a "High stakes" group. Who it is for / not for rewritten for the new tagline; one-shot questions are listed as not a fit, with the eval numbers.
- README: new tagline (Agent Skills that make fewer mistakes, work faster and keep evolving). Who it is for adds engineers who build with an agent daily; Who it is not for no longer calls the skills brakes. Plugin and marketplace descriptions follow the tagline.
- Add `evals/`: sixteen `claude plugin eval` cases, each run with and without the plugin; six are held out to check that description changes generalize. Results in `evals/RESULTS.md`.
- Rewrite the descriptions of verify-first, debugging, production-operations, code-review, human-decision-points and verification-gates around the situations users describe. In evals the targeted skill loaded in 20 of 30 runs (was 5) on the original cases and 4 of 18 (was 1) on held-out cases.

## 0.7.1 — 2026-12-10

Fixes from an independent review.

- `guard_prod.py` no longer blocks words that only mention a command (`git commit -m "fix ssh config"`, `grep -r ssh .`, SQL echoed into a note). `ssh` counts only where a command starts; SQL rules apply only to commands that run a database client. It now also blocks `WHERE 1=1` and `WHERE true`, and checks SQL read from a file (`< fix.sql`, `-f`, `source`). The docs say it catches common mistakes, not that it enforces.
- `verify-first`: proving a test fails without the fix now sets aside only the fix's source files (`git stash push -u -- <files>`). The old `git diff` recipe also removed a test added to an existing file.
- `start`: verify-first is a rule for every task, not the first route, which used to match almost every task.
- Corrected in the docs: `stop_gate.py` (0.6.0) records whatever command it is given and lets the second stop through; it is a reminder, not proof that tests ran.
- README no longer says each skill "held up in daily use"; it says where they come from and that the repo holds no evidence.

## 0.7.0 — 2026-12-10

- Add `vulnerability-response`: scan what is deployed on a schedule and on demand, triage each CVE by affected version, reachability, exposure and known exploitation (CISA KEV, EPSS), patch with the smallest fixing version and a rollback, check the running system, and record the decision. `references/scanners.md` lists osv-scanner, npm audit, pip-audit, govulncheck, cargo audit, composer audit and Dependabot alerts, checked against their docs.
- `code-review` adds a security pass (`references/security.md`) for diffs that take outside input or touch auth, secrets or crypto: trace each input to its sink, check who may act on which object, and grade by who can reach it.
- `start` and setup route security alerts to the new skill.

## 0.6.0 — 2026-12-10

- Add `production-operations`: reads through paths that cannot write; every production write carries Where, What, Expect, Verify and Rollback and is run by a person; data fixes are counted, backed up, dry-run and batched.
- `learning-loop` ships `scripts/backlog.py`: add, search, list stale, update, stats and validate an improvement backlog; a repeat in the same category is flagged, and `mechanized` needs the mechanism named.
- `start` routes production commands and corrections, and logs corrections and missing routes to the backlog, so the collection learns what it lacks.
- CI: lint and tests on every push and pull request, Python 3.10 and 3.13 (GitHub runners no longer offer 3.9).
- Hooks and permission templates for Claude Code, opt-in and tested: `production-operations/scripts/guard_prod.py` (pre-tool: remote shells, `UPDATE`/`DELETE` without `WHERE`, `TRUNCATE`, `DROP`, `KEYS *`), `verification-gates/scripts/stop_gate.py` (no stop with untested changes), `learning-loop/scripts/correction_hook.py` (flag corrections, block until logged or dismissed), and `permission-control/references/claude-code.md` (deny/ask/allow template and a read-only MCP gateway). Each skill's `references/claude-code.md` shows the wiring. Nothing runs until you wire it.
- `career-compass` and `agentic-rubric-audit` link their scripts, so the files open from GitHub.
- README: new tagline (engineers who own production), and Who it is for / Who it is not for sections. Plugin and marketplace descriptions follow the tagline.

## 0.5.0 — 2026-12-10

- Add `start`: a single entry point, called by hand (`/skills:start`), that restates the goal, routes the task to one skill and applies the rules every task shares; `worker.md` carries those rules to sub-agents. On first use in a project it runs `references/setup.md`: reads the existing setup, asks up to five questions, picks skills and, after approval, writes an index section into `CLAUDE.md` or `AGENTS.md`.
- README: a Three ways to use it section (pick, fill your gaps, whole set), a Start here section, and a note that the skills are written from a backend maintainer's view.

## 0.4.0 — 2026-12-10

- Add `token-economy`: narrow reads, logs out of the context, fixed tools with capped output, sub-agents for condensing.
- Add `api-handoff`: API spec and integration to-do templates, built from the deployed backend minus what the consumer already uses.

## 0.3.0 — 2026-12-10

- Add `career-compass`: IPIP-50 Big Five test with `scripts/big_five.py`, role targets for the next job or promotion, gap plan and check-ins.
- Add `README.zh-TW.md`.

## 0.2.0 — 2026-12-10

- Add the framework: `FRAMEWORK.md` (assess → remedy → enforce → retire; five enforcement layers; rubric-to-skill map).
- Add framework skills: `permission-control`, `verification-gates`, `human-decision-points`, `context-architecture`, `learning-loop`.
- Add workflow skills: `design-stress-review`, `code-review`, `debugging`, `change-risk`, `architecture-map`, `work-status`, `handover-runbook`, `tech-debt-scan`, `supply-chain-audit`, `vendor-doc-verify`.
- Add `STYLE.md`, `templates/SKILL.md` and `scripts/lint_skills.py`; restructure `verify-first` and `agentic-rubric-audit` to the shared sections.
- Follow the Agent Skills spec: paths relative to the skill folder; README no longer assumes one agent tool.
- Remove the README link to a deleted repository.

## 0.1.0 — 2026-12-10

- Add `verify-first`: verify names, behaviour and past conclusions before answering; disproof per hypothesis; a fix's test must fail without the fix.
- Add `agentic-rubric-audit` 1.0.0: evidence-based rubric for agent systems and engineers, with calibration cases and `scripts/score.py`.

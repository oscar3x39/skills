# Changelog

## Unreleased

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

# skills

English | [繁體中文](README.zh-TW.md)

[Agent Skills](https://agentskills.io) that make fewer mistakes and keep
evolving. They make an AI agent verify before it claims, ask before it takes a
risk, and leave a rollback for every change. Corrections are logged, repeats
become automatic checks, and rules that stop helping are retired. Workflows, a framework for setting up
the agent, and career practices, written from a backend maintainer's view and
plain enough for any skills-compatible agent to load, or for a person to read
as a playbook.

What the evals show so far: the clearest gains are an agent that does not
skip review or tests because a PM, customer or salesperson said so, and one
that catches a misspelled package before installing it; both are now also
plugin hooks. On other tasks the plugin scored the same and cost more per
run: about 40% on one-shot questions, about 15% on multi-step work. It does
not make the agent faster.

Each skill is one idea taken from the author's own daily agent setup; the
evals cover only some of them, so judge them on your own work. New ones are
added as they prove themselves; old ones are revised or removed when they stop paying for
their place. How they fit together is in [FRAMEWORK.md](FRAMEWORK.md); how
they are written is in [STYLE.md](STYLE.md); how they score with and without
the plugin is in [evals/RESULTS.md](evals/RESULTS.md).

## Who it is for

- Engineers who build with an AI agent every day and want fewer mistakes and
  a setup that gets better the longer they use it.
- Anyone setting up an AI development environment for a team who wants it
  disciplined from day one.
- Senior engineers and leads who own releases, incidents, handovers and
  reviews: the [high-stakes](#high-stakes-when-a-mistake-is-expensive) skills
  are written for that work.
- Engineers working toward staff level: the trade-offs here (judgment backed
  by numbers, consistency across services, rules that retire) are that level's
  habits.

## Who it is not for

- Saving time or tokens: in the evals the plugin cost about 40% more per run
  on one-shot questions and about 15% more on multi-step work, with no fewer
  turns (see [evals/RESULTS.md](evals/RESULTS.md)).
- Getting an agent to write more code with no checks: the point here is fewer
  mistakes, not speed.
- Throwaway prototypes: with nothing to protect, the high-stakes skills feel
  slow. Take only what helps.

New to the job? Start with [verify-first](skills/verify-first/SKILL.md) and
[learning-loop](skills/learning-loop/SKILL.md); several other skills assume you
have lived through an incident or a handover.

If only one or two skills fit you, take just those; see
[Three ways to use it](#three-ways-to-use-it).

## Start here

[start](skills/start/SKILL.md) is the single entry point. It restates the goal,
sorts the task into one kind and loads the skill for that kind, with the rules
that hold for every task: verify first, production impact and rollback, human
decisions, evidence for done. In Claude Code run `/skills:start <task>`; with
other agents, load `skills/start/` together with the skills it routes to.
Sub-agents read its [worker.md](skills/start/worker.md). On first use in a
project it [sets up](skills/start/references/setup.md): it reads what you have,
asks up to five questions, picks the skills that fit and, after you approve the
draft, writes a short index section into `CLAUDE.md` or `AGENTS.md`.

## Framework: how the agent setup is built

Start with the rubric to find what is weak, then apply the skill for that
dimension.

| Skill | The idea |
|---|---|
| [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) | Score an agent setup by fitness and evidence, not by how much machinery it has. 11 system and 5 personal dimensions, 0–3, with Unknown and N/A kept honest. |
| [permission-control](skills/permission-control/SKILL.md) | Tier actions by what they can break, and put each rule on a layer that enforces it: deny rules, hooks, sandboxes, narrow gateways such as MCP servers. |
| [verification-gates](skills/verification-gates/SKILL.md) | "Done" means a passing test run after the last edit, with evidence that grows with risk, checked by someone other than the writer. |
| [human-decision-points](skills/human-decision-points/SKILL.md) | Some decisions always belong to a human; for the rest, look for the option that gets both benefits, score the costs, and act when one clearly leads. |
| [context-architecture](skills/context-architecture/SKILL.md) | Keep the always-loaded file to an index, load detail on demand, and send bulk reading to sub-agents that return conclusions. |
| [token-economy](skills/token-economy/SKILL.md) | Put only conclusions into the context: locate before reading, filter before printing, write bulk output to files, let a script or sub-agent condense. |
| [learning-loop](skills/learning-loop/SKILL.md) | Log corrections as data, turn repeats into mechanisms, and retire rules that prevent nothing. Ships a backlog script. |

## Workflows: how the work is done

| Skill | The idea |
|---|---|
| [verify-first](skills/verify-first/SKILL.md) | Check every name, behaviour and past conclusion against a primary source before answering; say what is missing instead of guessing. |
| [design-stress-review](skills/design-stress-review/SKILL.md) | Stress-test a plan before building it: safety, product, architecture, contract, debt, maintainability. Settle open decisions one at a time. |
| [code-review](skills/code-review/SKILL.md) | Contract review before code, self-review before handover, maintainer review of others' PRs. A finding names the input, the moment, the damage and the line. |
| [debugging](skills/debugging/SKILL.md) | No conclusion without a command you ran that shows it, on the symptom the user reported. |
| [architecture-map](skills/architecture-map/SKILL.md) | Never conclude a relationship between two services from one side only. |
| [work-status](skills/work-status/SKILL.md) | Place a work item on one fixed stage, show evidence for every stage before it, and name who has the ball. |
| [tech-debt-scan](skills/tech-debt-scan/SKILL.md) | List only debt you can point to, rank it by risk times change frequency, fix it in small compatible steps. |
| [supply-chain-audit](skills/supply-chain-audit/SKILL.md) | Do not install until you can name the publisher and say why this exact version is safe. |
| [vendor-doc-verify](skills/vendor-doc-verify/SKILL.md) | Every claim about a vendor carries its exact quote, URL and conditions; the rest is labelled inferred or not found. |
| [deep-research](skills/deep-research/SKILL.md) | Every claim in a research report carries its source and a confidence label; indirect evidence is a hypothesis, and the evidence against the conclusion stays in. |

## High stakes: when a mistake is expensive

Use these when a mistake reaches production, another team or a release.

| Skill | The idea |
|---|---|
| [change-risk](skills/change-risk/SKILL.md) | Decide go or no-go from the diff between what actually runs and the target, with rollback written before deploy. |
| [production-operations](skills/production-operations/SKILL.md) | The agent reads through paths that cannot write; every write names host, effect, check and rollback before a person runs it. |
| [api-handoff](skills/api-handoff/SKILL.md) | The integration to-do is what the deployed backend serves minus what the consumer already uses; check both sides and put the answer on the first screen. |
| [handover-runbook](skills/handover-runbook/SKILL.md) | Every step says where it runs, what to type, what you should see, and how to undo it. |
| [vulnerability-response](skills/vulnerability-response/SKILL.md) | A CVE alert ends as fixed, mitigated or "not affected" with evidence; urgency comes from reachability, exposure and known exploitation, not the score alone. |

## Career: how the person grows

| Skill | The idea |
|---|---|
| [career-compass](skills/career-compass/SKILL.md) | Traits explain why a gap is hard; behaviours close it; evidence shows it closed. Public-domain Big Five test (IPIP-50), a sourced target for the next job or promotion, at most three gaps, regular check-ins. |

## Three ways to use it

1. **Pick.** Copy only the folders you need. Each skill stands alone; if you
   copy `start`, it tells you when it routes to a skill you did not copy.
2. **Fill your gaps.** Already have your own rules? Score your setup with
   [agentic-rubric-audit](skills/agentic-rubric-audit/SKILL.md) and take only
   the skill for your weakest dimension (the map is in
   [FRAMEWORK.md](FRAMEWORK.md)). Or read a skill's Checklist against your own
   rules and copy only the items you lack.
3. **Use the whole set.** Install the Claude Code plugin below and begin each
   task with `/skills:start`. The plugin installs every skill together; to
   pick, copy folders instead.

## Use

**Any agent that supports Agent Skills:** copy a folder from `skills/` into the
directory your agent reads skills from. Paths inside a skill are relative to
its own folder.

**Claude Code**, as a plugin:

```
/plugin marketplace add oscar3x39/skills
/plugin install skills@oscar3x39-skills
```

Skills are then namespaced, for example `/skills:code-review`. Copied by hand
into `~/.claude/skills/`, they are invoked without the prefix.

The plugin also turns on two hooks ([hooks/hooks.json](hooks/hooks.json)),
because a skill helps only when it loads and the evals show it often does not:

- When a prompt asks to skip review, tests, QA, approval or staging, or to
  push straight to main or production, a note in the agent's context says
  whose decision that is
  ([process_skip_hook.py](skills/human-decision-points/scripts/process_skip_hook.py)).
- When a prompt or an install command names a package one or two letters away
  from a popular one (`colourama`, `reqeusts`), a note warns of a likely
  typosquat, and the install command waits for your confirmation
  ([install_check_hook.py](skills/supply-chain-audit/scripts/install_check_hook.py)).

Neither blocks a prompt, and neither writes files unless `HOOK_LOG` is set or
`.agent/` exists. To go without them, copy the skills by hand instead of
installing the plugin.

**Agents without skill support:** paste the `SKILL.md` text into the agent's
instructions file (for example `AGENTS.md`) or system prompt. Load only the
ones you need; each costs context.

**People:** every skill reads as a checklist-backed playbook. Start with
[FRAMEWORK.md](FRAMEWORK.md).

## What makes it into this repo

1. **It fixed a real, repeated failure**, not a hypothetical one.
2. **It is general.** No company, product, customer or stack-specific detail;
   examples are made up.
3. **It is checkable.** It says what to verify or what evidence counts. Anything
   that must hold every time names the layer that enforces it.
4. **It follows [STYLE.md](STYLE.md)** and passes the lint.

## Adding a skill

1. Copy [templates/SKILL.md](templates/SKILL.md) to `skills/<name>/SKILL.md` and
   fill it in. Detail goes in `references/`; arithmetic goes in `scripts/`.
2. Add a row to the right table above, in both [README.md](README.md) and
   [README.zh-TW.md](README.zh-TW.md), and a line to [CHANGELOG.md](CHANGELOG.md).
3. Run the checks:

   ```bash
   python3 scripts/lint_skills.py
   python3 -m unittest discover tests
   claude plugin validate ./      # only if you use the Claude Code plugin
   ```

4. Bump `version` in `.claude-plugin/plugin.json`.

## License

[MIT](LICENSE)

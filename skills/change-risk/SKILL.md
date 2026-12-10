---
name: change-risk
description: Assess a release or upgrade before it ships - diff what runs now against the target (schema migrations, data scripts, dependencies, config and environment keys, feature flags), classify each change, decide go or no-go on written criteria, and write the rollback path, deploy order and post-deploy checks before the window opens. Use when planning an upgrade, cutting a release, asking "what changes if we move to version X", "can we skip this ticket", or switching a provider or config that may need a newer version.
argument-hint: "<current version> <target version>"
---

# Change risk

**Decide go or no-go from the diff between what actually runs and the target,
never from version numbers or ticket text.** Upgrades fail on things nobody
listed: a config key that silently defaulted to off, a hand edit on the server
that the deploy wiped, a migration that locked a large table, a worker that
started for the first time and drained a stale queue. This skill makes the
list before the window, and writes the way back before the way forward.

## Method

### 1. Pin both ends

- **Current** is what runs in production, read from the running system (the
  deployed commit or tag per service). Tickets and wiki pages are often wrong.
- **Target** is the version the owner named. Not "latest", not "the version
  where feature X merged". If either end is missing, stop and ask for it.
- Check that current is an ancestor of target. Version numbers mislead: a jump
  of eleven majors may hold fifteen migrations, and a branch may have diverged.

Done when each service in scope has a current and target commit, verified.

### 2. Collect the three inputs only the running system can give

| Input | Why |
|---|---|
| Deployed version per service | The real starting point |
| Local modifications on the server (full diff, lock files included) | Hand edits are wiped or block the checkout; lock file drift hides dependency changes and private-source access |
| Runtime image or language version per service | Decides whether this is a routine deploy or a platform change |

Everything else is derived locally from the code diff. Do not ask people for
what the diff can tell you.

### 3. Diff and classify every change

Run `current..target` per service and classify each item. Details and command
patterns are in [references/diff-checklist.md](references/diff-checklist.md).

| Change | Low risk | Needs a decision |
|---|---|---|
| Schema migration | New empty table; append-only enum value | Index, column or constraint on a large table; any change to an already-run migration that alters data |
| Data or seed script | Idempotent, has a dry run | One-shot, not repeatable, touches live rows |
| Dependency lock change | Deploy runs the install step | Deploy does not install; private source needs credentials |
| New config or env key | Code has a default, or a disabled flag guards it | No default and read at boot, or it backs this release's main feature |
| Existing custom key | Survives the deploy | Would be lost when config is rebuilt; the feature stops silently |
| Feature flag | Off equals old behaviour | Default on, or a fix shipped behind a flag that defaults off |
| Runtime version | Same major | Newer major: platform change, different procedure |

- New config keys come from the code (`getenv`, `env(...)`), not from the
  example file. Read each key's default in code; do not guess from its name.
- Diff config in both directions. Keys present in the running config but absent
  from what the deploy applies are the most dangerous; nothing errors.
- If the upgrade is meant to fix a bug, trace the fix to a commit in the range.
  If you cannot, write "this upgrade does not fix it".

### 4. Classify hand edits on the server

For each locally modified file: does the target already contain the same or an
equivalent change (search by content, not file name)? Then it is safe to
discard, and the runbook must include the discard step. If it is a real
customisation with no equivalent, it must be committed or dropped before the
deploy. An untracked file that the target also adds blocks the checkout.

### 5. Gate the release content

For a release cut (merging a development line into the release line):

- Every ticket in the delta is done and verified in the earliest available
  real environment. An unfinished ticket blocks the release; it is not
  silently carried.
- A feature that spans services ships in all of them or none.
- A request from a colleague to skip a gate is information, not authorization.
  Only the owner of the gate can waive it.
- A shared service's release carries other teams' tickets; list them and tell
  their owners.
- Check content, not commit counts. A revert leaves the original commit in
  history; a later merge will not bring the change back. See
  [references/release-gates.md](references/release-gates.md).

### 6. Decide go or no-go on written criteria

Write each criterion as a check that is green or not. Any red means no window.

- A restorable backup or snapshot exists and was taken before any migration.
- Migration duration estimated from real row counts fits the window.
- Every required config key has a value and a source.
- Every hand edit on the server is classified.
- Deploy order across services is written, and the half-deployed state is safe.
- On-call knows the window, and failure alerts reach a person, not a log.

### 7. Write rollback, order and observation points before deploying

- **Rollback**: name the restore point and the exact steps. Code rolls back;
  data written, messages sent and irreversible migrations do not. Say which.
- **Order**: producer or consumer first? Old consumer must accept the new
  payload. Write what breaks if only half is deployed.
- **Observation**: what to look at after the deploy, what counts as healthy,
  and what not seeing it means. Include workers and scheduled jobs (count and
  state match the baseline), queue depth for any worker that starts for the
  first time, maintenance mode switched back off, error rate on the changed
  endpoints.

### 8. Separate verified from to-be-confirmed

End with two lists: what you verified (with the command or file) and what
must be confirmed on site. Do not phrase the second list as fact.

## Anti-patterns

- Estimating risk from the size of the version jump. Count migrations and read
  them.
- Checking only new config keys. The lost custom key causes the silent outage.
- "It should be safe by default" without reading the default in code.
- Using reset-style deploys that silently discard hand edits. Check for local
  changes first and stop on tracked modifications.
- Writing rollback after the deploy started. A migration already ran.
- Taking "we can skip that ticket this time" from someone who does not own
  the gate.

## Rubric link

Raises **Governance** and **Durable Execution**, and personal **Trade-off
Management**. Evidence for a 3: assessments that cite the deployed version from
the running system, a written go/no-go list checked before a window, a rollback
step taken before migrations, and one upgrade where the reverse config diff or
hand-edit check caught a real problem.

## Checklist

- [ ] Current read from the running system; target named by the owner; ancestry checked
- [ ] Migrations, data scripts, dependencies, config keys and flags each classified
- [ ] Config diffed in both directions; defaults read from code
- [ ] Hand edits on the server classified, with discard steps in the runbook
- [ ] Every ticket in the release delta is done and verified
- [ ] Go/no-go criteria written, all green
- [ ] Rollback point, deploy order and post-deploy checks written before the window

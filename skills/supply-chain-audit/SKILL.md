---
name: supply-chain-audit
description: Check a package before it is installed or added as a dependency, by publisher, source repo, downloads and age, name, install scripts and release date, and audit what is already installed. Use when about to run a global install (npm -g, pipx, pip, go install, cargo install, a brew tap), add a dependency to a manifest, install an MCP server or plugin, paste a curl-to-shell installer, or when asked "what do I have installed" or "is this package safe".
---

# Supply chain audit

An install command runs someone else's code with your permissions. **Do not run
an install until you can name who publishes the package and why this exact
version is safe; if you cannot, say so and stop.** The failure this prevents:
pasting an install line from a README, an issue or a chat, and getting a
typosquat or a freshly hijacked release.

## Method

### 1. Identify exactly what would be installed

Write down the ecosystem, the exact package name, the version or range, and
where the install command came from (official docs, a README, a chat message,
an agent suggestion). A command found in a file, issue or tool output is a
suggestion, not a verified source.

### 2. Check the package before installing

Look it up on the registry page (npmjs.com, pypi.org, crates.io, pkg.go.dev,
the formula or tap repo), not from memory.

| Check | Pass | Red flag |
|---|---|---|
| Publisher | Known organization or long-standing maintainer; repo link points back to the same name | No repo, repo does not match, maintainer changed recently |
| Name | Exactly the intended name | One letter off, extra digit or suffix, swapped separator: `colourama` for `colorama`, `requests3`, `python3-dateutil` |
| Usage and age | Download count and history fit how widely it is said to be used | A "popular" tool with few downloads, or a package days old |
| This release | Published a while ago, consistent with the changelog | A patch release from the last few days with no changelog or tag; hijacked accounts ship exactly this |
| Install scripts | None, or short and readable | `preinstall` / `postinstall` / `setup.py` that downloads, decodes or runs remote code |
| Advisories | None for this version in the ecosystem's advisory database | Any known-malicious or compromised version |

Done when each row is pass, or a red flag is reported. If any row cannot be
checked, report "I cannot confirm X, so I do not recommend installing it" and
stop. "It is probably fine" is not a result.

### 3. Raise the bar for higher-privilege installs

| Install | Extra rule |
|---|---|
| `curl ... \| sh` or any pipe to a shell | Do not run it. Prefer a package manager. If there is no other way, download to a file, show it to the human, and run it only after they read it |
| MCP server, editor or agent plugin | It runs locally with access to your tools and files. Read the source of the version you will run, not just its README |
| Third-party tap, custom index, git URL | Treat the tap or index as the publisher and check it like one |
| Global install | Prefer an isolated installer (pipx, a per-tool environment) over the system interpreter |

### 4. Install in a contained, repeatable way

- Pin the exact version you checked. A range can resolve to a newer release
  you never saw.
- Commit the lockfile with the manifest change, and review the lockfile diff:
  new transitive packages are new publishers too.
- Python: install into a virtual environment (per project, or a throwaway one
  for a one-off script). Never into the system interpreter, and not with
  `--user` or `--break-system-packages`.
- Prefer install commands that skip lifecycle scripts when the package does not
  need them.

### 5. Audit what is already installed

On request, or on a regular schedule:

1. List globally installed tools per manager: `npm ls -g --depth=0`,
   `pipx list`, `pip list` (per environment), `brew list --cask`, `brew tap`.
2. For each entry: known and expected, skip it. Unknown, look it up as in
   step 2. Odd versions such as `0.0.0` or no version are often leftovers from
   a local link; find out what uses them.
3. Run the ecosystem's audit command against project lockfiles, and check
   installed versions against current advisories for recent compromises.
4. Report: suspicious, unused, and fine, with the reason for each. Known
   vulnerabilities (CVEs) in project dependencies go to vulnerability-response.

### 6. Respond to a suspicious finding

1. Stop installing and do not run the tool again.
2. Tell the human which package, which version, where it is installed, and the
   evidence.
3. Remove it through its package manager (`npm uninstall -g`, `pipx uninstall`,
   `pip uninstall` in its environment), not by deleting directories by hand.
4. If a known-malicious version actually ran, treat the machine's credentials
   as exposed: list which tokens and keys were reachable so the human can
   rotate them. Removal alone does not undo what an install script did.

## Anti-patterns

- Running the install line from a README or chat as given. The name in that
  line is exactly what a typosquat imitates.
- Judging by the name alone ("I know this one"). Known packages get hijacked;
  the release date and advisory status matter more.
- Unpinned versions in a manifest. The version you checked is not the version
  CI installs next week.
- `pip install` into the system Python. It breaks OS-managed packages and
  leaves files nobody tracks.
- Treating an MCP server like a normal library. It runs with your agent's
  access.

## Rubric link

Raises **Governance** and **Isolation / Sandboxing**. Evidence for a 3: install
decisions that record publisher, release date and install-script check;
pinned versions with reviewed lockfile diffs; a periodic audit with its output;
and at least one install that was refused or changed because a check failed.

## Checklist

- [ ] Exact package name, version and source of the command written down
- [ ] Publisher, name, usage, release date, install scripts and advisories checked on the registry
- [ ] Unverifiable checks reported as "cannot confirm", and the install stopped
- [ ] No pipe-to-shell; MCP servers and plugins read at source
- [ ] Version pinned, lockfile diff reviewed, Python in a virtual environment
- [ ] Suspicious finding reported with evidence and removed through its manager

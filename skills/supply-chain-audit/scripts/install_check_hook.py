#!/usr/bin/env python3
"""Prompt and pre-tool hook: flag package names one or two letters away from a popular package.

Works on two events (JSON on stdin):
  - UserPromptSubmit: looks at names in backticks and the words after an
    install verb (install, add, pip, npm i, ...) in the prompt; prints a note
    that Claude Code adds to the agent's context. Never blocks the prompt.
  - PreToolUse on Bash: looks at the package names of install commands (pip,
    pipx, uv, poetry, npm, yarn, pnpm, gem, cargo, go, brew); for a near miss
    it asks the person to confirm ("ask") and tells the agent why.
A near miss is a name that is not in the popular list but is within one edit
(two for names of eight letters or more) of a name that is, counting a swap
of two neighbouring letters as one edit. The list is short and generic; a
miss here does not mean a package is safe. On any error it exits 0 silently.
Each note is appended to the hook log (HOOK_LOG, or .agent/hook-log.jsonl
when .agent/ exists; otherwise nothing is written).

Test without an agent:
  echo '{"prompt":"pip install colourama"}' | python3 scripts/install_check_hook.py
"""
import datetime
import json
import os
import re
import sys

HOOK = "supply-chain-audit/install_check_hook"

POPULAR = set("""
requests urllib3 certifi idna charset-normalizer six setuptools wheel pip numpy pandas scipy
matplotlib seaborn scikit-learn tensorflow torch torchvision keras pillow opencv-python flask django
fastapi uvicorn gunicorn starlette pydantic sqlalchemy alembic psycopg2 psycopg2-binary pymysql redis
celery boto3 botocore awscli pyyaml toml tomli jinja2 markupsafe click colorama tqdm rich pytest
pytest-cov mock coverage black flake8 pylint mypy isort beautifulsoup4 lxml httpx aiohttp attrs
python-dateutil pytz cryptography paramiko openai anthropic transformers jupyter ipython selenium
scrapy docker kubernetes protobuf grpcio pyjwt bcrypt passlib marshmallow simplejson ujson orjson
lodash express react react-dom vue angular axios moment dayjs chalk commander debug typescript
webpack babel-core eslint prettier jest mocha chai sinon uuid dotenv cors body-parser mongoose
sequelize jsonwebtoken bcryptjs nodemon underscore async request colors yargs inquirer glob rimraf
mkdirp fs-extra semver minimist ws socket.io next nuxt svelte vite rollup esbuild tailwindcss
postcss autoprefixer sass styled-components redux react-router zod node-fetch cross-env
rails bundler nokogiri devise sidekiq puma rspec serde tokio clap rand reqwest anyhow thiserror
jq wget curl git node python python3 htop tree
""".split())

PROMPT_VERB = re.compile(r"\b(install|add|pip3?|pipx|npm|yarn|pnpm|gem|cargo|brew|requirements|dependency|dependencies)\b", re.I)
AFTER_VERB = re.compile(r"\b(?:install|add|i)\s+((?:[-\w.@/]+\s*){1,4})", re.I)
MANAGER = re.compile(r"\b(pip3?|pipx|uv|poetry|npm|yarn|pnpm|gem|cargo|brew|go get)\b", re.I)
BACKTICK = re.compile(r"`([A-Za-z0-9][\w.\-]{1,40})`")
COMMAND = re.compile(r"\b(?:pip3?|pipx|uv\s+pip|poetry|npm|yarn|pnpm|gem|cargo|go|brew)\s+(?:install|add|i|get)\b\s*([^;&|\n]*)")
NOTE = ("[skills: supply-chain-audit] `{name}` is not a well-known package but is {d} edit(s) from `{target}`, "
        "a common typosquat pattern. Confirm the exact name with the person and check the registry page "
        "(publisher, age, downloads, source repo) before installing; load the supply-chain-audit skill.")


def distance(a, b):
    """Damerau-Levenshtein (optimal string alignment) distance."""
    d = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def near_miss(name):
    name = name.lower().split("==")[0].split("@")[0].strip(".,;:'\"")
    if len(name) < 4 or name in POPULAR or not re.fullmatch(r"[a-z0-9][\w.\-]*", name):
        return None
    limit = 2 if len(name) >= 8 else 1
    best = min(POPULAR, key=lambda p: distance(name, p))
    d = distance(name, best)
    return (name, best, d) if 0 < d <= limit else None


def candidates_from_prompt(prompt):
    if not PROMPT_VERB.search(prompt):
        return []
    names = BACKTICK.findall(prompt)
    if MANAGER.search(prompt):  # free words only when a package manager is named
        for m in AFTER_VERB.finditer(prompt):
            names += m.group(1).split()
    return names


def candidates_from_command(command):
    names = []
    for m in COMMAND.finditer(command):
        names += [w for w in m.group(1).split() if not w.startswith("-")]
    return names


def first_miss(names):
    for n in names:
        hit = near_miss(n)
        if hit:
            return hit
    return None


def log(entry):
    # Shipped active with the plugin, so it writes only where logging was set up.
    if "HOOK_LOG" not in os.environ and not os.path.isdir(".agent"):
        return
    path = os.environ.get("HOOK_LOG", os.path.join(".agent", "hook-log.jsonl"))
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            entry.update(hook=HOOK, at=datetime.datetime.now().isoformat(timespec="seconds"))
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass  # logging must never decide the outcome


def main():
    try:
        event = json.load(sys.stdin)
        if "prompt" in event:
            hit, tool = first_miss(candidates_from_prompt(event.get("prompt") or "")), False
        elif event.get("tool_name") == "Bash":
            hit, tool = first_miss(candidates_from_command(event["tool_input"]["command"])), True
        else:
            return 0
    except (ValueError, KeyError, TypeError, AttributeError):
        return 0  # a broken event must not stop the agent; guard_prod is the one that fails closed
    if not hit:
        return 0
    name, target, d = hit
    note = NOTE.format(name=name, target=target, d=d)
    log({"decision": "ask" if tool else "note", "name": name, "near": target})
    if tool:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "ask",
            "permissionDecisionReason": note, "additionalContext": note}}))
    else:
        print(note)
    return 0


if __name__ == "__main__":
    sys.exit(main())

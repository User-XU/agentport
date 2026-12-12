<p align="center">
  <img src="docs/assets/agentport-social-preview.png" alt="AgentPort social preview" width="820" />
</p>

<h1 align="center">AgentPort</h1>

<p align="center">
  Pick up a project with another assistant without sharing the entire conversation.
</p>

<p align="center">
  <a href="https://github.com/User-XU/agentport"><img alt="status" src="https://img.shields.io/badge/status-alpha-2563eb?style=flat-square&labelColor=0b1020"></a>
  <a href="https://github.com/User-XU/agentport/blob/main/LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-14b8a6?style=flat-square&labelColor=0b1020"></a>
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-60a5fa?style=flat-square&labelColor=0b1020">
  <img alt="dependencies" src="https://img.shields.io/badge/deps-stdlib%20only-f8fafc?style=flat-square&labelColor=0b1020">
  <a href="https://github.com/User-XU/agentport/commits/main"><img alt="last commit" src="https://img.shields.io/github/last-commit/User-XU/agentport?style=flat-square&labelColor=0b1020&color=22c55e"></a>
</p>

<p align="center">
  English · <a href="README_CN.md">中文</a>
</p>

<p align="center">
  <a href="#overview">Overview</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="docs/usage-recipes.md">Recipes</a> ·
  <a href="docs/comparison-with-openviking.md">OpenViking comparison</a> ·
  <a href="ROADMAP.md">Roadmap</a>
</p>

---

## Overview

Suppose you are comparing two ranking strategies. At the end of the day you notice
that the teams may be counting eligible impressions differently. What should the
next assistant know before it compares the quick-skip rates?

The [sample handoff](examples/ranking-demo.md) records the open question in six
lines. It tells the next reader to compare the denominators and check how often
dwell time is missing. A transcript of the whole investigation would make that
detail harder to find.

AgentPort keeps task records in the project and reusable preferences in separate
Markdown files. The command line checks the selected task, its revision and common
signs of private data. You review the output and decide what to share.

## Quick Start

With Python 3.10 or later, inspect the policy supported by 0.5. This command
runs locally and creates no project files.

```bash
git clone https://github.com/User-XU/agentport.git
cd agentport
python3 scripts/agentport.py policy --example
```

### Read a handoff

Follow the [walkthrough](docs/continuity.md) to record `ranking-demo` in a
temporary project. In the same shell, use the directory `$p` from that example.

```bash
python3 scripts/agentport.py pack --target "$p" --task ranking-demo --host codex --review
```

Read `fields` to see what is still open. Save `revision` and pass it to
`--prior` next time to detect edits to the record. Even when the record is
unchanged, check whether the underlying data has moved.

### Share selected preferences

Mark the passages you want to share in your [personal context](docs/personal-context.md).
Replace the directory below with your own. The second command requires a valid
`instructions/policy.json` in that directory.

```bash
python3 scripts/agentport.py context --public /path/to/public
python3 scripts/agentport.py context --public /path/to/public --require-policy
```

Add `--project` and `--task` to include one handoff. You can work in an ordinary
folder without setting it up. If you want project entry files and a log, preview
the changes first.

```bash
python3 scripts/agentport.py init-project --target /path/to/project --dry-run
```

Remove `--dry-run` to write. Existing files are preserved by default.
See [machine setup](docs/quickstart.md) for a new host. Run `make verify` from
the repository root after changing the tool.

## Architecture

In the ranking example, the handoff identifies the denominator problem. The
assistant can inspect the filters or sample impressions first. The finished
report needs to show what each group actually counted and whether that
difference changes the conclusion.

```mermaid
flowchart TD
    A["User and project context"] -->|Question and prior evidence| B["Assistant chooses how to investigate"]
    B -->|Preliminary result| C["Check the data and project requirements"]
    C -->|Missing evidence| B
    C -->|Supported finding| D["Report the result and hand off if needed"]
    E["Permissions and privacy"] -->|Limit access and actions| B
```

See [architecture](docs/architecture.md) for what each revision and check can establish.

### Context Scopes

| Scope | Purpose | Sync posture |
| --- | --- | --- |
| `global` | thin user-level defaults | user controlled |
| `public` | shared cross-agent rules and memories | review before sharing |
| `project` | repository-specific rules, memory, logs | commit or push on explicit request |
| `private` | credentials, machine state, sensitive paths | local only |

### Repository Shape

```text
agentport/
  agent-entry/                  # canonical machine-level agent entry
  templates/project-context/    # project bootstrap files
  scripts/agentport.py          # unified CLI
  skills/agentport/             # optional agent skill adapter
  docs/                         # architecture, recipes, comparison
  tests/                        # stdlib unittest coverage
```

## CLI

| Command | Use |
| --- | --- |
| `context` | read the selected personal sections, optionally adding a project and a task |
| `pack` | export one handoff and optionally compare current evidence |
| `record` | preview a handoff and guard an authorized append with a base revision |
| `search` | search approved documents in explicitly selected projects |
| `init-machine` | copy root `agent-entry/` into a machine context workspace |
| `init-project` | Set up a specifically requested project with `--target` |
| `policy` | Print the supported contract or validate an explicit public directory |
| `audit` | check required files and likely secret leakage |
| `route` | classify candidate context before making it durable |

## Relationship To OpenViking

AgentPort reads files in directories you select. If you are considering a
separate retrieval service, see the [OpenViking comparison](docs/comparison-with-openviking.md).

## Status

AgentPort 0.5 is alpha software. The CLI runs locally using the Python standard
library. Appending a handoff requires POSIX file locking. Check for conflicts
separately when editing across devices.

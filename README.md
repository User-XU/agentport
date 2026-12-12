<p align="center">
  <img src="docs/assets/agentport-social-preview.png" alt="AgentPort social preview" width="820" />
</p>

<h1 align="center">AgentPort</h1>

<p align="center">
  Portable context governance for long-running AI working partners.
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

AgentPort is a file-first system for making an AI working partner portable
across machines, repositories, and agent clients.

Most agent memory systems begin with storage. AgentPort begins with governance:
where rules live, where memories live, what is safe to sync, what must stay
private, and how a new agent should bootstrap itself without old chat history.

It gives you a small, Git-friendly structure for:

- **agent entry**: shared startup instructions for Codex, Claude, Hermes, and
  similar agents
- **memory evolution**: a policy for deciding what becomes durable memory
- **project context**: repository-local rules, memory, logs, and private
  boundaries
- **context audit**: checks for required files and likely secret leakage
- **portable bootstrap**: repeatable setup for new machines and new projects

AgentPort is not a vector database and not just a prompt template. It is the
context contract around your agents.

## Why AgentPort

| Common problem | AgentPort answer |
| --- | --- |
| A useful agent forgets you when you change machines | `agent-entry/` carries shared startup rules and memory modules |
| Global preferences get mixed with project rules | scope model: `global`, `public`, `project`, `private` |
| Chat summaries pretend to be durable memory | memory write gate and routing policy |
| Secrets drift into synced folders | private boundary plus audit scanner |
| Every repo invents agent instructions differently | reusable project template with `AGENTS.md`, `CLAUDE.md`, `HERMES.md` |

## Quick Start

Clone the repository:

```bash
git clone https://github.com/User-XU/agentport.git
cd agentport
```

Initialize a machine-level context workspace:

```bash
/opt/anaconda3/bin/python scripts/agentport.py init-machine --target ~/AgentContext
```

Initialize agent context inside a project:

```bash
/opt/anaconda3/bin/python scripts/agentport.py init-project --target /path/to/project
```

Audit context placement:

```bash
/opt/anaconda3/bin/python scripts/agentport.py audit --target /path/to/project --json
```

Route a candidate memory before storing it:

```bash
/opt/anaconda3/bin/python scripts/agentport.py route \
  --text "For this project, always run make verify before claiming completion."
```

Verify this repository:

```bash
make verify
```

## Check a handoff before continuing

Use `pack --review` with the chosen project and task. Add `--prior` to detect a
changed record, even on the same day. Optional commit comparisons are offline.
A handoff never authorizes a commit or push. See [Continuity](docs/continuity.md).

## Personal context in every project

Version 0.3 adds the read-only `context` command. Use one personal baseline in every
project and retain its local rules. Add one specific task only when needed.
See the [portable context guide](docs/personal-context.md). No client configuration
changes or account access are required to generate Markdown.

## Resume work across agents

Version 0.2 adds a portable task record to the existing project log. Start with
the [walkthrough](docs/continuity.md) or [sample](examples/ranking-demo.md).
No service, database or global installation is required.

```bash
python3 scripts/agentport.py pack --target /path/to/project --task ranking-demo --host codex
python3 scripts/agentport.py pack --target /path/to/project --task ranking-demo --host chatgpt --format markdown
python3 scripts/agentport.py search --target /path/to/project --query "validation rules"
```

Use `record --file PATH --task TASK` to preview. Appends require explicit
`--write --base REVISION`. For a new task the base is `new`. Use only reviewed,
non-sensitive input. Nothing is sent to a provider.

## Architecture

One assistant can carry out all five steps with project files and the existing
CLI. [How the checks work](docs/architecture.md)

```mermaid
flowchart TD
    A["1 · Check goal and permissions"] --> B["2 · Select personal and project context"]
    B --> C{"Continue a task?"}
    C -->|Yes| D["Review the exact task and evidence"]
    C -->|No| E["3 · Perform the task"]
    D --> E
    E --> F{"4 · Verify against project criteria"}
    F -->|Failed| G["Correct the affected step"]
    G --> E
    F -->|Evidence missing| H["Report remaining gaps"]
    F -->|Passed| I["5 · Deliver verified results"]
    H --> I
    I -->|Needed and authorized| J["Preview and append a handoff"]
```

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
| `init-project` | create project-level agent context files |
| `audit` | check required files and likely secret leakage |
| `route` | classify candidate context before making it durable |

## Relationship To OpenViking

AgentPort is inspired by the same broad problem space as
[OpenViking](https://github.com/volcengine/OpenViking): agent context is
fragmented, hard to retrieve, and hard to evolve.

OpenViking approaches this as a context database. AgentPort approaches it as a
portable personal work system: Git-friendly files, explicit scopes, shared agent
entrypoints, project templates, and auditable memory evolution.

They can be complementary: AgentPort can define the human-readable source of
truth, while a future OpenViking-style backend could index and retrieve it.

## Status

AgentPort is alpha and intentionally local-first. The first release keeps the
core system simple: Markdown, Git, and Python standard library scripts.

Future stages may add MCP, indexing, visual inspection, or a richer retrieval
backend without replacing the file contracts.

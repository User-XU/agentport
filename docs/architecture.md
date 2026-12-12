# Architecture

## Five responsibilities in one task

A single assistant can handle a task using the project's files and the local CLI.
The assistant checks current evidence before acting. A new client gets only
the material it can actually access.

| Step | Decision | Evidence or action |
| --- | --- | --- |
| 1. Shared rules | What outcome is requested and what is authorized? | Current user request, personal rules and project limits. A prior handoff grants no permission. |
| 2. Context | Which facts can change the decision? | Read the personal sections, add the chosen project's rules and, for continuations, the exact task. Keep raw evidence in its own project. |
| 3. Execution | What can the current assistant do? | Use available tools to make the smallest change that meets the goal. Report any access gap. |
| 4. Verification | Does the result meet the project's checks? | Inspect actual outputs and run project tests. Fix a failed step and rerun the affected checks. Record missing evidence as unknown. |
| 5. Delivery and continuity | What should the user receive, and what needs to survive? | Deliver verified results and limitations. When authorized, preview and append a short handoff against the original revision. Maintain durable knowledge separately. |

For example, a new Work session can read a handoff saying a change is unpublished.
If the current remote already contains that change, report the remote evidence.
Check the active local files separately. A successful export cannot establish that
a different client loaded them. Read-only verification leaves the log unchanged.

## Files and commands

### Entry points

Agent entry files are the first documents an agent reads when it enters a
machine or project.

Purpose:

- point Codex, Claude, Hermes, and similar agents to the same shared rules
- keep agent-specific bootstrap files thin
- avoid duplicating policy text across every agent entrypoint

Machine template:

```text
agent-entry/
  instructions/
  memories/
  init/
```

The repository root contains this `agent-entry/` directly. It is the canonical
source for machine-level bootstrap files. `scripts/agentport.py init-machine` copies
it into a target workspace as `target/agent-entry/`.

Project template:

```text
AGENTS.md
CLAUDE.md
HERMES.md
.agent-context/
```

### Context scopes

The registry is a file-first map of where context belongs.

| Scope | Stored in | Purpose |
| --- | --- | --- |
| `global` | user-managed agent config | thin personal defaults |
| `public` | syncable shared context | cross-agent rules and memories |
| `project` | repository-local `.agent-context/` | project rules and memory |
| `private` | machine-local ignored paths | sensitive state |

The registry is intentionally compatible with Git and Obsidian-like vaults.

### Optional initialization

Initialization scripts create consistent starting structures:

- `scripts/agentport.py init-machine` creates machine-level `agent-entry/`.
- `scripts/agentport.py init-project` creates project-level `.agent-context/` files.
- templates are copied without overwriting by default.

New machines should inherit structure, then recalibrate local tools and paths.

### Review and retention

Evolution is the process of deciding whether a new fact or instruction should be
stored.

The first version is intentionally conservative:

- `scripts/agentport.py route` classifies candidate context into a recommended
  bucket.
- `scripts/agentport.py audit` checks required files and sensitive leakage.
- humans or agents can review recommendations before committing changes.

Later versions can add MCP, search indexes, embeddings, or OpenViking-style
context storage behind the same file contracts.

### Handoff checks

| Check | How to interpret the result |
| --- | --- |
| `context` | Compare the personal revision across projects. Project guidance stays local. A new question has no handoff. |
| `pack --review --prior` | A changed revision requires reviewing the newest evidence. An ambiguous or malformed record stops the handoff. |
| `--expected-head` and `--remote-head` | Compare against an independently observed tip. Different tips alone cannot establish merge status. |
| `record` | Preview first. Use `--write --base` only with authority to append. A conflicting revision requires a new comparison. |

The assistant checks acceptance criteria in the project itself. A stored record,
a successful export, or a passing CLI test alone cannot prove completion.
A commit and a push each require explicit instructions covering that action.

## Why File-First

A file-first system is easier to:

- clone to a new machine
- review in Git
- edit by hand
- use from any agent
- back up without vendor lock-in

Databases can be added later. They should accelerate retrieval, not replace the
governance model.

## Task continuity

The CLI passes explicitly selected roots to context_commands. It reads known
context documents on demand without maintaining a second index. A handoff is
a task-scoped log entry. The handoff module validates exact identity, freshness
on append, format and likely sensitive text. context_io checks relative paths
and serializes local appends. Clients need no shared provider account.
See [handoffs](continuity.md) for examples and limitations.

## Personal context and project boundaries

The read-only context command reads two explicit, marked sections from a personal
directory. Its default output is identical inside and outside repositories.
Projects inherit this layer and retain their own rules. If both a project root
and a task are supplied, only the latest record for that pair is considered. A malformed record
blocks export, even if an older record was valid.
A handoff conveys no new authorization. No client installation, user profile
discovery, background process or provider settings are involved.

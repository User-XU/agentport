# Architecture

## What the next assistant needs

In the [ranking example](../examples/ranking-demo.md), the last assistant
suspects that two teams count impressions differently. A useful handoff names
the open question and the evidence to check. It leaves the next assistant free
to start with a query, a sample or a test.

Three parts of the design matter here.

- **User and project context** supplies preferences and the exact task record.
  The record belongs to a project. The same task name in another directory
  refers to a different investigation.
- **The assistant** chooses a method. If inspecting the query reveals different
  filters, repeating the original calculation adds little. Recompute both rates
  with the same filters instead.
- **Permissions and verification** constrain what the assistant can do and what
  it can claim. A record mentioning publication grants no permission to publish.
  The report needs the counts behind each rate.

These parts cover five responsibilities in 0.5. Shared rules govern the work,
context locates the evidence, the assistant executes the task, checks establish
the result, and a handoff preserves unfinished work when needed.

## Verify the delivered artifact

Give the report to a reader who has never seen the chat. Can they tell which
impressions counted, how missing dwell time was handled, and whether correcting
the denominator changed the result? If any answer lives only in the chat, put
it in the report. A layout test cannot detect a missing denominator.

The CLI can check narrower claims. For example, `context --require-policy`
validates the [policy fields](../SCHEMA.md) before it emits a summary. Different
wording in a marked paragraph can change the personal revision without changing
the policy. A reviewer must still check that the prose agrees with the policy.

## Files and commands

### Entry points

Machine onboarding links to daily instructions once. Daily guidance never calls onboarding. Project setup requires a separate request and explicit target. Ordinary directories need no scaffolding.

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
- `scripts/agentport.py init-project --target PATH` explicitly creates project-level `.agent-context/` files.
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

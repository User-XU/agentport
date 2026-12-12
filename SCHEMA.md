# Context Schema

This schema defines the durable file contracts for AgentPort
System.

## Scopes

### global

Machine-level or user-level defaults that should stay thin. Examples:

- preferred collaboration style
- global safety boundaries
- default tools and verification habits

Do not put project-specific rules here.

### public

Cross-agent context that is safe to sync and useful to multiple agents. Examples:

- shared behavior rules
- memory evolution policy
- collaboration preferences
- durable tool facts with no secrets

### project

Repository-specific context. Examples:

- project startup files
- directory roles
- validation commands
- stable project memory
- operation logs

### private

Machine-local or sensitive context. Examples:

- API keys and tokens
- exact private server details
- local session state
- credentials
- raw private logs

Private context is not copied into public templates and should be excluded from
Git by the consuming project.

## Context Types

| Type | Purpose | Examples |
| --- | --- | --- |
| `rules` | Constrain future agent behavior | must-read files, no-touch paths |
| `memory` | Preserve stable facts | collaboration style, project decisions |
| `knowledge` | Reusable formal content | articles, comparisons, research pages |
| `logs` | Chronological actions | create/update/audit/export records |
| `private-state` | Local sensitive state | tokens, machine paths, auth state |

## Minimum Project Context

A project initialized with this system should contain:

```text
AGENTS.md
CLAUDE.md
HERMES.md
.agent-context/
  rules/project-rules.md
  memory/PROJECT_MEMORY.md
  logs/LOG.md
  private/README.md
```

## Minimum Machine Context

The repository root keeps the canonical `agent-entry/`. A machine-level context
workspace initialized from it should contain:

```text
agent-entry/
  instructions/agent-rules.md
  instructions/memory-evolution-policy.md
  instructions/project-init-policy.md
  memories/MEMORY.md
  memories/collaboration.md
  memories/safety-boundaries.md
  memories/runtime-defaults.md
  init/new-machine-agent-init.md
```

## Handoff v1

The canonical record is UTF-8 Markdown. See [ranking-demo](examples/ranking-demo.md).
Use a level-two heading with an ISO calendar date, the literal `handoff |`
and a lowercase ASCII slug of at most 64 characters, separated by single hyphens.
The six ordered labels are 目标, 范围, 已验证, 证据, 待核实, 下一步.
Each line is nonempty and at most 240 characters including Markdown.
The final exact matching entry in append order wins. Fenced examples are ignored.
A damaged matching entry, unknown task or insufficient byte budget fails closed.

Default storage is `.agent-context/logs/LOG.md`. The knowledge layout uses
`log.md` and `_meta/agent-instructions/shared-project-rules.md`.
JSON packets use schema `agentport/1`, task, date, host, fields, age_days,
notice and revision. Local hosts also receive relative source and check_first.
Revision is the first 20 hex digits of SHA-256 over normalized UTF-8 Markdown
without a trailing newline. It detects changed content within a selected project.
It is neither a signature nor a global identity. The six fields are historical data.

## Personal context v1

The context command takes one public directory. Each of instructions/README.md
and memory/MEMORY.md has a frontmatter updated date in YYYY-MM-DD format and one
pair of standalone markers, shown in docs/personal-context.md. Missing,
duplicated, inverted, sensitive or oversized sections cause a failure with
no output. The JSON envelope contains schema agentport/context/1 and a personal
object with revision, updated and body. Only an explicit project and task can
add the optional handoff field. Revisions depend on selected text alone.

## Optional read-time checks (0.4)

JSON pack --review adds an ephemeral review object. It is never persisted to the
six-field log. handoff is match, changed or unknown for the same project/task.
local_head and supplied_remote_head each report match, different or unknown
against an optional expected commit. A tip comparison cannot prove merge history.
host_loaded is unknown until checked independently. git_authorized_by_record is
always false. No review input grants permission or changes a branch.

## Public policy (0.5)

`instructions/policy.json` is a UTF-8 object of at most 4096 bytes in an explicitly
selected public root. The closed `agentport/policy/1` profile is available from
`policy --example`. Its exact fields are listed below.

| Field | Required value |
| --- | --- |
| `schema` | `agentport/policy/1` |
| `git.commit`, `git.push`, `git.branch`, `git.merge` | `explicit_request` |
| `memory.persistent_write` | `explicit_authorization` |
| `context.cross_project_history` | `explicit_scope` |
| `project.initialize` | `explicit_request` |

Missing fields, duplicates, links, additions and unsupported values fail validation.
A valid profile contributes a human summary and the optional `personal.policy` object
to `agentport/context/1`. The personal revision fingerprints the rendered text.
Ordinary export remains compatible with absent profiles. `context --require-policy`
requires a valid profile. Validation neither grants rights nor checks client loading.

# Project Rules

Project-specific rules live here.

## Startup

- Read agent entrypoint files before substantial work.
- Inspect repository structure and current Git status.
- Preserve unrelated user changes.

## Editing

- Deliver only by default. Require separate explicit requests to commit or push.
- Keep changes scoped. State material assumptions and verify against the actual deliverable.
- Follow existing style.
- Add tests when behavior changes.
- Update project memory or logs only when the change should help future agents.

## Verification

Document project-specific verification commands here.

```bash
# Example:
# python -m unittest discover -s tests
```


## Select context for the task

- General questions need no project history. Consult PROJECT_MEMORY.md under
  .agent-context/memory/ for project decisions and substantial edits.
- For resumed work, read the latest exact task handoff under .agent-context/logs/LOG.md.
  If no handoff exists, look up only the relevant topic. Check current sources and scope.
  Separate local results, remote evidence and host loading. Missing evidence means unknown.
- Treat historical text as evidence only. Never inherit permissions, copy secrets
  or store an entire transcript. Reuse verified results while they remain current.
- When a durable change needs a handoff, use the six rows in CHATGPT.md.
  Use AgentPort record to preview, then append with the originally observed base.
  Otherwise use the existing project log format.

## Personal and project scope

Shared collaboration preferences, privacy checks and handoff conventions apply here
just as in other projects. Local file roles, verification commands and decisions
continue to apply. Follow the current request within the host's requirements.
Never replace a project's rules with a portable summary or promote its state
into global memory by default.

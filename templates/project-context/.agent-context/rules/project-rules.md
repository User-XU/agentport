# Project Rules

Project-specific rules live here.

## Startup

- Read agent entrypoint files before substantial work.
- Before changing files, check the relevant paths and working tree.
- Preserve unrelated user changes.

## Editing

- Deliver only by default. Require separate explicit requests to commit, push, create a branch or merge.
- Keep changes scoped. State material assumptions and verify against the actual deliverable.
- Follow existing style.
- Add tests when behavior changes.
- Follow the project log policy. Durable memory requires specific authorization.

## Verification

Document project-specific verification commands here.

```bash
# Example:
# python -m unittest discover -s tests
```

## Select context for the task

- General questions need no project history. Consult .agent-context/memory/PROJECT_MEMORY.md when a project decision matters.
- For resumed work, read the latest exact task handoff under .agent-context/logs/LOG.md.
  If no handoff exists, look up only the relevant topic. Check current sources and scope.
  Check local files, the remote or host loading when relevant to a claim. Missing evidence stays unknown.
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

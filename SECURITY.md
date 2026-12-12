# Security

AgentPort is designed to reduce accidental context leakage,
but it cannot prove that every file is safe.

## What Must Stay Private

- API keys, tokens, passwords, cookies, and auth headers.
- Private keys and certificates.
- Local app state, session files, caches, and raw private logs.
- Internal server details that should not be synced.
- Machine-specific paths when they reveal sensitive local information.

## Built-In Checks

Run:

```bash
PYTHONDONTWRITEBYTECODE=1 /opt/anaconda3/bin/python scripts/agentport.py audit --target . --json
```

Audit checks required files and likely secret patterns. Treat it as a guardrail,
not a complete security scanner.

## Reporting

If you find a context leakage risk, document:

- where the leak can happen
- which file or workflow is involved
- whether the risk affects generated templates, audit logic, or docs
- a minimal reproduction when possible

## Context boundaries

Review before sharing. A heuristic scan cannot prove that material is safe.
The route command refuses empty or credential-like writes. Inbox entries are
unreviewed, even if safe_to_sync is true. New project templates ignore inbox
and private files except the private README. Check ignore rules in older projects.
The audit skips symlinks, private directories, unreadable encodings, files above
1 MB and unsupported formats. Missing or linked required files fail the audit.
Run against trusted local roots. File checks do not protect against hostile
processes replacing directories concurrently. No command uploads a handoff.

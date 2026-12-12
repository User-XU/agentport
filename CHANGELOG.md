# Changelog

## 0.5.0 · Explicit project setup and policy checks

- Both project setup commands now require `--target`. Opening a folder or reading
  a handoff leaves the folder alone.
- Use `policy --example` to inspect the expected settings. `context --require-policy`
  checks them before exporting any text. Older profiles without a policy still work
  in the default mode.
- Separate one-time setup from daily instructions. Check that a reader can use
  the finished work without the original conversation.

## 0.4.0 · Continuity

- Add optional, read-only handoff and commit comparisons with explicit unknowns.
- Keep existing project logs and Markdown packets compatible.
- Separate delivery from Git authorization. Refresh the three-layer mark.

## 0.3.0 · Personal context

- Add explicit, bounded personal context export with optional scoped handoff.
- Keep project rules in effect across supported agents. Include Work as a portable target.
- Verify independent projects, safe defaults and no cross-project history.

## 0.2.0 · Local working version

- Add exact-task packets, version-checked log appends and bounded reference search.
- Support knowledge vaults, ChatGPT Markdown and three local host entries.
- Refuse sensitive writes, avoid same-second inbox collisions, prune private directories and reject linked context paths.
- Keep existing route, audit and initialization commands.

## 0.1.0 - 2026-05-24

- Renamed the project to AgentPort.
- Reworked README into a formal open-source project landing page.
- Added `README_CN.md` and language switch links.
- Added `docs/assets/agentport-logo.svg`.
- Added `docs/assets/agentport-logo.png` and
  `docs/assets/agentport-social-preview.png` for repository branding.
- Created the first file-first MVP.
- Added canonical `agent-entry/` for machine-level bootstrap.
- Added project `.agent-context/` template with rules, memory, logs, and private
  placeholder.
- Added shared entry files for Codex, Claude, Hermes, and similar agents.
- Added initialization, audit, and memory-routing scripts.
- Added unified `scripts/agentport.py` CLI.
- Added optional `agentport` skill adapter.
- Added tests for project initialization, machine initialization, audit, and
  memory routing.

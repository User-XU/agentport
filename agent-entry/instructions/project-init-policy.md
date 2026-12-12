# Project setup is opt-in

For normal work use the directory as it is. Respect existing entrypoints, project rules and checks. Missing metadata is a valid state. Do not create .agent-context or copy a template on a visit, lookup or resume.

Only an explicit request for project initialization calls for setup. Inspect existing files, preview the selected target with `init-project --target PATH --dry-run`, and preserve existing rules and logs. Use the project's native format when it already has one. Overwriting existing content requires separate authority.

Review placeholders and audit before any authorized sync. Keep raw logs, credentials, local state and private data out of shared files.

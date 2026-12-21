# Workstation Troubleshooting

| Symptom | Check or recovery |
|---|---|
| WSL reports it is not installed | Confirm with `wsl --version` and `wsl --list --verbose`. This was the audit result. Resume installation only after the owner authorizes the system change |
| `docker` is missing or Compose fails | Check `Get-Command docker`, `docker compose version`, and the engine status from the intended shell. Verify the Linux engine and WSL integration after installation |
| WinGet launcher cannot start | Verify in a normal owner terminal with `winget --version`. Use trusted vendor ZIPs for supported portable tools. The audited sandbox could not execute the alias |
| Codex CLI warns about Windows temporary PATH aliases | Check `codex --version` and `codex mcp --help` in the user's terminal. Use an explicit executable path for project-local launches when required |
| GitHub CLI is not on PATH | Use the versioned full path documented in [toolchain](toolchain.md). Keep authentication separate |
| WSL filesystem is slow or file watching is unreliable | Use a separate Linux filesystem clone with Git synchronization. Recreate environment-specific caches in that clone |
| npm or PyPI times out | Check the correct registry with a small metadata request. Prefer approved caches or mirrors and retain digest verification |
| Docker registry returns 403 | Recheck host, network policy, and permitted registry or domestic mirror. An HTTP probe alone does not establish pull access |
| A tool or MCP is absent in a new agent | Read [agent setup](agent-setup.md), check settings discovery for that version, and start a fresh session. Use the documented CLI or official docs fallback |
| Browser MCP cannot launch | Check the approved executable, isolated profile, local dev origin, and MCP startup output. Use the agent's built-in browser or project Playwright tests when available |
| GitHub MCP rejects requests | Check whether authorization was granted and whether the selected token is scoped to the intended repository with read-only permissions. Keep tokens out of logs and examples |

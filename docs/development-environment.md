# Development Environment

## Windows audit

Observed on 2026-12-21 from PowerShell in the Windows clone at `D:\aha-temp\platform`. The kernel reported `10.0.26300.0` on x64. The sandbox denied a CIM query for the OS edition.

| Area | Observation |
|---|---|
| Repository | `git rev-parse --show-toplevel` resolved to the D: clone. Branch `main` was clean initially at `64b099d`; `origin/main` is the recorded upstream |
| WSL | `wsl.exe --version` and `wsl.exe --list --verbose` reported that WSL is not installed |
| Docker and Compose | `docker` was missing from PATH and the standard Docker Desktop install directory was absent. Docker Engine and Compose v2 could not be exercised |
| Package manager | The WinGet launcher exists, but this shell could not start it. The Node, npm, pnpm, Python, and uv checks succeeded |
| Browser | Edge and Chrome executables were present at their standard installation paths |
| Agent | Codex Desktop package 26.1215.5372.0 ships `codex-cli 0.179.0-alpha.5.1`. Its CLI could report its version and MCP help. The sandbox denied writes for temporary PATH aliases |
| Network | GitHub HTTPS refs, the GitHub API, npm metadata for both MCP packages and Repomix, and the Ubuntu archive were reachable. The PyPI index returned HTTP 200 but the large response hit the request timeout. Docker Hub returned HTTP 403, so pulls remain unverified. Context7 returned HTTP 405 for a GET to its MCP endpoint |
| Owner decision | Defer new WSL2, Ubuntu, and Docker Desktop installation. Continue workstation preparation without Administrator changes or a reboot |

Registry checks are a point-in-time result from this Windows session. Redo access checks from the target Iranian network before relying on external services.

## Target workstation layout

Use Ubuntu under WSL2 and Docker Desktop with Linux containers. See the [Microsoft WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install) and [Docker WSL 2 backend guide](https://docs.docker.com/desktop/features/wsl/). Workstation software, settings, credentials, and caches remain local. The repository holds documentation, tool requirements, and future lockfiles.

When the owner authorizes installation, verify virtualization support and Docker Desktop licensing and availability, install WSL and the approved Ubuntu distribution, and verify `wsl --list --verbose` reports VERSION 2 for Ubuntu. Enable the Linux engine and Ubuntu integration in Docker Desktop, then check `docker info --format '{{.OSType}}'` returns `linux` and `docker compose version` reports v2 from the shell the agent will use. Start with a permitted test image and test pull and startup from that shell. Coordinate any reboot with the owner.

Use `/mnt/d/aha-temp/platform` to read the existing checkout from WSL. For workloads with frequent filesystem operations, prefer a clone on the Linux filesystem and synchronize changes via Git. Use separate virtual environments, node_modules, and package stores for Windows and Linux.

See the [toolchain](toolchain.md), [MCP guide](mcp-servers.md), and [troubleshooting](troubleshooting.md).

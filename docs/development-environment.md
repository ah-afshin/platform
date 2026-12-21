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
| Initial owner decision | Defer WSL2, Ubuntu, and Docker Desktop installation during the first audit |

Registry checks are a point-in-time result from this Windows session. Redo access checks from the target Iranian network before relying on external services.

## Docker and PostgreSQL installation attempt

On 2026-12-21, the owner requested Docker and the PostgreSQL needed by the development stack. The session was not elevated and `wsl --status` reported that WSL was absent. The intended installation was per-user Docker Desktop, with PostgreSQL supplied by an official Linux container. PostgreSQL on the Windows host would be redundant for the Compose workflow.

| Check | Result |
|---|---|
| WSL engine | The owner approved WSL2 activation. The elevated Microsoft installer returned exit code 0 and `wsl --version` reported WSL 3.0.5.0 and kernel 6.18.58.1-1. `wsl --status` reported default version 2 and that WSL2 could not yet start |
| Ubuntu 24.04 | A follow-up `wsl --install --distribution Ubuntu-24.04 --web-download --no-launch` reported that changes take effect after a restart. `wsl --list --verbose` still reported no distributions. After the authorized restart, recheck WSL status and distribution registration before retrying. If WSL2 still reports a virtualization error, verify the Virtual Machine Platform component and firmware settings |
| Docker Desktop installer | The default installer URL and the checksum URL for the Windows x64 4.103.0 release returned HTTP 403. The versioned download stopped before executing any installer |
| Microsoft Store package | `winget --version` worked outside the sandbox. The read-only lookup for package `XP8CBJ40XLBWKX` stopped at the Store source agreements |
| Linux fallback | The official Docker Engine Ubuntu repository returned HTTP 403 from PowerShell. The official Microsoft WSL release API, Ubuntu 24.04 archive metadata, and Ubuntu's Compose package listing returned HTTP 200. If WSL2 is ready, check the candidate versions and availability of Ubuntu-maintained `docker.io` and `docker-compose-v2` from inside the distribution |
| PostgreSQL container | Docker Hub's registry returned HTTP 403. No image was pulled and no container or SQL check ran |

### Post-restart continuation

Windows restarted successfully on 2026-12-21 at 04:45:37 local time. After reboot, `wsl --status` reported default version 2 without the earlier WSL2 virtualization error. The first check found no registered distributions. Running `wsl --install --distribution Ubuntu-24.04 --web-download --no-launch` then succeeded, and `wsl --list --verbose` listed `Ubuntu-24.04` with version 2.

The running distribution reported Ubuntu 24.04.5 LTS and kernel `6.18.58.1-microsoft-standard-WSL2`. Ubuntu's APT repositories provided `docker.io` and `docker-compose-v2`. Docker client and server both reported 29.1.3, the daemon reported `linux x86_64`, and the Compose plugin reported `2.40.3+ds1-0ubuntu1~24.04.1`. The first stdin-only Compose configuration check needed an explicit project name. Use `docker compose -p platform-workstation-smoke -f - config --quiet` for that check. The package created the standard Docker group. Setup did not add any users to it.

- Compose configuration validation passed with the explicit project name. A one-shot Compose container assembled from Ubuntu's verified `busybox-static` package ran with networking disabled and a read-only filesystem. It printed `compose-local-container-ok`. The test container and local smoke image were removed. The BusyBox package was downloaded for the test without installing it in Ubuntu.
- Inside WSL, a probe of Docker Hub returned HTTP 403. The engine's pull of `postgres:17-bookworm` also failed, with an IPv6 network-unreachable error while resolving the image reference. No Postgres container image was pulled. Docker Desktop is not installed and the Ubuntu engine is the verified local route.
- Ubuntu's `postgresql-16` package installed PostgreSQL 16.16 as a native development fallback inside WSL. Its default `16/main` cluster accepted connections on the local Unix socket at port 5432, `SELECT 1` returned `1`, and `SHOW listen_addresses` returned `localhost`. No application database, network forwarding, or Windows PostgreSQL service was configured. This smoke check does not satisfy the later Compose-based PostgreSQL acceptance criteria or select the project database version.

To recheck the setup from PowerShell, run `wsl -d Ubuntu-24.04 -u root -- docker version`, `wsl -d Ubuntu-24.04 -u root -- docker compose version`, and `wsl -d Ubuntu-24.04 -u root -- runuser -u postgres -- psql -X -Atc "SELECT 1"`. For project work, finish Ubuntu's normal first-run user setup and use that account. The Linux packages can be maintained through APT. See the [Ubuntu Docker packages](https://packages.ubuntu.com/noble-updates/docker.io) and [Ubuntu PostgreSQL guide](https://documentation.ubuntu.com/server/how-to/databases/install-postgresql/).

### PLT-001 workstation preflight

On 2026-12-21 at baseline `10b380c`, Docker Engine 29.1.3, Compose 2.40.3, and the native PostgreSQL cluster were reachable inside Ubuntu on WSL2. The public ECR copy of the official PostgreSQL image resolved its manifest, but its layer download failed. PyPI and npm returned HTTP 200 to HEAD requests on a Django wheel and a Next.js tarball from the same WSL environment. These were availability probes without application version pins or dependency installation.

The local test used [Canonical Ubuntu Base 24.04.5 amd64](https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/). The Ubuntu CD Image key in the system keyring verified `SHA256SUMS.gpg`, and `sha256sum --check` verified the archive before import. The locally built `platform-preflight/postgresql:16-noble` image installed PostgreSQL 16.16 from Ubuntu APT and has image ID `sha256:45c6d46a1a434c0438bcf62aa526a45d083e33988d1854228aad31d17ac60ca7`.

A disposable Compose project used the local image with pull disabled, networking disabled, no published ports, and a named volume. It passed `pg_isready` and `SELECT 1`. The test wrote a marker, stopped the service, confirmed loss of access, ran `docker compose down` with the volume preserved, brought the service back, and read the marker. The disposable container and volume were removed afterward. The two local images remain available for the workstation. The temporary build used the legacy Docker builder for this check only.

The workstation is ready to start PLT-001 locally. The preflight image has no application credentials or networked database setup. PLT-001 will choose supported application images and runtime versions, configure and test the actual API and web stack, and establish a reproducible image source for a clean checkout and CI.

Use the [Docker Desktop Windows installation guide](https://docs.docker.com/desktop/setup/install/windows-install/), [release notes and checksums](https://docs.docker.com/desktop/release-notes/), and [official Postgres image](https://hub.docker.com/_/postgres). When a permitted installer source and Linux backend are available, verify the installer signature and published checksum, install Docker for the current user, and verify the Linux engine and the `docker compose` plugin. Then run a disposable PostgreSQL container with no published port and use `pg_isready` and `psql` with `SELECT 1` inside the container. Record the image tag, digest, and observed DB version. Choose the supported project version separately when PLT-001 pins its toolchain.

## Target workstation layout

Use Ubuntu under WSL2 and Docker Desktop with Linux containers. See the [Microsoft WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install) and [Docker WSL 2 backend guide](https://docs.docker.com/desktop/features/wsl/). Workstation software, settings, credentials, and caches remain local. The repository holds documentation, tool requirements, and future lockfiles.

For the WSL2 route, verify virtualization support and Docker Desktop licensing and availability. Where Ubuntu is used for project commands, verify `wsl --list --verbose` reports VERSION 2 and enable its Docker Desktop integration. Check that `docker info --format '{{.OSType}}'` returns `linux` and `docker compose version` reports the installed Compose plugin version from the shell the agent will use. Coordinate any reboot with the owner.

Use `/mnt/d/aha-temp/platform` to read the existing checkout from WSL. For workloads with frequent filesystem operations, prefer a clone on the Linux filesystem and synchronize changes via Git. Use separate virtual environments, node_modules, and package stores for Windows and Linux.

See the [toolchain](toolchain.md), [MCP guide](mcp-servers.md), and [troubleshooting](troubleshooting.md).

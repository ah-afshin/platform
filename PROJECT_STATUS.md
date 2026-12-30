# Project Status | Design Baseline 1.0

| Item | Status |
|---|---|
| Stage | PLT-001 merged and CI verified; PLT-002 implementation active |
| Observation | 2026-12-21, Windows x64, `D:\aha-temp\platform`, branch `main`, baseline `64b099d`. Working tree was clean before this documentation change |
| Software | Next.js Persian status page, Django/DRF health API, PostgreSQL, local Compose and test configuration. A GitHub Actions workflow is present and awaits a remote run |
| Current decisions | [Decision log](docs/decisions.md) |
| Current work | [PLT-002](docs/tasks/PLT-002.md), owner-authorized implementation on `codex/PLT-002-course-catalog`, from main `89cdb62`; owner-provided untracked specification preserved |
| Next application task | Finish PLT-002 slices A, B and C and educational walkthroughs; PLT-003 remains outside scope |
| Workstation evidence | [Environment audit](docs/development-environment.md), [toolchain](docs/toolchain.md), [agent setup](docs/agent-setup.md), and [MCP verification](docs/mcp-servers.md) |

The two historical source attachments are referenced in [sources](docs/sources.md), and were absent from the baseline clone. An early cloud prototype was separate from this repository. Its test results and implicit decisions are excluded from the project baseline. Import requires a specific owner request and independent review.

## Preparation checkpoint

- Translated the initial Markdown package in place and adopted English for repository documents. Persian RTL remains a product requirement.
- Added the seven environment guides under `docs/`, updated the entry points and skill index, and added optional VS Code recommendations and a Git ignore rule for local Codex settings.
- Installed eight pinned third-party skill folders and verified their entry filenames and front matter. The installed skill scripts and hooks were not executed.
- Installed GitHub CLI 2.108.0 from its verified official archive in a dedicated local directory. Installed Context7 4.9.15 and Playwright MCP 0.0.88 using npm with lifecycle scripts disabled. The two servers passed representative stdio checks. Codex listed the project-scoped Context7 entry as enabled and Playwright and GitHub as disabled.
- Documentation self-review verified all 32 baseline paths were retained, 27 files with Persian prose were translated, 95 relative links in 39 Markdown files resolved, seven repository skill manifests matched their directories, and the optional VS Code recommendations parsed as JSON. `git diff --check` passed. No independent review was performed.
- The owner deferred WSL2, Ubuntu, and Docker setup. Linux CLI installations, application tests, Compose, and remote CI were skipped. GitHub MCP has a disabled read-only configuration pending explicit account authorization and a working endpoint. A live read has not been verified.

## Pre-implementation checkpoint

On 2026-12-21, a documentation self-review on `main` at `ffa4d43` recorded findings in the [pre-implementation review](docs/pre-implementation-review.md) and linked it from the reference map. Docker and the standalone Compose command were still absent from the current PowerShell command lookup. The task, acceptance criteria, and business contracts remain as written pending owner decisions. No application checks were run.

## Workstation installation checkpoint

On 2026-12-21, from the Windows checkout on `main` at `1af18c8`, the owner requested Docker and PostgreSQL preparation and approved activation of WSL2. The WSL installer returned exit code 0, and WSL 3.0.5.0 with kernel 6.18.58.1-1 was verified. WSL defaults to version 2, but the follow-up Ubuntu install reported that the changes require a restart. No Linux distribution was registered at the last check. The official Docker Desktop and Docker Engine download endpoints and Docker Hub registry returned HTTP 403. The Microsoft Store lookup required source agreements. PostgreSQL is planned as an official development container, with the exact project version to be pinned in PLT-001. See the [installation record](docs/development-environment.md#docker-and-postgresql-installation-attempt) for the network evidence and remaining engine and SQL checks.

## Restart point

On 2026-12-21 at baseline `10b380c`, Windows restarted with owner authorization at 04:45:37 local time. Ubuntu 24.04.5 LTS was installed under WSL2. Docker Engine 29.1.3 and Compose 2.40.3 ran a disposable container from a locally assembled image. The official PostgreSQL image pull failed. Ubuntu's native PostgreSQL 16.16 fallback accepted local connections and returned `1` to `SELECT 1`. The [workstation installation record](docs/development-environment.md#post-restart-continuation) contains the detailed evidence and remaining registry blocker. PLT-001 remains planned at the owner's direction. Workstation-specific files and tools stay outside Git.

## Readiness checkpoint

On 2026-12-21 at baseline `10b380c` on `main`, [workstation preflight](docs/development-environment.md#plt-001-workstation-preflight) passed for a PostgreSQL container built from signed and checksum-verified Ubuntu Base and Ubuntu APT packages. Compose passed SQL, interruption, recovery, and named-volume preservation. PyPI and npm package artifact endpoints responded successfully from WSL. The public registry layer download still failed. The local preflight does not set project versions or satisfy product acceptance. No application scaffold, test suite, or CI workflow exists yet.

## PLT-001 local delivery checkpoint

On 2026-12-21, the owner-authorized scaffold at `acd67ba` added `apps/api`, `apps/web`, `compose.yaml`, `infrastructure/`, and dependency locks. The PowerShell and WSL [runbook](docs/local-development.md) covers setup, development, checks, smoke, and shutdown. The local build, two migrations, three Python tests, web checks, and Windows Playwright runs passed. Real DB loss left liveness at 200 and changed readiness to 503 with the Persian outage message, then recovery returned readiness to 200. Compose shutdown preserved migration records. The Linux browser CDN returned HTTP 403, so the same browser spec ran against the WSL-hosted stack using Edge on Windows. The read-only GitHub Actions workflow is configured and remote CI is unverified. Resume from the [task evidence](docs/tasks/PLT-001.md#evidence) before proceeding to the catalog milestone.

## Update contract

### PLT-001 reconciliation, 2026-12-31

Read-only GitHub API inspection confirmed PR #1 merged on 2026-12-22 at `89cdb6228609e13c788f74f52d8c2158550bfba4`. [PR CI](https://github.com/ah-afshin/platform/actions/runs/51120459076) at `ad97ba5` and [main CI](https://github.com/ah-afshin/platform/actions/runs/51157288606) at `89cdb62` both report `completed/success`. Remote main was independently checked with `git ls-remote`. Earlier checkpoints above describe historical observations, including the Chromium failure; they are not current blockers. No deployment is claimed. The isolated PLT-001 reproduction and PLT-002 evidence are tracked in the task sheets.

Replace this summary after each material change. Record the task ID, status, actual date, branch, verifiable baseline, changed paths, checks run and skipped, blockers, residual risk, and one next step. Keep long history in Git and task sheets. Use observed commit IDs.

# Project Status | Design Baseline 1.0

| Item | Status |
|---|---|
| Stage | PLT-002 merged and CI verified; PLT-003 authorized, environment feasibility in progress |
| Observation | 2026-12-31 (Asia/Tehran), Windows x64 / Ubuntu 24.04 WSL, `D:\aha-temp\platform`, branch `codex/PLT-002-course-catalog`, code checkpoint `9ec82a0`, from main `89cdb62` |
| Software | Persian status and catalog pages, Django/DRF health and read catalog APIs, PostgreSQL, staff admin, generated OpenAPI/TypeScript and extended shared CI path. PLT-001 remote CI passed; PLT-002 PR and main CI independently verified successful |
| Current decisions | [Decision log](docs/decisions.md) |
| Current work | [PLT-003](docs/tasks/PLT-003.md), branch `codex/PLT-003-identity-accounts`, baseline `1227c7b` |
| Next application task | Owner authorized PLT-003 local identity/accounts implementation; UI-001 deferred; no push, PR, deployment or PLT-004 |
| Workstation evidence | [Environment audit](docs/development-environment.md), [toolchain](docs/toolchain.md), [agent setup](docs/agent-setup.md), and [MCP verification](docs/mcp-servers.md) |

The two historical source attachments are referenced in [sources](docs/sources.md), and were absent from the baseline clone. An early cloud prototype was separate from this repository. Its test results and implicit decisions are excluded from the project baseline. Import requires a specific owner request and independent review.

## Historical local restart point: PLT-002

Three local implementation commits: `32443a1` (A), `1a6ae8e` (B), `9ec82a0` (C). Final evidence below is for the source committed at `9ec82a0`; the completion record is a subsequent documentation-only change. No push, PR publication, merge or deployment occurred for PLT-002.

Fresh migration, preserved PLT-001 upgrade, marker-preservation upgrade script, 22 PostgreSQL Python tests, six Vitest component tests, production web build, Ruff/mypy/web checks, migration drift and deterministic generated-contract checks passed. Deliberately stale and missing generated files were rejected with the designated drift exit code. Eleven Edge/Playwright test executions passed on real WSL services: eight catalog cases at 360/1280 px and three PLT-001 health cases across DB readiness, outage and recovery. The fresh SSR probe verified price changes, withdrawal and concealed metadata; DEBUG=False admin login/CSS returned 200. The original API smoke script also observed live=200 and ready=200/503/200.

Linux Chromium download failed with the provider's geographic HTTP 403. The extended Linux browser scripts and PLT-002 GitHub Actions run remain unexecuted; Windows Edge exercised byte-identical specs using the same pinned Playwright 1.66.1. An independent review was not obtained. See task evidence for commands, initial failures and exact limitations.

The successful synthetic `plt002-acceptance` stack is healthy at web port 3025 and API port 8025; keep a WSL development shell open while inspecting it. Other task-created test containers were stopped with volumes preserved. No usable staff user or password was seeded; provision one interactively as documented. The [onboarding index](docs/onboarding/README.md), retrospective PLT-001 walkthrough, PLT-002 walkthrough and template are now part of milestone Definition of Done.

All checkpoints below are historical observations. They do not replace the current restart point or the reconciled task evidence.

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

## Historical workstation restart point

On 2026-12-21 at baseline `10b380c`, Windows restarted with owner authorization at 04:45:37 local time. Ubuntu 24.04.5 LTS was installed under WSL2. Docker Engine 29.1.3 and Compose 2.40.3 ran a disposable container from a locally assembled image. The official PostgreSQL image pull failed. Ubuntu's native PostgreSQL 16.16 fallback accepted local connections and returned `1` to `SELECT 1`. The [workstation installation record](docs/development-environment.md#post-restart-continuation) contains the detailed evidence and remaining registry blocker. PLT-001 remains planned at the owner's direction. Workstation-specific files and tools stay outside Git.

## Readiness checkpoint

On 2026-12-21 at baseline `10b380c` on `main`, [workstation preflight](docs/development-environment.md#plt-001-workstation-preflight) passed for a PostgreSQL container built from signed and checksum-verified Ubuntu Base and Ubuntu APT packages. Compose passed SQL, interruption, recovery, and named-volume preservation. PyPI and npm package artifact endpoints responded successfully from WSL. The public registry layer download still failed. The local preflight does not set project versions or satisfy product acceptance. No application scaffold, test suite, or CI workflow exists yet.

## PLT-001 local delivery checkpoint

On 2026-12-21, the owner-authorized scaffold at `acd67ba` added `apps/api`, `apps/web`, `compose.yaml`, `infrastructure/`, and dependency locks. The PowerShell and WSL [runbook](docs/local-development.md) covers setup, development, checks, smoke, and shutdown. The local build, two migrations, three Python tests, web checks, and Windows Playwright runs passed. Real DB loss left liveness at 200 and changed readiness to 503 with the Persian outage message, then recovery returned readiness to 200. Compose shutdown preserved migration records. The Linux browser CDN returned HTTP 403, so the same browser spec ran against the WSL-hosted stack using Edge on Windows. The read-only GitHub Actions workflow is configured and remote CI is unverified. Resume from the [task evidence](docs/tasks/PLT-001.md#evidence) before proceeding to the catalog milestone.

## Update contract

### PLT-001 reconciliation, 2026-12-31

Read-only GitHub API inspection confirmed PR #1 merged on 2026-12-22 at `89cdb6228609e13c788f74f52d8c2158550bfba4`. [PR CI](https://github.com/ah-afshin/platform/actions/runs/51120459076) at `ad97ba5` and [main CI](https://github.com/ah-afshin/platform/actions/runs/51157288606) at `89cdb62` both report `completed/success`. Remote main was independently checked with `git ls-remote`. Earlier checkpoints above describe historical observations, including the Chromium failure; they are not current blockers. No deployment is claimed. The isolated PLT-001 reproduction and PLT-002 evidence are tracked in the task sheets.

Replace this summary after each material change. Record the task ID, status, actual date, branch, verifiable baseline, changed paths, checks run and skipped, blockers, residual risk, and one next step. Keep long history in Git and task sheets. Use observed commit IDs.

## PLT-003 kickoff reconciliation

Remote main matches local baseline `1227c7bfe6b35af99e70b0e90a7e00a7d030745d`. PLT-002 PR/main CI were independently read as completed/success; see its task reconciliation. Owner approved Keycloak email verification/recovery with Mailpit only in local development and isolated CI. Production channel/provider remain undecided. UI-001 is deferred. Existing untracked owner task is retained. Earlier local-only restart statements are historical.

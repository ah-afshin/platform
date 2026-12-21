# Project Status | Design Baseline 1.0

| Item | Status |
|---|---|
| Stage | English design package and local AI-assisted development environment preparation |
| Observation | 2026-12-21, Windows x64, `D:\aha-temp\platform`, branch `main`, baseline `64b099d`. Working tree was clean before this documentation change |
| Software | Design documents and agent workflows only. Application code, database, Dockerfile, executable CI, and deployments are planned |
| Current decisions | [Decision log](docs/decisions.md) |
| Current work | WSL installed for workstation preparation. Docker installer and PostgreSQL image access are blocked on the observed network |
| Next application task | [PLT-001](docs/tasks/PLT-001.md), planned and awaiting explicit implementation authorization |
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

After the owner-authorized Windows restart, verify WSL2 and Ubuntu registration, then continue with the [workstation installation record](docs/development-environment.md#docker-and-postgresql-installation-attempt). Review the [PLT-001 kickoff findings](docs/pre-implementation-review.md#resolve-when-starting-plt-001), record the selected environment and applicable decisions, and obtain explicit implementation authorization. Provider selection, media server capacity, and domain selection are not prerequisites for that task. Workstation-specific files and tools stay outside the Git record, with their reproducible setup in the guides.

## Update contract

Replace this summary after each material change. Record the task ID, status, actual date, branch, verifiable baseline, changed paths, checks run and skipped, blockers, residual risk, and one next step. Keep long history in Git and task sheets. Use observed commit IDs.

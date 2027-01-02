# Project Status | Design Baseline 1.0

| Item | Status |
|---|---|
| Stage | PLT-003 local implementation and corrective review complete; real Linux identity/outage recheck passed; new remote CI pending |
| Observation | 2027-01-02 (Asia/Tehran), Windows x64 / Ubuntu 24.04 WSL, `D:\aha-temp\platform`, branch `codex/PLT-003-identity-accounts`, corrective application checkpoint `57a9592`, from merged main `1227c7b` |
| Software | Persian status/catalog/account/teaching pages, Django/DRF public APIs, isolated public sessions, staff invitations and TeachingAssignment, optional real local Keycloak/Mailpit, PostgreSQL and generated contracts. PLT-001 remote CI passed; PLT-002 PR and main CI independently verified successful |
| Current decisions | [Decision log](docs/decisions.md) |
| Current work | [PLT-003](docs/tasks/PLT-003.md), branch `codex/PLT-003-identity-accounts`, baseline `1227c7b` |
| Next application task | Owner review of local commits, then separately authorized remote CI/publication. UI-001 deferred; no push, PR, deployment or PLT-004 |
| Workstation evidence | [Environment audit](docs/development-environment.md), [toolchain](docs/toolchain.md), [agent setup](docs/agent-setup.md), and [MCP verification](docs/mcp-servers.md) |

The two historical source attachments are referenced in [sources](docs/sources.md), and were absent from the baseline clone. An early cloud prototype was separate from this repository. Its test results and implicit decisions are excluded from the project baseline. Import requires a specific owner request and independent review.

## Current restart point: PLT-003

Local identity/accounts and scoped teaching are implemented. Real Windows Edge against WSL services passed verified registration, captured recovery, stable UUID, cookie isolation, local logout/SSO, two instructor invitations/assignments, cross-offering denial, immediate revocation and suspension. The shared check passed 41 PostgreSQL tests (including independent-connection races), six component tests, strict types/lint, migration drift and generated-contract checks. A populated PLT-002 baseline upgrade preserved staff, authored catalog IDs/content and publication history. Core-only catalog/health browser and outage checks passed unchanged.

Use [task evidence](docs/tasks/PLT-003.md), [walkthrough](docs/walkthroughs/PLT-003.md), [runbook](docs/local-identity.md), [self-review](docs/reviews/PLT-003.md) and [handoff](docs/handoffs/PLT-003.md), not historical session summaries. Local commits separate environment, backend, teaching UI/authorization and acceptance/handoff. Production contact/provider remain undecided. No staff SSO, public staff principals, purchases, theme migration or PLT-004 was added.

The direct Chromium download was confirmed to redirect to Google Storage and return403. A verified, exact-version official Microsoft Playwright image now supplies the Linux browsers. Real Linux identity acceptance, canonical issuer/callback routing, catalog tests and the original health outage/recovery assertions passed. The workflow is configured but new remote CI is not run because publication is not authorized. Both independently reproduced P2 races are fixed in `57a9592`: staff status changes preserve concurrent contact/eligibility, and invitations recheck expiry after acquiring the lock. Both regressions first failed against the old code; the corrected full check passed **46 PostgreSQL tests**, six component tests, strict mypy (49 source files), lint/format and schema drift checks. A separate read-only re-review passed **20 focused PostgreSQL tests** and closed both findings; see the [independent review](docs/reviews/PLT-003-independent.md). Real identity is not claimed from mock tests.

A fresh Linux browser rerun exposed a test ordering race around artificial cookie expiry: `waitForURL` could finish on the unchanged account URL before the SSO round trip and session-renewing page requests finished. Waiting for the final teaching response before expiring the cookie preserves the 401 and stable-UUID assertions. Test correction `df3a12a` passed the diagnostic scenario in14.9s and the final rebuilt-image scenario in14.8s. The full identity smoke exited0, including actual Keycloak outage, fail-closed login, preserved public catalog/liveness and restart discovery. The final image also passed `pnpm check` and the production build. Independent read-only review found no new P1/P2 or weakened assertions in that test delta. No application auth behavior or visual theme changed for it.

The accepted synthetic stack is `plt003-identity-utf8` on 3033/8033, Keycloak 8080 and Mailpit 8125. Keep its original restricted external secrets and volumes. The Linux core-only regression stack is `plt003-linux-regression` on3037/8037; the earlier Edge stack `plt003-regression` on3035/8035 is preserved. All PLT-002 stacks were preserved. See handoff for exact local overrides and restart constraints. No known local P1/P2 or Linux artifact blocker remains. Remote CI and production decisions remain outstanding; PLT-004 has not started.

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

## PLT-003 slice D completion record

Slice D local acceptance and documentation are complete for review. The previously outstanding final frontend/component check and final guarded populated-baseline upgrade both returned exit 0. Final real Edge acceptance passed with byte-identical tracked spec, including browser-cookie expiry. The local slice D commit records acceptance/CI scripts, walkthrough and handoff; locate it by `test(PLT-003): finalize identity acceptance and handoff (slice D)` in Git history. The A–C implementation checkpoint above remains an observed source reference, not a claim that no later local commit exists. Linux container-browser acquisition, new remote CI and independent authorization review remain unverified/open; production messaging is undecided. No push, PR or deployment occurred.

## Current Linux/security follow-up, 2027-01-01

Linux browser acquisition and actual container execution are now verified via the official exact-version MCR image. Final Linux real identity acceptance passed in8.9s plus actual provider outage/restart; catalog8cases passed, and the unchanged health3phases passed after correcting per-API local DNS retry bounds. The final cache gate accepts valid pinned content and rejects a corrupt manifest under optimized Python. The separate independent review is completed, not approved: two P2 authorization/data races are still open; a follow-up static review of the infrastructure delta found no additional P1/P2. No authorization source fixes were included. New remote CI remains unrun; no push, PR or deployment occurred.

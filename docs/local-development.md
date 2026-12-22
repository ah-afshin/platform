# PLT-001 Local Development

Ubuntu 24.04 on WSL2 or Linux x86_64 is the supported path for this slice. It needs Docker Engine, Compose, Buildx, curl, gpgv, and the Ubuntu archive keyring. Run commands from the repository root. Start a WSL shell with `wsl.exe -d Ubuntu-24.04 --cd /mnt/d/aha-temp/platform` from PowerShell, or run the explicitly prefixed equivalents below. This setup uses the verified Canonical Ubuntu Base archive, Ubuntu packages, the checksummed Node release, PyPI, and npm. It can build without Docker Hub. The Playwright image separately needs access to Playwright's browser CDN.

| Runtime | Version and support |
|---|---|
| Docker base | Ubuntu Base 24.04.5 amd64, verified with Canonical's signature and a pinned archive SHA-256. APT resolves current Ubuntu 24.04 security packages |
| Python | Ubuntu's 3.12 line, tested with 3.12.3 plus Ubuntu backports. [Python 3.12 upstream security support](https://peps.python.org/pep-0693/) runs through October 2028 |
| Django and DRF | Django 5.2.20 LTS and DRF 3.18.3, locked by uv 0.12.21. [Django 5.2 extended support](https://www.djangoproject.com/download/) ends April 2028 |
| PostgreSQL | Ubuntu's 16 line, tested with 16.16. [PostgreSQL 16 upstream support](https://www.postgresql.org/support/versioning/) runs through November 9, 2028 |
| Node.js and Next.js | Node.js 24.21.0 LTS, Next.js 16.5.3 and React 19.3.1, locked by pnpm 11.24.0. [Node 24 support](https://github.com/nodejs/Release/blob/main/schedule.json) ends April 30, 2028. [Next.js 16](https://nextjs.org/support-policy) is Active LTS as of the implementation date and the upstream policy sets two years from the initial release for the standard support window |

## Local setup

Copy `.env.example` to `.env`. Replace both placeholders with independently generated local values such as the output of two `openssl rand -hex 32` calls. Keep the file outside Git and avoid reusing account or production credentials. Compose passes the values only to the API and database. PostgreSQL creates an application role without superuser or database-creation privileges, plus a separate test database. Set `WEB_PORT` and `API_PORT` in `.env` when the defaults conflict.

All commands below use the same Compose project `plt001`. Run from an account authorized to use the Docker socket. On the audited workstation, these commands were exercised as WSL root. A regular Ubuntu user can instead invoke the Docker commands and wrapper scripts with `sudo`. Use a separate Compose project and different host ports for concurrent work.

| Step | Linux or WSL shell |
|---|---|
| Setup | `sh infrastructure/import-ubuntu-base.sh`, then `docker compose -p plt001 build`, then `docker compose -p plt001 up -d --wait db`. Apply migrations with `docker compose -p plt001 run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput` |
| Dev | `docker compose -p plt001 up -d --wait db api web`. The builds and server start from the tracked source. After changes, build the changed service and rerun `up` |
| Check | `sh infrastructure/check.sh plt001` runs Python formatting, lint, type, Django and test checks plus web formatting, lint, and types. `docker compose -p plt001 build web` runs the web production build |
| Test | `docker compose -p plt001 build api-check && docker compose -p plt001 run --rm --no-deps api-check uv run --no-sync pytest --reuse-db`. For the browser, first start the stack with the Dev command, then run `docker compose -p plt001 --profile smoke build browser && docker compose -p plt001 run --rm --no-deps browser` |
| Smoke | `docker compose -p plt001 --profile smoke build browser`, then `sh infrastructure/smoke.sh plt001`. It checks the running stack, stops the project's DB, checks the outage, and restores the DB |
| Down | `docker compose -p plt001 down` stops containers and preserves the named volume |

From PowerShell in the Windows checkout, use the commands below. The explicit `-u root` selects Ubuntu's root user without elevating PowerShell on Windows.

~~~powershell
$wslProject = "/mnt/d/aha-temp/platform"
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- sh infrastructure/import-ubuntu-base.sh
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 build
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 up -d --wait db
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 up -d --wait db api web
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- sh infrastructure/check.sh plt001
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 run --rm --no-deps api-check uv run --no-sync pytest --reuse-db
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 --profile smoke build browser
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- sh infrastructure/smoke.sh plt001
wsl.exe -d Ubuntu-24.04 -u root --cd $wslProject -- docker compose -p plt001 down
~~~

Open `http://localhost:3000` for the Persian page. The API's development-only loopback endpoints are `http://localhost:8000/health/live` and `http://localhost:8000/health/ready`. Only the web container requests the API on the rendering path. PostgreSQL uses a separate internal Compose network shared with Django and its test runner. The DB has no host port mapping. Liveness stays at 200 if PostgreSQL fails. Readiness returns 503 with a stable error code and the web page displays a Persian outage message.

The browser container uses the running `web` service's network namespace and reaches Next.js at `http://127.0.0.1:3000` inside that namespace. Keep `web` running before starting either the browser test or the smoke script.

## Troubleshooting and rollback

- If the web page is unreachable from Windows, verify `docker compose -p plt001 ps` in WSL and check local forwarding for the configured web port. Use the same Compose project name in all commands.
- If the browser CDN is unavailable, exercise the same Playwright spec using an installed Edge browser on Windows. From `apps/web`, run `pnpm install --frozen-lockfile --ignore-scripts` and set `$env:PLAYWRIGHT_CHANNEL = "msedge"`. Set `$env:PLAYWRIGHT_BASE_URL` if using a nondefault web port. Run `pnpm test:e2e` with `PLAYWRIGHT_EXPECT` set to `ready`. On the dedicated Compose project, stop only `db`, set `PLAYWRIGHT_EXPECT` to `database`, and repeat the test. Restore `db` with `up -d --wait db` even if an assertion fails, then rerun the test with `PLAYWRIGHT_EXPECT` set to `ready`. Run `SMOKE_BROWSER=0 sh infrastructure/smoke.sh plt001` in WSL for the accompanying API-only check.
- Keep a WSL terminal open during Windows-side browser checks if WSL otherwise stops the distribution between commands.
- Changes to database credentials do not update a cluster that already exists in the volume. Reuse its original local credentials or choose a separate project and fresh volume for a new environment. The normal `down` command preserves data. Keep any volume deletion limited to an explicitly disposable test project.
- CI uses the same scripts, with independently generated ephemeral values and a dedicated project. Its final step removes only that CI project's volumes.

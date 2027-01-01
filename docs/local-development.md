# Local Development

For optional PLT-003 accounts, see [local identity](local-identity.md). The core-only commands below do not start Keycloak or Mailpit.

Ubuntu 24.04 on WSL2 or Linux x86_64 is the supported path for this slice. It needs Docker Engine, Compose, Buildx, curl, gpgv, and the Ubuntu archive keyring. Run commands from the repository root. Start a WSL shell with `wsl.exe -d Ubuntu-24.04 --cd /mnt/d/aha-temp/platform` from PowerShell, or run the explicitly prefixed equivalents below. This setup uses the verified Canonical Ubuntu Base archive, Ubuntu packages, the checksummed Node release, PyPI, and npm. It can build without Docker Hub. The browser-test target uses the official digest-pinned Microsoft Playwright image; the direct browser CDN remains an observed network limitation. See the local identity guide for verified registry-cache import.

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
| Check | `sh infrastructure/check.sh plt001` runs Python formatting/lint/types (including modules), Django checks, migration drift, PostgreSQL tests, web formatting/lint/types, component tests, and schema/type drift with an isolated negative drift probe. `docker compose -p plt001 build web` runs the web production build |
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

## Catalog and staff administration (PLT-002)

The existing `/` status path and health endpoints remain. Open `/courses` for the catalog. All commands below run from the repository root in WSL/Linux with the same `.env`. Use a distinct project name and free host ports when preserving another stack; verification used `WEB_PORT=3023 API_PORT=8023` with `plt002-fresh`. Export port overrides for the entire shell session so later `up` commands use the same configuration.

```sh
export WEB_PORT=3023 API_PORT=8023
docker compose -p plt002 build db api web api-check contract-client
docker compose -p plt002 up -d --wait db
docker compose -p plt002 run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput
docker compose -p plt002 up -d --wait db api web
docker compose -p plt002 exec api uv run --no-sync python manage.py createsuperuser
docker compose -p plt002 exec -T api uv run --no-sync python manage.py seed_catalog
sh infrastructure/check.sh plt002
```

`createsuperuser` is interactive local provisioning; choose a new local password privately. No command seeds users or credentials. Open `http://localhost:8023/admin/` (or your API port). Admin assets are collected during the image build and served locally by WhiteNoise with `DEBUG=False`. Admin schedule fields use UTC; public pages explicitly convert to Tehran. Do not expose this development server publicly. For routine editors, a local administrator creates a staff user or group with Course/Offering add, view and change permissions; give `publish_course` and `publish_offering` only to publishers. Do not grant auth user/group management to editors. Draft editing and publication use the same catalog service. Published history cannot be deleted and cannot be revised by draft-only editors.

The seed is explicit, synthetic and insert-only: one complete course with two future published offerings at different prices, a draft sibling, an expired offering and a private draft parent. It does not run on startup or refresh dates on reruns. Existing titles, prices and publication changes remain untouched. If its dates have expired, create fresh synthetic data through admin or use a new test project; never overwrite staff content to make a demo pass.

Schema/types: follow [contract regeneration](../contracts/openapi/README.md). After model or serializer changes, build the API/tooling images, regenerate, review the resulting diff, then run `--check`. Missing generated files fail the check as well as stale content. Changed migrations require `makemigrations`, a fresh migrate, an upgrade test and PostgreSQL tests. Do not use `--fake` to conceal drift.

For clean integrated browser verification, use a **new, unseeded dedicated project** with migrated DB and running web/API; do not run the seed command first:

```sh
docker compose -p plt002 --profile smoke build browser
sh infrastructure/catalog-smoke.sh plt002
sh infrastructure/smoke.sh plt002
sh infrastructure/migration-upgrade.sh plt002-upgrade-new
```

`catalog-smoke.sh` first verifies empty state, seeds, checks real list → detail at 360 and 1280 px, stops only this project's API to verify unavailable state, restores it, and rechecks success. `smoke.sh` independently verifies DB ready → unavailable → recovered. Both outage scripts have recovery traps. The upgrade script requires a new disposable project per run; it constructs the two-migration PLT-001 baseline, writes a marker, upgrades and verifies the marker without resetting the volume. It stops containers afterward and preserves the volume. CI performs these same checks and removes only its own ephemeral volumes.

Component/format checks can run with `docker compose -p plt002 run --rm --no-deps web pnpm test:unit` and `pnpm check` respectively. Browser commands stay separate: `pnpm test:e2e` checks PLT-001 status; `pnpm test:catalog` checks catalog with `CATALOG_EXPECT=empty`, `ready` or `unavailable`. For the documented Windows Edge fallback, use those same phases and API stop/recovery on the dedicated stack. Browser artifacts remain ignored.

On PowerShell 7 with installed Edge, the repeatable fallback is `./infrastructure/verify-windows-browser.ps1 -Project plt002 -WebPort 3023 -ApiPort 8023 -AllowSynthetic`. Start from a new migrated **unseeded** project with built web/API images. The wrapper copies the unmodified tracked specs into ignored `.verification/browser-windows`, installs the exact Playwright version from the web manifest with scripts disabled, then runs empty → seeded → API unavailable → recovered catalog and health ready → DB unavailable → recovered. It verifies live API status codes, exercises `catalog-refresh.py`, restores stopped services and process environment variables, and preserves volumes. Screenshots are kept in `.verification/screenshots`. This tests Windows Edge against real WSL services; it does not establish a Linux Chromium result.

Both catalog wrappers also run `infrastructure/catalog-refresh.py` on synthetic data with an explicit test-only environment gate. It verifies fresh SSR price changes, withdrawal and concealed metadata using an ephemeral staff principal with narrowly scoped permissions, restores authored values in `finally`, and removes only its own principal. Audit events remain in the disposable database. Admin schedule entry uses UTC; public pages convert explicitly to Tehran time.

From PowerShell, prefix shell commands as in the setup examples with `wsl.exe -d Ubuntu-24.04 -u root --cd /mnt/d/aha-temp/platform --`. For script commands requiring port overrides, enter one WSL shell and export the variables there. Keep it open during the session to prevent WSL idle shutdown. Existing volumes retain their original credentials.

## Frontend assets and added dependencies

Vazirmatn 6.0.1 is installed through `@fontsource/vazirmatn` and bundled by Next.js; the browser never requests an external font provider. Copyright belongs to the Vazirmatn Project Authors. The complete SIL OFL 1.1 notice is retained at `apps/web/public/fonts/OFL.txt` and served at `/fonts/OFL.txt`. CSS falls back to locally installed Tahoma, Arial and sans-serif when a font asset cannot load. Color, spacing, focus and type tokens live in `app/globals.css`; prices use BigInt and all dates explicitly use the Persian calendar and Tehran timezone.

| Addition | Purpose, license and maintainer | Removal path |
|---|---|---|
| drf-spectacular 0.30.0 | OpenAPI export/validation; BSD-3-Clause; tfranzel project | Replace schema export and annotations together |
| WhiteNoise 6.12.0 | Local DEBUG=False admin assets; MIT; WhiteNoise maintainers | Replace static delivery before removing middleware |
| openapi-typescript 7.13.0 | Generated TS types; MIT; openapi-ts maintainers | Replace generator and drift check, regenerate artifacts |
| Vitest 5.1.2, jsdom 31.3.0 | Component test runtime/DOM; MIT; Vitest and jsdom projects | Replace unit runner/config; keep behavior coverage |
| Testing Library React 16.3.3 / DOM 10.4.2 | Accessible component queries; MIT; Testing Library project | Replace test helpers only |
| Fontsource Vazirmatn 6.0.1 | Local Persian fonts; SIL OFL 1.1 font, Fontsource packaging; Vazirmatn/Fontsource projects | Replace CSS imports and font family, retain notices as applicable |

Exact resolved dependencies and integrity hashes are in `uv.lock` and `pnpm-lock.yaml`; generator/test tools use the existing web lockfile. Installs in Docker/CI remain frozen with lifecycle scripts disabled. No additional package manager or independent client lockfile is introduced. This local stack is not production deployment configuration.

## Troubleshooting and rollback

- If the web page is unreachable from Windows, verify `docker compose -p plt001 ps` in WSL and check local forwarding for the configured web port. Use the same Compose project name in all commands.
- If the browser CDN is unavailable, exercise the same Playwright spec using an installed Edge browser on Windows. From `apps/web`, run `pnpm install --frozen-lockfile --ignore-scripts` and set `$env:PLAYWRIGHT_CHANNEL = "msedge"`. Set `$env:PLAYWRIGHT_BASE_URL` if using a nondefault web port. Run `pnpm test:e2e` with `PLAYWRIGHT_EXPECT` set to `ready`. On the dedicated Compose project, stop only `db`, set `PLAYWRIGHT_EXPECT` to `database`, and repeat the test. Restore `db` with `up -d --wait db` even if an assertion fails, then rerun the test with `PLAYWRIGHT_EXPECT` set to `ready`. Run `SMOKE_BROWSER=0 sh infrastructure/smoke.sh plt001` in WSL for the accompanying API-only check.
- Keep a WSL terminal open during Windows-side browser checks if WSL otherwise stops the distribution between commands.
- Changes to database credentials do not update a cluster that already exists in the volume. Reuse its original local credentials or choose a separate project and fresh volume for a new environment. The normal `down` command preserves data. Keep any volume deletion limited to an explicitly disposable test project.
- CI uses the same scripts, with independently generated ephemeral values and a dedicated project. Its final step removes only that CI project's volumes.

For the Linux DB-outage check, the local Compose API uses resolver options `timeout:1` and `attempts:1`. On the actual WSL host, missing DB names intermittently produced eight-second `EAI_AGAIN` waits, outside libpq's connection timeout and the unchanged frontend3.5s budget. The per-container setting bounds that delay; it changes neither host DNS, response contracts nor test expectations. The original Linux ready/down/recovered browser assertions passed afterward. Treat this as a local-development failure policy, not a production DNS recommendation.

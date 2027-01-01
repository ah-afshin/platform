# Local identity and instructor accounts

PLT-003 is for local development and isolated CI only. Production contact channel, provider, deployment and real delivery remain undecided. Read [ADR 013](adr/013-local-public-identity.md), [contracts](contracts.md), [task evidence](tasks/PLT-003.md) and the [walkthrough](walkthroughs/PLT-003.md). Keep the normal [core-only setup](local-development.md) unchanged when identity is unnecessary.

## Prepare and start

Use the existing Windows checkout from Ubuntu 24.04 WSL. Keep a WSL shell open during Windows browser checks. Prepare the normal `.env` and verified Ubuntu base as in the core guide. Generate three independent identity secrets outside Git, for example in a restricted `$HOME/.config/platform/identity.env` file:

```sh
umask 077
mkdir -p "$HOME/.config/platform"
{
  printf 'IDENTITY_DB_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'IDENTITY_ADMIN_PASSWORD=%s\n' "$(openssl rand -hex 32)"
  printf 'IDENTITY_CLIENT_SECRET=%s\n' "$(openssl rand -hex 32)"
} > "$HOME/.config/platform/identity.env"
set -a
. "$HOME/.config/platform/identity.env"
set +a
export WEB_PORT=3033 API_PORT=8033
dc() { docker compose -p plt003-local -f compose.yaml -f compose.identity.yaml "$@"; }
dc build db identity-db api api-check web contract-client
dc up -d --wait --wait-timeout 180 db identity-db keycloak mailpit
dc run --rm --no-deps api uv run --no-sync python manage.py migrate --noinput
dc up -d --wait api web
```

Use a new project and volume when initially changing database credentials or encoding. Identity PostgreSQL is private and initialized with `LANG=C.UTF-8`; the application DB and credentials are separate. Do not use `compose config` without `--quiet`, print environment files or save populated realm exports. Realm JSON contains an environment placeholder for the confidential client secret, not a secret value.

| Surface | Address |
|---|---|
| Public account and teaching pages | `http://localhost:3033/account` |
| Internal staff admin | `http://localhost:8033/admin/` |
| Canonical OIDC issuer | `http://identity.localhost:8080/realms/platform` |
| Local Keycloak admin | `http://identity.localhost:8080/admin/` |
| Mailpit capture UI | `http://localhost:8125` |

Only loopback ports are published. SMTP is private, capture-only, with no relay. Do not configure real SMTP, SMS or production credentials. Bootstrap Keycloak username is `local-admin`; obtain its generated password from your restricted local file. Create a separate Django staff account interactively using `dc exec api uv run --no-sync python manage.py createsuperuser`; public registration never creates one.

## Issuer, artifacts and restart

Windows Edge resolves the special-use `identity.localhost` name to loopback; ordinary Windows OS DNS did not. Compose resolves the exact same name using the Keycloak network alias. WSL host probes can use:

```sh
curl --resolve identity.localhost:8080:127.0.0.1 \
  http://identity.localhost:8080/realms/platform/.well-known/openid-configuration
dc exec -T api /app/.venv/bin/python -c 'import json; from urllib.request import urlopen; print(json.load(urlopen("http://identity.localhost:8080/realms/platform/.well-known/openid-configuration"))["issuer"])'
```

Do not change issuer between browser and backend or disable issuer verification. Next proxies only the listed auth/profile/teaching paths to Django. Catalog SSR, health and admin retain their existing paths. Only `http://localhost:3033` is a trusted additional CSRF origin; forwarded host headers do not select callback targets. Identity browser tests use Linux host networking to exercise the same host ports, including canonical callback routing.

Official artifacts are pinned by release and registry index digest in `compose.identity.yaml`: Keycloak 26.8.3 from Quay and Mailpit 1.35.1 from GHCR. If daemon IPv6/DNS fails while WSL libc IPv4 works, install Ubuntu's `skopeo` and run `sh infrastructure/import-identity-images.sh`. It retrieves only the official digest-pinned sources, verifies transferred content and imports through Docker archives. Then redefine `dc` with `-f .verification/identity/cache.yaml` appended. Archive conversion can change the local image/config digest and does not retain registry RepoDigests; the generated tag override is justified only by the preceding verified transfer. Do not substitute arbitrary mirrors or unverified caches.

The Linux browser-test image now derives from Microsoft's official `mcr.microsoft.com/playwright:v1.66.1-noble` image at index digest `sha256:6e51ecafc37cbc4a35e851b5610767561f89e7f0de7d2e91032b74a24f854199`. This supplies matching browser binaries/native libraries without the blocked Google Storage archive redirect. The checksummed project Node/pnpm and locked test dependencies are copied from the existing web build; a build-time guard checks that the project package stays at1.66.1. Browser provenance/version matching relies on the pinned default image digest or the checksum-verified generated override; arbitrary image overrides are not inspected by that guard. Application runtime images and themes are unchanged.

If Docker daemon DNS cannot fetch MCR while WSL libc IPv4 can, run `sh infrastructure/import-browser-image.sh`. The helper uses the official pinned source, verifies the amd64 manifest/config/every layer on cached reuse, imports a Docker archive and generates `.verification/identity/browser-cache.yaml`. Build with that file appended after the normal Compose files. For identity smoke, set `BROWSER_COMPOSE_OVERRIDE=.verification/identity/browser-cache.yaml` in addition to any `IDENTITY_COMPOSE_OVERRIDE`; these separate options avoid merging secrets into generated cache files. The cache source can be selected with `PLAYWRIGHT_IMAGE_CACHE` only if its contents pass the same pinned digest checks. No unverified mirror, browser version substitution or disabled TLS validation is used.
Normal startup import skips an existing realm. Changing the tracked JSON does not update existing users, clients or localization. Apply reviewed changes explicitly in the local Keycloak admin; preserve users and never force destructive reimport. In this session the existing realm was updated through the local Admin API to enable `fa`/`en` and default `fa`. Login requests explicitly select Persian (`ui_locales=fa`). Bundled Persian login/email translations were verified in the pinned theme JAR; the provider theme itself is unchanged.

Use `dc down` to stop while preserving volumes. Never append `--volumes` to a manually maintained stack. Identity and application accounts survive restarts. Preserve the original secret file: changing an environment variable does not update an existing DB role or imported client secret.

## Manual demonstration

1. Open `/account`, follow the Persian sign-in/registration/recovery link and choose provider registration. Use a fresh synthetic `@example.test` address. Open its verification message in Mailpit. Follow the captured link; the observed Keycloak flow requests password setup after verification. The account page shows a stable UUID and email.
2. Sign out. `/api/v1/me/` now returns 401. Sign in again: Keycloak SSO may resume without a password and the UUID stays unchanged. Local logout deliberately leaves provider SSO until its own expiry. For a password/recovery demonstration, use a fresh private browser context, choose provider recovery, capture its Mailpit message, set the new password and verify the same UUID.
3. In Django admin, active staff with `accounts.add_invitation` create an invitation for that exact verified address. Its 72-hour, single-use secret is stored only as a digest. The local email contains an `/account#invite=...` link; its fragment avoids server access logs. Open it in the signed-in browser and explicitly press the acceptance button. GET alone does not consume it. Pending secret storage is tab-local and cleared after acceptance.
4. Staff with both admin add permission and `catalog.change_teachingassignment` assign an eligible Account to an Offering. Public instructor labels do not assign identity. The account page links to a Persian read-only teaching detail. It exposes only assigned course title, public label and start/end times. No roster, publication, editing or purchase rights are granted.
5. Uncheck `is_active` on that assignment in admin. The existing public session receives an empty list / concealed detail 404 on the next request. Suspending the Account changes protected responses to 401. The learner profile remains accessible when only teaching rights are revoked.

## Automated verification and rollback

Use a dedicated synthetic stack; acceptance fixture preparation is gated by `IDENTITY_ACCEPTANCE=1` and a generated staff password. The fixture command only seeds its reserved test staff principal and synthetic catalog. Never run it against shared authored data.

```sh
sh infrastructure/check.sh plt003-local
sh infrastructure/identity-upgrade.sh plt003-upgrade-new
sh infrastructure/identity-smoke.sh plt003-local
```

The identity smoke script runs a real browser test, then stops only its Keycloak to verify catalog availability and closed login failure, restores it with a trap and checks discovery again. It requires the secrets exported above. Set `IDENTITY_COMPOSE_OVERRIDE=.verification/identity/cache.yaml` for the verified artifact fallback. If Linux browser artifacts are blocked, use `IDENTITY_BROWSER=0` for the API/outage portion and separately run PowerShell:

```powershell
./infrastructure/verify-identity-windows.ps1 -Project plt003-local -AllowSynthetic
```

The Windows wrapper uses installed Edge and the exact pinned Playwright dependency with the byte-identical tracked spec. It provisions the restricted synthetic staff password over stdin and restores process environment values. Browser traces, screenshots, videos and retained failure output are disabled for identity tests. No inbox or populated identity exports belong in artifacts. The separate ordinary catalog screenshot checks do not capture account data.

The workflow adds the Linux identity path with ephemeral secrets. Local success is not remote CI success; see task evidence for executed and blocked checks. An independent authorization review is required before release.

New direct dependencies are Authlib 1.10.0 (BSD-3-Clause, Hsiaoming Yang/Authlib maintainers) for maintained OIDC validation and Requests 2.34.2 (Apache-2.0, Requests maintainers) for its synchronous HTTP transport. Exact transitive versions/integrity are in `apps/api/uv.lock`. Removal requires replacing the BFF adapter and repeating real validation/negative tests; never replace it with handwritten token parsing. Keycloak is Apache-2.0 and Mailpit MIT; official images remain pinned separately from application dependency locks.

Rollback: stop exposing the new auth entry points and unset `IDENTITY_MODE` (omitting the overlay does this). Existing public sessions then fail closed. Keep additive accounts, invitations, assignments, audit tables and both DB volumes; do not reverse migrations that drop them. The PLT-002 build remains compatible with the additional tables/nullable audit column, as checked by the upgrade snapshot. Reverting code is not a database backup or production release procedure.

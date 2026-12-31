# ADR 013: Local public identity boundary

Status: adopted and implemented for local development / isolated CI. See PLT-003 task evidence for environment-specific acceptance.

Owner approved verified email through Keycloak and Mailpit for local development and isolated CI only. Production contact channel, provider and delivery remain open. Email is replaceable contact data. UI-001 is deferred. Preserve [ADR 012](012-catalog-and-staff-principals.md).

The selected flow is a confidential Django BFF using Authorization Code with PKCE S256, state and nonce via a maintained OIDC library. Discovery and ID token issuer must equal the configured canonical issuer. Validate signature, audience and expiry before calling account services. Provider credentials and tokens stay server-side. No email linking, staff SSO, AUTH_USER_MODEL replacement or instructor-label mapping.

Public sessions must use a distinct cookie and database-backed namespace from Django admin, rotate at successful login, expire after 30 minutes idle / 8 hours absolute, and check Account.is_active on each protected request. Domain suspension and assignment revocation must take effect next request; provider-side revocation may lag until expiry unless backchannel logout is later implemented. Logout invalidates only the app session and does not depend on provider availability. Real repeat login established that provider SSO survives local logout.

Canonical local issuer: `http://identity.localhost:8080/realms/platform`, with a Compose DNS alias and loopback-only Windows port. Windows OS DNS did not resolve identity.localhost; actual Windows Edge special-use resolution, WSL host probes with explicit loopback resolution and Compose API discovery passed. Do not disable issuer checking to work around networking. The Linux browser path uses host networking; its separate artifact/execution evidence is recorded in the task. HTTP and sslRequired=none apply only to this explicitly selected development overlay.

The narrow same-origin auth/protected API proxy restricts trusted browser origin to `http://localhost:3033`, preserve CSRF checks and reject arbitrary return URLs. Public catalog reads remain anonymous with the existing empty DRF default authentication. Authlib validates the actual callback before Account creation. Provider tokens are never sent to browser code.

| Actor | Intended permission |
|---|---|
| Anonymous | Existing public catalog; start registration, login and recovery |
| Verified active Account | Own profile; explicitly accept intended-address invitation |
| Eligible instructor | Learner access plus own active assigned offerings, list and concealed detail |
| Suspended Account | No protected access |
| Active authorized internal staff | Explicit invitation, cancellation, assignment and revocation permissions |
| Public identity, including instructor | No Django admin access |

Accounts owns identity/contact/status and invitations/eligibility. Catalog owns TeachingAssignment. Transactions and unique constraints prevent duplicate identities; email changes preserve UUID. The current Account service is an internal persistence boundary, never proof of authentication.

Rollback uses a compatible preceding application with auth entry points disabled and additive account/identity tables retained. Never delete identity or catalog volumes or reverse data-dropping migrations. Realm startup import skips existing realms; configuration updates need reviewed explicit admin changes, not a destructive reimport. No production configuration or external SMTP relay is authorized.

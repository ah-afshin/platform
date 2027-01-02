# Domain and API Contracts

This document defines target behavior. The endpoints below are preliminary. Once the API exists, the schema generated from DRF is authoritative for message shapes, and this document is authoritative for business rules. Resolve discrepancies in the change that introduces them.

## Local service health

- `GET /health/live` returns HTTP 200 with `{"status":"ok"}` while the Django process serves requests. It does not open a database connection.
- `GET /health/ready` attempts a PostgreSQL query and returns HTTP 200 with `{"status":"ready"}` on success. A database error returns HTTP 503 with the stable code `database_unavailable` and a generic message. Neither endpoint stores or returns connection details. Both responses use `Cache-Control: no-store`.
- The Persian status page reads readiness from the API on each render. It distinguishes a reported DB outage from an unreachable API. The page itself remains readable during either condition.

## Data and access

- Create an Account with an internal UUID and a unique (issuer, subject) mapping. Changing the email address does not create a new account. Automatic identity linking by email is prohibited. Keycloak manages passwords and recovery. The Django BFF uses a trusted library for Authorization Code with PKCE, state and nonce, and validation of issuer, audience, signature, and expiry. Test secure server-side sessions, scoped HttpOnly cookies with Secure in production, a SameSite setting compatible with OIDC and bank redirects, CSRF protection for browser mutations, logout, and session revocation.
- Course holds durable content. Offering is a sellable run with capacity, price, deadline, and time zone. Each offering has multiple sessions and can have multiple TeachingAssignments. Require positive capacity and initial sale price, a start before the end, a deadline before the start, and capacity at least as high as current commitments. Archiving preserves purchase history.
- Guests see only published public data. Students see only their own purchases and entitlements. Approved instructors see only sessions and the necessary roster for assigned offerings. Content administrators handle publishing only. Finance administrators handle financial operations only and must record a reason. Roles can be combined. Check authorization per object and request, including lists, exports, admin, and jobs. Revoking a teaching assignment blocks subsequent access.

## Implemented catalog boundary (PLT-002)

`catalog` owns Course and Offering UUIDs. Course slugs and offering parentage are stable after creation. Authored content is plain text. Positive whole IRR prices fit PostgreSQL signed bigint; monetary API fields are decimal digit strings. Instants are stored in UTC and emitted in ISO 8601 with an offset. Public instructor labels confer no identity or permissions.

Active internal staff need model add/change permission for drafts and separate `publish_course` / `publish_offering` permission for publication and all changes to previously published material. Writes use catalog services and append actor/action/object/time audit events atomically. No admin bulk actions or deletion. Published offerings require complete text and a published parent; withdrawal of a parent conceals its children immediately. Internal Django principals remain separate from future Account and OIDC identity; see [ADR 012](adr/012-catalog-and-staff-principals.md). No public authentication is implemented here.

One request-time selector includes only published offerings with published parents and `enrollment_deadline > now`. All other states, exact-deadline and expired rows are concealed. Courses require at least one eligible offering. List counts, pagination and nested detail use that selector with ordering by `starts_at`, then UUID. Responses and server fetches are `no-store`. Missing and concealed courses share a 404 response; infrastructure failure is 503, never an empty list.

`GET /api/v1/offerings/` uses fixed pages of 20 and `{count, next, previous, results}`; next/previous are page numbers or null. `page` is a positive integer, with invalid input returning 400 and nonexistent pages returning 404. `GET /api/v1/courses/{slug}/` includes content and the same eligible offerings. Public writes return 405. Catalog errors have `code`, generic `message`, and generated `request_id`; health responses remain unchanged. The generated schema in `contracts/openapi/v1.yaml` defines message shapes.

Instructor authoring remains deferred beyond PLT-003. PLT-003 grants only read access to active assigned offerings; scheduling, content editing and publication are excluded.

## Implemented local identity boundary (PLT-003)

This is an optional local/isolated-CI integration, not production messaging configuration. See [ADR 013](adr/013-local-public-identity.md) and [runbook](local-identity.md). Django `auth.User` remains an internal staff principal. Public Account has a UUID and a unique `(issuer, subject)`; email is replaceable verified contact data and never an identity-linking or privilege key.

| Method | Private route | Result |
|---|---|---|
| GET | `/auth/login/` | Fixed callback authorization redirect with PKCE/state/nonce and Persian locale; unavailable provider returns 503 |
| GET | `/auth/callback/` | Authlib-validated verified identity creates/resolves Account, rotates session and redirects to `/account`; invalid/replayed callback returns 401 |
| POST | `/auth/logout/` | CSRF required; flush only public application session and redirect to `/account`; provider SSO remains |
| GET | `/api/v1/me/` | Own `{id, email, csrf}` or 401 `{code, csrf}` for CSRF bootstrap |
| POST | `/auth/invitations/accept/` | Form secret and CSRF; verified intended account, valid single-use invitation required; 401 absent session, 403 unavailable invitation |
| GET | `/api/v1/teaching/` | `{results: [...]}` for own active assignments only; 401 absent/expired/suspended public session |
| GET | `/api/v1/teaching/{offering_uuid}/` | Same envelope with one assigned item, or concealed 404 |

These explicitly protected plain Django routes are documented separately from the unchanged public DRF schema/client. Teaching items expose only `id`, `title`, `instructor_label`, `starts_at`, `ends_at`; no roster, editing or purchase data. Account and teaching browser fetches are same-origin and no-store. All auth/protected responses are private/no-store. Unknown/missing and unauthorized teaching details share 404.

Public cookies are `public_sessionid` / `public_csrftoken`, isolated from admin cookies, HttpOnly and SameSite=Lax. Secure is mandatory outside the explicit HTTP local identity mode. Database sessions expire after 30 minutes idle and 8 hours absolute. Every protected request checks Account activity; every teaching request rechecks eligibility and assignment. Disabling identity denies pre-existing public sessions. Provider revocation has no implemented backchannel and can lag until application expiry; logout deliberately leaves provider SSO.

Accounts owns 72-hour single-use invitations and eligibility. Secrets use 32 random bytes and only digests persist. GET never accepts an invitation; intended email equality is exact against contact verified at login. Staff must be active and have explicit add/change invitation permissions. Assignments are owned by catalog, unique per account/offering, created/revoked only through its service with `catalog.change_teachingassignment`; the admin also enforces add permission for new rows. Labels do not confer rights. Successful mutations append audit rows; assignment events include target Account UUID, and rejected authorization logs omit email, secrets and provider material. Revoking an assignment blocks the next request while preserving learner access.

Staff Account status changes use an accounts-owned, permission-checked transaction that locks a fresh row and writes only `is_active`; concurrent verified-contact and eligibility updates must survive stale admin forms. The status change and its audit event roll back together. Invitation acceptance locks the digest row before testing cancellation, consumption, recipient and expiry using a fresh post-lock timestamp; the same timestamp becomes `accepted_at`. Waiting for a row lock does not extend invitation validity.

## Purchases and concurrency (future milestones)

1. Read the price from the server. Snapshot the integer amount in rials, currency IRR, cancellation policy version, and instructor share. Represent the amount in JSON as a string of decimal digits. Convert to tomans only with an explicit unit and without hidden rounding at the UI or PSP boundary. Treat browser-supplied amounts as untrusted.
2. Lock the offering row in a short transaction. Check the deadline, active sales, previous purchases, unexpired holds, and active enrollments. When a seat is available, create a time-limited Hold and a pending Order. Set expiry using the server clock and the approved gateway policy. Active enrollments plus valid holds must never exceed capacity. Reusing the same key for the same account, operation, and payload returns the same result. A different payload with the same key returns 409.
3. Create a separate PaymentAttempt. A bank callback only triggers a server-side inquiry. According to the PSP contract, match the merchant ID, order, amount, unit, status, and reference. Redirect data grants no access. On timeout, set the status to unknown and create a reconciliation job. Check for a prior debit before another attempt.
4. Record verification in a transaction, locking the offering, order, and payment attempt in that order. A successful reference is unique within a provider, with one Enrollment per account and offering and one ledger entry per event. Consume a valid hold and activate the enrollment. If payment arrives after expiry or is debited again, record the funds received and open a review and refund case. Automatic allocation beyond capacity is prohibited. Dispatch the receipt through the outbox after commit.
5. Periodically reconcile bank reports against the ledger, alert on discrepancies, and review manually with a reason and receipt. Make financial corrections through reversing entries, preserving history. After a full refund is confirmed, revoke access and adjust the instructor share in the same local transaction. Queue failed refunds for follow-up. Settle only after reconciliation and the end of the contractual window, with authorized approval, amount, beneficiary, reference, and a control total. Statuses are independent.

| Object | Main transitions |
|---|---|
| Offering | draft → published → closed → completed or cancelled |
| Hold | held → consumed, expired, or released |
| PaymentAttempt | created → pending → verified, failed, or unknown, followed by inquiry for unknown |
| Order | pending → paid, expired, or review, and paid → refund_pending → refunded |
| Enrollment | active → revoked or completed |
| Session | scheduled → live → ended or cancelled |

## Live sessions

The adapter encapsulates create, join, status, and end operations. Use a unique room ID per session and make repeated creation idempotent. An authorized instructor starts the room. For each join request, verify the active account, instructor assignment or student entitlement, time window, status, and offering on the server. The server assigns the moderator role. Generate the join link on demand and prevent storage, caching, and logging. To limit replay, test the capabilities of the applicable BBB version and the internal single-use control independently. Internal expiry does not guarantee revocation of the external link. For revocation during a session, verify active removal and actual provider support, and communicate limitations to support.

## HTTP examples

| Method | Path under /api/v1 | Main result |
|---|---|---|
| GET | /offerings/ | Paginated public list |
| POST | /orders/ | offering_id and Idempotency-Key, with status and expiry in the response |
| GET | /me/enrollments/ | Entitlements for the current user only |
| GET | /orders/{id}/ | Trackable result for the order owner |
| POST | /sessions/{id}/join/ | Short-lived result with Cache-Control set to no-store |

Errors contain a stable code, translatable message, optional field_errors, and request_id. Use 400 for invalid input, 401 for session issues, 403 for denied access, 404 for a missing or concealed resource, 409 for conflicts, 429 for rate limiting, and 503 for temporary outages. Introduce a new version and a client migration plan for breaking changes. Keep the callback separate and restricted according to the official gateway protocol, with no blanket CSRF exemption.

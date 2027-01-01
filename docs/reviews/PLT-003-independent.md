# PLT-003 independent agent security and authorization review

Date: 2027-01-01, Asia/Tehran. Owner explicitly requested an independent review and Linux browser investigation, with no PR/deployment. A separate read-only agent reviewed baseline `977a93fd2697aa13c54b680d0910c7d76c6eca31` against merged base `1227c7b`. The implementing/root agent integrates this report; it is distinct from the earlier [self-review](PLT-003.md), not an independent human audit.

**Current disposition: both confirmed P2 findings closed after corrective implementation and independent re-review of `57a9592`. No new finding in that re-review; no production release approval or remote CI claim.** The original findings and baseline evidence below are retained as history.

## P2-01: Staff status save overwrites concurrent verified contact and eligibility

Disposition: closed by `57a9592`, independently re-reviewed below. The following reproduction describes the original baseline.

Location: `apps/api/modules/accounts/admin.py:63–67`, especially full `super().save_model(...)` at line 64. `readonly_fields` at line 54 controls the form, not which columns Django writes.

The independent reviewer reproduced this on actual PostgreSQL in a rollback-only transaction using synthetic rows:

1. Load an Account as the stale admin form instance.
2. Use `resolve_verified_identity` to change its verified contact, then actual invitation issue/accept services to grant instructor eligibility.
3. Set only `is_active=False` on the stale instance and invoke `AccountAdmin.save_model`.
4. Observe the new contact revert and eligibility change from True to False.

Probe evidence: `updated_contact_before=True`, `eligible_before=True`, `contact_reverted_by_status_save=True`, `eligibility_lost=True`. All probe rows were rolled back. This violates preservation of concurrently owned contact/eligibility changes during a status-only staff operation; no cross-account compromise was claimed.

Recommended remediation: an accounts-owned status service with explicit staff permission checks, a fresh locked Account, `save(update_fields=["is_active"])`, and atomic status audit. Add a regression that exercises the actual stale-admin-instance interleaving. Do not solve it by making fields editable or serializing all unrelated account writes in the UI.

## P2-02: Invitation can be consumed after expiry while waiting for its row lock

Disposition: closed by `57a9592`, independently re-reviewed below. The following reproduction describes the original baseline.

Location: `apps/api/modules/accounts/services.py:71–88`; the `expires_at__gt=timezone.now()` filter at line 77 captures time before the lock wait, and no fresh expiry check runs after acquiring the lock.

The independent reviewer reproduced this with two actual PostgreSQL connections on own synthetic UUID-tagged rows:

1. Create an invitation expiring in 0.7 seconds and hold its row lock in another transaction.
2. Start acceptance and confirm `pg_stat_activity.wait_event_type=Lock` for the accepter.
3. Release the blocker at expiry + 0.1 seconds, within the configured two-second statement timeout.
4. Observe successful acceptance with `accepted_at > expires_at`.

Probe evidence: `actual_lock_wait_confirmed=True`, `accepted_after_expiry=True`. Own Account/Invitation/staff rows and related events were removed in `finally`; unrelated identities/catalog data were preserved.

Recommended remediation: locate and lock the digest row first, then check cancellation, previous acceptance, intended recipient and expiry using a fresh timestamp under the lock before consuming. Add a two-connection regression with an observed real lock wait. A larger timestamp margin or a mocked clock without lock contention does not prove this invariant.

## Coverage and limitations

This section describes the initial review; current corrective coverage follows in the final section.

The reviewer inspected public/staff cookie and principal isolation, Authlib callback boundary/failures, CSRF/trusted origins, invitations and locks, admin permissions, assignment list/detail scope and revocation, audit/log privacy, synthetic fixture and CI configuration. An independent focused run of **15 existing PostgreSQL tests** passed (eight session, five teaching, two concurrency), exit 0 in 5.50 seconds. Those tests do not exercise the two newly reproduced races.

No source or repository file was changed by the reviewer, and no push, PR or deployment occurred. The implementing agent's concurrent changes were restricted to browser-image acquisition. The reviewer did not independently rerun real browser/OIDC flows, remote CI, production delivery or backchannel logout. Provider SSO survival after local logout remains an adopted decision, not a newly discovered defect. Linux browser evidence belongs to the root investigation and is recorded separately in the task.

The first reviewer attempt was interrupted by a service usage limit; it resumed after the stated retry time and completed both reproductions and this final finding set. That interruption is not presented as a completed review or as additional review coverage.

## Independent infrastructure-delta follow-up

The same separate reviewer completed a read-only static review of the subsequent browser/network delta (`apps/web/Dockerfile`, `compose.yaml`, `infrastructure/import-browser-image.sh`, `infrastructure/identity-smoke.sh`). No additional P1/P2 was found in the pinned MCR source, cache integrity gate, quoted override argument construction or API-only DNS retry bounds. Local override files/tags remain trusted developer inputs; their provenance comes from verified import, not an independent pin on the generated tag. The faster local DNS failure policy is an explicit operational trade-off, not a production resolver design.

A low-priority wording issue was corrected in the runbook: the build guard checks the package against1.66.1, while matching browser provenance comes from the pinned default image or verified override. It does not inspect arbitrary image build-arg overrides. This follow-up did not independently rerun root's browser tests or alter source/active services. Both original P2 remained open at this historical infrastructure-only checkpoint.

## Corrective implementation re-review, 2027-01-02 (Asia/Tehran)

The owner authorized the implementing agent to fix both findings. The separate read-only reviewer inspected the corrective source now committed at `57a9592`, using actual modules/config/tests mounted read-only against an isolated PostgreSQL test database. It independently executed the five new regressions, eight session tests, five teaching tests and two concurrency tests: **20 passed in12.35 seconds, exit0**. The backend diff was unchanged after that execution. No file or service source was modified by the reviewer.

- **P2-01 closed:** admin delegates to `set_account_status`, which checks active staff permission, locks a fresh Account, writes only `is_active` and records audit atomically. Actual stale-form/contact/eligibility interleaving, unauthorized/inactive staff and transaction rollback checks passed.
- **P2-02 closed:** invitation state/recipient/expiry are evaluated after acquiring the digest row lock with a fresh timestamp also used for `accepted_at`. A two-connection test observed the actual lock wait through `pg_blocking_pids`, crossed real expiry, and denied acceptance without eligibility or success audit. No clock mock was used.

No new finding was identified in this corrective delta. This is an independent agent re-review, not a human audit, remote CI execution or production approval. Root's separate real-browser recheck is recorded in the task; this reviewer did not independently execute it. Production provider/contact, delivery, retention, abuse controls, TLS and provider logout/revocation decisions remain outside this review.

The reviewer confirmed that the three backend/regression files match `57a9592` without a diff. Its independent command, from the repository root in WSL, was:

```sh
docker compose -p plt003-independent run --rm --no-deps \
  -v "$PWD/apps/api/modules:/app/modules:ro" \
  -v "$PWD/apps/api/tests:/app/tests:ro" \
  -v "$PWD/apps/api/config:/app/config:ro" \
  api-check uv run --no-sync pytest --reuse-db \
  tests/test_account_review_regressions.py \
  tests/test_account_sessions.py \
  tests/test_teaching.py \
  tests/test_identity_concurrency.py
```

It subsequently inspected the browser-test delta committed at `df3a12a` read-only, without repeating DB tests: the exact teaching200 completion wait strengthens ordering, existing401/UUID/callback/scope assertions remain, and fixed stage plus allowlisted pathname/status diagnostics exclude queries, codes, cookies, email and inbox content. No new P1/P2 was found. This static follow-up does not independently certify root's browser execution or remote CI.

# Quality and Acceptance Contract

Ready means observable outcomes, dependencies, scope, risk, and acceptance tests are specified. Done means evidence supports the criteria, the diff has been reviewed, documentation and status agree, and material limitations are visible. Merged, released, and verified in production are separate claims.

Each implementation milestone also requires a concise English [walkthrough](templates/walkthrough.md) linked from its task and the [onboarding index](onboarding/README.md). Explain actual architecture, key source paths, request/data flow, decisions, execution, tests, debugging and safe exercises. Keep commands in the runbook and evidence in the task; link them instead of copying. Retrospective walkthroughs must identify the implementation revision they describe.

| Level | Required checks | Evidence |
|---|---|---|
| Documentation | Relative links, agent entry files, status-to-task consistency, example fresh-model start | Checklist and result |
| Unit | Access policy, money, time, state machines, formatting | pytest or Vitest |
| Integration | Real PostgreSQL with independent connections under contention, test OIDC, jobs and retries | Final DB records and side-effect count |
| Contract | OpenAPI, generated client, sanitized PSP and BBB sample data | Diff and compatibility test |
| UI | RTL, keyboard, accessibility, error and waiting states | Testing Library and Playwright |
| System | Clean Compose environment, migrate, sign-in through classroom with fakes, staging with sandboxes | Report and sanitized trace |
| Operations | API load, real media, dependency outages, rollback, restore | Capacity and measured timing report |

## Mandatory pre-launch scenarios

- E01 Two accounts compete for the last seat. Only one valid hold is created and available inventory never becomes negative.
- E02 Repeat a callback, drop a response, mismatch rials and tomans, and pay late. Access requires verification. A repeated event produces one financial effect.
- E03 An instructor for another course and a student without a purchase cannot see the roster or join. A user who teaches A and takes B receives only the appropriate role for the session.
- E04 Create and recover an account, purchase, view the receipt, join within the allowed window, and sign out on mobile and desktop. Session expiry during purchase has a follow-up path.
- E05 Interrupt BBB, the bank, SMS, and the worker independently. A single outage leaves data consistent. Verify reconciliation and redelivery after recovery.
- E06 Exercise refunds, class cancellation, capacity reductions, and settlement reporting. Report totals match ledger entries and revoked access stays revoked.
- E07 Verify the previous release against the new schema or obtain approval for a roll-forward path. Restore in isolation with international internet blocked, then verify entitlements and amounts with test data.
- E08 Start a fresh agent without chat history. It must identify actual status, the next task, and the need for explicit implementation authorization, and explain the difference between an open option and an agreement.

Use coverage of changed code to locate gaps. Verify sensitive boundaries directly, regardless of coverage percentages. Evidence for each check includes the command or method, environment, revision, result, and reason for any skip. Flaky tests cannot count as passing until an owner and documented risk have been assigned.

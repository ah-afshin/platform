# Delivery Roadmap

Each row describes planned work. Split large rows into small PRs with independent acceptance criteria before execution. Identity, inventory, payments, and classrooms are on the critical path to sales.

| ID | Dependencies and outcome | Exit criteria |
|---|---|---|
| [PLT-001](tasks/PLT-001.md) | After start authorization · Local scaffold and CI | Clean startup, DB connection, web-to-API smoke test, reproducible guide |
| [PLT-002](tasks/PLT-002.md) | 001 merged · Owner-authorized catalog, offerings, and initial internal panel | One course with two offerings, hidden draft, Persian time and price display, aligned schema and client |
| [PLT-003](tasks/PLT-003.md) | 002 merged; local implementation/re-review complete, remote CI pending · Keycloak/Mailpit email and permissions; production contact/provider open | Sign-in, sign-out, recovery, instructor invitation, combined roles, and access denial tests |
| PLT-004 | 002 and 003 · Schedule and purchases with a fake adapter | Contended capacity, expired holds, repeated verification, dashboard, and test receipt |
| PLT-005 | 004 and financial agreement · Domestic PSP and share reporting | Valid sandbox, reconciliation, refunds, audit, and reviewable manual settlement |
| PLT-006 | 003 and 004 · BBB and instructor panel | Authorized joins, session control, network outage handling, and measured capacity report. Hosting can be evaluated earlier |
| PLT-007 | Incremental from 001, finishing after 005 and 006 · Operations | Staging, approved releases, monitoring, and domestic rollback and recovery drills |
| PLT-008 | All preceding work and launch authorization · Limited pilot | Complete trial class, support, terms of use, cost controls, and a launch decision based on results |

## After the pilot

Address observed problems and reliability first, then consider public instructor applications and multi-vendor settlement under a separate agreement. Content, labs, and non-educational products each require separate discovery and an ADR. Build general-purpose frameworks when observed traffic or concrete requirements justify them.


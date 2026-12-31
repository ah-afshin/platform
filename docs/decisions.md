# Architecture Decision Log | Baseline 1.0

**Agreed** reflects prior discussion. **Baseline** is the proposed implementation choice for details the owner delegated to engineering judgment. It takes effect on design approval. **Open** requires evidence or a business decision. The entries are initial short ADRs. For a material change, use the [template](templates/adr.md) in `docs/adr/` with the next number, link the earlier record to its replacement, and update the contracts and testing plan.

| ID | Status and decision | Rationale, cost, and review trigger |
|---|---|---|
| 001 | Agreed · Monorepo and Modular Monolith, with separate media and identity services | Local transactions and integrated review for a small team. The core releases together. Extract a service when a bottleneck or a need for independent delivery is demonstrated |
| 002 | Baseline · Supported Django LTS + DRF + PostgreSQL | Admin, ORM, and transactions for class sales. Compared with NestJS, accept the cost of two languages and keep them aligned with OpenAPI. Pin Python and exact versions in PLT-001 |
| 003 | Agreed · Next.js App Router, TypeScript, Tailwind, and shadcn/ui | Indexable public pages and a shared portal. The project maintains the imported components |
| 004 | Baseline · Self-hosted Keycloak from the accounts phase, OIDC, and Django-side sessions | SSO and multi-product readiness at the cost of an extra service. Add LDAP only for a demonstrated directory need. Educational accounts and class roles live in the core |
| 005 | Baseline · Self-hosted BigBlueButton behind an adapter | Teaching features and an existing API. Approve the version and installation method after compatibility and capacity testing. If supported container deployment is unavailable, use the official separate-machine option and record the exception |
| 006 | Agreed · Local Docker Compose, initial production on a VPS in Iran, Caddy, and Ansible | Limited costs and operations. Failure of one host may take down the entire web service. Adopt Kubernetes after a need for multi-host orchestration and a team to maintain it |
| 007 | Baseline · Celery with Redis when queues are needed, and domestic S3-compatible storage when files are needed | Jobs may be redelivered. PostgreSQL remains the financial source of truth. Review the Redis version, license, and Valkey option before installation |
| 008 | Agreed · GitHub Actions, a registry, staging, and approved production releases | Developer convenience and an external dependency. Launch requires a recoverable domestic copy and an internet outage drill |
| 009 | Agreed · Development with Codex and other models, with Markdown documentation in Git | Portable and inexpensive. Check documentation for drift in every change. Use MkDocs for internal publishing if needed |
| 010 | Baseline · Paid classes, instructor invitations, share accounting, and manual settlement initially | Financial controls before opening the marketplace. The owner defines contract and settlement policy |
| 011 | Baseline · Persian RTL, IRR for storage, and UTC timestamps | Avoid ambiguity in price and date. Convert at the presentation and gateway boundaries under explicit rules |
| [012](adr/012-catalog-and-staff-principals.md) | Adopted · Isolated Django staff principals and catalog publication services | Keep future UUID/OIDC accounts separate; atomic audited publication, shared public visibility selector |

## Open choices and decision deadlines

| Before | Decision and owner | Required evidence |
|---|---|---|
| PLT-003 | Owner with technical proposal · Email or mobile contact and recovery, domestic messaging provider | Delivery on Iranian networks, cost, reliability, and abuse controls |
| PLT-005 | Owner · Iranian PSP or payment facilitator, instructor contract, revenue share, fees, tax, cancellations, and refunds | Merchant terms, versioned official documentation, amount unit, tests, inquiry, and reconciliation reports |
| PLT-006 | Operations lead and owner · Concurrency, network, hosting, domains, and cost cap | Tests from user ISPs, port capacity, TURN, and budget |
| PLT-007 | Owner · Availability objectives, RPO/RTO, retention, incident contact, and user rights | Cost, a real recovery drill, and review of regulations and commitments |
| Before external integration | Owner · Final Git and registry hosting, service terms, and access | Availability and terms in Iran, plus a domestic fallback |

Vendor selection, account opening, server purchases, and live transactions require separate authorization.

## PLT-001 implementation

The owner authorized PLT-001 under the existing design. The local slice applies decisions 002, 003, 006, and 011 using Django LTS, DRF, PostgreSQL, Next.js with TypeScript and Tailwind, Docker Compose, and a Persian RTL page. [Local development](local-development.md) records the verified component versions and artifact sources. Docker Engine runs inside Ubuntu on WSL2 for this workstation. The local setup does not select production infrastructure or a deployment method.

## PLT-003 local authorization

[ADR 013](adr/013-local-public-identity.md) records the owner-approved local/isolated-CI email capture boundary and planned session separation. Production contact channel and provider remain undecided; the earlier PLT-003 contact deadline now applies before production use. Identity integration is not complete.

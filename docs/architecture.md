# Target Architecture and Dependency Flow

~~~mermaid
flowchart TD
 B[Browser] --> C[Caddy HTTPS]
 C --> W[Next.js web]
 C --> A[Django API and admin]
 W --> A
 B --> K[Keycloak]
 A --> K
 K --> I[(Identity DB)]
 A --> P[(Platform PostgreSQL)]
 A --> G[Iran payment adapter]
 A --> L[Classroom adapter]
 L --> M[BigBlueButton]
 B -->|WebRTC| M
 P --> T[Outbox dispatcher]
 T --> R[Redis]
 R --> J[Celery worker]
 J --> P
 J --> N[Domestic notifications]
~~~

The web app and API share a public origin. Route `/api/v1/`, `/auth/`, and the internal admin panel to Django, and route pages to Next.js. Identity and media use separate domains. The browser connects to media directly, bypassing the public web application. BBB and PSP keys are available only to their respective server-side adapters. Keep private SSR data out of public caches.

## Future repository layout

Implemented through PLT-002: `apps/api/modules/catalog` owns course/offering persistence, staff publication, selectors and read API. `contracts/openapi` and `packages/api-client` contain generated schema/types and a typed source client; Docker preserves their relative directory layout. Django staff admin is isolated from future domain accounts ([ADR 012](adr/012-catalog-and-staff-principals.md)). Web serves the PLT-001 status page and Persian catalog routes. Keycloak, the other business modules and deployment services in the target diagram are not yet implemented. See the [walkthroughs](onboarding/README.md).

~~~text
apps/web/                 public, student, teaching, staff UI
apps/api/config/          settings, urls, worker configuration
apps/api/modules/         business domains
apps/api/integrations/    OIDC, classroom, gateway, notification adapters
packages/api-client/      generated TypeScript client
packages/ui/              shared UI when reuse is demonstrated
contracts/openapi/        exported, versioned schema
infrastructure/           compose, proxy, ansible, monitoring
tests/                    system, e2e, load, recovery
docs/                     decisions, contracts, tasks, runbooks
skills/                   portable workflows
.github/workflows/        CI and later delivery
~~~

Create directories and services as they become necessary. The worker uses the same image and core logic with a separate command. Keycloak may initially share the PostgreSQL server with a separate database and database user. Queries and foreign keys into private Keycloak tables are prohibited.

## Module boundaries

| Owner | Exclusively owned data and operations | Consumers |
|---|---|---|
| accounts | Account, external identity, profile, instructor status | All modules through IDs and policy |
| catalog | Course, Offering, TeachingAssignment, capacity, publishing | Public catalog, enrollments, sessions |
| enrollments | Hold, Enrollment, access entitlements, capacity policy | Purchases and join requests |
| billing | Order, PaymentAttempt, Refund, ledger, reconciliation | Sales panel and instructor reports |
| classrooms | Session, room ID, issuing join requests | Students and instructors |
| notifications | Preferences and delivery outcomes | Event consumers |
| audit | Records of sensitive changes and evidence for support | Restricted to authorized administrators |

Within each module, use models for constraints, services for commands, selectors for reads, policies for authorization, api for validation and HTTP transport, and tests for behavior. Views, serializers, admin, and jobs use the same services. Depend on a module's public API and leave direct writes to its models to that module. Foreign keys within the core are allowed with an explicit deletion policy. Orchestrate purchases in the application layer, keep lock ordering consistent, and avoid circular imports. Check boundaries with import tests during PR review.

Keep network calls outside long-running transactions. Persist state changes and the outbox in one transaction, dispatch after commit, consume idempotently with a unique event_id, bound retries, and keep a queue for reviewing failures. Enforce capacity independently of the message broker. Synchronous processing suffices for simple needs at first.

## Scaling

Before splitting services, measure queries, indexes, memory, queues, p95 latency, and network cost. Move files and local state out of replicas first, cap database connections, then scale web and workers independently. Before extracting a module, specify data ownership, API compatibility, phased migration, observability, contract tests, and rollback.

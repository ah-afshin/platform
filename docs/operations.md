# CI/CD and Operations Plan for Iran

These are target procedures. Runner and VPS configuration require separate execution.

## Environments

- Local uses Compose, synthetic data, mock services, localhost-only ports, isolated named volumes, and local email. Web development is independent of the video server.
- Staging uses the same release digest, separate data and secrets, a PSP sandbox, and controlled classroom sessions. It can start as a temporary environment. If co-hosted, separate networks, resources, and volumes and record the shared-host risk. Keep load tests off production.
- Production uses a domestic VPS with Caddy, TLS, the app, a private database network, and off-host backups. Run BBB on a suitable separate host with DNS and a public IP. Verify UDP, NAT, TURN, TLS, and version compatibility against the official version-specific docs. Use Ansible with a non-sensitive inventory and idempotent execution. Development and production share code and promotable artifacts. Keep development tools and sample data out of production.

## Target delivery pipeline

1. Run PR checks with read-only permissions. Validate links and documentation status and run lint, formatting, type, unit, and architecture checks. Use temporary PostgreSQL for migrations from scratch and from the previous release, and detect model changes without migrations and schema drift. Check dependencies, licenses, secrets, and images. Pin actions and base images.
2. Build test artifacts and run system, Playwright, and failure-path tests on an isolated network. Attach results and sanitized logs to the PR. Run relevant checks for docs-only changes. Once checks are defined, merge only when required checks pass and blocking findings are resolved.
3. After merge to main, build the release once for the final revision, test those images, and record the SBOM, commit ID, and immutable digests. Publish to an authorized registry and verify a domestic copy. The vX.Y.Z tag points to a manifest for web, api, worker, schema version, configuration, and rollback instructions. Deploy by immutable identifier.
4. Deploy staging automatically after access is verified. Run migrations once under a lock, check readiness, and smoke-test sandbox purchases, sign-in, and roles. Production requires manual approval of a specific release, checks of backup freshness and disk space, protection against overlapping releases, and a rollback plan. The internal agent pulls only approved artifacts. If foreign CI is unreachable, verify and use the same release manifest via the domestic route.
5. Apply compatible migrations before shifting traffic. Compare health, errors, latency, queues, and financial discrepancies against the baseline. Announce maintenance when resources are constrained and use gradual rollout when capacity permits. On failure, return traffic to the last healthy digest only when the schema is compatible. Otherwise suspend affected writes and roll forward under authorized supervision. Production backup restoration is manual.

## Continuity during international outages

| Goal | Prepare while connected | During an outage |
|---|---|---|
| Keep service running | Fonts, scripts, DNS, identity, assets, media networking, payments, and alerts reachable within Iran | Check login and classroom paths from domestic ISPs, pause nonessential releases, identify degraded dependencies and offer a way to track affected requests |
| Restore the existing release | Two healthy releases, manifests, service images, configurations, backups, separate recovery keys, and media host installation packages accessible domestically | Verify digests in isolation, restore DB, files, and identity, then smoke-test and reconcile before reopening traffic |
| Develop and build a new release | An authorized Git mirror or complete bundle with required submodules and LFS objects, complete caches of locked packages, base images, local CI tools, and docs | Branch, test, and build locally without international access. If a dependency is missing, pause releases and retain the current healthy version |

The GitHub dashboard, external DNS, certificate renewal, network time, CAPTCHA, messaging, and cloud models are dependencies too. Product and runbook execution must remain available when models are unreachable. Test all three rows separately in staging with international egress blocked and domestic routes allowed. Claim offline support only after a successful drill.

## Backups and incidents

For budget discussion, propose an RPO of at most 15 minutes for financial data using WAL and an RTO of four hours for the core. Commit only after testing and approval. Take regular base backups, keep continuous WAL, and store separate copies of the identity DB, config, files, and keys. Keep at least one encrypted off-host copy with separate access. Verify integrity, retention, and cost. Before launch and monthly thereafter, restore on an isolated network with external sending disabled. Check migrations, accounts, purchases, balances, permissions, and actual elapsed time. After snapshot recovery, reconcile financial events with the provider before re-enabling workers.

Use Prometheus and Grafana for metrics, Loki for structured logs, and Sentry where domestically accessible or a sanitized alternative for error monitoring. Liveness checks only process health, readiness checks essential dependencies, and PSP outages are tracked separately. Send domestic alerts for disk, CPU, DB, queue latency, certificates, backup age, sign-in errors, and discrepancies. Record incidents with the [template](templates/incident.md), from detection to durable remediation.

## Classroom capacity and cost

Proposed scenarios are 1×25, 1×100, and 3×50 with an instructor, screen sharing, variable camera participation, and mobile users. Record the version and official requirements first. Run real WebRTC tests from multiple domestic networks. k6 measures API load only. Record join success, connection time, packet loss, jitter, CPU, RAM, ingress and egress, TURN use, and audio dropouts. Set sales limits using measured results and an approved safety margin. Report fixed web and media costs, bandwidth, backup, messaging, monitoring, and staging separately. More concurrent rooms may require distribution across hosts. A larger host count alone cannot guarantee single-room capacity.

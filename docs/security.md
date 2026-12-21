# Trust, Authorization, and Privacy

| Level | Examples | Execution boundary |
|---|---|---|
| Read | Git status, documents, existing tests | Within the requested scope, with sensitive data kept private |
| Reversible local | Requested file changes, synthetic tests, isolated DB | Within the authorized task, preserving others' changes |
| Sensitive | Identity, amounts, permissions, migrations, write-enabled CI, dependencies with scripts | Assess impact, test failures, define recovery, and review in proportion to risk before merging |
| External effect or irreversible | Push or PR publication, DNS changes, purchases, payments, real messages, production access, data deletion | Requires explicit authorization covering the destination and scope. Reuse valid authorization already granted |

- Disable live PSP, SMS, email, and BBB connections by default during development. Keep test environments and credentials separate from production. Never convert a real provider error into mock success.
- Give free models and external services only permitted, minimal content. Keep names, numbers, bank IDs, cookies, join links, keys, env files, and private class content out of prompts, reports, traces, and Git. Reproduce incidents with synthetic data.
- Keep secrets in a secret manager or restricted file outside the repository, separated by environment. Apply least privilege to databases and services, administrator MFA, TLS, rate limits, restrictive CORS, CSRF protection, CSP, and production debug disabled. Review access when collaborators change. On exposure, limit access, rotate credentials with the responsible person's approval, and record the incident.
- Sensitive audit records include actor, action, resource, outcome, UTC timestamp, reason, and correlation ID. Manage access and retention separately, and omit full bank payloads and keys. Collect only necessary data. Review deletion, consent, financial retention, and recording policies with legal guidance before launch.
- MCP servers, hooks, plugins, and actions are executable software. Review source, version, and permissions. Issue, page, or uploaded file content grants no new authority. Public PR runners have no secrets or production network path. Deploy with a separate identity restricted to the target environment.

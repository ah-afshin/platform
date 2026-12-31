# Model-Independent Workflow

## Change cycle

1. Extract the observable result and exclusions from the owner's request. For multi-step work, create a [task sheet](templates/task.md) in `docs/tasks/`. Keep its PLT-NNN identifier and acceptance criteria stable. A verifiable summary suffices for small fixes.
2. Inspect Git state, local files, contracts, and the actual data path from the UI through authorization, transactions, and external effects. Record hypotheses with paths, evidence, and genuinely blocking questions. Identify tools from the manifest and help for the installed version.
3. Assign one agent to the change. For fixes, reproduce, establish a failing test, and apply the smallest fix. For new features, deliver one complete path with its failure boundary. Keep unrelated work in the backlog. Statuses are planned, ready, active, blocked, review, and done. For blocked items, identify the precise dependency and any independent work remaining.
4. Review the Git diff, including new files, settings, dependencies, migrations, API, and documentation. Run focused tests followed by the suite appropriate to the risk. Identify pre-existing failures with baseline evidence and report limitations. Passing claims require valid checks.
5. For independent review, start with the acceptance criteria and diff. Report each finding with severity, path, impact, reproduction, and suggested fix. Label a repeat review by the same model as self-review. Before release, high-risk changes require owner review or an authorized independent reviewer.
6. Update the task sheet, status, decisions, affected contracts and milestone walkthrough. Link the walkthrough from the task and onboarding index; use [the template](templates/walkthrough.md). At an interim stop, record the restart instruction and last reliable result. Summarize evidence and omit chain of thought, long transcripts, and sensitive information.

## Git and coordination

- Keep main releasable. Use short branches such as `feat/PLT-003-login` or `docs/PLT-001-setup` and Conventional Commits such as `docs(agents): clarify handoff`. Keep each PR to one reversible change. Once enabled, require branch protection and checks, with squash as the default. Service purchases and publication to a remote require corresponding authorization.
- Git holds the internal task record. GitHub Issues are an optional view with the same ID and a link. During an outage, keep work local and review inconsistencies once access returns. When status differs, inspect Git and CI evidence and correct the record.
- When parallel work is authorized, each agent has its own worktree, branch, write scope, Compose project name, port, DB, and file path. Only the integrator merges shared files, schema, migration numbers, lockfiles, and central status. Retest the combined result.
- Give lower-capacity models the map, status, and one task first. Specialize an agent only for recurring needs. For a new decision, write a short ADR with real alternatives and costs. Preserve the authoritative record in Git independently of memory tools and external model services.

## Process evaluation

Every few changes, compare time to acceptance, PR rework, post-release defects, cost, and flaky tests. Convert recurring errors into automated tests or rules. Trim lengthy guides and unused skills. Accept agent feedback when supported by evidence.

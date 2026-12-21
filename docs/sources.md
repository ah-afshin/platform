# Prior Work and Client Compatibility

The initial design records that two owner-supplied documents from other projects were reviewed. Repository rules live in AGENTS.md and the linked documents. Verify time-sensitive claims or tool capabilities when using those sources. The two source attachments are referenced by filename below and are not present in the checked-out baseline.

| Source | Adopted practice | Adaptation |
|---|---|---|
| AI-ASSISTED-DEVELOPMENT-BEST-PRACTICES.md | Load context incrementally, default to one agent, define measurable tasks, use a sandbox, and review independently and evaluate outcomes | Add automation and parallel agents when justified and authorized |
| AI-PROJECT-BLUEPRINT.md | Shared entry point, ADRs, skill metadata, drift checks, migrations, access control, and separation of mocks | Serka's domain, runtime commands, authorization, infrastructure, and project-specific rules stay with Serka |

## Client integration

- Codex uses AGENTS.md when supported. Claude Code, Gemini, and Copilot have short entry files. For Cursor and other clients, explicitly add the root guide and status to context. Verify discovery by repeating E08 in the client being used.
- The skills directory is the portable reference. If a client requires a specific path, check its versioned documentation and use a thin adapter or a generated copy with an equivalence check. The initial design package installs nothing in global user settings. Workstation-specific setup is documented in [agent setup](agent-setup.md).
- Searching tracked text and symbols is the default. Graphify or a similar index is currently unnecessary. When adding one, record its version, source commit, rebuild time, local output path, privacy constraints, and tool-free fallback.
- The initial design package enables no MCP servers or hooks. Before adoption, record need, source, version and digest, read/write scope, data transfer, cost, fallback, OS, shell, timeout, failure behavior, and removal. Essential checks must also run in CI independently of hooks. See the [MCP inventory](mcp-servers.md) for the workstation audit.
- Internal skill versions are tracked in Git. For third-party dependencies, record the source, license, pinned revision, code review, next review date, and consistency of the catalog with installed content. When a contract changes, check the skill examples and client entry points as part of the change.

# Tooling Roadmap

| Gate | Decision or trigger | Evidence required |
|---|---|---|
| Workstation baseline | Audit Windows and retain working tools. The owner requested Docker and PostgreSQL preparation after the initial deferral. Docker download and registry access are blocked on the observed network. See the [installation record](development-environment.md#docker-and-postgresql-installation-attempt) | Windows versions, verified Linux engine and Compose plugin, and a disposable PostgreSQL query |
| Linux tool preparation | When the owner approves WSL setup, install the missing optional CLI utilities in Ubuntu as they become useful | Verify from the same shell that will run builds and agents |
| First application delivery | Start PLT-001 only with separate explicit owner authorization while using [engineering standards](engineering.md) to choose supported versions | Lockfiles, local checks, and acceptance evidence from PLT-001 |
| Verification skill | After a real UI and failure path exist, invoke create-verification-skill to capture behavior against the running application | A repeatable Playwright or equivalent check on the real UI, including a failure path. Keep deterministic checks runnable outside an agent |
| GitHub MCP | Activate only after an authorized read-only credential and a repository scope are available | Read-only configuration, minimal tool inventory, and one successful repository metadata or file read |
| Browser diagnostics | Prefer native browser controls or Playwright. Consider Chrome DevTools MCP for a concrete console, performance, or CDP investigation | Isolated browser profile, bounded access, and a demonstrated gap |
| Semantic navigation | Revisit Serena once ordinary Git, ripgrep, and IDE navigation are measurably inadequate | Scoped project, reviewed language servers, local indexing cost, and read-only pilot |
| Offline rehearsal | Once the actual toolchain and images are pinned, restore permitted caches using a clean environment | Recorded successful build or clearly identified missing artifacts |

Tooling aids delivery. It grants no implementation, publication, deployment, or account authority.

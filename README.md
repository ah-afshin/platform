# Platform | Engineering Handbook 1.0

A Persian-language platform for selling and hosting live classes, starting with Embedded Linux. The implementation provides a local service-status page and public course catalog backed by Django and PostgreSQL, with internal staff publication through Django admin.

## Start on Windows

Open a PowerShell terminal in the Git checkout and run `git rev-parse --show-toplevel` and `git status --short --untracked-files=all` to verify the root and local changes. Use [the workstation guide](docs/development-environment.md) for the WSL2 and Docker prerequisites.

## Run and verify the local stack

The [local development guide](docs/local-development.md) covers the Persian status page, API, PostgreSQL, and real outage and recovery checks from Linux, WSL, and PowerShell.

## Reading order

1. Start each session with the [agent guide](AGENTS.md) and [current status](PROJECT_STATUS.md).
2. Consult the [document map](docs/README.md) and [decision log](docs/decisions.md) for the reasoning behind the design.
3. Use the [roadmap](docs/roadmap.md) and [first task](docs/tasks/PLT-001.md) for the delivery sequence and scope of the first change.
4. See [skills](skills/README.md) for portable workflows.
5. Follow [developer onboarding and milestone walkthroughs](docs/onboarding/README.md) to learn the actual code and practice safe changes.

## Prompt for a session without prior context

> Read AGENTS.md and PROJECT_STATUS.md from the root first. Verify the actual Git state. Report the current goal, constraints, relevant open decisions, and first authorized task, with document paths. If I have only requested review or design, leave implementation for a separate request.

An example of explicit authorization for future implementation is “I approve the design. Implement only PLT-001 against its acceptance criteria. Record the outcome and evidence in the repository.” The example itself grants no authorization.

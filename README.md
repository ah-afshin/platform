# Platform | Engineering Handbook 1.0

A Persian-language platform for selling and hosting live classes, starting with Embedded Linux. This release contains documentation and workflows only. Running the application, installing application dependencies, and connecting to a server are outside this phase.

## Start on Windows

If starting from the original ZIP, extract it into the root of an empty clone. Place `AGENTS.md` alongside the hidden `.git` directory and retain the clone's existing `.git` directory. From that directory in PowerShell, run `git rev-parse --show-toplevel` and `git status --short --untracked-files=all` to verify the root and local changes. Review the files before each commit. The documents require no special software to read.

## Reading order

1. Start each session with the [agent guide](AGENTS.md) and [current status](PROJECT_STATUS.md).
2. Consult the [document map](docs/README.md) and [decision log](docs/decisions.md) for the reasoning behind the design.
3. Use the [roadmap](docs/roadmap.md) and [first task](docs/tasks/PLT-001.md) for the delivery sequence and scope of the first change.
4. See [skills](skills/README.md) for portable workflows.

## Prompt for a session without prior context

> Read AGENTS.md and PROJECT_STATUS.md from the root first. Verify the actual Git state. Report the current goal, constraints, relevant open decisions, and first authorized task, with document paths. If I have only requested review or design, leave implementation for a separate request.

An example of explicit authorization for future implementation is “I approve the design. Implement only PLT-001 against its acceptance criteria. Record the outcome and evidence in the repository.” The example itself grants no authorization.

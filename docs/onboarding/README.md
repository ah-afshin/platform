# Developer onboarding

This path helps the owner learn to maintain the platform incrementally. Start with the actual code, make one prediction, run one check, and explain the result before modifying behavior. English is the repository language; the product UI is Persian and RTL.

1. Read [current status](../../PROJECT_STATUS.md), the [reference map](../README.md) and [architecture](../architecture.md). Separate implemented modules from the target architecture.
2. Prepare the [development environment](../development-environment.md) and follow [local development](../local-development.md). Use a dedicated Compose project and synthetic data. Do not share outage-test databases.
3. Follow [PLT-001: local service health](../walkthroughs/PLT-001.md), then [PLT-002: catalog and publication](../walkthroughs/PLT-002.md), and [PLT-003: verified identity and scoped teaching](../walkthroughs/PLT-003.md).
4. Before a change, read its task, relevant [contracts](../contracts.md), [decisions](../decisions.md) and [workflow](../workflow.md). Run the smallest relevant test, then the integrated checks.

Walkthroughs are educational maps, not a second specification or runbook. Their [template](../templates/walkthrough.md) is part of milestone completion. Read the task evidence for what was actually tested; a command appearing in a walkthrough does not establish a passing result. Ask a future agent to explain one source file or one test at a time, then try the prediction exercises independently.

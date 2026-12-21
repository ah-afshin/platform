# AI Agent Setup

## Common entry point

Use [AGENTS.md](../AGENTS.md), [project status](../PROJECT_STATUS.md), and one task as the initial context. Select references from the [map](README.md) and [repository skill index](../skills/README.md). Claude Code, Gemini and Copilot have short entry files. For Cursor or a client without automatic discovery, explicitly attach the root guide and status. Repeat E08 from [quality](quality.md) with a fresh agent. Keep repository instructions in English and reply to the owner in Persian unless requested otherwise.

The project works with plain Git and Markdown. MCP, third-party skills, and provider-specific plugins are optional workstation capabilities. Before configuring another client, check its documented discovery path and user or project scope. Preserve existing configuration and avoid adding duplicate tools.

## Installed workstation skills

The following skills were installed to new directories under `%USERPROFILE%\.codex\skills` on 2026-12-21. These are local Codex installations. To use one in another client, add only that skill through the client-supported discovery mechanism. Installation placed the files without running the upstream skill scripts, setting up hooks, or installing creative tool dependencies. Start a fresh Codex turn to discover new skills.

| Skill | When to use | Official source and pin |
|---|---|---|
| deslop | Review cleanup opportunities in a code diff while preserving deliberate comments, defensive logic, and existing behavior | [Cursor team kit](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/cursor-team-kit/skills/deslop) |
| create-verification-skill | After an app exists, build a verification workflow from real user actions and acceptance checks | [Cursor pstack](https://github.com/cursor/plugins/tree/6e5454d3122958dd6a90e7299668a37cf2440ec3/pstack/skills/create-verification-skill) |
| improve-codebase-architecture and codebase-design | Review architecture after there is code and evidence of friction. codebase-design supplies the vocabulary requested by the architecture skill | [Matt Pocock engineering skills](https://github.com/mattpocock/skills/tree/6634aff3416b6cd9cc6ac825ab68349096ff35eb/skills/engineering) |
| impeccable | First design skill to consider for substantive UI design, critique, and polish, including RTL, responsive states, and accessibility. Version 4.13.16 | [Paul Bakaus](https://github.com/pbakaus/impeccable/tree/ba1ff6f68a9f5ac8b0ef3275214765a0ec41a83f/.agents/skills/impeccable) |
| ui-ux-pro-max | Consult the local design dataset and use it to review specific UI and UX choices | [Next Level Builder](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/379cf5c88b5e7978040eb244b8e1ad684e4e63f6/.claude/skills/ui-ux-pro-max) |
| antialgorithm | Generate and weigh creative alternatives when a creative choice is open | [mankidev](https://github.com/mankidev/antialgorithm/tree/c40b60225b07eae3b720c716f393820caae36bd6) |
| apple-design | Use Emil Kowalski's web-focused skill when motion, gesture, spatial interaction, or typography needs attention | [Emil Kowalski](https://github.com/emilkowalski/skills/tree/82d613b20ae1ef6e8c1951232d8f8edabf784f95/skills/apple-design) |
| awesome-design-md | Consult examples for design-system research. The linked directory is a reference collection | [VoltAgent collection](https://github.com/VoltAgent/awesome-design-md/tree/main/design-md) |

The owner-supplied name apple-design can refer to several public packages. This setup chose Emil Kowalski's web-focused skill for the planned web application. Inspect references for general design patterns and define the platform's own visual design when there is an approved design task.

To install or update a skill, use Codex's skill-installer with the pinned repo, revision, and directory. Review upstream licensing, instructions, dependencies, and permissions before execution. Preserve notices in archived copies as required by the license. Stage updates outside existing install directories, then replace only the intended skill after verification. Remove a skill by removing only its dedicated user skill directory. Verify the name and front matter in a fresh session. The Impeccable launcher may obtain its pinned engine at first use, depending on the upstream release. Its engine and hooks were not run during setup. Use the repository standards and permitted cached skill text if the engine or internet is unavailable.

## Bundled skills in the audited Codex session

- Content: imagegen, documents, pdf, Presentations, Spreadsheets, template-creator, visualize.
- Tools: computer-use, cloud-desktop, cloud-environment-runtime, excel-live-control, video-understanding.
- Pages and sites: write-page, maintain-space, organize-space, page-comments, manage-schedules, sites, sites-remix.
- Skills and plugins: openai-docs, skill-creator, skill-installer, plugin-management.

These were already listed in the active skill catalog. Plugin-backed skills can require their corresponding tool surface in the current client. Use the client catalog and [official Codex skill documentation](https://learn.chatgpt.com/docs/build-skills) for discovery; use their source documents or local exports when the associated tool surface is unavailable.

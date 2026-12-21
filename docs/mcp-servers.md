# MCP Servers

## Workstation configuration and verification

Codex CLI 0.179.0-alpha.5.1 supports MCP settings in TOML. Use `.codex/config.toml` for a trusted project. The workstation file is ignored by Git because it contains machine-specific paths. Check the effective status from this project directory with `codex mcp list` and start a fresh agent session to expose new tools. Each other client can map the launchers to its documented project-scoped stdio or HTTP configuration. See the [Codex MCP guide](https://learn.chatgpt.com/docs/extend/mcp) and [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference).

| Server | State on Windows | Verified behavior and boundary |
|---|---|---|
| Context7 | Installed `@upstash/context7-mcp@4.9.15`. Enabled in this project's local Codex configuration | Initialized over stdio and used both `resolve-library-id` and `query-docs` to resolve Next.js and retrieve App Router documentation without credentials. These are the only tools exposed in the project configuration. Queries go to Context7, so use public API and library context only |
| Microsoft Playwright MCP | Installed `@playwright/mcp@0.0.88`. Configured as an opt-in entry, disabled by default where native browser controls suffice | Initialized over stdio, opened a synthetic page on localhost in isolated, headless Edge, and returned its expected accessible heading. Use for concrete browser verification gaps, with a temporary profile, approved local origin, sandbox and workspace file restrictions |
| Official GitHub MCP | Configured as a disabled read-only HTTP entry. Native stdio is the preferred later option if the hosted endpoint is inaccessible | An unauthenticated GET to the hosted endpoint from Windows returned 403. No credential, MCP login, or repository operation was attempted. Authorized read-only access and testing are pending |
| Chrome DevTools MCP | Evaluated, deferred | Consider for targeted performance traces or deeper CDP diagnostics when native browser controls and Playwright cannot supply the needed evidence |
| Serena | Evaluated, deferred | Consider for semantic navigation when the repository has source code and conventional search or IDE navigation shows a measurable gap |

The pre-existing user configuration declared `node_repl`. The current session also offered native browser and web tooling. Existing global agent configuration was preserved. The audit inspected config file presence and server names for selected Codex, Cursor, Claude, Gemini, and VS Code user paths, without displaying credential or configuration values.

## Local npm servers

To reproduce installation on Windows or Linux, choose a dedicated user-owned prefix and cache outside the repository. Run the following in the intended environment with its own prefix and cache paths.

~~~sh
npm install --prefix <local-prefix> --cache <local-cache> --ignore-scripts --no-audit --no-fund --save-exact @upstash/context7-mcp@4.9.15 @playwright/mcp@0.0.88
~~~

On the audited machine the prefix is `%LOCALAPPDATA%\PlatformDevTools\mcp-2026-12-21`. In a trusted project's local config, set `command` to the verified Node executable and the first argument to the installed package's executable JavaScript path, resolved from the package.json `bin` field. Limit server tools with `enabled_tools`. For Playwright, use `--headless --isolated --browser msedge --allowed-origins http://127.0.0.1:3000` on this Windows workstation. Port 3000 is a placeholder for a future local application origin. Use an installed browser supported by the actual host, keep its sandbox on, and never attach a daily-use signed-in profile. The origin option limits ordinary requests and does not provide hard network isolation or prevent redirects. For stronger isolation, use the project's local network boundary.

Test a Context7 connection with a generic request to resolve Next.js and check that the returned library is the intended one. For Playwright, start a temporary localhost fixture, navigate to it, and verify an expected rendered or accessible heading using a snapshot. Allow ordinary navigation and UI actions only for the task. Avoid enabling arbitrary browser code or unrestricted filesystem access. See [Context7](https://github.com/upstash/context7) and [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp).

To update either server, review release notes, package scripts, capabilities, and license, install pinned versions in a new prefix, test them, and change the local launcher paths. To uninstall, disable the project entry, then remove only that dedicated package or prefix when unused. Keep the local lockfile and approved package cache to reproduce an offline installation. Context7 lookups still require network access, with official cached docs as fallback. The isolated browser can test local pages offline when the package and browser are available.

## GitHub MCP

Prefer Git and the local task records for routine work. If the owner authorizes GitHub access, limit a fine-grained credential to the intended repository and read-only contents and metadata. Inject it from the approved local secret store into the agent process, without storing its value in Git, examples, or shell history. Keep server-side read-only controls and the client tool allowlist in addition to the limited credential.

The disabled Codex HTTP entry uses the official `https://api.githubcopilot.com/mcp/` endpoint, `X-MCP-Readonly: true`, the `repos` toolset, and an allowlist limited to `get_file_contents`. It reads the token via `bearer_token_env_var = "PLATFORM_GITHUB_MCP_TOKEN"`. For a supported official native binary, use stdio with the server's `--read-only` flag and an explicit repository tool selection, with `GITHUB_PERSONAL_ACCESS_TOKEN` provided to that process by the secret store. Pin a reviewed release and verify its official checksum. After authorization, check the exported tools and perform one read of a harmless file in the approved repository. If the hosted route is blocked, retest via the official local binary, which still requires GitHub API access. Upgrade by reviewing the next release and repeating the read-only verification. Disable the entry, remove the isolated binary if installed, and have the owner revoke the credential when decommissioning. See the [official GitHub MCP server](https://github.com/github/github-mcp-server) and [remote server guide](https://github.com/github/github-mcp-server/blob/main/docs/remote-server.md).

## Later activation

[Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) can reveal browser contents, console data, and network information. Review the exact version, telemetry options, and access scope before using it with an isolated development profile. [Serena](https://github.com/oraios/serena) provides semantic code tools and may invoke language servers and file operations. Restrict its project root, select read-only capabilities for evaluation, and review language-server dependencies. Neither package was installed. Native tools, Git and ripgrep, and project tests remain the offline fallbacks.

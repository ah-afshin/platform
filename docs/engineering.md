# Engineering Standards

## Environment and tooling

The reference development environment is Linux. On Windows, run Linux containers under WSL2 using Docker Engine with Compose and Buildx, or Docker Desktop where available. A VirtualBox Linux VM with Docker Engine and Compose v2 is another option. The clone on D: is usable from PowerShell. Its WSL path is `/mnt/d/aha-temp/platform`. If bind mounts are slow, create a separate clone on the Linux filesystem and synchronize through Git. Use a single environment to write to a working tree at a time. Keep virtual environments and node_modules separate across operating systems.

- In PLT-001, record supported versions of Python, Node LTS, PostgreSQL, Django LTS, and Next.js, including compatibility and end-of-support dates. Use uv and uv.lock for Python, and pnpm and pnpm-lock.yaml for web. Record package manager versions and use frozen installs in CI. Pin base images by version and digest, and update them in separate PRs.
- Use UTF-8, LF, lowercase English paths, and English identifiers, commit messages, and repository documentation. Use Ruff format/check, type hints, and mypy with django-stubs for Python. Run pytest and pytest-django against real PostgreSQL. Use TypeScript strict mode, ESLint, Prettier, Vitest, and Testing Library. Use Playwright for end-to-end flows and k6 for API loads. Pin versions following compatibility tests.
- Keep testing and validation close to the module that owns the logic. Use thin views, input allowlists, and traceable errors with no public stack traces. For new dependencies, record the reason, license, maintainer, and removal path. Generate the schema with drf-spectacular and the client with openapi-typescript. Regenerate generated files instead of editing them by hand.
- Include migrations with model changes and test upgrades from the previous release. Split high-risk changes over releases into expand, resumable backfill, read cutover, and contract. Keep sensitive data out of fixtures, screenshots, and traces.
- Keep local files, keys, dumps, caches, video, and large generated output out of Git. Include only placeholders and required/optional descriptions in .env.example. Incomplete sensitive configuration must fail production startup.

## Persian UI

Set HTML `lang=fa` and `dir=rtl`. Use CSS logical properties and `dir=auto` or `bdi` for user-provided text. Keep code, terminal text, and file paths LTR and copyable as-is. Normalize Persian and Arabic digits to ASCII in numeric fields. Preserve passwords and codes exactly. Store timestamps in UTC, use ISO 8601 with offset for the API, and display Solar Hijri dates in Asia/Tehran with the time zone stated. Show digit grouping and currency units. Receipts include the exact rial amount. Host appropriately licensed fonts and assets required for purchases and classes domestically.

Use shared color, spacing, and typography tokens for a responsive UI. Target WCAG 2.2 AA with keyboard navigation, visible focus, errors associated with the relevant fields, and status cues independent of color. Design empty, loading, error, connection loss, payment under review, and session expiry states. Check price labels, dates, and mixed-direction text such as a Persian sentence meaning "STM32 board and the /dev/ttyUSB0 path" at 360 px and desktop widths.

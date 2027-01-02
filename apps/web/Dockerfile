ARG PLAYWRIGHT_BROWSER_IMAGE=mcr.microsoft.com/playwright:v1.66.1-noble@sha256:6e51ecafc37cbc4a35e851b5610767561f89e7f0de7d2e91032b74a24f854199
FROM platform-local/ubuntu-base:24.04.5 AS web-tools

RUN apt-get update -o Acquire::Languages=none \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends ca-certificates curl xz-utils \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSL --retry 2 --max-time 240 https://nodejs.org/dist/v24.21.0/node-v24.21.0-linux-x64.tar.xz -o /tmp/node.tar.xz \
    && echo 'fd8e59d5a511510f6a298afb548f18c7d2b1be404d8b4a27d94fbe49f56cb2d6  /tmp/node.tar.xz' | sha256sum --check \
    && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 --no-same-owner \
    && rm /tmp/node.tar.xz \
    && npm install --global --ignore-scripts pnpm@11.24.0

ENV NEXT_TELEMETRY_DISABLED=1
WORKDIR /repo/apps/web
COPY apps/web/package.json apps/web/pnpm-lock.yaml ./
RUN --mount=type=cache,target=/root/.local/share/pnpm/store \
    pnpm install --frozen-lockfile --ignore-scripts --store-dir=/root/.local/share/pnpm/store --network-concurrency=8 --fetch-timeout=600000
FROM web-tools AS web
COPY packages/api-client/ /repo/packages/api-client/
COPY contracts/openapi/ /repo/contracts/openapi/
COPY apps/web/ ./
RUN pnpm build

CMD ["pnpm", "start"]

FROM ${PLAYWRIGHT_BROWSER_IMAGE} AS browser
# Official image supplies the matching browsers and native libraries. Keep the
# project's checksummed Node/pnpm and locked test dependencies from our build.
COPY --from=web-tools /usr/local/ /usr/local/
COPY --from=web /repo/ /repo/
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    NEXT_TELEMETRY_DISABLED=1
WORKDIR /repo/apps/web
RUN node -e "if (require('@playwright/test/package.json').version !== '1.66.1') throw Error('Update the pinned Playwright image and package together')"
CMD ["pnpm", "test:e2e"]

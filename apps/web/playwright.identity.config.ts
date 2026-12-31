import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  testMatch: "identity.spec.ts",
  reporter: "line",
  workers: 1,
  retries: 0,
  preserveOutput: "never",
  use: {
    actionTimeout: 15_000,
    navigationTimeout: 20_000,
    channel: process.env.PLAYWRIGHT_CHANNEL === "msedge" ? "msedge" : undefined,
    trace: "off",
    screenshot: "off",
    video: "off",
  },
});

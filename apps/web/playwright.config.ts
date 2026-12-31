import { defineConfig, devices } from "@playwright/test";

const use = {
  ...devices["Desktop Chrome"],
  baseURL: process.env.PLAYWRIGHT_BASE_URL ?? "http://127.0.0.1:3000",
};

export default defineConfig({
  testDir: "./tests",
  testMatch: "**/*.spec.ts",
  reporter: "line",
  use:
    process.env.PLAYWRIGHT_CHANNEL === "msedge"
      ? { ...use, channel: "msedge" }
      : use,
});

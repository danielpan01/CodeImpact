import { availableParallelism } from "node:os";
import { defineConfig, devices } from "@playwright/test";

// Isolated servers ensure tests exercise this checkout, not stale user processes.
const apiPort = 8002;
const webPort = 5174;

export default defineConfig({
  // Heavy fixtures share the same bounded analysis service. Cap browser
  // concurrency without increasing the production worker timeout.
  workers: Math.min(3, Math.max(1, Math.floor(availableParallelism() / 2))),
  testDir: "./tests",
  testIgnore: "**/quality/**",
  outputDir: "test-results/e2e",
  use: {
    baseURL: `http://127.0.0.1:${webPort}`,
    colorScheme: "light",
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command: `../.venv/bin/python -m uvicorn browser_api:app --app-dir ../tests --host 127.0.0.1 --port ${apiPort}`,
      url: `http://127.0.0.1:${apiPort}/health`,
      reuseExistingServer: false,
    },
    {
      command: "npm run dev",
      env: {
        CODEIMPACT_API_PORT: String(apiPort),
        CODEIMPACT_WEB_PORT: String(webPort),
      },
      url: `http://127.0.0.1:${webPort}`,
      reuseExistingServer: false,
    },
    {
      command:
        "npm run build && ../.venv/bin/python -m codeimpact.serve --port 8003 --static-dir dist",
      env: {
        CODEIMPACT_ACCESS_KEY: "browser-test-only-pilot-key-with-32-characters",
        CODEIMPACT_REQUESTS_PER_MINUTE: "600",
        CODEIMPACT_CONCURRENCY: "8",
      },
      url: "http://127.0.0.1:8003/ready",
      reuseExistingServer: false,
    },
  ],
  projects: [
    {
      name: "desktop",
      use: {
        ...devices["Desktop Chrome"],
        channel: "chromium",
        launchOptions: { args: ["--disable-gpu"] },
      },
    },
    {
      name: "mobile",
      use: {
        ...devices["Pixel 7"],
        channel: "chromium",
        launchOptions: { args: ["--disable-gpu"] },
      },
    },
    {
      name: "firefox",
      testMatch: [
        "**/release.spec.ts",
        "**/impact.spec.ts",
        "**/comparison-review.spec.ts",
        "**/lifecycle-review.spec.ts",
        "**/atlas-review.spec.ts",
        "**/horizon-review.spec.ts",
        "**/prism-review.spec.ts",
        "**/meridian-review.spec.ts",
        "**/saved-report.spec.ts",
        "**/pilot.spec.ts",
        "**/diagnostics.spec.ts",
      ],
      use: { ...devices["Desktop Firefox"] },
    },
    {
      name: "webkit",
      testMatch: [
        "**/release.spec.ts",
        "**/impact.spec.ts",
        "**/comparison-review.spec.ts",
        "**/lifecycle-review.spec.ts",
        "**/atlas-review.spec.ts",
        "**/horizon-review.spec.ts",
        "**/prism-review.spec.ts",
        "**/meridian-review.spec.ts",
        "**/saved-report.spec.ts",
        "**/pilot.spec.ts",
        "**/diagnostics.spec.ts",
      ],
      use: { ...devices["Desktop Safari"] },
    },
    {
      name: "webkit-phone",
      testMatch: [
        "**/release.spec.ts",
        "**/impact.spec.ts",
        "**/comparison-review.spec.ts",
        "**/lifecycle-review.spec.ts",
        "**/atlas-review.spec.ts",
        "**/horizon-review.spec.ts",
        "**/prism-review.spec.ts",
        "**/meridian-review.spec.ts",
        "**/saved-report.spec.ts",
        "**/pilot.spec.ts",
        "**/diagnostics.spec.ts",
      ],
      use: { ...devices["iPhone 13"] },
    },
  ],
});

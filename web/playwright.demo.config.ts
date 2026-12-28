import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "walkthrough",
  outputDir: "test-results/walkthrough",
  use: {
    baseURL: "http://127.0.0.1:4175/CodeImpact/",
    colorScheme: "light",
    trace: "retain-on-failure",
  },
  webServer: {
    command:
      "../.venv/bin/python -m http.server 4175 --bind 127.0.0.1 --directory demo-dist",
    url: "http://127.0.0.1:4175/CodeImpact/",
    reuseExistingServer: false,
  },
  projects: [
    {
      name: "desktop",
      use: { ...devices["Desktop Chrome"], channel: "chromium" },
    },
    {
      name: "phone",
      use: { ...devices["iPhone 13"], viewport: { width: 320, height: 720 } },
    },
  ],
});

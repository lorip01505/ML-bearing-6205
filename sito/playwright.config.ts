import { defineConfig } from "@playwright/test";

// Uses the Microsoft Edge already installed on Windows: no browser download
export default defineConfig({
  testDir: "./e2e",
  outputDir: "./test-results/output",
  timeout: 90_000,
  workers: 2,
  reporter: [["list"]],
  use: {
    baseURL: "http://localhost:4317",
    channel: "msedge",
    launchOptions: { args: ["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] },
  },
  webServer: {
    command: "npm run build && npm run preview",
    url: "http://localhost:4317",
    reuseExistingServer: true,
    timeout: 180_000,
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 } },
    { name: "phone", use: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } },
  ],
});

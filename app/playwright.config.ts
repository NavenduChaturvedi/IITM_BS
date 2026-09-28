import { defineConfig, devices } from "@playwright/test";
import { existsSync } from "node:fs";

// The cloud container ships Chromium at /opt/pw-browsers; elsewhere Playwright's own download is used.
const localChromium = "/opt/pw-browsers/chromium";

export default defineConfig({
  testDir: "e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://localhost:4173",
    launchOptions: existsSync(localChromium) ? { executablePath: localChromium } : {},
  },
  // PC is the main study device for the degree; phones must work too
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], viewport: { width: 1440, height: 900 } } },
    { name: "phone", use: { ...devices["Pixel 7"] } },
  ],
  webServer: { command: "npm run preview", url: "http://localhost:4173", reuseExistingServer: true, timeout: 30_000 },
});

import { defineConfig, devices } from "@playwright/test";
import { existsSync } from "node:fs";

// The cloud container ships Chromium at /opt/pw-browsers; elsewhere Playwright's own download is used.
const localChromium = "/opt/pw-browsers/chromium";

export default defineConfig({
  testDir: "e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://localhost:4173",
    ...devices["Pixel 7"],
    launchOptions: existsSync(localChromium) ? { executablePath: localChromium } : {},
  },
  webServer: { command: "npm run preview", url: "http://localhost:4173", reuseExistingServer: true, timeout: 30_000 },
});

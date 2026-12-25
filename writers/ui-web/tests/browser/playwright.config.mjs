// The browser test of the writer ui-web: the console's output for the synthetic service of
// writers/fixtures/console-kinds, served by the test's own server (server.mjs). The case against a
// real service and the live graph page of a real spec build have their own configuration
// (playwright.service.config.mjs, `task writers:service`).
import {defineConfig} from "playwright/test"

export default defineConfig({
  testDir: ".",
  globalSetup: "./network.mjs",
  testMatch: "*.spec.mjs",
  testIgnore: ["old.spec.mjs", "served.spec.mjs", "service.spec.mjs", "site.spec.mjs"],
  outputDir: "../../../../build/writers/ui-web/browser-results",
  reporter: "list",
  timeout: 30000,
  use: {browserName: "chromium", headless: true},
})

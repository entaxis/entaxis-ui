// The browser test of a page of the old catalog on this line (`task writers:old`).
import {defineConfig} from "playwright/test"

export default defineConfig({
  testDir: ".",
  globalSetup: "./network.mjs",
  testMatch: "old.spec.mjs",
  outputDir: "../../../../build/writers/ui-web/browser-old-results",
  reporter: "list",
  timeout: 30000,
  use: {browserName: "chromium", headless: true, javaScriptEnabled: false},
})

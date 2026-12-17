// The browser test of the writer ui-web against a real service: the console of spec's example
// todo-docker in front of the Go service built from it (service.spec.mjs, `task writers:service`).
import {defineConfig} from "playwright/test"

export default defineConfig({
  testDir: ".",
  testMatch: "service.spec.mjs",
  outputDir: "../../../../build/writers/ui-web/browser-service-results",
  reporter: "list",
  timeout: 30000,
  use: {browserName: "chromium", headless: true},
})

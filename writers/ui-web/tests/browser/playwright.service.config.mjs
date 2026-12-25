// The browser test of the writer ui-web against a real service: the console of spec's example
// todo-docker in front of the Go service built from it (service.spec.mjs), and the live graph page
// as a real spec build writes it, ui-layout's wasm module beside it (site.spec.mjs); both built by
// `task writers:service`.
import {defineConfig} from "playwright/test"

export default defineConfig({
  testDir: ".",
  globalSetup: "./network.mjs",
  testMatch: ["service.spec.mjs", "site.spec.mjs"],
  outputDir: "../../../../build/writers/ui-web/browser-service-results",
  reporter: "list",
  timeout: 30000,
  use: {browserName: "chromium", headless: true},
})

// The browser test of the page of served/fixtures against its service (`task served`). The service
// listens on a free port and names it in the first line of its trace.
import {defineConfig} from "playwright/test"

export default defineConfig({
  testDir: ".",
  globalSetup: "./network.mjs",
  testMatch: "served.spec.mjs",
  outputDir: "../../../../build/writers/ui-web/browser-served-results",
  reporter: "list",
  timeout: 30000,
  use: {browserName: "chromium", headless: true},
  webServer: {
    command: `${process.env.UI_SERVED_RUNNER} --bindings build/bindings.json build/module/cir/door.wasm`,
    cwd: "../../../../served/fixtures/door",
    wait: {stdout: /"bound":"\\"(?<ui_served_service>[\d.:]+)\\""/},
  },
})

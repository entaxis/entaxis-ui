// A button outside a form (records/console-design.md D188):
// the synthetic page of writers/fixtures/jsx/runs, served by the test's own server (server.mjs) with the
// page clock installed. A press of a row's button sends the action with the row's scenario and the row
// shows the status of the run.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    api.workbench.scenarios = [
      {name: "open-and-close", status: "failed", steps: 4},
      {name: "reopen", status: "failed", steps: 6},
    ]
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

test("a button in no form sends its action with the arguments of its row", async ({page, api}) => {
  await page.clock.install()
  await page.goto(new URL("runs.html", api.url).href)
  await expect(page.locator("form")).toHaveCount(0)
  const status = name => page.locator(`[id="runs.list.${name}.scenario.status"]`)
  await expect(status("reopen")).toHaveText("failed")
  await page.getByRole("button", {name: "Run reopen", exact: true}).click()
  await expect(status("reopen")).toHaveText("passed")
  await expect(status("open-and-close")).toHaveText("failed")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/scenarios/reopen/run", "{}"]])
})

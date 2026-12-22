// A button outside a form and the tone of a badge at the end of a row (records/console-design.md D188):
// the synthetic page of writers/fixtures/jsx/runs, served by the test's own server (server.mjs) with the
// page clock installed. A press of a row's button sends the action with the row's scenario and the row
// shows the status of the run; the last value of a row keeps the color of its tone, and a plain one is grey.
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

test("a badge at the end of a row has the color of its tone and a plain value the muted one", async ({page, api}) => {
  await page.goto(new URL("runs.html", api.url).href)
  const rgb = text => text.match(/[0-9]+/g).slice(0, 3).map(Number)
  const token = name => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)
  for (const [row, name] of [["ok", "ok"], ["info", "info"], ["warn", "warn"], ["error", "error"], ["neutral", "muted"], ["plain", "muted"]]) {
    const color = await page.locator(`[id="runs.tones.${row}.value"]`).evaluate(el => getComputedStyle(el).color)
    expect(rgb(color), row).toEqual(rgb(await token(name)))
  }
})

// A workbench as entaxis-studio shows one (records/console-design.md D140): the synthetic page of
// writers/fixtures/jsx/workbench, served by the test's own server (server.mjs) with the page clock
// installed. Its chips count the model's diagnostics and its paragraph the scenarios, each the
// runtime's count of the live list or map, which follows the data on the next poll; each chip's tone
// follows the comparison of its count with a natural through its mapping (D141). The number of the
// model's types and its tone were known when the page was built and show without JavaScript. The page is
// written as a screenshot at 1400 px in the dark mode to build/writers/ui-web/screenshots/.
import {expect, test as base} from "playwright/test"
import {fileURLToPath} from "node:url"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The model's diagnostics and scenarios as a studio service answers them. */
function seed(api) {
  api.workbench.diagnostics = {
    errors: [],
    warnings: ["unused field `note`", "state `Paused` is unreachable"],
    obligations: {identity: "ticket.spec", contrastHolds: "theme.spec", toneName: "appearance.spec"},
  }
  api.workbench.scenarios = [
    {name: "open-and-close", status: "passed", steps: 4},
    {name: "reopen", status: "failed", steps: 6},
  ]
}

test("the chips count the live diagnostics, and their tones follow the counts", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const chip = id => page.locator(`[id="workbench.${id}"]`)
  await expect(chip("summary.errors")).toHaveText("0 errors")
  await expect(chip("summary.warnings")).toHaveText("2 warnings")
  await expect(chip("summary.obligations")).toHaveText("3 obligations")
  await expect(chip("summary.errors")).toHaveAttribute("data-tone", "ok")
  await expect(chip("summary.warnings")).toHaveAttribute("data-tone", "warn")
  await expect(chip("summary.obligations")).toHaveAttribute("data-tone", "warn")
  await expect(chip("scenarios")).toHaveText("2 scenarios")
  api.workbench.diagnostics.errors.push("no initial state")
  api.workbench.diagnostics.warnings = []
  delete api.workbench.diagnostics.obligations.toneName
  api.workbench.scenarios.pop()
  await page.clock.runFor(2000)
  await expect(chip("summary.errors")).toHaveText("1 errors")
  await expect(chip("summary.warnings")).toHaveText("0 warnings")
  await expect(chip("summary.obligations")).toHaveText("2 obligations")
  await expect(chip("scenarios")).toHaveText("1 scenarios")
  await expect(chip("summary.errors")).toHaveAttribute("data-tone", "error")
  await expect(chip("summary.warnings")).toHaveAttribute("data-tone", "ok")
  await expect(chip("summary.obligations")).toHaveAttribute("data-tone", "warn")
  // Each tone's color is its token's.
  for (const [id, tone] of [["summary.errors", "error"], ["summary.warnings", "ok"]]) {
    const color = await chip(id).evaluate(el => getComputedStyle(el).color)
    const ink = await page.evaluate(t => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${t}`).trim(), tone)
    expect(color.match(/[0-9]+/g).slice(0, 3).map(Number)).toEqual(ink.match(/[0-9]+/g).slice(0, 3).map(Number))
  }
})

test("the number of the model's types and its tone show without JavaScript", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(new URL("workbench.html", api.url).href)
  await expect(page.locator('[id="workbench.model.types"]')).toHaveText("4 types")
  await expect(page.locator('[id="workbench.model.types"]')).toHaveAttribute("data-tone", "info")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

test("the workbench at 1400 px in the dark mode", async ({browser, api}) => {
  seed(api)
  const context = await browser.newContext({colorScheme: "dark", viewport: {width: 1400, height: 900}})
  const page = await context.newPage()
  await page.goto(new URL("workbench.html", api.url).href)
  await expect(page.locator('[id="workbench.summary.warnings"]')).toHaveText("2 warnings")
  await page.screenshot({path: `${SHOTS}workbench-dark-1400.png`, fullPage: true})
  await context.close()
})

// A workbench as entaxis-studio shows one (records/console-design.md D140): the synthetic page of
// writers/fixtures/jsx/workbench, served by the test's own server (server.mjs) with the page clock
// installed. Its chips count the model's diagnostics and its table's caption the scenarios, each the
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
  await expect(chip("scenarios.caption")).toHaveText("2 scenarios")
  api.workbench.diagnostics.errors.push("no initial state")
  api.workbench.diagnostics.warnings = []
  delete api.workbench.diagnostics.obligations.toneName
  api.workbench.scenarios.pop()
  await page.clock.runFor(2000)
  await expect(chip("summary.errors")).toHaveText("1 errors")
  await expect(chip("summary.warnings")).toHaveText("0 warnings")
  await expect(chip("summary.obligations")).toHaveText("2 obligations")
  await expect(chip("scenarios.caption")).toHaveText("1 scenarios")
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
  await expect(page.locator('[id="workbench.model.types"]')).toHaveText("5 types")
  await expect(page.locator('[id="workbench.model.types"]')).toHaveAttribute("data-tone", "info")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

/** The red, green and blue of a computed CSS color or of a token's value. */
const rgb = color => color.match(/[0-9]+/g).slice(0, 3).map(Number)

/** The value of the theme's token `name` on the page. */
const token = (page, name) => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)

// Undo and Redo (D142): each the kit's Form the screen calls with its scope and its action, its
// SubmitButton secondary, on the control color in ink as any other button; a submission sends no
// input and reloads the diagnostics at once, with no tick of the clock.
test("Undo and Redo are secondary buttons whose forms submit and reload the diagnostics", async ({page, api}) => {
  seed(api)
  api.workbench.past = [{errors: ["no initial state"], warnings: [], obligations: {}}]
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const errors = page.locator('[id="workbench.summary.errors"]')
  await expect(errors).toHaveText("0 errors")
  for (const name of ["Undo", "Redo"]) {
    const form = page.getByRole("form", {name})
    const button = form.getByRole("button", {name})
    await expect(button).toHaveAttribute("type", "submit")
    await expect(button).toHaveAttribute("data-emphasis", "secondary")
    const [color, background] = await button.evaluate(el => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor])
    expect(rgb(color)).toEqual(rgb(await token(page, "ink")))
    expect(rgb(background)).toEqual(rgb(await token(page, "control")))
  }
  await page.getByRole("button", {name: "Undo"}).click()
  await expect(errors).toHaveText("1 errors")
  await expect(errors).toHaveAttribute("data-tone", "error")
  await page.getByRole("button", {name: "Redo"}).click()
  await expect(errors).toHaveText("0 errors")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/undo", "{}"], ["/api/workbench/redo", "{}"]])
  expect(api.workbench.past.length).toBe(1)
})

// The scenarios (D143): a DataTable whose header cells hold their text and whose live rows, one per
// scenario keyed by its name, hold its name, its status as a chip whose tone its mapping gives, its
// steps and a quiet Run button, the kit's Form whose action POSTs the scenario's run without an input;
// the scenarios reload after it at once, with no tick of the clock.
test("each scenario's row holds its status chip and a quiet Run button that runs it", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const table = page.getByRole("table", {name: "2 scenarios"})
  await expect(table.getByRole("columnheader")).toHaveText(["Scenario", "Status", "Steps", "Run"])
  const rows = table.locator("tbody > tr")
  await expect(rows).toHaveCount(2)
  await expect(rows.first().locator(".kit-badge")).toHaveAttribute("data-tone", "ok")
  const row = rows.filter({hasText: "reopen"})
  await expect(row.getByRole("cell")).toHaveText(["reopen", "failed", "6", "Run"])
  const chip = row.getByRole("cell").nth(1).locator(".kit-badge")
  await expect(chip).toHaveAttribute("data-tone", "error")
  const form = row.getByRole("cell").nth(3).getByRole("form", {name: "Run"})
  const run = form.getByRole("button", {name: "Run"})
  await expect(run).toHaveAttribute("type", "submit")
  await expect(run).toHaveAttribute("data-emphasis", "quiet")
  // Quiet: the accent, on no ground and without an outline.
  const [color, background, border] = await run.evaluate(el => {
    const s = getComputedStyle(el)
    return [s.color, s.backgroundColor, s.borderTopColor]
  })
  expect(rgb(color)).toEqual(rgb(await token(page, "accent")))
  expect(background).toBe("rgba(0, 0, 0, 0)")
  expect(border).toBe("rgba(0, 0, 0, 0)")
  await run.click()
  await expect(chip).toHaveText("passed")
  await expect(chip).toHaveAttribute("data-tone", "ok")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/scenarios/reopen/run", "{}"]])
})

test("the workbench at 1400 px in the dark mode", async ({browser, api}) => {
  seed(api)
  const context = await browser.newContext({colorScheme: "dark", viewport: {width: 1400, height: 900}})
  const page = await context.newPage()
  await page.goto(new URL("workbench.html", api.url).href)
  await expect(page.locator('[id="workbench.summary.warnings"]')).toHaveText("2 warnings")
  await expect(page.locator("tbody > tr")).toHaveCount(2)
  await page.screenshot({path: `${SHOTS}workbench-dark-1400.png`, fullPage: true})
  await context.close()
})

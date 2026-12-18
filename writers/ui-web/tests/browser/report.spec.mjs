// The synthetic report page of writers/fixtures/jsx/report in a browser (records/console-design.md
// D105 to D107), served by the test's own server (server.mjs). A context with JavaScript disabled
// sees its landmarks, one each of banner, main and content information and a named set of links;
// its headings 1 to 6 in order; its meters, named, with the numbers their calls give; and its
// known bar list, an ordered list whose items read their label and value, each bar as long as its
// value's share of the largest value, the tracks of all bars aligned. With JavaScript the live bar
// list reads the run's slowest jobs from the API and the runtime measures its bars by the same rule.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const PAGE = "report.html"
const JOBS = [{name: "build", seconds: 120}, {name: "test", seconds: 90}, {name: "lint", seconds: 30}]

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    api.report.jobs = JOBS
    await use(api)
    await api.close()
  },
  noScript: async ({browser, api}, use) => {
    const context = await browser.newContext({javaScriptEnabled: false})
    const page = await context.newPage()
    await page.goto(new URL(PAGE, api.url).href)
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

/** Each bar of `list`: its fill's length as a share of its track, and its track's place. */
const bars = list => list.locator("li").evaluateAll(lis => lis.map(li => {
  const track = li.querySelector(".ui-bar-track").getBoundingClientRect()
  const fill = li.querySelector(".ui-bar-fill").getBoundingClientRect()
  return {share: Math.round(fill.width / track.width * 100) / 100, left: track.left, width: track.width}
}))

test("without JavaScript the report shows its landmarks, one main and its headings in order", async ({noScript, api}) => {
  await expect(noScript).toHaveTitle("Nightly run")
  await expect(noScript.getByRole("banner")).toHaveCount(1)
  await expect(noScript.getByRole("main")).toHaveCount(1)
  await expect(noScript.getByRole("contentinfo")).toHaveCount(1)
  await expect(noScript.getByRole("navigation", {name: "Sections"})).toBeVisible()
  await expect(noScript.getByRole("banner").getByRole("heading", {level: 1})).toHaveText("Nightly run")
  await expect(noScript.getByRole("contentinfo")).toHaveText("Written by the nightly run")
  const levels = await noScript.locator("h1, h2, h3, h4, h5, h6").evaluateAll(hs => hs.map(h => Number(h.tagName.slice(1))))
  expect(levels).toEqual([1, 2, 3, 4, 5, 6])
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript a meter is named and holds the numbers its call gives", async ({noScript}) => {
  const passed = noScript.getByRole("meter", {name: "Checks passed"})
  await expect(passed).toBeVisible()
  expect(await passed.evaluate(m => [m.value, m.min, m.max, m.low, m.high, m.optimum])).toEqual([46, 0, 50, 40, 48, 50])
  const minutes = noScript.getByRole("meter", {name: "Minutes of the budget"})
  expect(await minutes.evaluate(m => [m.value, m.min, m.max, ...["low", "high", "optimum"].map(a => m.hasAttribute(a))]))
    .toEqual([34, 0, 60, false, false, false])
})

test("without JavaScript the known bar list is an ordered list of bars measured by their values", async ({noScript}) => {
  const list = noScript.getByRole("list", {name: "Errors by kind"})
  await expect(list).toBeVisible()
  await expect(list.getByRole("listitem")).toHaveText(["Timeout 42", "Refused 21", "Parse 0"].map(t => new RegExp(`^${t.replace(" ", "\\s*")}$`)))
  expect(await list.evaluate(l => l.tagName)).toBe("OL")
  const measured = await bars(list)
  expect(measured.map(b => b.share)).toEqual([1, 0.5, 0])
  expect(new Set(measured.map(b => b.left)).size).toBe(1)
  expect(new Set(measured.map(b => b.width)).size).toBe(1)
  await expect(noScript.getByRole("list", {name: "Slowest jobs"})).toHaveCount(0)
})

test("the live bar list reads the run's jobs and the runtime measures its bars", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.goto(new URL(PAGE, api.url).href)
  const list = page.getByRole("list", {name: "Slowest jobs"})
  await expect(list.getByRole("listitem")).toHaveText([/^build\s*120$/, /^test\s*90$/, /^lint\s*30$/])
  const fills = await list.locator(".ui-bar-fill").evaluateAll(fs => fs.map(f => f.style.width))
  expect(fills).toEqual(["100%", "75%", "25%"])
  expect((await bars(list)).map(b => b.share)).toEqual([1, 0.75, 0.25])
  expect(api.log.filter(r => r.path.startsWith("/api/")).map(r => r.path)).toEqual(["/api/report/jobs"])
  expect(errors).toEqual([])
  await context.close()
})

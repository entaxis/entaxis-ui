// A model's records on an authored page (records/page-values-design.md §2.2, records/console-design.md
// D170): the synthetic board of writers/fixtures/jsx/records, whose page takes one instance of the
// model by its name and every instance of two types, served by the test's own server (server.mjs)
// from tests/golden/records-page, which the cargo test holds the writer's output to byte for byte.
// The values are written into the page when it is built, so a context with JavaScript disabled reads
// them all: a field of the named record, fields through references, the number of items of two
// lists, each milestone with the gaps it needs and its plan (a stored number, a duration, a decimal
// and a Boolean, the type's defaults where an instance gives none), and every gap as a row of the
// columns the screen names, in the model's order, an absent note an empty cell. The page calls no
// API. Written as a single file (D104, tests/golden/single-file/board.html) and opened from a
// file:// URL with no server, it shows the same rows and requests nothing. The page of what a unit
// computes (writers/fixtures/jsx/computed, D214) is read from its golden files in the same way.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const SINGLE = new URL("../golden/single-file/board.html", import.meta.url)
const ROWS = [
  ["Collections in a type", "Resolved", "Language", "0", ""],
  ["Loops over a list", "Open", "Language", "1", "Waits for collections"],
  ["A table of records", "Open", "Writers", "2", ""],
]

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
  noScript: async ({browser, api}, use) => {
    const context = await browser.newContext({javaScriptEnabled: false})
    const page = await context.newPage()
    await page.goto(new URL("board.html", api.url).href)
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The text of each cell of each body row of `table`. */
const cells = table => table.locator("tbody:not(.ui-table-empty) > tr").evaluateAll(rows => rows.map(row => [...row.cells].map(cell => cell.textContent.trim())))

test("without JavaScript the board shows a field of its record, fields through references and the totals of two lists", async ({noScript, api}) => {
  await expect(noScript).toHaveTitle("Gaps and roadmap")
  await expect(noScript.getByRole("heading", {level: 1})).toHaveText("Gaps and roadmap")
  await expect(noScript.locator('[id="board.lead"]')).toHaveText("Led by Language, first First page")
  await expect(noScript.locator('[id="board.totals"]')).toHaveText("Gaps: 3, milestones: 3")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript every gap is a row of the chosen columns in the model's order", async ({noScript}) => {
  const table = noScript.getByRole("table", {name: "Gaps"})
  await expect(table).toBeVisible()
  await expect(table.getByRole("columnheader")).toHaveText(["Gap", "Status", "Owner", "Needs", "Note"])
  expect(await cells(table)).toEqual(ROWS)
})

test("without JavaScript each milestone shows the gaps it needs, their number and its stored number, duration, decimal and Boolean", async ({noScript}) => {
  const unplanned = "0 tasks in 0ms, share 0.0, fixed: false"
  const tiles = [
    ["first-page", "First page", "Gaps needed: 2", "12 tasks in 3600000ms, share 0.5, fixed: true", ["Collections in a type", "A table of records"]],
    ["ranking", "Ranked lists", "Gaps needed: 1", unplanned, ["Loops over a list"]],
    ["later", "Later", "Gaps needed: 0", unplanned, []],
  ]
  for (const [id, name, needs, plan, gaps] of tiles) {
    const tile = noScript.locator(`[id="board.${id}.milestone"]`)
    await expect(tile.locator(`[id="board.${id}.milestone.name"]`)).toHaveText(name)
    await expect(tile.locator(`[id="board.${id}.milestone.needs"]`)).toHaveText(needs)
    await expect(tile.locator(`[id="board.${id}.milestone.plan"]`)).toHaveText(plan)
    const items = tile.getByRole("listitem")
    await expect(items).toHaveCount(gaps.length)
    if (gaps.length > 0) await expect(items).toHaveText(gaps)
  }
  expect(await noScript.locator('[id$=".milestone"]').evaluateAll(tiles => tiles.map(tile => tile.id)))
    .toEqual(tiles.map(([id]) => `board.${id}.milestone`))
})

test("without JavaScript a page of a site and a single file show what their unit computes", async ({browser}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  for (const directory of ["computed-page", "single-file"]) {
    await page.goto(new URL(`../golden/${directory}/progress.html`, import.meta.url).href)
    await expect(page.locator('[id="progress.figures"]')).toHaveText("2 open, 2 ranked")
    await expect(page.getByRole("listitem")).toHaveText(["Tables of rows", "Loops over a list"])
    const ready = page.getByRole("table", {name: "Gaps"}).locator("tbody:not(.ui-table-empty) > tr > td:last-child")
    await expect(ready).toHaveText(["false", "true", "false"])
  }
  await context.close()
})

test("from a file:// URL with no server the single file shows the same rows and requests nothing", async ({browser}) => {
  expect(SINGLE.protocol).toBe("file:")
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(SINGLE.href)
  await expect(page).toHaveTitle("Gaps and roadmap")
  await expect(page.locator('[id="board.totals"]')).toHaveText("Gaps: 3, milestones: 3")
  expect(await cells(page.getByRole("table", {name: "Gaps"}))).toEqual(ROWS)
  expect(JSON.parse(await page.locator("#ui-live").textContent()).bindings).toEqual([])
  expect(errors).toEqual([])
  expect(requests.filter(u => !u.startsWith("file:"))).toEqual([])
  await context.close()
})

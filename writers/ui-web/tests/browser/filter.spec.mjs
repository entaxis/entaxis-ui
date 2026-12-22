// Rows chosen by filters (records/console-design.md D187): the synthetic catalogue of
// writers/fixtures/jsx/filter, written as a single file (tests/golden/single-file/filter.html) and
// opened from a file:// URL with no server. A choice of each filter leaves the rows that hold both
// values, the count says how many, and nothing is requested. Without scripts every row shows, the
// filters are gone and the count's own text stands.
import {expect, test} from "playwright/test"

const SINGLE = new URL("../golden/single-file/filter.html", import.meta.url)

test.describe.configure({mode: "parallel"})

const shown = page => page.locator('[id="site.body.books.list.shown"]')
const choose = (page, filter, value) => page.getByRole("group", {name: filter}).getByText(value, {exact: true}).click()

test("the rows that hold every chosen value show, and the count says how many", async ({browser}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(SINGLE.href)
  const titles = () => page.locator("details > summary:visible > :first-child").allTextContents()
  await expect(shown(page)).toHaveText("4 of 4 books")
  await choose(page, "Floor", "Upper · 3")
  await expect(shown(page)).toHaveText("3 of 4 books")
  expect(await titles()).toEqual(["Ferries and their pilots", "Songs for two voices", "Streets of the old town"])
  await choose(page, "Subject", "Maps")
  await expect(shown(page)).toHaveText("1 of 4 books")
  expect(await titles()).toEqual(["Streets of the old town"])
  // The first row that shows has no rule of its own under the one above the list.
  const first = page.locator(".kit-row-list > li").filter({hasText: "Streets of the old town"})
  expect(await first.evaluate(el => getComputedStyle(el).borderTopWidth)).toBe("0px")
  await choose(page, "Floor", "Lower · 1")
  expect(await titles()).toEqual(["An atlas of rivers"])
  await choose(page, "Subject", "Music")
  await expect(shown(page)).toHaveText("0 of 4 books")
  expect(await titles()).toEqual([])
  await expect(page.locator(".kit-row-list")).toBeHidden()
  await choose(page, "Subject", "All")
  await choose(page, "Floor", "All · 4")
  await expect(shown(page)).toHaveText("4 of 4 books")
  // A row opens and closes by its head, which holds its texts.
  const atlas = page.locator("details", {hasText: "An atlas of rivers"})
  await expect(atlas.getByText("Rivers", {exact: true})).toBeHidden()
  await atlas.locator("summary").click()
  await expect(atlas.getByText("Rivers", {exact: true})).toBeVisible()
  expect(errors).toEqual([])
  expect(requests.filter(u => !u.startsWith("file:"))).toEqual([])
  await context.close()
})

test("without scripts every row shows and the filters are gone", async ({browser}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(SINGLE.href)
  await expect(page.locator("details > summary")).toHaveCount(4)
  for (const row of await page.locator("details > summary").all()) await expect(row).toBeVisible()
  await expect(shown(page)).toHaveText("4 books")
  for (const filter of await page.locator(".ui-filter").all()) await expect(filter).toBeHidden()
  await context.close()
})

// Rows chosen by filters (records/console-design.md D187): the synthetic catalogue of
// writers/fixtures/jsx/filter, written as a single file (tests/golden/single-file/filter.html) and
// opened from a file:// URL with no server. A choice of each filter leaves the rows that hold both
// values, the count says how many, and nothing is requested. Without scripts every row shows, the
// filters are gone and the count's own text stands.
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"

const SINGLE = new URL("../golden/single-file/filter.html", import.meta.url)
const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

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

test("a button of a row copies the row's name into the clipboard", async ({browser}) => {
  const context = await browser.newContext({permissions: ["clipboard-read", "clipboard-write"]})
  const page = await context.newPage()
  await page.goto(SINGLE.href)
  const copy = page.locator('[id="site.body.books.list.rows.atlas.book.copy"]')
  await copy.evaluate(el => { el.closest("details").open = true })
  await copy.getByRole("button", {name: "Copy the name"}).click()
  await expect(copy.getByRole("status")).toHaveText("Copied")
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe("atlas")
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
  for (const copy of await page.locator(".ui-copy").all()) await expect(copy).toBeHidden()
  await context.close()
})

test("on a page of 390 px a long badge leaves the text of its row the row's width", async ({browser}) => {
  const context = await browser.newContext({viewport: {width: 390, height: 844}})
  const page = await context.newPage()
  await page.goto(SINGLE.href)
  const head = page.locator("details > summary").first()
  await head.evaluate(row => {
    const badge = row.querySelector(".kit-badge")
    badge.textContent = "In use inside Entaxis"
    const second = badge.cloneNode(true)
    second.textContent = "New"
    second.removeAttribute("id")
    badge.after(second)
  })
  await page.screenshot({path: `${SHOTS}row-on-a-phone.png`})
  const at = await head.evaluate(row => {
    const box = el => {
      const {left, right, top, bottom, width} = el.getBoundingClientRect()
      return {left, right, top, bottom, width}
    }
    const [title, line, badge, second] = [...row.children].map(box)
    return {row: box(row), title, line, badge, second}
  })
  for (const text of [at.title, at.line]) expect(text.width).toBeGreaterThanOrEqual(at.row.width * 2 / 3)
  expect(at.badge.top).toBeGreaterThanOrEqual(at.line.bottom)
  expect(at.badge.left).toBeCloseTo(at.line.left, 0)
  // Two badges that fit share a line, and both stay in the row.
  expect(at.second.top).toBeCloseTo(at.badge.top, 0)
  expect(at.second.left).toBeGreaterThan(at.badge.right)
  expect(at.second.bottom).toBeLessThanOrEqual(at.row.bottom)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390)
  // A press still opens the row.
  await head.click()
  await expect(page.locator("details").first()).toHaveAttribute("open", "")
  await context.close()
})

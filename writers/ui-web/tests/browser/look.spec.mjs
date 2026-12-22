// The look of the console over the synthetic service and of the static guide page (records/console-
// design.md D85, D86, D114), served by the test's own server (server.mjs). A page that sets no mode
// shows the dark mode of the kit's theme whatever the reader prefers, dark or light. Each element
// takes its colors from the tokens the page's app.css declares, and they hold the default theme's
// dark values. Each page is also written as a screenshot to build/writers/ui-web/screenshots/ for
// review of the visual difference. At 375 px a table wider than the page scrolls in its own box,
// keeping its caption and its table semantics, and the page does not scroll sideways. The console
// with the synthetic overlay Example Co (D99) shows the brand in its one banner, its own Header
// (D118), and takes the overlay's dark accent whatever the reader prefers (D114). The page of key
// figures and toned badges (D100) gives each tone its tokens' ink and ground and a figure its size,
// its label and trend on lines of their own.
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test as base} from "playwright/test"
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

/** The value of the token `name` as the page declares it, its color channels as numbers. */
async function token(page, name) {
  return page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)
}

/** The channels of a computed color, `rgb(9, 15, 26)` or `rgb(9 15 26)` alike. */
function channels(color) {
  return (color.match(/[0-9.]+/g) ?? []).slice(0, 3).map(Number)
}

async function computed(locator, property) {
  return channels(await locator.evaluate((el, p) => getComputedStyle(el)[p], property))
}

for (const scheme of ["dark", "light"]) {
  test(`the console for a reader who prefers ${scheme} takes its colors from the dark tokens`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(api.url)
    const card = page.locator(".kit-card").first()
    await expect(card).toBeVisible()
    const background = channels(await token(page, "background"))
    expect(background).toEqual([9, 15, 26])
    expect(await computed(page.locator("body"), "backgroundColor")).toEqual(background)
    expect(await computed(page.locator("body"), "color")).toEqual(channels(await token(page, "ink")))
    expect(await computed(card, "backgroundColor")).toEqual(channels(await token(page, "surface")))
    expect(await computed(card, "borderTopColor")).toEqual(channels(await token(page, "line")))
    expect(await card.evaluate(el => getComputedStyle(el).borderTopLeftRadius)).toBe(await token(page, "radius-lg"))
    const submit = page.locator("button.kit-submit").first()
    expect(await computed(submit, "backgroundColor")).toEqual(channels(await token(page, "accent")))
    expect(await computed(submit, "color")).toEqual(channels(await token(page, "on-accent")))
    const badge = page.locator(".kit-badge").first()
    expect(await badge.evaluate(el => getComputedStyle(el).textTransform)).toBe("uppercase")
    expect(await computed(badge, "color")).toEqual(channels(await token(page, "muted")))
    expect(await page.locator("body").evaluate(el => getComputedStyle(el).fontSize)).toBe("14px")
    mkdirSync(SHOTS, {recursive: true})
    await page.screenshot({path: `${SHOTS}console-${scheme}.png`, fullPage: true})
    await context.close()
  })

  test(`the guide page for a reader who prefers ${scheme} frames its code and rules its table from the tokens`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, javaScriptEnabled: false, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(new URL("docs/guide.html", api.url).href)
    const code = page.locator("pre").first()
    await expect(code).toBeVisible()
    expect(await computed(code, "backgroundColor")).toEqual(channels(await token(page, "code-surface")))
    expect(await computed(code, "color")).toEqual(channels(await token(page, "code-ink")))
    expect(await computed(page.locator("th").first(), "color")).toEqual(channels(await token(page, "muted")))
    expect(await page.locator("h1").evaluate(el => getComputedStyle(el).fontSize)).toBe("20px")
    mkdirSync(SHOTS, {recursive: true})
    await page.screenshot({path: `${SHOTS}guide-${scheme}.png`, fullPage: true})
    await context.close()
  })
}

// The instances of a type are a grid of cards (records/console-design.md D110 to D112): at 1280 px
// the two tickets stand side by side in columns of one width, at 375 px they stack in one column, and
// the page never scrolls sideways. Each card shows its values as a description list, names beside
// values, and its events as a row of closed disclosures.
for (const [width, columns] of [[1280, 2], [375, 1]]) {
  test(`at ${width} px the cards of a type stand in ${columns} column${columns === 1 ? "" : "s"}`, async ({browser, api}) => {
    const context = await browser.newContext({viewport: {width, height: 900}})
    const page = await context.newPage()
    await page.goto(api.url)
    const cards = page.locator('[id="console.main.types.Ticket.type.screen"] .kit-card-grid > li')
    await expect(cards).toHaveCount(2)
    const [first, second] = [await cards.nth(0).boundingBox(), await cards.nth(1).boundingBox()]
    if (columns === 2) {
      expect(second.y).toBe(first.y)
      expect(second.x).toBeGreaterThan(first.x + first.width)
      expect(second.width).toBe(first.width)
    } else {
      expect(second.x).toBe(first.x)
      expect(second.y).toBeGreaterThan(first.y + first.height)
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
    const values = cards.nth(0).locator("dl > div")
    await expect(values).toHaveCount(7)
    const [name, shown] = [await values.first().locator("dt").boundingBox(), await values.first().locator("dd").boundingBox()]
    expect(shown.y).toBeLessThan(name.y + name.height)
    expect(shown.x).toBeGreaterThan(name.x + name.width)
    await expect(cards.nth(0).locator(".kit-actions > details:not([open])")).toHaveCount(8)
    await expect(cards.nth(0).getByRole("form")).toHaveCount(0)
    // The states of the type take their tones when the page is built (D119): Absent neutral, Open
    // ok, Closed info, each its tone's ink.
    const chips = page.getByRole("list", {name: "States"}).first().locator(".kit-badge")
    for (const [name, tone] of [["Absent", "neutral"], ["Open", "ok"], ["Closed", "info"]]) {
      const chip = chips.filter({hasText: new RegExp(`^${name}$`)})
      await expect(chip).toHaveAttribute("data-tone", tone)
      if (tone !== "neutral") expect(await computed(chip, "color")).toEqual(channels(await token(page, tone)))
    }
    await context.close()
  })
}

// A document's sections are bands of the style sheet (records/console-design.md D120): a section
// of level 2 opens on the panel color with the accent at its start, a deeper one under a rule, and
// the headings keep their element paths, which a document's anchors name.
test("a document's sections open on bands and keep their element paths", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 1280, height: 900}})
  const page = await context.newPage()
  await page.goto(new URL("docs/guide.html", api.url).href)
  const section = page.locator('h2[id="guide.catalog"]')
  await expect(section).toHaveText("Catalog")
  expect(await computed(section, "backgroundColor")).toEqual(channels(await token(page, "surface")))
  expect(await computed(section, "borderLeftColor")).toEqual(channels(await token(page, "accent")))
  const deeper = page.locator('h3[id="guide.products"]')
  expect(await computed(deeper, "borderTopColor")).toEqual(channels(await token(page, "line")))
  const ground = locator => locator.evaluate(el => getComputedStyle(el).backgroundColor)
  expect(await ground(deeper)).toBe("rgba(0, 0, 0, 0)")
  expect(await ground(page.locator('h1[id="guide.title"]'))).toBe("rgba(0, 0, 0, 0)")
  await context.close()
})

test("at 375 px a wide table scrolls in its own box and the page does not scroll sideways", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 375, height: 800}})
  const page = await context.newPage()
  await page.goto(new URL("docs/guide.html", api.url).href)
  const table = page.getByRole("table", {name: "Products and their prices"})
  await expect(table).toBeVisible()
  // The test widens the table past the page: one cell holds a word that does not break.
  await table.getByRole("cell").first().evaluate(td => { td.textContent += " " + "pricing".repeat(20) })
  const box = await table.evaluate(t => ({scroll: t.scrollWidth, client: t.clientWidth, right: t.getBoundingClientRect().right}))
  expect(box.scroll).toBeGreaterThan(box.client)
  expect(box.right).toBeLessThanOrEqual(375)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375)
  await expect(page.locator("caption")).toBeVisible()
  await expect(table.getByRole("columnheader")).toHaveText(["Product", "Price"])
  expect(await table.evaluate(t => { t.scrollLeft = 80; return t.scrollLeft })).toBeGreaterThan(0)
  await context.close()
})

/** Grows the guide's table to `columns` columns and `rows` rows by copies of its own cells, as the
 * writer wrote them, each with a text of its own. */
const grown = (table, columns, rows) => table.evaluate((t, [columns, rows]) => {
  const [head, row] = [t.tHead.rows[0], t.tBodies[0].rows[0]]
  while (head.cells.length < columns) head.append(head.cells[1].cloneNode(true))
  while (row.cells.length < columns) row.append(row.cells[1].cloneNode(true))
  while (t.rows.length < rows) t.tBodies[0].append(row.cloneNode(true))
  for (const r of t.rows) for (const c of r.cells) c.textContent = `${c.tagName === "TH" ? "Name" : "A value"} ${r.rowIndex}.${c.cellIndex}`
}, [columns, rows])

/** Whether each point lies in the cell it is asked for: nothing covers it there. */
const uncovered = (table, places) => table.evaluate((t, places) => places.map(([row, column]) => {
  const cell = t.rows[row].cells[column]
  const box = cell.getBoundingClientRect()
  return document.elementFromPoint(box.x + 4, box.y + box.height / 2) === cell
}), places)

// A table of 28 columns and 281 rows in a window of 1400 by 1000 (records/console-design.md D193):
// from a row in its middle and a column at its end the head row and the first column show, over the
// cells that scroll, and the whole box, whose own bar scrolls it sideways, fits the window.
test("a wide and long table keeps its head row, its first column and its sideways scroll in reach", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 1400, height: 1000}})
  const page = await context.newPage()
  await page.goto(new URL("docs/guide.html", api.url).href)
  const table = page.getByRole("table", {name: "Products and their prices"})
  const small = await table.evaluate(t => ({scroll: t.scrollHeight, client: t.clientHeight}))
  expect(small.scroll).toBe(small.client)
  await grown(table, 28, 281)
  expect(await table.evaluate(t => [t.rows.length, t.rows[0].cells.length])).toEqual([281, 28])
  await table.evaluate(t => t.scrollIntoView({block: "center"}))
  await table.evaluate(t => t.rows[140].cells[27].scrollIntoView({block: "center", inline: "end"}))
  const at = await table.evaluate(t => {
    const box = e => { const {left, top, right, bottom} = e.getBoundingClientRect(); return {left, top, right, bottom} }
    return {
      table: box(t), head: box(t.rows[0].cells[27]), first: box(t.rows[140].cells[0]), corner: box(t.rows[0].cells[0]),
      cell: box(t.rows[140].cells[27]), wide: t.scrollWidth - t.clientWidth, left: t.scrollLeft, border: t.clientTop,
    }
  })
  // The box fits the window, and the cell asked for is in it.
  expect(at.table.top).toBeGreaterThanOrEqual(0)
  expect(at.table.bottom).toBeLessThanOrEqual(1000)
  expect(at.table.right).toBeLessThanOrEqual(1400)
  expect(at.wide).toBeGreaterThan(0)
  expect(at.left).toBeGreaterThan(0)
  expect(at.cell.right).toBeLessThanOrEqual(at.table.right)
  // The head stands at the top of the box, the first column at its start, and nothing covers them.
  expect(at.head.top).toBeCloseTo(at.table.top + at.border, 0)
  expect(at.corner.top).toBeCloseTo(at.table.top + at.border, 0)
  expect(at.corner.left).toBeCloseTo(at.table.left + at.border, 0)
  expect(at.first.left).toBeCloseTo(at.table.left + at.border, 0)
  expect(at.first.top).toBeGreaterThan(at.head.bottom)
  expect(await uncovered(table, [[0, 0], [0, 27], [140, 0], [140, 27]])).toEqual([true, true, true, true])
  for (const cell of ["thead th:first-child", "thead th:last-child", "tbody th:first-child"])
    expect(await table.locator(cell).first().evaluate(el => getComputedStyle(el).backgroundColor)).toMatch(/^rgb\(/)
  // The wheel scrolls it sideways from the row it is over.
  const {left} = at
  await page.mouse.move(700, (at.first.top + at.first.bottom) / 2)
  await page.mouse.wheel(-300, 0)
  await expect.poll(() => table.evaluate(t => t.scrollLeft)).toBeLessThan(left)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(1400)
  mkdirSync(SHOTS, {recursive: true})
  await page.screenshot({path: `${SHOTS}table-extent.png`})
  // On paper the table is as tall as its rows.
  await page.emulateMedia({media: "print"})
  const paper = await table.evaluate(t => ({box: t.getBoundingClientRect().height, rows: t.tBodies[0].getBoundingClientRect().height}))
  expect(paper.box).toBeGreaterThan(paper.rows)
  await context.close()
})

test("at 375 px the first column of a wide table scrolls with the others and its head row stays", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false, viewport: {width: 375, height: 800}})
  const page = await context.newPage()
  await page.goto(new URL("docs/guide.html", api.url).href)
  const table = page.getByRole("table", {name: "Products and their prices"})
  await grown(table, 12, 120)
  await table.evaluate(t => t.scrollIntoView({block: "center"}))
  await table.evaluate(t => t.rows[60].cells[11].scrollIntoView({block: "center", inline: "end"}))
  const at = await table.evaluate(t => ({
    left: t.getBoundingClientRect().left, top: t.getBoundingClientRect().top + t.clientTop,
    first: t.rows[60].cells[0].getBoundingClientRect().right, head: t.rows[0].cells[11].getBoundingClientRect().top,
  }))
  expect(at.first).toBeLessThan(at.left)
  expect(at.head).toBeCloseTo(at.top, 0)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375)
  await context.close()
})

for (const scheme of ["dark", "light"]) {
  test(`the console with the overlay Example Co for a reader who prefers ${scheme} shows its banner and its dark accent`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, javaScriptEnabled: false, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(new URL("brand/index.html", api.url).href)
    // One banner (D118): the console's own Header, whose Brand the overlay's brand fills.
    await expect(page.getByRole("banner")).toHaveCount(1)
    const banner = page.getByRole("banner").locator(".kit-brand")
    await expect(banner).toHaveText("Example Co")
    const logo = banner.locator("img")
    await expect(logo).toHaveAttribute("alt", "")
    expect(await logo.evaluate(img => img.complete && img.naturalWidth > 0)).toBe(true)
    expect(await logo.evaluate(el => getComputedStyle(el).height)).toBe(await token(page, "size-logo"))
    expect(channels(await token(page, "accent"))).toEqual([246, 160, 77])
    expect(channels(await token(page, "on-accent"))).toEqual([42, 19, 0])
    expect(await page.locator(".ui-tab > label").first().evaluate(el => getComputedStyle(el).borderTopLeftRadius)).toBe("4px")
    expect(await page.locator("body").evaluate(el => getComputedStyle(el).fontFamily)).toContain("Example Sans")
    mkdirSync(SHOTS, {recursive: true})
    await page.screenshot({path: `${SHOTS}brand-${scheme}.png`})
    await context.close()
  })
}

for (const scheme of ["dark", "light"]) {
  test(`key figures and badges in the ${scheme} mode take their tones and sizes from the tokens`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, javaScriptEnabled: false, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(new URL("figures.html", api.url).href)
    const row = page.locator(".kit-kpi-row")
    await expect(row).toBeVisible()
    expect(await computed(row, "backgroundColor")).toEqual(channels(await token(page, "surface")))
    const value = page.locator(".kit-kpi-value").first()
    expect(await value.evaluate(el => getComputedStyle(el).fontSize)).toBe("28px")
    expect(await computed(page.locator(".kit-kpi-label").first(), "color")).toEqual(channels(await token(page, "muted")))
    // A figure's number and unit share a line; its label lies below them.
    const latency = page.locator('[id="figures.kpis.latency"]')
    const [number, unit, label] = await Promise.all(["value", "unit", "label"].map(part => latency.locator(`.kit-kpi-${part}`).boundingBox()))
    expect(unit.y).toBeLessThan(number.y + number.height)
    expect(unit.x).toBeGreaterThan(number.x + number.width - 1)
    expect(label.y).toBeGreaterThanOrEqual(number.y + number.height - 1)
    for (const [id, tone] of [["passed", "ok"], ["slow", "warn"], ["failed", "error"]]) {
      const badge = page.locator(`[id="figures.badges.${id}"]`)
      await expect(badge).toHaveAttribute("data-tone", tone)
      expect(await computed(badge, "color")).toEqual(channels(await token(page, tone)))
      expect(await computed(badge, "backgroundColor")).toEqual(channels(await token(page, `${tone}-surface`)))
      expect(await badge.evaluate(el => getComputedStyle(el).textTransform)).toBe("uppercase")
    }
    const draft = page.locator('[id="figures.badges.draft"]')
    expect(await computed(draft, "color")).toEqual(channels(await token(page, "muted")))
    expect(await computed(draft, "backgroundColor")).toEqual(channels(await token(page, "control")))
    expect(await computed(page.locator('[id="figures.kpis.errors.trend"]'), "color")).toEqual(channels(await token(page, "error")))
    expect(await computed(page.locator('[id="figures.kpis.requests.trend"]'), "color")).toEqual(channels(await token(page, "ok")))
    mkdirSync(SHOTS, {recursive: true})
    await page.screenshot({path: `${SHOTS}figures-${scheme}.png`})
    await context.close()
  })
}

// The static guide page of writers/fixtures/jsx/document in a browser (records/console-design.md
// D51 to D58), served by the test's own server (server.mjs). A context with JavaScript disabled
// sees the whole page, and an accessibility smoke check holds its structure: one h1, headings in
// order without a skipped level, lists of list items, a table named by its caption whose header
// cells have their scope, a code block naming its language; it lies below the site's root
// directory and reaches app.css and app.js up one. With JavaScript the runtime mounts the page
// without an error.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const PAGE = "docs/guide.html"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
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

test("without JavaScript the guide shows its headings in order", async ({noScript, api}) => {
  await expect(noScript).toHaveTitle("Shop guide")
  const levels = await noScript.locator("h1, h2, h3, h4, h5, h6").evaluateAll(hs => hs.map(h => Number(h.tagName.slice(1))))
  expect(levels).toEqual([1, 2, 3, 4, 5, 6])
  expect(levels.filter(l => l === 1)).toHaveLength(1)
  for (let i = 1; i < levels.length; i++) expect(levels[i]).toBeLessThanOrEqual(levels[i - 1] + 1)
  for (const [level, name] of [[1, "Shop guide"], [2, "Catalog"], [3, "Products"], [4, "Prices"], [5, "Taxes"], [6, "Rounding"]]) {
    await expect(noScript.getByRole("heading", {name, level, exact: true})).toBeVisible()
  }
  expect(await noScript.locator("h3").evaluate(h => getComputedStyle(h).fontSize)).toBe("14px")
  // The page lies below the site's root directory and reaches its style sheet up one directory.
  expect(api.log.map(r => r.path)).toContain("/app.css")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the guide's lists are lists of items with their markers", async ({noScript}) => {
  const lists = noScript.getByRole("list")
  await expect(lists).toHaveCount(2)
  const bullets = lists.nth(0)
  const steps = lists.nth(1)
  await expect(bullets.getByRole("listitem")).toHaveText(["Fruit", "Bread", "Cheese"])
  await expect(steps.getByRole("listitem")).toHaveText(["Weigh the goods", "Price them by weight"])
  expect(await bullets.evaluate(l => [l.tagName, getComputedStyle(l).listStyleType])).toEqual(["UL", "disc"])
  expect(await steps.evaluate(l => [l.tagName, getComputedStyle(l).listStyleType])).toEqual(["OL", "decimal"])
  const items = await noScript.getByRole("listitem").evaluateAll(lis => lis.map(li => li.parentElement.tagName))
  expect(new Set(items)).toEqual(new Set(["UL", "OL"]))
})

test("without JavaScript the guide's quote is a block quote set apart", async ({noScript}) => {
  const quote = noScript.getByRole("blockquote")
  await expect(quote).toHaveText("Every price includes the tax of the day it is paid.")
  expect(await quote.evaluate(q => [q.tagName, getComputedStyle(q).borderInlineStartStyle])).toEqual(["BLOCKQUOTE", "solid"])
})

test("without JavaScript the guide's table is named by its caption and its header cells have their scope", async ({noScript}) => {
  const table = noScript.getByRole("table", {name: "Products and their prices"})
  await expect(table).toBeVisible()
  await expect(table.getByRole("columnheader")).toHaveText(["Product", "Price"])
  await expect(table.getByRole("rowheader")).toHaveText(["Apple", "Rye bread"])
  await expect(table.getByRole("cell")).toHaveText(["2 per kilo", "4 per loaf"])
  const scopes = await table.locator("th").evaluateAll(ths => ths.map(th => [th.parentElement.parentElement.tagName, th.getAttribute("scope")]))
  expect(scopes).toEqual([["THEAD", "col"], ["THEAD", "col"], ["TBODY", "row"], ["TBODY", "row"]])
  await expect(table.getByRole("row")).toHaveCount(3)
})

test("without JavaScript the guide's code block keeps its text and names its language", async ({noScript}) => {
  const code = noScript.locator("pre > code")
  await expect(code).toHaveText("spec check catalog")
  await expect(code).toHaveClass("language-shell")
  expect(await code.evaluate(c => getComputedStyle(c.parentElement).whiteSpace)).toBe("pre")
})

test("with JavaScript the runtime mounts the static page without an error", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()) })
  await page.goto(new URL(PAGE, api.url).href)
  await expect(page.getByRole("heading", {name: "Shop guide", level: 1})).toBeVisible()
  await page.waitForLoadState("networkidle")
  expect(errors).toEqual([])
  expect(api.log.map(r => r.path)).toEqual(expect.arrayContaining(["/docs/guide.html", "/app.css", "/app.js"]))
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

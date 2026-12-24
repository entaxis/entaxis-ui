// The lowered documents in a browser (records/console-design.md D70): the contract's scenario at
// guides/getting-started.html and the handbook of writers/fixtures/documents at handbook/index.html
// and handbook/shop/returns.html, its catalog at shop/catalog.html, whose tables and lists are
// expanded from Tabled and Listed (D82), and its report at report/data.html, whose tables and lists
// hold data (D97), as tests/golden holds them, served by the test's own server
// (server.mjs). A context with JavaScript disabled sees each whole page: its headings in order, one
// h1 and no skipped level, lists of list items, a table of its caption, column headers and cells, a
// code block naming its language, an external link that opens without a target, links to documents
// of the site written from the page's directory, an anchor of the page, and the style sheet reached
// up as many directories as the page lies deep. With JavaScript the runtime mounts a page two
// directories deep from ../../app.js without an error.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const GUIDE = "guides/getting-started.html"
const INDEX = "handbook/index.html"
const RETURNS = "handbook/shop/returns.html"
const CATALOG = "shop/catalog.html"
const REPORT = "report/data.html"

/** The report's findings, each one's name and raw value, as writers/fixtures/documents/report.spec holds them. */
const FINDINGS = [
  ["*starred*", "2 * 3"],
  ["snake_case", "__init__"],
  ["`tick`", "a``b"],
  ["[label](target)", "[0-9]+"],
  ["<b>bold</b>", "<script>alert(1)</script>"],
  ["C:\\temp", "\\d+\\.\\d*"],
  ["Fish & Chips", "&amp;"],
  ["a > b", "->"],
  ["\"double\" and 'single'", "x=\"1\" y='2'"],
]

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
  noScript: async ({browser}, use) => {
    const context = await browser.newContext({javaScriptEnabled: false})
    const page = await context.newPage()
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The levels of the page's headings in their order. */
const levels = page => page.locator("h1, h2, h3, h4, h5, h6").evaluateAll(hs => hs.map(h => Number(h.tagName.slice(1))))

/** One h1 and no level skipped on the way down. */
function outline(found) {
  expect(found.filter(l => l === 1)).toHaveLength(1)
  expect(found[0]).toBe(1)
  for (let i = 1; i < found.length; i++) expect(found[i]).toBeLessThanOrEqual(found[i - 1] + 1)
}

test("without JavaScript the scenario's headings are the title and its sections in order", async ({noScript, api}) => {
  await noScript.goto(new URL(GUIDE, api.url).href)
  await expect(noScript).toHaveTitle("Getting started")
  const found = await levels(noScript)
  expect(found).toEqual([1, 2, 3, 2])
  outline(found)
  for (const [level, name] of [[1, "Getting started"], [2, "Install"], [3, "Notes"], [2, "Catalog"]]) {
    await expect(noScript.getByRole("heading", {name, level, exact: true})).toBeVisible()
  }
  // One directory deep, the page reaches app.css up one and its style applies.
  expect(await noScript.locator("h1").evaluate(h => getComputedStyle(h).fontSize)).toBe("20px")
  const paths = api.log.map(r => r.path)
  expect(paths).toContain("/app.css")
  expect(paths).not.toContain("/guides/app.css")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the scenario's lists are lists of items with their markers", async ({noScript, api}) => {
  await noScript.goto(new URL(GUIDE, api.url).href)
  const lists = noScript.getByRole("list")
  await expect(lists).toHaveCount(2)
  const steps = lists.nth(0)
  const platforms = lists.nth(1)
  await expect(steps.getByRole("listitem")).toHaveText(["Download the release", "Run shop serve"])
  await expect(steps.getByRole("listitem").nth(1).locator("code")).toHaveText("shop serve")
  await expect(platforms.getByRole("listitem")).toHaveText(["Linux", "macOS"])
  expect(await steps.evaluate(l => [l.tagName, getComputedStyle(l).listStyleType])).toEqual(["OL", "decimal"])
  expect(await platforms.evaluate(l => [l.tagName, getComputedStyle(l).listStyleType])).toEqual(["UL", "disc"])
})

test("without JavaScript the scenario's table has column headers and a cell per column", async ({noScript, api}) => {
  await noScript.goto(new URL(GUIDE, api.url).href)
  const table = noScript.getByRole("table")
  await expect(table).toHaveCount(1)
  // Its caption, the block's `caption`, names it and is its first child.
  await expect(noScript.getByRole("table", {name: "Support", exact: true})).toHaveCount(1)
  expect(await table.evaluate(t => t.firstElementChild.tagName)).toBe("CAPTION")
  await expect(table.getByRole("columnheader")).toHaveText(["Platform", "Status"])
  await expect(table.getByRole("rowheader")).toHaveCount(0)
  await expect(table.getByRole("row")).toHaveCount(3)
  await expect(table.getByRole("cell")).toHaveText(["Linux", "supported", "macOS", ""])
  await expect(table.getByRole("cell", {name: "supported"}).locator("em")).toHaveText("supported")
  const scopes = await table.locator("th").evaluateAll(ths => ths.map(th => [th.parentElement.parentElement.tagName, th.getAttribute("scope")]))
  expect(scopes).toEqual([["THEAD", "col"], ["THEAD", "col"]])
})

test("without JavaScript the scenario's code block keeps its text and names its language", async ({noScript, api}) => {
  await noScript.goto(new URL(GUIDE, api.url).href)
  const code = noScript.locator("pre > code")
  await expect(code).toHaveClass("language-sh")
  expect(await code.textContent()).toBe("shop serve --port 8080\n")
  expect(await code.evaluate(c => getComputedStyle(c.parentElement).whiteSpace)).toBe("pre")
})

test("without JavaScript the scenario's quote holds an external link that opens without a target", async ({noScript, api}) => {
  await noScript.goto(new URL(GUIDE, api.url).href)
  const quote = noScript.getByRole("blockquote")
  await expect(quote).toHaveText("Read the release notes")
  const link = quote.getByRole("link", {name: "release notes"})
  await expect(link).toHaveAttribute("href", "https://example.org/shop/releases")
  await expect(link).toHaveAttribute("rel", "noopener")
  expect(await link.getAttribute("target")).toBeNull()
})

test("without JavaScript a page two directories deep has headings down to level 6 and its style from ../../app.css", async ({noScript, api}) => {
  await noScript.goto(new URL(RETURNS, api.url).href)
  await expect(noScript).toHaveTitle("Returns")
  const found = await levels(noScript)
  expect(found).toEqual([1, 2, 3, 4, 5, 6])
  outline(found)
  for (const [level, name] of [[1, "Returns"], [2, "Accepting a return"], [3, "Refunds"], [4, "Exceptions"], [5, "Perishables"], [6, "Approvals"]]) {
    await expect(noScript.getByRole("heading", {name, level, exact: true})).toBeVisible()
  }
  expect(await noScript.getByRole("blockquote").evaluate(q => getComputedStyle(q).borderInlineStartStyle)).toBe("solid")
  const paths = api.log.map(r => r.path)
  expect(paths).toContain("/app.css")
  expect(paths.filter(p => p.endsWith("app.css") && p !== "/app.css")).toEqual([])
  await expect(noScript.getByRole("table").getByRole("columnheader")).toHaveText(["Paid with", "Refunded to"])
  await expect(noScript.getByRole("list")).toHaveCount(2)
})

test("without JavaScript links to documents of the site and to an anchor of the page lead there", async ({noScript, api}) => {
  await noScript.goto(new URL(RETURNS, api.url).href)
  const anchor = noScript.getByRole("link", {name: "the refunds"})
  await expect(anchor).toHaveAttribute("href", "#returns.refunds")
  await anchor.click()
  expect(new URL(noScript.url()).hash).toBe("#returns.refunds")
  await expect(noScript.locator("[id='returns.refunds']")).toHaveText("Refunds")
  const home = noScript.getByRole("link", {name: "the handbook"})
  await expect(home).toHaveAttribute("href", "../../handbook/index.html")
  await home.click()
  await expect(noScript).toHaveURL(new URL(INDEX, api.url).href)
  await expect(noScript.getByRole("heading", {name: "Shop handbook", level: 1})).toBeVisible()
  const refunds = noScript.getByRole("link", {name: "Refunds"})
  await expect(refunds).toHaveAttribute("href", "../handbook/shop/returns.html#returns.refunds")
  await refunds.click()
  await expect(noScript).toHaveURL(new URL(`${RETURNS}#returns.refunds`, api.url).href)
  await expect(noScript.getByRole("heading", {name: "Refunds", level: 3})).toBeVisible()
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

// WCAG 2.2, 2.5.8 (records/console-design.md D231): a target is 24 by 24 px, or a circle of 24 px around its middle
// meets no other target and no other such circle. A link inside a sentence is as high as its line and is not asked.
for (const path of ["documents/handbook/index.html", "old-page/shelf.html"]) {
  test(`every link of ${path} outside a sentence is a target of 24 px or has the room of one`, async ({noScript, api}) => {
    await noScript.goto(new URL(`golden/${path}`, api.url).href)
    const crowded = await noScript.locator("a[href]").evaluateAll(all => {
      const links = all.filter(a => [...a.parentElement.childNodes].every(n => n.nodeType !== Node.TEXT_NODE || n.data.trim() === ""))
      const boxes = links.map(a => a.getBoundingClientRect())
      const small = b => b.height < 24 || b.width < 24
      const middle = b => [b.x + b.width / 2, b.y + b.height / 2]
      const near = ([x, y], b) => Math.hypot(Math.max(b.left - x, 0, x - b.right), Math.max(b.top - y, 0, y - b.bottom)) < 12
      const meets = (a, b) => near(middle(a), b) || (small(b) && Math.hypot(middle(a)[0] - middle(b)[0], middle(a)[1] - middle(b)[1]) < 24)
      return links.filter((_, i) => small(boxes[i]) && boxes.some((b, k) => k !== i && meets(boxes[i], b))).map(a => a.textContent)
    })
    expect(crowded).toEqual([])
  })
}

test("a link inside a sentence is no higher than its line", async ({noScript, api}) => {
  await noScript.goto(new URL(RETURNS, api.url).href)
  const link = noScript.getByRole("link", {name: "the refunds"})
  expect(await link.evaluate(a => getComputedStyle(a).display)).toBe("inline")
  expect(await link.evaluate(a => getComputedStyle(a).paddingBlock)).toBe("0px")
})

// The catalog's tables and lists are the blocks spec-document expands from its Tabled and Listed
// implementations (records/console-design.md D82): a table per implementation named by its title,
// a column per field, a row per instance, and a list of the instances' names, after the section's
// own block in the order of the implementations.
test("without JavaScript the catalog's tables and lists of instances follow their sections' blocks", async ({noScript, api}) => {
  await noScript.goto(new URL(CATALOG, api.url).href)
  await expect(noScript).toHaveTitle("Catalog")
  const products = noScript.getByRole("table", {name: "Products and their stock", exact: true})
  await expect(products).toHaveCount(1)
  await expect(products.getByRole("columnheader")).toHaveText(["name", "unit", "stock", "price", "organic", "shelfLife", "supplier", "tags", "note"])
  await expect(products.getByRole("row")).toHaveCount(3)
  await expect(products.getByRole("row").nth(1).getByRole("cell")).toHaveText(["Mug", "Piece", "12", "8.5", "false", "0s", "potter", "kitchen, glazed", ""])
  await expect(products.getByRole("row").nth(2).getByRole("cell")).toHaveText(["Apples", "Kilo", "40", "2.25", "true", "336h", "orchard", "", "Picked in the morning"])
  const lists = noScript.getByRole("list")
  await expect(lists).toHaveCount(2)
  await expect(lists.nth(0).getByRole("listitem")).toHaveText(["Mug", "Apples"])
  await expect(lists.nth(1).getByRole("listitem")).toHaveText(["Potter", "Orchard"])
  const tables = noScript.getByRole("table")
  await expect(tables).toHaveCount(2)
  await expect(tables.nth(1).locator("caption")).toHaveCount(0)
  await expect(tables.nth(1).getByRole("columnheader")).toHaveText(["name", "city"])
  await expect(tables.nth(1).getByRole("cell")).toHaveText(["Potter", "Berlin", "Orchard", "Hamburg"])
  // In the document's order: the products' block, table and list, then the suppliers' list and table.
  const order = await noScript.locator("main h2, main p, main table, main ul").evaluateAll(es => es.map(e => e.tagName))
  expect(order).toEqual(["H2", "P", "TABLE", "UL", "H2", "UL", "TABLE"])
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

// The report's tables and lists hold data (records/console-design.md D97): its paragraph's Code
// run, each cell, each column of the expanded table and each item of the expanded list shows its
// text as the model holds it, with the characters a markup format reads and those HTML escapes, and
// no element a text names.
test("without JavaScript the report's Code run, cells, columns and items show their texts as written", async ({noScript, api}) => {
  await noScript.goto(new URL(REPORT, api.url).href)
  await expect(noScript).toHaveTitle("Data report")
  await expect(noScript.locator("main p code")).toHaveText("CIR_SCHEDULE=\"*/5 * * * *\" run <in.txt >out.txt [--dry] `date` C:\\tmp && echo 'ok'")
  const characters = noScript.getByRole("table", {name: "Characters", exact: true})
  await expect(characters.getByRole("cell")).toHaveText(["*a* _b_ `c` [d] <e> \\f", "x & y > z \"q\" 'r'"])
  const findings = noScript.getByRole("table", {name: "Findings and their values", exact: true})
  await expect(findings.getByRole("columnheader")).toHaveText(["name", "raw_value"])
  await expect(findings.getByRole("cell")).toHaveText(FINDINGS.flat())
  await expect(noScript.getByRole("list").getByRole("listitem")).toHaveText(FINDINGS.map(([name]) => name))
  await expect(noScript.locator("main b, main script")).toHaveCount(0)
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("with JavaScript the runtime mounts a page two directories deep without an error", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()) })
  await page.goto(new URL(RETURNS, api.url).href)
  await expect(page.getByRole("heading", {name: "Returns", level: 1})).toBeVisible()
  await page.waitForLoadState("networkidle")
  expect(errors).toEqual([])
  expect(api.log.map(r => r.path)).toEqual(expect.arrayContaining([`/${RETURNS}`, "/app.css", "/app.js"]))
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

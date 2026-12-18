// The look of the console over the synthetic service and of the static guide page in both modes of
// the kit's theme (records/console-design.md D85, D86), served by the test's own server
// (server.mjs). The reader's preferred color scheme selects the mode: dark by default in the IR,
// light under prefers-color-scheme: light. Each element takes its colors from the tokens the page's
// app.css declares, and the dark mode holds the default theme's dark values. Each page is also
// written as a screenshot to build/writers/ui-web/screenshots/ for review of the visual difference.
// At 375 px a table wider than the page scrolls in its own box, keeping its caption and its table
// semantics, and the page does not scroll sideways. The console with the synthetic overlay
// Example Co (D99) shows the brand's banner and takes the overlay's accent in both modes. The page
// of key figures and toned badges (D100) gives each tone its tokens' ink and ground and a figure its
// size, its label and trend on lines of their own.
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
  test(`the console in the ${scheme} mode takes its colors from the tokens`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(api.url)
    const card = page.locator(".kit-card").first()
    await expect(card).toBeVisible()
    const background = channels(await token(page, "background"))
    expect(background).toEqual(scheme === "dark" ? [9, 15, 26] : [243, 246, 250])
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

  test(`the guide page in the ${scheme} mode frames its code and rules its table from the tokens`, async ({browser, api}) => {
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

for (const scheme of ["dark", "light"]) {
  test(`the console with the overlay Example Co in the ${scheme} mode shows its banner and its accent`, async ({browser, api}) => {
    const context = await browser.newContext({colorScheme: scheme, javaScriptEnabled: false, viewport: {width: 1280, height: 900}})
    const page = await context.newPage()
    await page.goto(new URL("brand/index.html", api.url).href)
    const banner = page.locator("header.ui-brand")
    await expect(banner).toHaveText("Example Co")
    const logo = banner.locator("img")
    await expect(logo).toHaveAttribute("alt", "")
    expect(await logo.evaluate(img => img.complete && img.naturalWidth > 0)).toBe(true)
    expect(await logo.evaluate(el => getComputedStyle(el).height)).toBe(await token(page, "size-logo"))
    expect(channels(await token(page, "accent"))).toEqual(scheme === "dark" ? [246, 160, 77] : [168, 72, 10])
    expect(channels(await token(page, "on-accent"))).toEqual(scheme === "dark" ? [42, 19, 0] : [255, 255, 255])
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

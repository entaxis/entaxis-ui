// A single file of the writer ui-web (records/console-design.md D104): the page of key figures of
// writers/fixtures/jsx/figures, which has no live binding, written with the option
// output=single-file, which tests/golden/single-file/figures.html holds byte for byte. A single
// file is a static report with no API (org adr-0028 and adr-0029); a page with live bindings is
// refused by the writer and served same-origin by the service instead. Opened from a file:// URL
// with no server, it shows its production content with its inline style applied, requests no other
// file and its inline runtime mounts it without an uncaught error. Served by the test server, which
// serves it no app.css and no app.js, it requests nothing beside itself.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const GOLDEN = new URL("../golden/single-file/figures.html", import.meta.url)

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The page's look: the canvas and the body's padding as computed, and a token as written. */
const look = page => page.evaluate(() => {
  const body = getComputedStyle(document.body)
  const root = getComputedStyle(document.documentElement)
  return {background: body.backgroundColor, token: root.getPropertyValue("--ui-background").trim(), padding: body.paddingTop}
})

test("from a file:// URL with no server the single file shows its page styled and its runtime mounts it", async ({browser}) => {
  expect(GOLDEN.protocol).toBe("file:")
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(GOLDEN.href)
  await expect(page).toHaveTitle("Figures")
  await expect(page.getByRole("heading", {level: 1})).toHaveText("Figures")
  await expect(page.locator('[id="figures.kpis.requests.value"]')).toHaveText("1204")
  await expect(page.locator('[id="figures.kpis.errors.trend"]')).toHaveAttribute("data-tone", "error")
  // The inline style sheet holds the theme's tokens and the fixed rules.
  const style = await look(page)
  expect(style.token).toMatch(/^rgb\(/)
  expect(style.background).not.toBe("rgba(0, 0, 0, 0)")
  expect(style.padding).not.toBe("0px")
  // The live program holds no binding: nothing calls an API.
  expect(JSON.parse(await page.locator("#ui-live").textContent()).bindings).toEqual([])
  expect(errors).toEqual([])
  expect(requests.filter(u => /app\.(css|js)$/.test(u))).toEqual([])
  expect(requests.filter(u => !u.startsWith("file:"))).toEqual([])
  await context.close()
})

test("served by the test server the single file requests nothing beside itself", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.goto(new URL("single-file.html", api.url).href)
  await expect(page.getByRole("heading", {level: 1})).toHaveText("Figures")
  await expect(page.locator('[id="figures.kpis.requests.value"]')).toHaveText("1204")
  expect((await look(page)).padding).not.toBe("0px")
  expect(errors).toEqual([])
  expect(api.log.map(r => r.path)).toEqual(["/single-file.html"])
  await context.close()
})

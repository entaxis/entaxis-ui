// The icon and the font file an overlay ships with a page (records/console-design.md D194): the page
// of key figures under the synthetic overlay of writers/fixtures/brand/shipped.spec, as a site
// (tests/golden/shipped-page, at /shipped/figures.html) and as a single file
// (tests/golden/single-file/shipped.html, opened from a file:// URL with the network off). Each
// printable character of the font Example Blocks is one square as wide as the font is high, so ten
// letters of 20 px are 200 px wide, and in no other font. A browser shows a page's icon outside the
// page, where no test reads it: the test loads the picture the head links as the browser does. The
// site is also written as a screenshot to build/writers/ui-web/screenshots/.
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const SINGLE = new URL("../golden/single-file/shipped.html", import.meta.url)
const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The width of ten letters of 20 px in the family Example Blocks, else in the generic sans-serif. */
const width = page => page.evaluate(async () => {
  await document.fonts.ready
  const line = document.createElement("span")
  line.textContent = "iiiiiiiiii"
  line.style.cssText = 'position: absolute; font: 400 20px "Example Blocks", sans-serif; letter-spacing: 0'
  document.body.append(line)
  const {width} = line.getBoundingClientRect()
  line.remove()
  return width
})

/** The font files the page declares, each with its state. */
const faces = page => page.evaluate(async () => {
  await document.fonts.ready
  return [...document.fonts].map(f => `${f.family.replaceAll('"', "")} ${f.status}`)
})

/** The page's icon: its address as written, its media type and the width of the picture it loads. */
const icon = page => page.evaluate(async () => {
  const link = document.querySelector('link[rel="icon"]')
  const picture = new Image()
  picture.src = link.href
  await picture.decode()
  return {address: link.getAttribute("href"), type: link.type, width: picture.naturalWidth}
})

test("a site shows the icon and the font it ships, which the machine does not have", async ({browser, api}) => {
  const context = await browser.newContext({viewport: {width: 1280, height: 900}})
  const page = await context.newPage()
  const requests = []
  page.on("request", r => requests.push(r.url()))
  // The same letters on a page that ships no font are of another width: the family is not installed.
  await page.goto(new URL("figures.html", api.url).href)
  expect(await width(page)).toBeLessThan(150)
  await page.goto(new URL("shipped/figures.html", api.url).href)
  await expect(page.getByRole("heading", {level: 1})).toHaveText("Figures")
  expect(await faces(page)).toEqual(["Example Blocks loaded"])
  expect(await width(page)).toBeCloseTo(200, 0)
  expect(await page.locator("body").evaluate(el => getComputedStyle(el).fontFamily)).toBe('"Example Blocks", sans-serif')
  expect(await icon(page)).toEqual({address: "icon.svg", type: "image/svg+xml", width: 16})
  expect(requests.filter(u => !u.startsWith(new URL("/", api.url).href))).toEqual([])
  expect(requests).toContain(new URL("shipped/example-blocks.ttf", api.url).href)
  mkdirSync(SHOTS, {recursive: true})
  await page.screenshot({path: `${SHOTS}shipped.png`})
  await context.close()
})

test("a single file shows the icon and the font it holds with the network off", async ({browser}) => {
  expect(SINGLE.protocol).toBe("file:")
  const context = await browser.newContext({offline: true})
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(SINGLE.href)
  await expect(page.getByRole("heading", {level: 1})).toHaveText("Figures")
  expect(await faces(page)).toEqual(["Example Blocks loaded"])
  expect(await width(page)).toBeCloseTo(200, 0)
  const {address, type, width: wide} = await icon(page)
  expect(address).toMatch(/^data:image\/svg\+xml;base64,/)
  expect({type, wide}).toEqual({type: "image/svg+xml", wide: 16})
  expect(errors).toEqual([])
  expect(requests.filter(u => u !== SINGLE.href && !u.startsWith("data:"))).toEqual([])
  await context.close()
})

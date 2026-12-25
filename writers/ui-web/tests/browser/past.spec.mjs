// The past of a figure as a line behind its number (records/console-design.md D219), over the
// synthetic page of writers/fixtures/jsx/past in the mode its reader prefers. The line lies behind
// the number, as wide as the figure and as high as the number, and no other text lies on it (D234).
// The number stands on the line's color at 4.5:1, measured from the colors Chromium computes. A figure the page reads from its service draws its
// line again when the answer changes; one without a value of its past shows its number alone. Each
// mode is also written as a screenshot to build/writers/ui-web/screenshots/. Beside it lies names.html, whose texts
// from the same service have names in them (D237).
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"
import {channels, ratio} from "./contrast.mjs"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

test.describe.configure({mode: "parallel"})

/** The page `file`, whose service answers what `answer` holds. */
async function open(browser, scheme, answer, file = "past.html") {
  const api = await start()
  const context = await browser.newContext({colorScheme: scheme, viewport: {width: 1280, height: 900}})
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.route("**/api/visits", route => route.fulfill({json: answer.now}))
  await page.clock.install()
  await page.goto(api.url + "marks/" + file)
  return {page, errors, close: async () => { await context.close(); await api.close() }}
}

const day = i => `2026-03-${String(i + 1).padStart(2, "0")}`
const points = values => values.map((value, i) => value === null ? {at: day(i)} : {at: day(i), value})
const line = (page, figure) => page.locator(`[id="past.${figure}.line"]`)
const drawn = (page, figure) => line(page, figure).locator("path").getAttribute("d")

for (const scheme of ["dark", "light"]) {
  test(`the number of a figure stands on the line of its past and no other text does in the ${scheme} mode`, async ({browser}) => {
    const {page, errors, close} = await open(browser, scheme, {now: {now: 58, past: points([31, 44, 40, 58])}})
    await expect(line(page, "live.figures.visits")).toBeVisible()
    for (const figure of ["load", "gaps", "single", "level", "balance"]) {
      const tile = page.locator(`[id="past.known.${figure}"]`)
      const seen = await tile.evaluate(el => {
        const box = e => (({x, y, width, height}) => ({x, y, width, height}))(e.getBoundingClientRect())
        const line = el.querySelector(".ui-line")
        const texts = [...el.children].filter(e => e !== line)
        return {
          tile: box(el), line: box(line),
          stroke: getComputedStyle(line.querySelector("path")).stroke,
          texts: texts.map(e => {
            const range = document.createRange()
            range.selectNodeContents(e)
            const r = range.getBoundingClientRect()
            const top = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2)
            return {id: e.id, box: box(e), color: getComputedStyle(e).color, top: top === e}
          }),
        }
      })
      const [number, ...small] = seen.texts
      expect(Math.abs(seen.line.y - number.box.y)).toBeLessThan(1)
      expect(Math.abs(seen.line.height - number.box.height)).toBeLessThan(1)
      expect(Math.abs(seen.line.x - number.box.x)).toBeLessThan(1)
      for (const text of small) {
        expect(text.box.y, `${text.id} lies below the line`).toBeGreaterThanOrEqual(seen.line.y + seen.line.height)
        expect(Math.abs(seen.line.width - text.box.width), `${text.id} is as wide as the line`).toBeLessThan(1)
      }
      // Beside another figure the lines of the two stay apart.
      expect(seen.line.x).toBeGreaterThan(seen.tile.x + 4)
      expect(seen.line.x + seen.line.width).toBeLessThan(seen.tile.x + seen.tile.width - 4)
      expect(small.length).toBeGreaterThan(0)
      for (const text of seen.texts) {
        expect(text.top, `${text.id} lies in front`).toBe(true)
        expect(ratio(channels(text.color), channels(seen.stroke)), text.id).toBeGreaterThanOrEqual(4.5)
      }
    }
    await expect(page.getByRole("img", {name: "First 80, last 96, lowest 60, highest 120"})).toBeVisible()
    await expect(line(page, "known.none")).toBeHidden()
    mkdirSync(SHOTS, {recursive: true})
    await page.locator('[id="past"]').screenshot({path: `${SHOTS}past-${scheme}.png`})
    expect(errors).toEqual([])
    await close()
  })
}

test("a figure the page reads draws its line again when the answer changes", async ({browser}) => {
  const answer = {now: {now: 3, past: points([1, 3])}}
  const {page, errors, close} = await open(browser, "dark", answer)
  const visits = line(page, "live.figures.visits")
  const number = page.locator('[id="past.live.figures.visits.value"]')
  await expect(visits).toHaveAttribute("aria-label", "First 1, last 3, lowest 1, highest 3")
  expect(await drawn(page, "live.figures.visits")).toBe("M0 1000L200 0")
  const next = async now => {
    answer.now = now
    await page.clock.runFor(2000)
    await expect(number).toHaveText(String(now.now))
  }
  // A gap ends the line; it is not drawn as 0.
  await next({now: 4, past: points([2, 6, null, null, 4])})
  await expect(visits).toHaveAttribute("aria-label", "First 2, last 4, lowest 2, highest 6")
  expect(await drawn(page, "live.figures.visits")).toBe("M0 1000L50 0M194 500h6")
  // No value of the past: the number alone.
  await next({now: 5, past: []})
  await expect(visits).toBeHidden()
  await next({now: 6, past: points([null, null])})
  await expect(visits).toBeHidden()
  // 1,000 points in the same tile.
  const minute = i => new Date(Date.UTC(2026, 2, 1, 0, i)).toISOString()
  await next({now: 7, past: Array.from({length: 1000}, (_, i) => ({at: minute(i), value: i * 7919 % 1000}))})
  await expect(visits).toHaveAttribute("aria-label", "First 0, last 81, lowest 0, highest 999")
  expect((await drawn(page, "live.figures.visits")).match(/[ML]/g).length).toBeLessThanOrEqual(804)
  expect(errors).toEqual([])
  await close()
})

test("the names in a text of the service are code, and no other sign of it is read", async ({browser}) => {
  const of = (...names) => ({now: 1, pages: names.map((name, i) => ({name, visits: i}))})
  const answer = {now: of("The page `start`", "<b>`a`</b> & `<i>`")}
  const {page, errors, close} = await open(browser, "light", answer, "names.html")
  const items = page.getByRole("listitem")
  await expect(items).toHaveText(["The page start: 0", "<b>a</b> & <i>: 1"])
  await expect(items.locator("code")).toHaveText(["start", "a", "<i>"])
  await expect(items.locator("b, i")).toHaveCount(0)
  // The same answer leaves the text as it stands, and another one writes it again.
  const first = await items.first().locator("code").elementHandle()
  await page.clock.runFor(2000)
  expect(await first.evaluate(el => el.isConnected)).toBe(true)
  answer.now = of("No name", "One ` alone")
  await page.clock.runFor(2000)
  await expect(items).toHaveText(["No name: 0", "One ` alone: 1"])
  await expect(items.locator("code")).toHaveCount(0)
  expect(errors).toEqual([])
  await close()
})

test("a bar in parts is as wide as its place, in a grid too", async ({page}) => {
  const api = await start()
  await page.setViewportSize({width: 420, height: 900})
  await page.goto(new URL("golden/rings-page/rings.html", api.url).href)
  const bar = page.locator('[id="rings.statusBar"]')
  await bar.evaluate(el => {
    const grid = document.createElement("div")
    grid.style.display = "grid"
    el.replaceWith(grid)
    grid.append(el)
  })
  const [place, drawing] = await bar.evaluate(el => [el.parentElement.parentElement, el.querySelector("svg")].map(e => e.getBoundingClientRect().width))
  expect(drawing).toBe(place)
  await api.close()
})

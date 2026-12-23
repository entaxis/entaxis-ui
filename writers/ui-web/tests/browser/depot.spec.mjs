// The steps a thing goes through as a track (records/console-design.md D220), over the synthetic
// page of writers/fixtures/jsx/depot in the mode its reader prefers. Each state shows as its word
// and as a mark of its own shape, so it needs no color, and reads at 4.5:1. The steps of tracks one
// below the other stand in the same columns, at any width, and the page never scrolls sideways. An
// empty list, one row and 1,000 rows are the answers of its service. Each mode is also written as a
// screenshot to build/writers/ui-web/screenshots/.
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"
import {channels, ratio} from "./contrast.mjs"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))
const STEPS = ["Receive", "Weigh", "Sort", "Hand over"]

test.describe.configure({mode: "parallel"})

/** The page, whose service answers what `answer` holds. */
async function open(browser, scheme, answer, width = 1280) {
  const api = await start()
  const context = await browser.newContext({colorScheme: scheme, viewport: {width, height: 900}})
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.route("**/api/parcels", route => route.fulfill({json: answer.now}))
  await page.clock.install()
  await page.goto(api.url + "marks/depot.html")
  return {page, errors, close: async () => { await context.close(); await api.close() }}
}

const parcel = (name, ...states) => ({name, steps: STEPS.map((step, i) => ({name: step, state: states[i] ?? "Waiting"}))})
const states = track => track.locator(".kit-badge").allTextContents()
const sideways = page => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)

for (const scheme of ["dark", "light"]) {
  test(`a step shows its state as a word and a mark of its own in the ${scheme} mode`, async ({browser}) => {
    const {page, errors, close} = await open(browser, scheme, {now: {parcels: [parcel("T-1", "Passed", "Here")]}})
    const known = page.locator(`[id="depot.known"]`)
    const tracks = known.getByRole("list").filter({has: page.locator(".kit-step")})
    expect(await states(tracks.nth(0))).toEqual(expect.arrayContaining(["Passed"]))
    const marks = await known.locator(".kit-step > .kit-badge").evaluateAll(badges => badges.map(b => ({
      word: b.textContent,
      mark: getComputedStyle(b, "::before").content,
      color: getComputedStyle(b).color, ground: getComputedStyle(b).backgroundColor,
    })))
    const shapes = new Map(marks.map(m => [m.word, m.mark]))
    expect([...shapes.keys()].sort()).toEqual(["Failed", "Here", "Passed", "Stopped", "Waiting"])
    expect(new Set(shapes.values()).size).toBe(5)
    // An emoji is drawn in colors of its own.
    for (const [word, mark] of shapes) expect(mark, word).not.toMatch(/\p{Emoji}/u)
    for (const m of marks) expect(ratio(channels(m.color), channels(m.ground)), m.word).toBeGreaterThanOrEqual(4.5)
    // An assistive technology reads the word without the mark.
    await expect(known.locator(".kit-step").nth(2)).toMatchAriaSnapshot(`
      - listitem:
        - paragraph: Sort
        - paragraph: Here
    `)
    mkdirSync(SHOTS, {recursive: true})
    await page.locator(`[id="depot"]`).screenshot({path: `${SHOTS}depot-${scheme}.png`})
    expect(errors).toEqual([])
    await close()
  })
}

for (const width of [1280, 768, 360]) {
  test(`the steps of tracks one below the other stand in the same columns at ${width} px`, async ({browser}) => {
    const {page, errors, close} = await open(browser, "dark", {now: {parcels: []}}, width)
    const lefts = await page.locator(`[id="depot.known"] .kit-step-track`).evaluateAll(tracks =>
      tracks.map(t => [...t.children].map(s => Math.round(s.getBoundingClientRect().x))))
    expect(lefts.length).toBe(4)
    for (const track of lefts) expect(track).toEqual(lefts[0])
    if (width === 1280) expect(new Set(lefts[0]).size).toBe(4)
    expect(await sideways(page)).toBe(0)
    expect(errors).toEqual([])
    await close()
  })
}

test("no row, one row and 1,000 rows show their tracks, and a step changes in place", async ({browser}) => {
  const answer = {now: {parcels: []}}
  const {page, errors, close} = await open(browser, "dark", answer)
  const live = page.locator(`[id="depot.live"]`)
  const tracks = live.locator(".kit-step-track")
  await expect(live).toBeAttached()
  await expect(tracks).toHaveCount(0)
  const next = async parcels => {
    answer.now = {parcels}
    await page.clock.runFor(2000)
    await expect(tracks).toHaveCount(parcels.length)
  }
  await next([parcel("T-1", "Passed", "Here")])
  expect(await states(tracks.first())).toEqual(["Passed", "Here", "Waiting", "Waiting"])
  const kept = await tracks.first().locator(".kit-step").nth(1).elementHandle()
  answer.now = {parcels: [parcel("T-1", "Passed", "Failed")]}
  await page.clock.runFor(2000)
  await expect(tracks.first().locator(".kit-badge").nth(1)).toHaveText("Failed")
  await expect(tracks.first().locator(".kit-badge").nth(1)).toHaveAttribute("data-tone", "error")
  expect(await kept.evaluate(e => e.isConnected)).toBe(true)
  await next(Array.from({length: 1000}, (_, i) => parcel(`T-${i + 1}`, "Passed", "Passed", i % 2 ? "Here" : "Stopped")))
  expect(await states(tracks.nth(999))).toEqual(["Passed", "Passed", "Here", "Waiting"])
  expect(await sideways(page)).toBe(0)
  expect(errors).toEqual([])
  await close()
})


// The steps a thing goes through as a track (records/console-design.md D220), over the synthetic
// page of writers/fixtures/jsx/depot in the mode its reader prefers. Each state shows as its word
// and as a mark of its own shape, so it needs no color, and reads at 4.5:1. The steps of tracks one
// below the other stand in the same columns, at any width, and the page never scrolls sideways. An
// empty list, one row and 1,000 rows are the answers of its service. Each mode is also written as a
// screenshot to build/writers/ui-web/screenshots/.
// Below the tracks stand the scans of a day (D221): when each began, by the clock of its reader, what
// it was, how long it took and its result. One that runs counts on every second without a request,
// from the time its service says it is, and nothing but the number changes.
import {mkdirSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"
import {channels, ratio} from "./contrast.mjs"
import {start} from "./server.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))
const T0 = 1798000000000
const STEPS = ["Receive", "Weigh", "Sort", "Hand over"]

test.describe.configure({mode: "parallel"})

/** The page, whose service answers what `answer` holds. */
async function open(browser, scheme, answer, width = 1280, options = {}) {
  const api = await start()
  const context = await browser.newContext({colorScheme: scheme, viewport: {width, height: 900}, timezoneId: "Europe/Berlin", ...options})
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  let asked = 0
  await page.route("**/api/parcels", route => {
    asked++
    return route.fulfill({json: {at: T0, ...answer.now}})
  })
  // The clock of the page is years behind the clock of the service, and stands still until a test
  // moves it.
  await page.clock.install({time: new Date("2020-02-29T12:00:00Z")})
  await page.clock.pauseAt(new Date("2020-02-29T12:00:01Z"))
  await page.goto(api.url + "marks/depot.html")
  return {page, errors, asked: () => asked, close: async () => { await context.close(); await api.close() }}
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
  const live = page.locator(`[id="depot.today.live"]`)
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


const scan = (number, begun, more = {}) => ({number, what: "Weigh the parcel", begun, result: "Going", ...more})
const ages = page => page.locator(`[id="depot.today.scans"] .kit-age`)

test("a scan known when the page is built shows when it began and how long it took", async ({browser}) => {
  const {page, errors, close} = await open(browser, "dark", {now: {}})
  const log = page.locator(`[id="depot.log"]`)
  expect(await log.locator(".kit-age").allTextContents()).toEqual(["20 ms", "1 min 28 s"])
  // The ages of the rows end at one line, and so begin their results.
  const at = await log.locator("li > .kit-inline").evaluateAll(rows => rows.map(row => [
    Math.round(row.querySelector(".kit-age").getBoundingClientRect().right),
    Math.round(row.querySelector(".kit-badge").getBoundingClientRect().left),
  ]))
  expect(at[1]).toEqual(at[0])
  // The day differs from the day of the page, so each time has its date.
  expect(await log.locator(".kit-clock-time").allTextContents()).toEqual(["2026-12-23 05:26:40", "2026-12-23 05:26:44"])
  expect(errors).toEqual([])
  await close()
})

for (const reducedMotion of ["no-preference", "reduce"]) {
  test(`a scan that runs counts on without a request, motion: ${reducedMotion}`, async ({browser}) => {
    const answer = {now: {at: T0 + 57000, scans: [scan(1, T0)]}}
    const {page, errors, asked, close} = await open(browser, "dark", answer, 1280, {reducedMotion})
    await expect(ages(page)).toHaveText("57 s")
    const before = asked()
    const text = await ages(page).elementHandle()
    const left = await ages(page).evaluate(e => e.getBoundingClientRect().right)
    await page.clock.runFor(1000)
    await expect(ages(page)).toHaveText("58 s")
    expect(asked()).toBe(before)
    expect(await text.evaluate(e => e.isConnected)).toBe(true)
    expect(await ages(page).evaluate(e => e.getBoundingClientRect().right)).toBe(left)
    expect(await page.evaluate(() => document.getAnimations().length)).toBe(0)
    // An answer that came faster than the one before does not put the number back.
    answer.now = {at: T0 + 58000, scans: [scan(1, T0)]}
    await page.clock.runFor(1000)
    await expect.poll(asked).toBeGreaterThan(before)
    await expect(ages(page)).toHaveText("59 s")
    // Once it ended it shows how long it took and stands still.
    answer.now = {at: T0 + 62000, scans: [scan(1, T0, {ended: T0 + 61500, result: "Fine"})]}
    await page.clock.runFor(2000)
    await expect(ages(page)).toHaveText("1 min 1 s")
    await page.clock.runFor(5000)
    await expect(ages(page)).toHaveText("1 min 1 s")
    expect(errors).toEqual([])
    await close()
  })
}

test("an answer of a new time alone changes nothing on the page", async ({browser}) => {
  const answer = {now: {at: T0, scans: [scan(1, T0 - 9000, {ended: T0 - 5200, result: "Fine"})]}}
  const {page, errors, asked, close} = await open(browser, "dark", answer)
  await expect(ages(page)).toHaveText("3.8 s")
  await page.evaluate(() => {
    globalThis.changes = 0
    new MutationObserver(all => { globalThis.changes += all.length })
      .observe(document.body, {subtree: true, childList: true, characterData: true, attributes: true})
  })
  const before = asked()
  answer.now = {...answer.now, at: T0 + 2000}
  await page.clock.runFor(4000)
  await expect.poll(asked).toBeGreaterThan(before)
  expect(await page.evaluate(() => globalThis.changes)).toBe(0)
  expect(errors).toEqual([])
  await close()
})

for (const scheme of ["dark", "light"]) {
  test(`no scan, one and 1,000 that run show their ages in the ${scheme} mode, on a phone too`, async ({browser}) => {
    const answer = {now: {scans: []}}
    const {page, errors, close} = await open(browser, scheme, answer, 360)
    await expect(page.locator(`[id="depot.today.scans"]`)).toBeAttached()
    await expect(ages(page)).toHaveCount(0)
    answer.now = {at: T0, scans: [scan(1, T0 - 3000)]}
    await page.clock.runFor(2000)
    await expect(ages(page)).toHaveText("3 s")
    const many = Array.from({length: 1000}, (_, i) => scan(i + 1, T0 - 1000 * i))
    answer.now = {at: T0 + 2000, scans: many}
    await page.clock.runFor(2000)
    await expect(ages(page)).toHaveCount(1000)
    await expect(ages(page).nth(999)).toHaveText("16 min 41 s")
    await page.clock.runFor(1000)
    await expect(ages(page).nth(999)).toHaveText("16 min 42 s")
    const colors = await ages(page).first().evaluate(e => {
      let ground = e
      while (/, 0\)$|transparent/.test(getComputedStyle(ground).backgroundColor)) ground = ground.parentElement
      return [getComputedStyle(e).color, getComputedStyle(ground).backgroundColor]
    })
    expect(ratio(channels(colors[0]), channels(colors[1]))).toBeGreaterThanOrEqual(4.5)
    expect(await sideways(page)).toBe(0)
    expect(errors).toEqual([])
    await close()
  })
}

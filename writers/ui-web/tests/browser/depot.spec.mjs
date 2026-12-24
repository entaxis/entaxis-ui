// The steps a thing goes through as a track (records/console-design.md D220), over the synthetic
// page of writers/fixtures/jsx/depot in the mode its reader prefers. Each state shows as its word
// and as a mark of its own shape, so it needs no color, and reads at 4.5:1. The steps of tracks one
// below the other stand in the same columns, at any width, and the page never scrolls sideways. An
// empty list, one row and 1,000 rows are the answers of its service. Each mode is also written as a
// screenshot to build/writers/ui-web/screenshots/.
// Below the tracks stand the scans of a day (D221): when each began, by the clock of its reader, what
// it was, how long it took and its result. One that runs counts on every second without a request,
// from the time its service says it is, and nothing but the number changes.
// Last stand the trips of its vans as a table with figures and their totals (D222).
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
    const nothing = page.getByRole("list", {name: "Scans of today"}).getByText("No scans yet")
    await expect(nothing).toBeVisible()
    await expect(ages(page)).toHaveCount(0)
    answer.now = {at: T0, scans: [scan(1, T0 - 3000)]}
    await page.clock.runFor(2000)
    await expect(ages(page)).toHaveText("3 s")
    await expect(nothing).toBeHidden()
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

// The trips of the vans as a table with figures (D222): each ends at the end of its column, one the
// data does not have is said so, a total holds the rows that show, and the reader sorts by a column.
const trip = (name, begun, more = {}) => ({name, begun, result: "Going", ...more})
const column = (table, i) => table.locator(`tbody:not(.ui-empty) > tr:not([hidden]) > *:nth-child(${i})`).allInnerTexts()
const totals = async table => (await table.locator("tfoot > tr > *").allInnerTexts()).map(text => text.trim().split(/\n+/))
const sorter = (table, name) => table.getByRole("columnheader", {name}).getByRole("button")

for (const scheme of ["dark", "light"]) {
  test(`a figure ends at the end of its column and an unknown one is said so in the ${scheme} mode`, async ({browser}) => {
    const {page, errors, close} = await open(browser, scheme, {now: {}})
    const table = page.getByRole("table", {name: "Known trips"})
    expect(await column(table, 1)).toEqual(["North 1", "North 2", "South 1", "South 2"])
    expect(await column(table, 3)).toEqual(["4", "12", "0", "unknown"])
    expect(await column(table, 4)).toEqual(["1 min 28 s", "1 h 30 min", "unknown", "unknown"])
    expect(await column(table, 5)).toEqual(["2\u202f600\u00a0kg", "940\u00a0kg", "11\u202f800\u00a0kg", "unknown"])
    expect(await column(table, 6)).toEqual(["1\u202f409.50\u00a0cents", "86.25\u00a0cents", "unknown", "unknown"])
    expect(await totals(table)).toEqual([["Total"], [""], ["16", "1 unknown"], ["1 h 31 min", "2 unknown"],
      ["11\u202f800\u00a0kg", "largest", "1 unknown"], ["1\u202f495.75\u00a0cents", "2 unknown"], [""]])
    for (const i of [3, 4, 5, 6]) {
      const ends = await table.locator(`tr > *:nth-child(${i})`).evaluateAll(cells => cells.map(cell => {
        const range = document.createRange()
        range.selectNodeContents(cell.querySelector("button") ?? cell)
        return getComputedStyle(cell).textAlign + " " + (range.getBoundingClientRect().right <= cell.getBoundingClientRect().right)
      }))
      expect(new Set(ends)).toEqual(new Set(["end true"]))
    }
    for (const part of [sorter(table, "Cost"), table.locator(".ui-figure-note").first(), table.locator("tfoot th")]) {
      const colors = await part.evaluate(e => {
        let ground = e
        while (/, 0\)$|transparent/.test(getComputedStyle(ground).backgroundColor)) ground = ground.parentElement
        return [getComputedStyle(e).color, getComputedStyle(ground).backgroundColor]
      })
      expect(ratio(channels(colors[0]), channels(colors[1]))).toBeGreaterThanOrEqual(4.5)
    }
    await sorter(table, "Load").click()
    await table.scrollIntoViewIfNeeded()
    mkdirSync(SHOTS, {recursive: true})
    await page.locator(`[id="depot"]`).screenshot({path: `${SHOTS}depot-tables-${scheme}.png`})
    expect(errors).toEqual([])
    await close()
  })
}

test("a press on a header sorts by its column, a second one turns it round and a third one ends it", async ({browser}) => {
  const {page, errors, close} = await open(browser, "dark", {now: {}})
  const table = page.getByRole("table", {name: "Known trips"})
  const given = ["North 1", "North 2", "South 1", "South 2"]
  const press = async (name, sort, rows) => {
    await sorter(table, name).click()
    expect(await column(table, 1), `${name} ${sort}`).toEqual(rows)
    expect(await table.locator("th[aria-sort]").evaluateAll(heads => heads.map(h => h.getAttribute("aria-sort")))).toEqual(sort ? [sort] : [])
  }
  // A trip without a figure stays last either way.
  await press("Stops", "descending", ["North 2", "North 1", "South 1", "South 2"])
  await press("Stops", "ascending", ["South 1", "North 1", "North 2", "South 2"])
  await press("Stops", undefined, given)
  await press("Begun", "descending", ["South 2", "North 2", "North 1", "South 1"])
  await press("Van", "ascending", given)
  await press("Van", "descending", [...given].reverse())
  await press("Waited", "descending", ["North 2", "North 1", "South 1", "South 2"])
  // A header is a button, so the keyboard sorts too.
  await sorter(table, "Load").focus()
  await page.keyboard.press("Enter")
  expect(await column(table, 1)).toEqual(["South 1", "North 1", "North 2", "South 2"])
  await expect(sorter(table, "Load")).toBeFocused()
  expect(errors).toEqual([])
  await close()
})

test("a total holds the rows that the filter shows", async ({browser}) => {
  const {page, errors, close} = await open(browser, "dark", {now: {}})
  const table = page.getByRole("table", {name: "Known trips"})
  await page.getByRole("group", {name: "Result"}).getByText("Fine", {exact: true}).click()
  expect(await column(table, 1)).toEqual(["North 1", "South 1"])
  expect((await totals(table)).slice(2, 6)).toEqual([["4"], ["1 min 28 s", "1 unknown"], ["11\u202f800\u00a0kg", "largest"], ["1\u202f409.50\u00a0cents", "1 unknown"]])
  await sorter(table, "Load").click()
  expect(await column(table, 1)).toEqual(["South 1", "North 1"])
  await page.getByRole("group", {name: "Result"}).getByText("All", {exact: true}).click()
  expect(await column(table, 1)).toEqual(["South 1", "North 1", "North 2", "South 2"])
  expect((await totals(table))[2]).toEqual(["16", "1 unknown"])
  expect(errors).toEqual([])
  await close()
})

test("rows that change keep the order the reader chose and the focus", async ({browser}) => {
  const answer = {now: {trips: [trip("A", T0, {stops: 1}), trip("B", T0 + 1000, {stops: 5}), trip("C", T0 + 2000)]}}
  const {page, errors, close} = await open(browser, "dark", answer)
  const table = page.getByRole("table", {name: "Trips of today"})
  await expect(table.locator("tbody:not(.ui-empty) > tr")).toHaveCount(3)
  await sorter(table, "Stops").focus()
  await page.keyboard.press("Enter")
  expect(await column(table, 1)).toEqual(["B", "A", "C"])
  const kept = await table.locator("tbody:not(.ui-empty) > tr").first().elementHandle()
  answer.now = {trips: [trip("A", T0, {stops: 9, cost: "0.1"}), trip("B", T0 + 1000, {stops: 5, cost: "0.2"}), trip("C", T0 + 2000), trip("D", T0 + 3000, {stops: 7})]}
  await page.clock.runFor(2000)
  await expect(table.locator("tbody:not(.ui-empty) > tr")).toHaveCount(4)
  expect(await column(table, 1)).toEqual(["A", "D", "B", "C"])
  expect((await totals(table))[2]).toEqual(["21", "1 unknown"])
  expect((await totals(table))[5]).toEqual(["0.30\u00a0cents", "2 unknown"])
  expect(await kept.evaluate(e => e.isConnected)).toBe(true)
  await expect(sorter(table, "Stops")).toBeFocused()
  expect(errors).toEqual([])
  await close()
})

for (const scheme of ["dark", "light"]) {
  test(`no trip, one and 1,000 stand in a table that the page does not scroll for in the ${scheme} mode, on a phone too`, async ({browser}) => {
    const answer = {now: {trips: []}}
    const {page, errors, close} = await open(browser, scheme, answer, 360)
    const table = page.locator("table").filter({has: page.getByText("Trips of today")})
    const rows = table.locator("tbody:not(.ui-empty) > tr")
    const nothing = table.getByRole("cell", {name: "No trips yet"})
    await expect(table).toBeAttached()
    await expect(rows).toHaveCount(0)
    await expect(nothing).toBeVisible()
    await expect(table.locator("tfoot")).toBeHidden()
    expect(await sideways(page)).toBe(0)
    answer.now = {trips: [trip("A", T0, {stops: 3})]}
    await page.clock.runFor(2000)
    await expect(rows).toHaveCount(1)
    await expect(nothing).toBeHidden()
    expect((await totals(table)).slice(2, 4)).toEqual([["3"], ["unknown"]])
    answer.now = {trips: Array.from({length: 1000}, (_, i) => trip(`T-${i}`, T0 + i, {stops: i, waited: 1000}))}
    await page.clock.runFor(2000)
    await expect(rows).toHaveCount(1000)
    expect((await totals(table)).slice(2, 4)).toEqual([["499\u202f500"], ["16 min 40 s"]])
    await sorter(table, "Stops").click()
    expect((await column(table, 1)).slice(0, 2)).toEqual(["T-999", "T-998"])
    // The totals stand at the end of the box while its rows scroll.
    expect(await table.evaluate(t => t.tFoot.getBoundingClientRect().bottom <= t.getBoundingClientRect().bottom + 1)).toBe(true)
    expect(await sideways(page)).toBe(0)
    expect(errors).toEqual([])
    await close()
  })
}

// What is wider than its place (records/console-design.md D228): the synthetic pages of
// writers/fixtures/jsx/harbour, served by the test's own server (server.mjs) from
// tests/golden/harbour-page, which the cargo test holds the writer's output to byte for byte. A table
// and a code block that scroll in their own box have a name and a place in the tab order there, and
// the arrow keys scroll them; a row of key figures cuts off nothing and no figure runs over the next.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

const SIZES = [{width: 360, height: 780}, {width: 768, height: 1024}, {width: 1280, height: 900}]
const PAGES = {
  "harbour.html": [["table", "Lights of the harbour"]],
  "command.html": [["group", "The command that lights the harbour"], ["table", "Options of the command"]],
  "ships.html": [],
}

/** Each element of the page whose text or box its own box or one around it cuts off, and that no one can scroll to. */
const cut = page => page.evaluate(() => {
  const found = []
  for (const el of document.querySelectorAll("main, main *")) {
    const style = getComputedStyle(el)
    if (style.overflowX === "visible" && el.clientWidth > 0 && el.scrollWidth > el.clientWidth)
      found.push(`${el.id}: ${el.scrollWidth} in ${el.clientWidth}`)
    const box = el.getBoundingClientRect()
    for (let around = el.parentElement; around; around = around.parentElement) {
      const {overflowX} = getComputedStyle(around)
      if (["auto", "scroll"].includes(overflowX)) break
      if (!["hidden", "clip"].includes(overflowX)) continue
      const edge = around.getBoundingClientRect()
      if (box.left < edge.left + around.clientLeft - 0.5 || box.right > edge.left + around.clientLeft + around.clientWidth + 0.5)
        found.push(`${el.id}: cut off by ${around.id}`)
    }
  }
  return found
})

for (const size of SIZES) {
  test(`at ${size.width} px what is wider than its place is in reach of the keyboard`, async ({page, api}) => {
    await page.setViewportSize(size)
    for (const [file, boxes] of Object.entries(PAGES)) {
      await page.goto(new URL(file, api.url).href)
      expect(await cut(page), file).toEqual([])
      expect(await page.evaluate(() => document.documentElement.scrollWidth), file).toBeLessThanOrEqual(size.width)
      const wide = await page.evaluate(() => [...document.querySelectorAll("main *")]
        .filter(el => ["auto", "scroll"].includes(getComputedStyle(el).overflowX)).map(el => el.id))
      expect(wide.length, file).toBe(boxes.length)
      for (const [role, name] of boxes) {
        const box = page.getByRole(role, {name, exact: true})
        await expect(box).toHaveCount(1)
        expect(wide).toContain(await box.getAttribute("id"))
        // Tab reaches the box from the start of the page.
        await page.evaluate(() => { document.activeElement?.blur(); getSelection().removeAllRanges() })
        for (let n = 0; n < 12 && !(await box.evaluate(el => el === document.activeElement)); n++) await page.keyboard.press("Tab")
        await expect(box).toBeFocused()
        const more = await box.evaluate(el => el.scrollWidth - el.clientWidth)
        if (size.width === 360 && name !== "Options of the command") expect(more, name).toBeGreaterThan(0)
        if (more > 0) {
          await page.keyboard.press("ArrowRight")
          await expect.poll(() => box.evaluate(el => el.scrollLeft), {message: name}).toBeGreaterThan(0)
        }
      }
    }
  })
}

test("a word longer than the place of a key figure breaks in it", async ({page, api}) => {
  await page.setViewportSize(SIZES[2])
  await page.goto(new URL("ships.html", api.url).href)
  const values = page.locator(".kit-kpi-value")
  await expect(values).toHaveCount(4)
  const [first, second] = await values.evaluateAll(els => els.map(el => el.getBoundingClientRect().toJSON()))
  expect(first.right).toBeLessThanOrEqual(second.left)
})

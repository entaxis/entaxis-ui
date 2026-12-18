// Tones a mapping gives a live value (records/console-design.md D101): the synthetic page of
// writers/fixtures/jsx/tones, served by the test's own server (server.mjs) with the page clock
// installed. Each instance of api/tickets shows its state as a badge whose tone the IR's mapping
// gives; when the test changes an instance's state in the service's data, the next poll shows the
// badge in the tone of the new state, and a state no case names in the mapping's default. The
// badge whose state is known when the page is built carries its tone without JavaScript.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

test("a badge's tone follows its instance's state through the mapping, an unknown state the default", async ({page, api}) => {
  await page.clock.install()
  await page.goto(new URL("tones.html", api.url).href)
  const badge = page.locator('[id="tones.instances.t1.row.state"]')
  await expect(badge).toHaveText("Absent")
  await expect(badge).toHaveAttribute("data-tone", "warn")
  const ticket = api.collections.tickets.instances.find(i => i.name === "t1")
  for (const [state, tone] of [["Open", "ok"], ["Closed", "error"], ["Paused", "neutral"], ["Absent", "warn"]]) {
    ticket.state = state
    await page.clock.runFor(2000)
    await expect(badge).toHaveText(state)
    await expect(badge).toHaveAttribute("data-tone", tone)
    const color = await badge.evaluate(el => getComputedStyle(el).color)
    const ink = await page.evaluate(t => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${t === "neutral" ? "muted" : t}`).trim(), tone)
    expect(color.match(/[0-9]+/g).slice(0, 3).map(Number)).toEqual(ink.match(/[0-9]+/g).slice(0, 3).map(Number))
  }
  // The other instance keeps its own state's tone.
  await expect(page.locator('[id="tones.instances.t2.row.state"]')).toHaveAttribute("data-tone", "warn")
})

test("without JavaScript the badge whose state is known when built carries its tone", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(new URL("tones.html", api.url).href)
  await expect(page.locator('[id="tones.fixed"]')).toHaveAttribute("data-tone", "error")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

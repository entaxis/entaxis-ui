// A page that shows the answers recorded with it (records/console-design.md D211): the synthetic page of
// writers/fixtures/jsx/recorded, written as a single file (tests/golden/single-file/recorded.html) and
// opened from a file:// URL with no server. Its reads and its command get the recorded answers, a read
// without one fails in its place, and the page requests nothing but its own file. The page shows the times
// it measured of itself (D212).
import {expect, test} from "playwright/test"

const SINGLE = new URL("../golden/single-file/recorded.html", import.meta.url)

test("opened from disk, a page shows its recorded answers and sends no request", async ({page}) => {
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(SINGLE.href)
  const parcels = page.getByRole("list", {name: "Parcels"}).getByRole("listitem")
  await expect(parcels).toHaveCount(2)
  // The body of an answer is text of the page's program, whatever it holds.
  await expect(parcels.nth(0)).toContainText("P 1 to the north quay")
  await expect(parcels.nth(0)).toContainText("Keep </script> dry")
  await expect(parcels.nth(1)).toContainText("P 2 to the lighthouse")
  await expect(parcels.nth(1)).toContainText("no answer is recorded for GET api/parcels/P%202/note")
  const close = page.getByRole("button", {name: "Close the day"})
  await close.click()
  await expect(page.getByRole("form", {name: "Close the day"})).toContainText("HTTP 409: open-parcel: a parcel is still on its way")
  await expect(close).toBeEnabled()
  expect(requests).toEqual([SINGLE.href])
  expect(errors).toEqual([])
})

test("the page shows its load, its first and its last render, and counts the renders of its answers", async ({page}) => {
  await page.goto(SINGLE.href)
  const figure = id => page.locator(`[id="recorded.times.${id}.value"]`)
  // The list and the note of each parcel.
  await expect(figure("renders")).toHaveText("3")
  const loaded = await page.evaluate(() => performance.getEntriesByType("navigation")[0].loadEventEnd)
  await expect(figure("load")).toHaveText(loaded.toFixed(1))
  await expect(figure("first")).toHaveText(/^[0-9]+\.[0-9]$/)
  await expect(figure("last")).toHaveText(/^[0-9]+\.[0-9]$/)
  const first = await figure("first").textContent()
  // The answer to the command and the list read after it.
  await page.getByRole("button", {name: "Close the day"}).click()
  await expect(figure("renders")).toHaveText("5")
  await expect(figure("first")).toHaveText(first)
})

test("a page with recorded answers reads nothing on a timer", async ({page}) => {
  await page.clock.install()
  await page.goto(SINGLE.href)
  const renders = page.locator('[id="recorded.times.renders.value"]')
  await expect(renders).toHaveText("3")
  await page.clock.runFor(10000)
  await page.getByRole("button", {name: "Close the day"}).click()
  await expect(renders).toHaveText("5")
})

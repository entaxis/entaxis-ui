// A page that shows the answers recorded with it (records/console-design.md D211): the synthetic page of
// writers/fixtures/jsx/recorded, written as a single file (tests/golden/single-file/recorded.html) and
// opened from a file:// URL with no server. Its reads and its command get the recorded answers, a read
// without one fails in its place, and the page requests nothing but its own file.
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

// Pictures from resources (records/console-design.md D111): the synthetic page of
// writers/fixtures/images, served by the test's own server (server.mjs) beside its raster image.
// Without JavaScript the PNG loads from the file beside the page and is named by its label, the SVG
// written into the page is named by its label, and the decorative SVG is no image to a reader.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test("without JavaScript the page shows its raster image from beside it and its SVGs in it", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(new URL("images.html", api.url).href)
  const photo = page.getByRole("img", {name: "A blue tile", exact: true})
  await expect(photo).toBeVisible()
  await expect.poll(() => photo.evaluate(img => [img.complete, img.naturalWidth, img.naturalHeight])).toEqual([true, 4, 3])
  const mark = page.getByRole("img", {name: "The mark of the pictures page", exact: true})
  await expect(mark).toBeVisible()
  await expect(mark.locator("svg circle")).toHaveCount(1)
  // The accessibility tree holds the two named images; the decorative one is hidden from it, and an
  // SVG inside a named image is no image of its own.
  const tree = await page.locator("main").ariaSnapshot()
  expect(tree.match(/- img /g)).toHaveLength(2)
  await expect(page.locator('[id="pictures.ornament"]')).toHaveAttribute("aria-hidden", "true")
  await expect(page.locator('[id="pictures.ornament"] svg')).toBeVisible()
  expect(api.log.map(r => r.path).filter(p => p !== "/images.html" && p !== "/app.css" && p !== "/app.js")).toEqual(["/photo.png"])
  await context.close()
})

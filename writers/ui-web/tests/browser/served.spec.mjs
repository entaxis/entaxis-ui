// The page of served/fixtures as served/entaxis-ui-http-web.spec writes it, against the service in
// Spec of served/fixtures/door (`task served`). The page stands behind a gateway, as in a
// deployment: it serves the files of the page and names the member of each request.
import {readFileSync} from "node:fs"
import {expect, test} from "playwright/test"

const dir = new URL("../../../../build/writers/served/", import.meta.url)
const service = `http://${process.env.UI_SERVED_SERVICE}`
const origin = "https://library.example"
const files = {
  "/desk": ["index.html", "text/html"],
  "/app.css": ["app.css", "text/css"],
  "/app.js": ["app.js", "text/javascript"],
  "/app.json": ["app.json", "application/json"],
}

/** The page written from the table with the digest `old`, or as it is, and the requests it sends. The
 *  gateway loses the answers of the paths in `lost`. */
async function open(page, old) {
  const seen = {sent: [], served: "", lost: []}
  await page.route(`${origin}/**`, async route => {
    const request = route.request()
    const {pathname} = new URL(request.url())
    if (files[pathname]) {
      const [name, contentType] = files[pathname]
      const text = readFileSync(new URL(name, dir), "utf8")
      const body = old ? text.replace(/"digest":\s*"sha256:[0-9a-f]+"/, `"digest":"${old}"`) : text
      return route.fulfill({body, contentType})
    }
    const headers = await request.allHeaders()
    seen.sent.push([request.method(), pathname, request.postDataJSON(), headers["x-member"]])
    const response = await route.fetch({url: service + pathname, headers: {...headers, "x-member": "ada"}})
    seen.served = response.headers()["routes-digest"]
    if (seen.lost.includes(pathname)) return route.abort()
    return route.fulfill({response})
  })
  await page.goto(`${origin}/desk`)
  await expect(page.locator("table, [data-element=loans]").first()).toBeVisible()
  seen.page = await page.locator("body").getAttribute("data-routes")
  return seen
}

/** A page of an older table sends its requests to routes that may have moved. */
function sameTable({page, served}) {
  if (page !== served) {
    throw new Error(`the page was written from the table ${page}, the service serves ${served}`)
  }
}

/** Playwright takes an answer that is still on its way at the end of a test for a fault. */
test.afterEach(({page}) => page.unrouteAll({behavior: "wait"}))

test("two buttons of one operation reach the service over its routes", async ({page}) => {
  const seen = await open(page)
  sameTable(seen)
  expect(seen.sent).toEqual([
    ["POST", "/visits", {}, undefined],
    ["GET", "/loans", null, undefined],
  ])

  const day = page.getByRole("button", {name: "Reserve for a day", exact: true})
  const week = page.getByRole("button", {name: "Reserve for a week", exact: true})
  await expect(week).toBeVisible()
  seen.sent.length = 0
  await day.click()
  await expect(page.getByRole("cell", {name: "atlas", exact: true})).toBeVisible()
  await week.click()
  await expect(page.getByRole("cell", {name: "primer", exact: true})).toBeVisible()
  await expect(page.getByRole("cell", {name: "ada", exact: true})).toHaveCount(2)
  expect(seen.sent).toEqual([
    ["POST", "/books/atlas/loans", {"for-days": 1}, undefined],
    ["GET", "/loans", null, undefined],
    ["POST", "/books/primer/loans", {"for-days": 7}, undefined],
    ["GET", "/loans", null, undefined],
  ])

  await day.click()
  await expect(page.getByRole("alert")).toContainText("reserve: reserved (The book is reserved.)")

  // The link reads again, and neither opens the page a second time nor leaves it.
  seen.sent.length = 0
  await page.getByRole("link", {name: "Refresh"}).click()
  await expect(page.getByRole("alert")).toHaveCount(0)
  expect(seen.sent).toEqual([["GET", "/loans", null, undefined]])
  await expect(page).toHaveURL(`${origin}/desk`)
})

test("a typed input stays a segment of the path, and a lost answer sends nothing again", async ({page}) => {
  const seen = await open(page)
  const book = page.getByRole("textbox", {name: "book"})
  const reserve = page.getByRole("button", {name: "Reserve by name"})
  seen.sent.length = 0
  await book.fill("../visits")
  await reserve.click()
  await expect(page.getByRole("alert")).toContainText("reserve: invalid request inputs")
  expect(seen.sent.filter(([method]) => method === "POST")).toEqual([])

  await book.fill("folio")
  await page.getByRole("link", {name: "Refresh"}).click()
  await expect(page.getByRole("alert")).toHaveCount(0)
  await expect(book).toHaveValue("folio")

  seen.lost.push("/books/folio/loans")
  seen.sent.length = 0
  await reserve.click()
  await expect(page.getByRole("alert")).toContainText("outcome unknown, refresh before retrying")
  await page.getByRole("link", {name: "Refresh"}).click()
  await expect(page.getByRole("alert")).toHaveCount(0)
  await expect(page.getByRole("cell", {name: "folio", exact: true})).toBeVisible()
  expect(seen.sent.filter(([method]) => method === "POST")).toEqual([
    ["POST", "/books/folio/loans", {"for-days": 2}, undefined],
  ])
})

test("a page of an older table is named by both digests", async ({page}) => {
  const old = `sha256:${"0".repeat(64)}`
  const seen = await open(page, old)
  expect(() => sameTable(seen)).toThrow(
    `the page was written from the table ${old}, the service serves ${seen.served}`,
  )
})

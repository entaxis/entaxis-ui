// A page served below a folder (records/console-design.md D216): the synthetic page of
// writers/fixtures/jsx/recorded at /ui-web/ of a server whose service answers below /api/. Written as
// one file with the option `data` = "/" (tests/golden/single-file/below.html), it reads and commands
// at that address. Written without the option (tests/golden/recorded-page/recorded.html) it
// asks below its own folder. The server is the routes of the case, and it answers no other path.
import {readFileSync} from "node:fs"
import {expect, test} from "playwright/test"

const SERVER = "http://harbour.test"
const golden = file => readFileSync(new URL(`../golden/${file}`, import.meta.url), "utf8")
const RUNTIME = readFileSync(new URL("../../runtime/app.js", import.meta.url), "utf8")
const ANSWERS = {
  "GET /api/parcels": [200, [{id: "P 1", to: "the north quay"}]],
  "GET /api/parcels/P%201/note": [200, {text: "Keep dry"}],
  "POST /api/parcels/close": [409, {code: "open-parcel", error: "a parcel is still on its way"}],
}

/** Serves `html` at /ui-web/<file> beside the runtime and the service; gives the requests of the page. */
async function serve(page, file, html) {
  const asked = new Set()
  await page.route(`${SERVER}/**`, route => {
    const request = route.request()
    const {pathname} = new URL(request.url())
    if (pathname === `/ui-web/${file}`) return route.fulfill({contentType: "text/html; charset=utf-8", body: html})
    if (pathname === "/ui-web/app.js") return route.fulfill({contentType: "text/javascript; charset=utf-8", body: RUNTIME})
    if (pathname === "/ui-web/app.css") return route.fulfill({contentType: "text/css; charset=utf-8", body: ""})
    const key = `${request.method()} ${pathname}`
    asked.add(key)
    const [status, body] = ANSWERS[key] ?? [404, {code: "no-route", error: `no route ${pathname}`}]
    return route.fulfill({status, contentType: "application/json", body: JSON.stringify(body)})
  })
  await page.goto(`${SERVER}/ui-web/${file}`)
  return asked
}

test("a page of one file below a folder reads and commands at the address it names", async ({page}) => {
  const asked = await serve(page, "parcels.html", golden("single-file/below.html"))
  const parcels = page.getByRole("list", {name: "Parcels"}).getByRole("listitem")
  await expect(parcels).toHaveCount(1)
  await expect(parcels).toContainText("P 1 to the north quay")
  await expect(parcels).toContainText("Keep dry")
  await page.getByRole("button", {name: "Close the day"}).click()
  await expect(page.getByRole("form", {name: "Close the day"})).toContainText("HTTP 409: open-parcel: a parcel is still on its way")
  expect([...asked].sort()).toEqual(Object.keys(ANSWERS).sort())
})

test("a page that names no address asks below its own folder", async ({page}) => {
  const asked = await serve(page, "recorded.html", golden("recorded-page/recorded.html"))
  await expect.poll(() => [...asked]).toEqual(["GET /ui-web/api/parcels"])
  await expect(page.getByRole("list", {name: "Parcels"}).getByRole("listitem")).toHaveCount(0)
})

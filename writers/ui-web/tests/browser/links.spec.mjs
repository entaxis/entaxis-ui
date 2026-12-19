// Links of an authored page (records/page-values-design.md §5.1, records/console-design.md D172): the
// synthetic pages of writers/fixtures/jsx/links, served by the test's own server (server.mjs) from
// tests/golden/links-page, which the cargo test holds the writer's output to byte for byte. The
// addresses are written into the pages when they are built, so a context with JavaScript disabled
// follows them: the link to an anchor goes to the element of the page it names; the link to a page of
// the site opens it one directory below the root, and its link back returns to the first page and
// its anchor; the link to a file names the file the build ships beside the pages, which the server
// answers; each external link stands in the cell of its issue's row of a table, in the model's order,
// shows the stored title of that issue as its text and holds the address the page's argument gives
// whole, with rel noopener and no target: no value of the model's records is part of an external
// address (D172). No external address is opened: the test requests nothing outside its own server.
// The pages call no API.
import {readFileSync} from "node:fs"
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const SHIPPED = new URL("../../../fixtures/jsx/links/files/issues.csv", import.meta.url)

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
  noScript: async ({browser, api}, use) => {
    const context = await browser.newContext({javaScriptEnabled: false})
    const page = await context.newPage()
    await page.goto(new URL("links.html", api.url).href)
    await use(page)
    await context.close()
  },
})

test.describe.configure({mode: "parallel"})

test("without JavaScript the link to an anchor goes to the element of the page it names", async ({noScript, api}) => {
  await expect(noScript).toHaveTitle("Links")
  const link = noScript.getByRole("link", {name: "The issues below"})
  await expect(link).toHaveAttribute("href", "#links.issues")
  await link.click()
  await expect(noScript).toHaveURL(new URL("links.html#links.issues", api.url).href)
  expect(await noScript.locator(":target").evaluateAll(targets => targets.map(target => target.id))).toEqual(["links.issues"])
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the link to a page of the site opens it, and its link back returns to the anchor", async ({noScript, api}) => {
  await noScript.getByRole("link", {name: "About this page"}).click()
  await expect(noScript).toHaveURL(new URL("guide/about.html", api.url).href)
  await expect(noScript).toHaveTitle("About")
  await expect(noScript.getByRole("heading", {level: 1})).toHaveText("About")
  const back = noScript.getByRole("link", {name: "Back to the issues"})
  await expect(back).toHaveAttribute("href", "../links.html#links.issues")
  await back.click()
  await expect(noScript).toHaveURL(new URL("links.html#links.issues", api.url).href)
  await expect(noScript.getByRole("heading", {level: 1})).toHaveText("Links")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

test("without JavaScript the link to a file names the file the build ships beside the pages", async ({noScript, api}) => {
  const link = noScript.getByRole("link", {name: "The issues as a file"})
  await expect(link).toHaveAttribute("href", "files/issues.csv")
  const address = await link.evaluate(a => a.href)
  expect(address).toBe(new URL("files/issues.csv", api.url).href)
  const answer = await noScript.request.get(address)
  expect(answer.status()).toBe(200)
  expect(await answer.text()).toBe(readFileSync(SHIPPED, "utf8"))
})

test("without JavaScript each external link stands in the row of its issue and holds the address of the page's argument, with rel noopener and no target", async ({noScript, api}) => {
  const issues = [
    ["collections", "Collections in a type", "https://example.org/issues"],
    ["loops", "Loops over a list", "https://example.org/issues"],
  ]
  const table = noScript.getByRole("table", {name: "Issues"})
  await expect(table.getByRole("columnheader")).toHaveText(["Issue", "Title"])
  const links = table.getByRole("link")
  await expect(links).toHaveText(issues.map(([, title]) => title))
  expect(await links.evaluateAll(all => all.map(a => [a.closest("tr").cells[0].textContent, a.textContent, a.getAttribute("href"), a.getAttribute("rel"), a.getAttribute("target")])))
    .toEqual(issues.map(([id, title, address]) => [id, title, address, "noopener", null]))
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
})

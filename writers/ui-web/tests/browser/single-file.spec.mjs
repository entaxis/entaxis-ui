// A single file of the writer ui-web (records/console-design.md D104): the console's page over
// writers/fixtures/console-kinds written with the option output=single-file, which
// tests/golden/single-file/index.html holds byte for byte. Opened from a file:// URL with no
// server, it shows its production content with its inline style applied, requests no other file,
// and its inline runtime mounts it without an uncaught error; its Query calls a relative path,
// which no file origin answers, so it shows the IR's network message. Served by the test server,
// which serves it no app.css and no app.js, its live parts read the API and an event form fires,
// as the site's page does.
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const GOLDEN = new URL("../golden/single-file/index.html", import.meta.url)

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

const program = async page => JSON.parse(await page.locator("#ui-live").textContent())
const queryMessages = async page => (await program(page)).bindings.find(b => b.query && b.messages).messages

/** The text of a message up to its first placeholder, as a pattern of the start of a text. */
const startOf = (before, parts) =>
  new RegExp("^" + (before + parts.slice(0, parts.findIndex(p => typeof p !== "string"))
    .join("")).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))

const card = (page, id) => page.getByRole("listitem").filter({has: page.getByRole("heading", {name: id, exact: true})})
const state = scope => scope.locator('[id$=".head.state"]')

test("from a file:// URL with no server the single file shows its page styled and its runtime mounts it", async ({browser}) => {
  expect(GOLDEN.protocol).toBe("file:")
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(GOLDEN.href)
  await expect(page).toHaveTitle("Service console")
  await expect(page.getByRole("heading", {level: 1})).toBeVisible()
  // The inline style sheet holds the theme's tokens and the fixed rules.
  const style = await page.evaluate(() => {
    const body = getComputedStyle(document.body)
    const root = getComputedStyle(document.documentElement)
    return {background: body.backgroundColor, token: root.getPropertyValue("--ui-background").trim(), padding: body.paddingTop}
  })
  expect(style.token).toMatch(/^rgb\(/)
  expect(style.background).not.toBe("rgba(0, 0, 0, 0)")
  expect(style.padding).not.toBe("0px")
  // The runtime mounted the page: the Query's body shows, and its read of a relative path, which no
  // file origin answers, fails with the IR's message.
  await expect(page.getByText(startOf("Could not read tickets: ", (await queryMessages(page)).network))).toBeVisible()
  expect(errors).toEqual([])
  expect(requests.filter(u => /app\.(css|js)$/.test(u))).toEqual([])
  expect(requests.filter(u => !u.startsWith("file:"))).toEqual([])
  await context.close()
})

test("served by its API's origin the single file reads and fires without app.css or app.js", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.goto(new URL("single-file.html", api.url).href)
  const t1 = card(page, "t1")
  await expect(state(t1)).toHaveText("Absent")
  const open = t1.getByRole("form", {name: "open", exact: true})
  await open.getByLabel("actor", {exact: true}).fill("ann")
  await open.getByLabel("title", {exact: true}).fill("Fix login")
  await open.getByRole("button", {name: "open", exact: true}).click()
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(t1)).toHaveText("Open")
  expect(errors).toEqual([])
  const paths = api.log.map(r => r.path)
  expect(paths).not.toContain("/app.css")
  expect(paths).not.toContain("/app.js")
  expect(paths.filter(p => !p.startsWith("/api/"))).toEqual(["/single-file.html"])
  await context.close()
})

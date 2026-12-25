// Programs run in the page in a browser (records/run-host-design.md §9.2): the synthetic pages of
// writers/fixtures/jsx/run as the writer writes them (tests/golden/run-page), served by the test
// server of server.mjs beside entaxis-host's page module, its glue and its wasm as `task run-host`
// builds them at the pin, and the program echo-api.wasm. The program listens on `api`, answers each
// request with its target and the POSTs it took, and writes its lines (echo-api.wat). The page
// clock is not installed: the worker's clock is not the page's (HOST-11).
// - B1: echo.html runs the compiled program, shows its status, its output and its exit, and sends a
//   Query's and a form's requests to it, none to the server; Stop, then Start runs it fresh.
// - Failures: a page served without isolation, a program changed after the build, a grant that
//   lacks what the program requires.
// - CSP: echo.html under a strict Content-Security-Policy runs as it does without one.
// - B3: two actors in one page share one run (actors.html).
// - B4: two runs in one page, each use reaching its own (pair.html).
// - B2: mirror.html runs a cir/1 program with cir's interpreter (mirror.json).
import {createHash} from "node:crypto"
import {readFileSync} from "node:fs"
import {expect, test} from "playwright/test"
import {start} from "./server.mjs"

const byId = (page, id) => page.locator(`[id="${id}"]`)
const lines = (page, log) => byId(page, log).locator(".kit-run-line")

/** A page of `api` in a new context, with its uncaught errors, its workers and its console's CSP reports. */
async function open(browser, api, file) {
  const context = await browser.newContext()
  const page = await context.newPage()
  const seen = {errors: [], workers: [], csp: []}
  page.on("pageerror", e => seen.errors.push(e.message))
  page.on("worker", w => seen.workers.push(w.url()))
  page.on("console", m => { if (/Content Security Policy/.test(m.text())) seen.csp.push(m.text()) })
  await page.goto(api.url + file)
  return {context, page, seen}
}

/** The requests that reached the test server for the run's uses: none may (§4.5). */
const usesAtServer = api => api.log.filter(r => r.path.startsWith("/api/items"))

test("B1: the page runs the compiled program, shows its output and exit, and sends its uses to it", async ({browser}) => {
  const api = await start()
  const {context, page, seen} = await open(browser, api, "echo.html")
  const phase = byId(page, "echo.program.head.status.phase")
  await expect(phase).toHaveText("Running")
  await expect(phase).toHaveAttribute("data-tone", "ok")
  // The run is Running once its worker is made, and the browser tells of a new worker a moment later.
  await expect.poll(() => seen.workers).toHaveLength(1)
  const log = lines(page, "echo.program.log.log")
  await expect(page.getByRole("log", {name: "Output"})).toBeVisible()
  // The log is one stop of the Tab key, a line of it none (D228).
  await expect(page.getByRole("log", {name: "Output"})).toHaveAttribute("tabindex", "0")
  await expect(log.nth(0)).not.toHaveAttribute("tabindex")
  // stderr first, toned as an error; then NAME and the bound address on stdout.
  await expect(log.nth(0)).toHaveText("starting")
  await expect(log.nth(0)).toHaveAttribute("data-tone", "error")
  await expect(log.nth(1)).toHaveText("page")
  await expect(log.nth(1)).toHaveAttribute("data-tone", "neutral")
  // The log is one block: a line has no outline and no space around it, unlike a code block.
  await expect(log.nth(1)).toHaveCSS("border-top-width", "0px")
  await expect(log.nth(1)).toHaveCSS("padding-top", "0px")
  // The Query waits for the listener, then shows the program's answer; the program logs the request.
  await expect(byId(page, "echo.read.answer")).toHaveText("/api/items")
  await expect(log.filter({hasText: /^\/api\/items\s*$/})).toHaveCount(1)
  // The form posts to the program; its answer and the request's line show.
  await byId(page, "echo.add.text-input").fill("milk")
  await byId(page, "echo.add.send").click()
  await expect(byId(page, "echo.add.answer")).toHaveText("/api/items")
  await expect(log.filter({hasText: /^\/api\/items \{.*"value":"milk".*\}$/})).toHaveCount(1)
  // Stop: the program answers `stopped`, writes its last line and exits 0.
  await byId(page, "echo.program.controls.stop").click()
  await expect(phase).toHaveText("Ended")
  await expect(byId(page, "echo.program.head.status.exit")).toHaveText("exit 0")
  await expect(log.last()).toHaveText("stopped")
  // A request to a run that is not running fails as the network message, by name.
  await byId(page, "echo.add.send").click()
  await expect(byId(page, "echo.add.send-error")).toHaveText("network: the run echo is not running")
  await expect(byId(page, "echo.read.read-error")).toHaveText("network: the run echo is not running")
  // Start runs it fresh: a new window, a new worker, and the Query reads again once it listens.
  await byId(page, "echo.program.controls.start").click()
  await expect(phase).toHaveText("Running")
  await expect(log.nth(0)).toHaveText("starting")
  await expect(byId(page, "echo.read.answer")).toHaveText("/api/items")
  await expect(byId(page, "echo.read.read-error")).toBeHidden()
  expect(seen.workers).toHaveLength(2)
  expect(usesAtServer(api)).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("a page served without cross-origin isolation shows the isolation message, and no worker starts", async ({browser}) => {
  const api = await start()
  api.run.isolated = false
  const {context, page, seen} = await open(browser, api, "echo.html")
  await expect(byId(page, "echo.program.head.status.phase")).toHaveText("Failed")
  await expect(byId(page, "echo.program.error")).toHaveText(/^Not cross-origin isolated: refused \(not-isolated\): the page is not cross-origin isolated/)
  await expect(byId(page, "echo.read.read-error")).toHaveText("network: the run echo is not running")
  expect(seen.workers).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("a program changed after the build shows the load message with both digests, and does not run", async ({browser}) => {
  const api = await start()
  api.run.program = Buffer.from("\0asm\x01\0\0\0")
  const changed = "sha256:" + createHash("sha256").update(api.run.program).digest("hex")
  const {context, page, seen} = await open(browser, api, "echo.html")
  const built = JSON.parse(readFileSync(new URL("../golden/run-page/echo.html", import.meta.url), "utf8")
    .match(/<script type="application\/json" id="ui-live">(.*)<\/script>/)[1]).runs[0].program.digest
  await expect(byId(page, "echo.program.head.status.phase")).toHaveText("Failed")
  await expect(byId(page, "echo.program.error")).toHaveText(
    `Not loaded: echo-api.wasm has the digest ${changed}, not ${built} of the page`)
  expect(seen.workers).toEqual([])
  await context.close()
  await api.close()
})

test("a grant that lacks what the program requires: the host refuses the start, and the start message names why", async ({browser}) => {
  const api = await start()
  const {context, page, seen} = await open(browser, api, "narrow.html")
  await expect(byId(page, "narrow.program.head.status.phase")).toHaveText("Failed")
  await expect(byId(page, "narrow.program.error")).toHaveText(
    "Not started: requirement-mismatch: refused (requirement-mismatch): requirement-mismatch: ProcessInfo is derived and not required")
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("CSP: under default-src 'self', script-src 'self' 'wasm-unsafe-eval' and worker-src 'self' the page runs the program", async ({browser}) => {
  const api = await start()
  api.run.csp = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'"
  const {context, page, seen} = await open(browser, api, "echo.html")
  await expect(byId(page, "echo.program.head.status.phase")).toHaveText("Running")
  await expect(byId(page, "echo.read.answer")).toHaveText("/api/items")
  await byId(page, "echo.add.send").click()
  await expect(byId(page, "echo.add.answer")).toHaveText("/api/items")
  const served = api.log.find(r => r.path === "/echo.html")
  expect(served).toBeTruthy()
  expect(seen.csp).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("B3: two actors in one page share one run, and a post of one shows in the other", async ({browser}) => {
  const api = await start()
  const {context, page, seen} = await open(browser, api, "actors.html")
  const posts = actor => byId(page, `actors.${actor}.read.posts`)
  await expect(posts("actor-a")).toHaveText("posts 0")
  await expect(posts("actor-b")).toHaveText("posts 0")
  await byId(page, "actors.actor-a.add.send").click()
  await expect(posts("actor-a")).toHaveText("posts 1")
  await expect(posts("actor-b")).toHaveText("posts 1")
  await byId(page, "actors.actor-b.add.send").click()
  await expect(posts("actor-a")).toHaveText("posts 2")
  await expect(posts("actor-b")).toHaveText("posts 2")
  expect(seen.workers).toHaveLength(1)
  expect(usesAtServer(api)).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("B4: two runs in one page, each use reaching its own, and stopping one leaves the other serving", async ({browser}) => {
  const api = await start()
  const {context, page, seen} = await open(browser, api, "pair.html")
  await expect(byId(page, "pair.echo.head.status.phase")).toHaveText("Running")
  await expect(byId(page, "pair.other.head.status.phase")).toHaveText("Running")
  await expect(lines(page, "pair.echo.log.log").nth(1)).toHaveText("page")
  await expect(lines(page, "pair.other.log.log").nth(1)).toHaveText("other")
  await expect(byId(page, "pair.read-echo.posts")).toHaveText("echo posts 0")
  await expect(byId(page, "pair.read-other.posts")).toHaveText("other posts 0")
  await byId(page, "pair.add.send").click()
  await expect(byId(page, "pair.read-echo.posts")).toHaveText("echo posts 1")
  await expect(byId(page, "pair.read-other.posts")).toHaveText("other posts 0")
  await byId(page, "pair.other.controls.stop").click()
  await expect(byId(page, "pair.other.head.status.phase")).toHaveText("Ended")
  await byId(page, "pair.add.send").click()
  await expect(byId(page, "pair.read-echo.posts")).toHaveText("echo posts 2")
  await expect(byId(page, "pair.read-other.read-error")).toHaveText("network: the run other is not running")
  await expect(byId(page, "pair.echo.head.status.phase")).toHaveText("Running")
  await byId(page, "pair.other.controls.start").click()
  await expect(byId(page, "pair.read-other.posts")).toHaveText("other posts 0")
  await expect(byId(page, "pair.read-other.read-error")).toBeHidden()
  expect(seen.workers).toHaveLength(3)
  expect(usesAtServer(api)).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

test("B2: cir's interpreter runs a cir/1 program in the page, which answers the page's uses", async ({browser}) => {
  const api = await start()
  const {context, page, seen} = await open(browser, api, "mirror.html")
  const phase = byId(page, "mirror.program.head.status.phase")
  await expect(phase).toHaveText("Running")
  const log = lines(page, "mirror.program.log.log")
  await expect(log.nth(0)).toHaveText("starting")
  const posts = byId(page, "mirror.actor.read.posts")
  await expect(posts).toHaveText("posts 0")
  await byId(page, "mirror.actor.add.text-input").fill("milk")
  await byId(page, "mirror.actor.add.send").click()
  await expect(posts).toHaveText("posts 1")
  await expect(log.filter({hasText: /^\/api\/items \{.*"value":"milk".*\}$/})).toHaveCount(1)
  await byId(page, "mirror.program.controls.stop").click()
  await expect(phase).toHaveText("Ended")
  await expect(byId(page, "mirror.program.head.status.exit")).toHaveText("exit 0")
  await expect(log.last()).toHaveText("stopped")
  const files = api.log.map(r => r.path)
  expect(files).toContain("/cir_run_web_bg.wasm")
  expect(files).not.toContain("/entaxis_host_web_bg.wasm")
  expect(seen.workers).toHaveLength(1)
  expect(usesAtServer(api)).toEqual([])
  expect(seen.errors).toEqual([])
  await context.close()
  await api.close()
})

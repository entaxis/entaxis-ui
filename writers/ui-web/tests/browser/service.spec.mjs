// The console in a browser against a real service (records/console-design.md D68): the Go service
// that `spec build --entry service` builds from spec's example todo-docker at the pin
// (writers/fixtures/todo-docker), named by UI_WEB_SERVICE, which `task writers:service` builds and
// sets. Each test starts it as its own process on a free loopback port and stops it; a harness proxy
// on another port serves the console's page as tests/golden/todo-docker holds it, the console's
// app.css and the runtime, and forwards /api/... to the service, as the deployment's proxy maps /api
// to the service on one origin. Two browser contexts act as two actors, each with the page clock
// installed, so a poll happens when the test runs the clock. Without UI_WEB_SERVICE the test fails.
//
// The second case runs the same two actors against the Go service on spec-model/2 (spec-service/4,
// spec docs/build.md §5.1) that `spec build --v2 --entry service` builds from the same unit, named by
// UI_WEB_SERVICE4, in front of the console built for it: instances with their lifecycle, state and
// lets, the operations each admits now, bodies of spec-model/2, the trace page on /api/_trace
// (tests/golden/trace-page) and the route document /api/_routes. The third sends the members a Choice
// gives (console-kinds' prioritize, plan and stock) to the service on spec-model/2 that the same
// command builds from writers/fixtures/console-kinds, named by UI_WEB_SERVICE4_KINDS: each with its
// closed set. The consoles of these two cases are the files `spec build --target ui-web` wrote over
// spec-plugin/4 (a plugin of `protocol = 4`), in the directories UI_WEB_CONSOLE4 and
// UI_WEB_CONSOLE4_KINDS name, which `task writers:service` holds byte for byte to
// tests/golden/todo-docker-v2 and tests/golden/console-kinds-v2 first.
import {spawn} from "node:child_process"
import http from "node:http"
import {readFileSync} from "node:fs"
import {pathToFileURL} from "node:url"
import {expect, test as base} from "playwright/test"

const FILES = {
  "/": ["text/html; charset=utf-8", new URL("../golden/todo-docker/index.html", import.meta.url)],
  "/index.html": ["text/html; charset=utf-8", new URL("../golden/todo-docker/index.html", import.meta.url)],
  "/app.css": ["text/css; charset=utf-8", new URL("../golden/console-kinds/app.css", import.meta.url)],
  "/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
}

/** The files `spec build --target ui-web` wrote into the directory the variable `name` names. */
function built(name) {
  const dir = process.env[name]
  if (!dir) throw new Error(`${name} names no console spec build wrote: run \`task writers:service\``)
  const at = file => new URL(file, pathToFileURL(dir.endsWith("/") ? dir : dir + "/"))
  return {
    "/": ["text/html; charset=utf-8", at("index.html")],
    "/index.html": ["text/html; charset=utf-8", at("index.html")],
    "/app.css": ["text/css; charset=utf-8", at("app.css")],
    "/app.js": ["text/javascript; charset=utf-8", at("app.js")],
  }
}

/** The console of console-kinds on spec-service/4. */
const files4Kinds = () => built("UI_WEB_CONSOLE4_KINDS")

/** The console on spec-service/4 and the trace page, which reads /api/_trace. */
const files4 = () => ({
  ...built("UI_WEB_CONSOLE4"),
  "/trace.html": ["text/html; charset=utf-8", new URL("../golden/trace-page/trace.html", import.meta.url)],
})

/**
 * The service the variable `name` names as its own process on a free loopback port, once it prints
 * `listening on <addr>`.
 */
async function startService(name = "UI_WEB_SERVICE") {
  const binary = process.env[name]
  if (!binary) throw new Error(`${name} names no service binary: run \`task writers:service\``)
  const child = spawn(binary, ["--addr", "127.0.0.1:0"], {stdio: ["ignore", "pipe", "inherit"]})
  const addr = await new Promise((resolve, reject) => {
    let out = ""
    child.on("error", reject)
    child.on("exit", code => reject(new Error(`the service ended with ${code} before it listened`)))
    child.stdout.on("data", chunk => {
      out += chunk
      const line = out.split("\n")[0]
      if (out.includes("\n")) {
        const match = /^listening on (127\.0\.0\.1:[0-9]+)$/.exec(line)
        if (match) resolve(match[1])
        else reject(new Error(`the service printed ${JSON.stringify(line)}`))
      }
    })
  })
  child.removeAllListeners("exit")
  return {addr, stop: () => new Promise(resolve => {
    child.once("exit", resolve)
    child.kill()
  })}
}

/** The harness proxy: the console's files, and /api/... forwarded to the service as it is. */
async function startProxy(service, files = FILES) {
  const log = []
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://localhost")
    log.push({method: req.method, path: url.pathname})
    const file = files[url.pathname]
    if (req.method === "GET" && file) {
      res.writeHead(200, {"content-type": file[0]})
      res.end(readFileSync(file[1]))
      return
    }
    if (!url.pathname.startsWith("/api/")) {
      res.writeHead(404, {"content-type": "text/plain; charset=utf-8"})
      res.end("404 page not found\n")
      return
    }
    const [host, port] = service.addr.split(":")
    const forward = http.request({host, port, method: req.method, path: req.url, headers: req.headers}, answer => {
      res.writeHead(answer.statusCode, answer.headers)
      answer.pipe(res)
    })
    forward.on("error", () => res.destroy())
    req.pipe(forward)
  })
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve))
  return {
    url: `http://127.0.0.1:${server.address().port}/`,
    log,
    close: () => new Promise(resolve => {
      server.close(resolve)
      server.closeAllConnections()
    }),
  }
}

const test = base.extend({
  api: async ({}, use) => {
    const service = await startService()
    const proxy = await startProxy(service)
    await use(proxy)
    await proxy.close()
    await service.stop()
  },
  api4: async ({}, use) => {
    const service = await startService("UI_WEB_SERVICE4")
    const proxy = await startProxy(service, files4())
    await use(proxy)
    await proxy.close()
    await service.stop()
  },
  kinds4: async ({browser}, use) => {
    const service = await startService("UI_WEB_SERVICE4_KINDS")
    const proxy = await startProxy(service, files4Kinds())
    const context = await browser.newContext()
    const page = await context.newPage()
    await page.goto(proxy.url)
    await use({page, api: proxy})
    await context.close()
    await proxy.close()
    await service.stop()
  },
  actors4: async ({browser, api4}, use) => {
    const contexts = [await browser.newContext(), await browser.newContext()]
    const pages = []
    for (const context of contexts) {
      const page = await context.newPage()
      await page.clock.install()
      await page.goto(api4.url)
      pages.push(page)
    }
    await use(pages)
    for (const context of contexts) await context.close()
  },
  actors: async ({browser, api}, use) => {
    const contexts = [await browser.newContext(), await browser.newContext()]
    const pages = []
    for (const context of contexts) {
      const page = await context.newPage()
      await page.clock.install()
      await page.goto(api.url)
      pages.push(page)
    }
    await use(pages)
    for (const context of contexts) await context.close()
  },
})

const card = (page, id) => page.getByRole("listitem").filter({has: page.getByRole("heading", {name: id, exact: true})})
const form = (scope, event) => scope.getByRole("form", {name: event, exact: true})

/**
 * The forms a card of the console on spec-service/4 shows are the commands its instance lists, each
 * that can move (spec docs/build.md §5.1, An instance); one whose move depends on the inputs not yet
 * given carries the console's neutral note.
 */
async function admits(scope, events) {
  await expect(scope.getByRole("form")).toHaveCount(events.length)
  for (const event of events) await expect(form(scope, event)).toBeVisible()
  await expect(scope.getByText("depends on your inputs", {exact: true})).toHaveCount(events.length)
}

const state = scope => scope.locator('[id$=".head.state"]')

async function submit(f, event, values) {
  for (const [label, value] of Object.entries(values)) await f.getByLabel(label, {exact: true}).fill(value)
  await f.getByRole("button", {name: event, exact: true}).click()
}

test("two actors against the real todo service: one sees the other's move after the poll, and a refusal is shown by name", async ({actors: [a, b], api}) => {
  await expect(state(card(a, "milk"))).toHaveText("Absent")
  await expect(state(card(b, "milk"))).toHaveText("Absent")

  const add = form(card(a, "milk"), "add")
  await submit(add, "add", {actor: "alice", title: "Milk"})
  await expect(add.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "milk"))).toHaveText("Open")
  await expect(card(a, "milk").getByText('title = "Milk"')).toBeVisible()

  await expect(state(card(b, "milk"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "milk"))).toHaveText("Open")
  await expect(card(b, "milk").getByText('title = "Milk"')).toBeVisible()

  const complete = form(card(b, "milk"), "complete")
  await submit(complete, "complete", {actor: "carol", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 2: refusal NotMember")
  await submit(complete, "complete", {actor: "bob", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 3: Open to Done")
  await expect(state(card(b, "milk"))).toHaveText("Done")

  await expect(state(card(a, "milk"))).toHaveText("Open")
  await a.clock.runFor(2000)
  await expect(state(card(a, "milk"))).toHaveText("Done")
  await expect(card(a, "milk").getByText("done = true")).toBeVisible()
  await expect(card(a, "milk").getByText("version = 2")).toBeVisible()

  const posts = api.log.filter(r => r.method === "POST").map(r => r.path)
  expect(posts).toEqual(["/api/todotasks/milk/add", "/api/todotasks/milk/complete", "/api/todotasks/milk/complete"])
  for (const r of api.log.filter(r => r.method === "GET")) {
    expect(["/", "/app.css", "/app.js", "/api/todotasks"], r.path).toContain(r.path)
  }
})

test("two actors against the real todo service on spec-service/4: the operations each instance admits, values of spec-model/2, the trace and the routes", async ({actors4: [a, b], api4, browser}) => {
  await expect(state(card(a, "milk"))).toHaveText("Absent")
  await expect(state(card(b, "milk"))).toHaveText("Absent")
  // The service lists what can move: at Absent add alone, unknown until its inputs are given.
  await admits(card(a, "milk"), ["add"])
  await expect(card(a, "milk").getByText("version = 0", {exact: true})).toBeVisible()
  await expect(card(a, "milk").getByText('members = ["alice", "bob"]', {exact: true})).toBeVisible()

  await submit(form(card(a, "milk"), "add"), "add", {actor: "alice", title: "Milk"})
  await expect(state(card(a, "milk"))).toHaveText("Open")
  await expect(card(a, "milk").getByText('title = "Milk"')).toBeVisible()
  await admits(card(a, "milk"), ["rename", "complete", "delete"])

  await expect(state(card(b, "milk"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "milk"))).toHaveText("Open")
  await expect(card(b, "milk").getByText('title = "Milk"')).toBeVisible()

  const complete = form(card(b, "milk"), "complete")
  await submit(complete, "complete", {actor: "carol", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 2: refusal NotMember")
  await submit(complete, "complete", {actor: "bob", expectedVersion: "1"})
  await expect(state(card(b, "milk"))).toHaveText("Done")
  await admits(card(b, "milk"), ["reopen", "delete"])

  await expect(state(card(a, "milk"))).toHaveText("Open")
  await a.clock.runFor(2000)
  await expect(state(card(a, "milk"))).toHaveText("Done")
  await expect(card(a, "milk").getByText("done = true")).toBeVisible()
  await expect(card(a, "milk").getByText("version = 2")).toBeVisible()
  await admits(card(a, "milk"), ["reopen", "delete"])

  const posts = api4.log.filter(r => r.method === "POST").map(r => r.path)
  expect(posts).toEqual(["/api/todotasks/milk/add", "/api/todotasks/milk/complete", "/api/todotasks/milk/complete"])
  for (const r of api4.log.filter(r => r.method === "GET")) {
    expect(["/", "/app.css", "/app.js", "/api/todotasks"], r.path).toContain(r.path)
  }

  // The trace page reads the three steps from /api/_trace, its query in values of spec-model/2.
  const context = await browser.newContext()
  const trace = await context.newPage()
  await trace.goto(api4.url + "trace.html")
  await expect(trace.getByRole("list", {name: "Trace"}).getByRole("listitem")).toHaveText(
    ["Step 1: milk Moved", "Step 2: milk Refused", "Step 3: milk Moved"])
  await context.close()
  expect(api4.log.filter(r => r.path === "/api/_trace").length).toBeGreaterThan(0)

  // The route document of the served build names the collection the console was built with.
  const routes = await (await fetch(api4.url + "api/_routes")).json()
  expect(routes.format).toBe("spec-routes/1")
  expect(routes.systems.TodoTask.collection).toBe("todotasks")
  expect(routes.routes.map(r => `${r.method} ${r.path}`)).toEqual(expect.arrayContaining(
    ["GET /api/todotasks", "POST /api/todotasks/{id}/{event}"]))

  // A command the instance does not list still answers: refused with no-outcome.
  const unlisted = await fetch(api4.url + "api/todotasks/milk/complete", {method: "POST",
    headers: {"content-type": "application/json"},
    body: JSON.stringify({facts: {}, args: {actor: {kind: "string", value: "bob"},
      expectedVersion: {kind: "int", value: 2, natural: true}}, out: {}})})
  expect(unlisted.status).toBe(200)
  expect(await unlisted.json()).toMatchObject({outcome: "refused", refusal: "no-outcome", from: "Done", to: "Done"})
})

test("members a Choice gives reach the real console-kinds service on spec-service/4 with their closed set", async ({kinds4: {page, api}}) => {
  const t1 = card(page, "t1")
  await expect(state(t1)).toHaveText("Absent")
  await admits(t1, ["open"])
  await submit(form(t1, "open"), "open", {actor: "ann", title: "Fix the gate"})
  await expect(state(t1)).toHaveText("Open")
  await expect(t1.getByRole("form")).toHaveCount(7)
  await expect(t1.getByText("depends on your inputs", {exact: true})).toHaveCount(6)
  await expect(form(t1, "open")).toHaveCount(0)

  const prioritize = form(t1, "prioritize")
  await prioritize.getByLabel("High", {exact: true}).check()
  await submit(prioritize, "prioritize", {actor: "ann"})
  await expect(prioritize.getByRole("status")).toHaveText("Step 2: Open to Open")
  await expect(t1.getByText("priority = Priority.High", {exact: true})).toBeVisible()

  const entries = scope => scope.locator(":scope > ol > li")
  const add = scope => scope.locator(":scope > button").click()
  const plan = form(t1, "plan")
  const levels = plan.getByRole("group", {name: "levels", exact: true})
  await add(levels)
  await entries(levels).nth(0).getByRole("radio", {name: "Low", exact: true}).check()
  await submit(plan, "plan", {actor: "ann"})
  await expect(plan.getByRole("status")).toHaveText("Step 3: Open to Open")

  const stock = form(t1, "stock")
  const rates = stock.getByRole("group", {name: "rates", exact: true})
  await add(rates)
  await entries(rates).nth(0).getByRole("radio", {name: "High", exact: true}).check()
  await entries(rates).nth(0).getByLabel("rates value", {exact: true}).fill("1.25")
  await submit(stock, "stock", {actor: "ben"})
  await expect(stock.getByRole("status")).toHaveText("Step 4: Open to Open")

  const posts = api.log.filter(r => r.method === "POST").map(r => r.path)
  expect(posts).toEqual(["/api/tickets/t1/open", "/api/tickets/t1/prioritize", "/api/tickets/t1/plan", "/api/tickets/t1/stock"])
})

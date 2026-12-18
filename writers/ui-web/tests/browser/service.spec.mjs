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
// UI_WEB_SERVICE4, in front of the console built for it (tests/golden/todo-docker-v2): instances with
// their lifecycle, state and lets, the operations each admits now, bodies of spec-model/2, the trace
// page on /api/_trace (tests/golden/trace-page) and the route document /api/_routes.
import {spawn} from "node:child_process"
import http from "node:http"
import {readFileSync} from "node:fs"
import {expect, test as base} from "playwright/test"

const FILES = {
  "/": ["text/html; charset=utf-8", new URL("../golden/todo-docker/index.html", import.meta.url)],
  "/index.html": ["text/html; charset=utf-8", new URL("../golden/todo-docker/index.html", import.meta.url)],
  "/app.css": ["text/css; charset=utf-8", new URL("../golden/console-kinds/app.css", import.meta.url)],
  "/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
}

/** The console on spec-service/4 and the trace page, which reads /api/_trace. */
const FILES4 = {
  ...FILES,
  "/": ["text/html; charset=utf-8", new URL("../golden/todo-docker-v2/index.html", import.meta.url)],
  "/index.html": ["text/html; charset=utf-8", new URL("../golden/todo-docker-v2/index.html", import.meta.url)],
  "/trace.html": ["text/html; charset=utf-8", new URL("../golden/trace-page/trace.html", import.meta.url)],
}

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
    const proxy = await startProxy(service, FILES4)
    await use(proxy)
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
  // At Absent the service admits add with an unknown require (it reads the actor) and the others,
  // whose requires hold where no outcome leaves Absent (spec docs/build.md §5.1, An instance).
  await expect(card(a, "milk").getByText("add: a require is unknown", {exact: true})).toBeVisible()
  await expect(card(a, "milk").getByRole("form")).toHaveCount(5)
  await expect(card(a, "milk").getByText("version = 0", {exact: true})).toBeVisible()
  await expect(card(a, "milk").getByText('members = ["alice", "bob"]', {exact: true})).toBeVisible()

  const add = form(card(a, "milk"), "add")
  await submit(add, "add", {actor: "alice", title: "Milk"})
  await expect(add.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "milk"))).toHaveText("Open")
  await expect(card(a, "milk").getByText('title = "Milk"')).toBeVisible()
  await expect(card(a, "milk").getByText("complete: a require is unknown", {exact: true})).toBeVisible()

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
})

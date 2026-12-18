// The console in a browser against a real service (records/console-design.md D68): the Go service
// that `spec build --entry service` builds from spec's example todo-docker at the pin
// (writers/fixtures/todo-docker), named by UI_WEB_SERVICE, which `task writers:service` builds and
// sets. Each test starts it as its own process on a free loopback port and stops it; a harness proxy
// on another port serves the console's page as tests/golden/todo-docker holds it, the console's
// app.css and the runtime, and forwards /api/... to the service, as the deployment's proxy maps /api
// to the service on one origin. Two browser contexts act as two actors, each with the page clock
// installed, so a poll happens when the test runs the clock. Without UI_WEB_SERVICE the test fails.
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

/** The service as its own process on a free loopback port, once it prints `listening on <addr>`. */
async function startService() {
  const binary = process.env.UI_WEB_SERVICE
  if (!binary) throw new Error("UI_WEB_SERVICE names no service binary: run `task writers:service`")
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
async function startProxy(service) {
  const log = []
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://localhost")
    log.push({method: req.method, path: url.pathname})
    const file = FILES[url.pathname]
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
/** The form of an event in a card, its disclosure opened first by a click on its summary. */
async function form(scope, event) {
  const summary = scope.locator("summary", {hasText: new RegExp(`^${event}$`)})
  if (!(await summary.evaluate(s => s.parentElement.open))) await summary.click()
  return scope.getByRole("form", {name: event, exact: true})
}
/** The value a card shows for a field: the group of its description list that names the field and holds the value. */
const value = (scope, field, shown) => scope.locator("dl > div")
  .filter({has: scope.page().locator("dt").getByText(field, {exact: true})})
  .filter({has: scope.page().locator("dd").getByText(shown, {exact: true})})
const state = scope => scope.locator('[id$=".head.state"]')

async function submit(f, event, values) {
  for (const [label, value] of Object.entries(values)) await f.getByLabel(label, {exact: true}).fill(value)
  await f.getByRole("button", {name: event, exact: true}).click()
}

test("two actors against the real todo service: one sees the other's move after the poll, and a refusal is shown by name", async ({actors: [a, b], api}) => {
  await expect(state(card(a, "milk"))).toHaveText("Absent")
  await expect(state(card(b, "milk"))).toHaveText("Absent")

  const add = await form(card(a, "milk"), "add")
  await submit(add, "add", {actor: "alice", title: "Milk"})
  await expect(add.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "milk"))).toHaveText("Open")
  await expect(value(card(a, "milk"), "title", '"Milk"')).toBeVisible()

  await expect(state(card(b, "milk"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "milk"))).toHaveText("Open")
  await expect(value(card(b, "milk"), "title", '"Milk"')).toBeVisible()

  const complete = await form(card(b, "milk"), "complete")
  await submit(complete, "complete", {actor: "carol", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 2: refusal NotMember")
  await submit(complete, "complete", {actor: "bob", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 3: Open to Done")
  await expect(state(card(b, "milk"))).toHaveText("Done")

  await expect(state(card(a, "milk"))).toHaveText("Open")
  await a.clock.runFor(2000)
  await expect(state(card(a, "milk"))).toHaveText("Done")
  await expect(value(card(a, "milk"), "done", "true")).toBeVisible()
  await expect(value(card(a, "milk"), "version", "2")).toBeVisible()

  const posts = api.log.filter(r => r.method === "POST").map(r => r.path)
  expect(posts).toEqual(["/api/todotasks/milk/add", "/api/todotasks/milk/complete", "/api/todotasks/milk/complete"])
  for (const r of api.log.filter(r => r.method === "GET")) {
    expect(["/", "/app.css", "/app.js", "/api/todotasks"], r.path).toContain(r.path)
  }
})

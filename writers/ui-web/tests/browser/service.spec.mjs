// The console in a browser against a real service (records/console-design.md D68, D160): the Go
// service that `spec build --entry service` builds from the served build `todo` of spec's example
// todo-docker at the pin (writers/fixtures/todo-docker), named by UI_WEB_SERVICE, and the console
// that a real `spec build --target ui-web` writes for the Build that names `todo` in routesOf, its
// directory named by UI_WEB_CONSOLE; both with the profile `moved`, whose table moves the API from
// /api/todotasks to /api/todos. `task writers:service` builds both and sets the two variables. Each
// test starts the service as its own process on a free loopback port and stops it; a harness proxy on
// another port serves the console's files and forwards to the service what a route of the console's
// routes.json matches, as a deployment's proxy routes by the table's paths, not by a prefix (spec
// docs/routes.md §8.5), and answers anything else 404. Two browser contexts act as two actors, each
// with the page clock installed, so a poll happens when the test runs the clock. Without
// UI_WEB_SERVICE or UI_WEB_CONSOLE the test fails.
import {spawn} from "node:child_process"
import http from "node:http"
import {readFileSync} from "node:fs"
import {join} from "node:path"
import {expect, test as base} from "playwright/test"

/** The directory of the console a real `spec build --target ui-web` wrote. */
function consoleDir() {
  const dir = process.env.UI_WEB_CONSOLE
  if (!dir) throw new Error("UI_WEB_CONSOLE names no console: run `task writers:service`")
  return dir
}

/** The console's files by path. */
function files() {
  const dir = consoleDir()
  return {
    "/": ["text/html; charset=utf-8", join(dir, "index.html")],
    "/index.html": ["text/html; charset=utf-8", join(dir, "index.html")],
    "/app.css": ["text/css; charset=utf-8", join(dir, "app.css")],
    "/app.js": ["text/javascript; charset=utf-8", join(dir, "app.js")],
    "/routes.json": ["application/json", join(dir, "routes.json")],
  }
}

/** Whether the path `path` matches the template `template` of a route (spec docs/routes.md §3). */
function matches(template, path) {
  const want = template.split("/")
  const got = path.split("/")
  return want.length === got.length && want.every((w, i) => /^\{[a-z]+\}$/.test(w) ? got[i] !== "" : w === got[i])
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

/** The harness proxy: the console's files, and what a route of its table matches forwarded as it is. */
async function startProxy(service) {
  const log = []
  const served = files()
  const table = JSON.parse(readFileSync(served["/routes.json"][1], "utf8"))
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://localhost")
    log.push({method: req.method, path: url.pathname})
    const file = served[url.pathname]
    if (req.method === "GET" && file) {
      res.writeHead(200, {"content-type": file[0]})
      res.end(readFileSync(file[1]))
      return
    }
    if (!table.routes.some(r => r.method === req.method && matches(r.path, url.pathname))) {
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
    table,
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

test("two actors against the real todo service on its moved routes: one sees the other's move after the poll, and a refusal is shown by name", async ({actors: [a, b], api}) => {
  // The console was built with the moved table, and the service serves it.
  expect(api.table.format).toBe("spec-routes/1")
  expect(api.table.routes.map(r => `${r.method} ${r.path}`)).toEqual([
    "GET /api/todos", "GET /api/todos/{id}", "POST /api/todos/{id}/{event}",
    "GET /api/todos/{id}/queries/{query}", "POST /api/todos/{id}/queries/{query}",
  ])

  await expect(state(card(a, "milk"))).toHaveText("Absent")
  await expect(state(card(b, "milk"))).toHaveText("Absent")

  const add = await form(card(a, "milk"), "add")
  await submit(add, "add", {actor: "alice", title: "Milk"})
  await expect(add.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "milk"))).toHaveText("Open")
  await expect(value(card(a, "milk"), "title", "Milk")).toBeVisible()

  await expect(state(card(b, "milk"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "milk"))).toHaveText("Open")
  await expect(value(card(b, "milk"), "title", "Milk")).toBeVisible()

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
  expect(posts).toEqual(["/api/todos/milk/add", "/api/todos/milk/complete", "/api/todos/milk/complete"])
  for (const r of api.log.filter(r => r.method === "GET")) {
    expect(["/", "/app.css", "/app.js", "/api/todos"], r.path).toContain(r.path)
  }
  expect(api.log.some(r => r.path.includes("todotasks"))).toBe(false)
})

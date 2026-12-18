// The console in a browser against a real service (records/console-design.md D68, D160, D163): the
// Go service that `spec build --entry service` builds from the served build `todo` of spec's example
// todo-docker at the pin (writers/fixtures/todo-docker), and the console that a real
// `spec build --target ui-web` writes for the Build that names `todo` in routesOf. The profile
// `moved` moves the API from /api/todotasks to /api/todos by the binding alone; the profile `renamed`
// renames the collection in the model too. `task writers:service` builds the consoles and the
// service and names them:
// - UI_WEB_SERVICE, UI_WEB_CONSOLE: the Go service and the console of the profiles `moved` and
//   `renamed`, the collection renamed in the profile;
// - UI_WEB_CONSOLE_MOVED, UI_WEB_PROJECT, UI_WEB_SPEC: the console of the binding moved alone, the
//   project and the spec command line the test builds the Go service of that binding with.
// Each test starts its service as its own process on a free loopback port and stops it; a harness
// proxy on another port serves the console's files and forwards to the service what a route of the
// console's routes.json matches, as a deployment's proxy routes by the table's paths, not by a
// prefix (spec docs/routes.md §8.5), and answers anything else 404. Two browser contexts act as two
// actors, each with the page clock installed, so a poll happens when the test runs the clock.
// Without its variables a test fails. The todo console against a todo service run in the page
// (records/run-host-design.md §9.2, B5) runs as an expected failure until its gaps close.
import {execFileSync, spawn} from "node:child_process"
import http from "node:http"
import {readFileSync, rmSync} from "node:fs"
import {join} from "node:path"
import {expect, test} from "playwright/test"

/** The value of the environment variable `name`, which `task writers:service` sets. */
function env(name) {
  const value = process.env[name]
  if (!value) throw new Error(`${name} is not set: run \`task writers:service\``)
  return value
}

/** The files of the console in the directory `dir`, by path. */
function files(dir) {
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

/** The service `binary` as its own process on a free loopback port, once it prints `listening on <addr>`. */
async function startService(binary) {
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

/** The harness proxy: the console's files of `dir`, and what a route of its table matches forwarded. */
async function startProxy(service, dir) {
  const log = []
  const served = files(dir)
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

/**
 * The two-actor case on the moved routes: the service `binary` behind the harness proxy, which
 * serves the console of `dir`; two browser contexts act, one sees the other's move after the poll,
 * a refusal is shown by name, and every call takes a path of the moved table.
 */
async function twoActors(browser, binary, dir) {
  const service = await startService(binary)
  const api = await startProxy(service, dir)
  const contexts = []
  try {
    // The console was built with the moved table.
    expect(api.table.format).toBe("spec-routes/1")
    expect(api.table.routes.map(r => `${r.method} ${r.path}`)).toEqual([
      "GET /api/todos", "GET /api/todos/{id}", "POST /api/todos/{id}/{event}",
      "GET /api/todos/{id}/queries/{query}", "POST /api/todos/{id}/queries/{query}",
    ])
    const pages = []
    for (let i = 0; i < 2; i++) {
      const context = await browser.newContext()
      contexts.push(context)
      const page = await context.newPage()
      await page.clock.install()
      await page.goto(api.url)
      pages.push(page)
    }
    const [alice, bob] = pages

    await expect(state(card(alice, "milk"))).toHaveText("Absent")
    await expect(state(card(bob, "milk"))).toHaveText("Absent")

    const add = await form(card(alice, "milk"), "add")
    await submit(add, "add", {actor: "alice", title: "Milk"})
    await expect(add.getByRole("status")).toHaveText("Step 1: Absent to Open")
    await expect(state(card(alice, "milk"))).toHaveText("Open")
    await expect(value(card(alice, "milk"), "title", "Milk")).toBeVisible()

    await expect(state(card(bob, "milk"))).toHaveText("Absent")
    await bob.clock.runFor(2000)
    await expect(state(card(bob, "milk"))).toHaveText("Open")
    await expect(value(card(bob, "milk"), "title", "Milk")).toBeVisible()

    const complete = await form(card(bob, "milk"), "complete")
    await submit(complete, "complete", {actor: "carol", expectedVersion: "1"})
    await expect(complete.getByRole("status")).toHaveText("Step 2: refusal NotMember")
    await submit(complete, "complete", {actor: "bob", expectedVersion: "1"})
    await expect(complete.getByRole("status")).toHaveText("Step 3: Open to Done")
    await expect(state(card(bob, "milk"))).toHaveText("Done")

    await expect(state(card(alice, "milk"))).toHaveText("Open")
    await alice.clock.runFor(2000)
    await expect(state(card(alice, "milk"))).toHaveText("Done")
    await expect(value(card(alice, "milk"), "done", "true")).toBeVisible()
    await expect(value(card(alice, "milk"), "version", "2")).toBeVisible()

    const posts = api.log.filter(r => r.method === "POST").map(r => r.path)
    expect(posts).toEqual(["/api/todos/milk/add", "/api/todos/milk/complete", "/api/todos/milk/complete"])
    for (const r of api.log.filter(r => r.method === "GET")) {
      expect(["/", "/app.css", "/app.js", "/api/todos"], r.path).toContain(r.path)
    }
    expect(api.log.some(r => r.path.includes("todotasks"))).toBe(false)
  } finally {
    for (const context of contexts) await context.close()
    await api.close()
    await service.stop()
  }
}

// Collection renamed in the profile: the profile `renamed` gives TodoTask the collection `todos` in
// the model beside the binding of `moved`. The console of both profiles is byte for byte the console
// of `moved` (task writers:service), and this case runs it against the Go service of both. It proves
// the console on a moved table whose model renames the collection too; the next test is the case
// org adr-0046 asks for, a route moved by the binding alone.
test("collection renamed in the profile: two actors against the real todo service on its moved routes, one sees the other's move after the poll, and a refusal is shown by name", async ({browser}) => {
  await twoActors(browser, env("UI_WEB_SERVICE"), env("UI_WEB_CONSOLE"))
})

// The binding moved alone, the collection unchanged (org adr-0046): the Go service built from the
// table of the profile `moved` with the model untouched, which it serves since spec d458bb2 (S-16
// closed, spec docs/routes.md §8.2), behind the console of that binding. Until then this case ran as
// an expected failure naming S-16 (records/console-design.md D163); the marker is gone with the gap.
test("binding moved alone: two actors against the real todo service on a route moved by the binding alone, the collection unchanged", async ({browser}) => {
  test.setTimeout(180000)
  const project = env("UI_WEB_PROJECT")
  const out = join(project, "..", "moved-service")
  rmSync(out, {recursive: true, force: true})
  try {
    execFileSync(env("UI_WEB_SPEC"), [
      "build", "build.spec", "routes.spec", "--target", "go", "--entry", "service", "--profile", "moved", "--out", out,
    ], {cwd: project, env: {...process.env, CGO_ENABLED: "0"}, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"]})
  } catch (e) {
    throw new Error(`spec build of the Go service on the binding moved alone failed:\n${e.stdout}${e.stderr}`)
  }
  await twoActors(browser, join(out, "go", "todo"), env("UI_WEB_CONSOLE_MOVED"))
})

// B5, the todo console against a todo service run in the page (records/run-host-design.md §9.2,
// §9.3): the runner's service main of the served build `todo` as a cir/1 program, run by cir's
// interpreter on entaxis-host's page host, behind the console whose uses the page sends to it.
// Blocked by named gaps, so it runs as an expected failure (records/console-design.md D163), failing
// first where the first gap does: spec writes the cir/1 module of `--entry service` without the
// service main (SPEC-1, spec docs/run.md §1.5, design, not built); its main needs `records`, which
// the page host refuses (HOST-4, entaxis-host-web's `unknown-provider`); and the page of the
// console beside its run is written with that program, the resource its run declares, once it
// builds. The marker comes off when they close.
test.fail("SPEC-1 and HOST-4, expected to fail: B5, the todo console against a todo service run in the page", {
  annotation: {
    type: "gap",
    description: "SPEC-1: spec docs/run.md §1.5, the runner's service main, design, not built; HOST-4: entaxis-host-web refuses records, unknown-provider (records/run-host-design.md §10.2)",
  },
}, async () => {
  test.setTimeout(180000)
  const project = env("UI_WEB_PROJECT")
  const out = join(project, "..", "page-service")
  rmSync(out, {recursive: true, force: true})
  try {
    execFileSync(env("UI_WEB_SPEC"), [
      "build", "build.spec", "routes.spec", "--target", "cir", "--entry", "service", "--out", out,
    ], {cwd: project, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"]})
  } catch (e) {
    throw new Error(`spec build of the todo service as cir/1 failed:\n${e.stdout}${e.stderr}`)
  }
  const module = JSON.parse(readFileSync(join(out, "cir", "todo.cir.json"), "utf8"))
  expect(module.funcs.map(f => f.name), "SPEC-1: the runner's service main").toContain("main")
  throw new Error("HOST-4: the page host provides no records; the console's page beside the run is written with the program once it builds")
})

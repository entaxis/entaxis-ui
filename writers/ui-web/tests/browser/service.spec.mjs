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
//   project and the spec command line the test builds the Go service of that binding with;
// - UI_WEB_SERVICE4, UI_WEB_CONSOLE4: the Go service on spec-model/2 (spec-service/4, spec
//   docs/build.md §5.1) that `spec build --v2 --entry service` builds from todo.spec, and its console
//   that `spec build --target ui-web` writes over spec-plugin/4 (`task writers:console4`, held byte
//   for byte to tests/golden/todo-docker-v2): instances with their lifecycle, state and lets, the
//   operations each lists as able to move, bodies of spec-model/2, the trace page on /api/_trace
//   (tests/golden/trace-page) and the route document /api/_routes;
// - UI_WEB_SERVICE4_KINDS, UI_WEB_CONSOLE4_KINDS: the same of writers/fixtures/console-kinds
//   (tests/golden/console-kinds-v2), whose members a Choice gives are sent with their closed set;
// - UI_WEB_SERVICE4_GAUGES, UI_WEB_GAUGES: the same service of writers/fixtures/jsx/gauges and a page
//   that names its system as the answer (tests/golden/gauges-page, D227).
// Each test starts its service as its own process on a free loopback port and stops it; a harness
// proxy on another port serves the console's files and forwards to the service what a route of the
// console's routes.json matches, as a deployment's proxy routes by the table's paths, not by a
// prefix (spec docs/routes.md §8.5), and answers anything else 404. Two browser contexts act as two
// actors, each with the page clock installed, so a poll happens when the test runs the clock.
// Without its variables a test fails.
import {execFileSync, spawn} from "node:child_process"
import http from "node:http"
import {readFileSync, rmSync} from "node:fs"
import {join} from "node:path"
import {fileURLToPath} from "node:url"
import {expect, test} from "playwright/test"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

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

/**
 * The harness proxy: the console's files of `dir` and the pages of `extra`, and what a route of
 * `table` matches forwarded, `table` the console's routes.json unless given, and the paths of
 * `reads` forwarded as they are.
 */
async function startProxy(service, dir, {table, extra = {}, reads = []} = {}) {
  const log = []
  const served = {...files(dir), ...extra}
  if (table) delete served["/routes.json"]
  else table = JSON.parse(readFileSync(served["/routes.json"][1], "utf8"))
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, "http://localhost")
    log.push({method: req.method, path: url.pathname})
    const file = served[url.pathname]
    if (req.method === "GET" && file) {
      res.writeHead(200, {"content-type": file[0]})
      res.end(readFileSync(file[1]))
      return
    }
    const routed = table.routes.some(r => r.method === req.method && matches(r.path, url.pathname))
    if (!routed && !(req.method === "GET" && reads.includes(url.pathname))) {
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
/** The form of an operation in a card of the console on spec-service/4, which stands open. */
const form4 = (scope, event) => scope.getByRole("form", {name: event, exact: true})

/**
 * The forms a card of the console on spec-service/4 shows are the commands its instance lists, each
 * that can move (spec docs/build.md §5.1, An instance); one whose move depends on the inputs not yet
 * given carries the console's neutral note.
 */
async function admits(scope, events) {
  await expect(scope.getByRole("form")).toHaveCount(events.length)
  for (const event of events) await expect(form4(scope, event)).toBeVisible()
  await expect(scope.getByText("depends on your inputs", {exact: true})).toHaveCount(events.length)
}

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
    const changed = alice.waitForResponse(r => r.request().method() === "POST" && r.url().endsWith("/add"))
    await submit(add, "add", {actor: "alice", title: "Milk"})
    expect((await (await changed).json()).node).toMatch(/^type:TodoTask\/transition:[0-9]+$/)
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


// The consoles on spec-service/4 (records/spec-0.3.md): a request of spec-plugin/4 carries no route
// table, so the writer writes no routes.json, and the console calls the paths of the default table
// that `spec build --v2` builds the service with. The proxy forwards what a route of the table the
// service serves matches, read from its route document GET /api/_routes, and the service's two fixed
// reads below /api/_ (spec docs/build.md §5.1, Reads).
const READS4 = ["/api/_routes", "/api/_trace"]

/** The service `binary` on spec-service/4 behind the harness proxy, which serves the console of `dir`. */
async function startService4(binary, dir, extra = {}) {
  const service = await startService(binary)
  const table = await (await fetch(`http://${service.addr}/api/_routes`)).json()
  const api = await startProxy(service, dir, {table, extra, reads: READS4})
  return {service, api}
}

/** `n` pages of their own browser contexts on `url`, each with the page clock installed. */
async function pagesOn(browser, url, contexts, n) {
  const pages = []
  for (let i = 0; i < n; i++) {
    const context = await browser.newContext()
    contexts.push(context)
    const page = await context.newPage()
    await page.clock.install()
    await page.goto(url)
    pages.push(page)
  }
  return pages
}

test("two actors against the real todo service on spec-service/4: the operations each instance admits, values of spec-model/2, the trace and the routes", async ({browser}) => {
  const {service, api: api4} = await startService4(env("UI_WEB_SERVICE4"), env("UI_WEB_CONSOLE4"), {
    "/trace.html": ["text/html; charset=utf-8", new URL("../golden/trace-page/trace.html", import.meta.url)],
  })
  const contexts = []
  try {
    const [a, b] = await pagesOn(browser, api4.url, contexts, 2)
    await expect(state(card(a, "milk"))).toHaveText("Absent")
    await expect(state(card(b, "milk"))).toHaveText("Absent")
    // The service lists what can move: at Absent add alone, unknown until its inputs are given.
    await admits(card(a, "milk"), ["add"])
    await expect(card(a, "milk").getByText("version = 0", {exact: true})).toBeVisible()
    await expect(card(a, "milk").getByText('members = ["alice", "bob"]', {exact: true})).toBeVisible()

    await submit(form4(card(a, "milk"), "add"), "add", {actor: "alice", title: "Milk"})
    await expect(state(card(a, "milk"))).toHaveText("Open")
    await expect(card(a, "milk").getByText("title = Milk", {exact: true})).toBeVisible()
    await admits(card(a, "milk"), ["rename", "complete", "delete"])

    await expect(state(card(b, "milk"))).toHaveText("Absent")
    await b.clock.runFor(2000)
    await expect(state(card(b, "milk"))).toHaveText("Open")
    await expect(card(b, "milk").getByText("title = Milk", {exact: true})).toBeVisible()

    const complete = form4(card(b, "milk"), "complete")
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
    const [trace] = await pagesOn(browser, api4.url + "trace.html", contexts, 1)
    await expect(trace.getByRole("list", {name: "Trace"}).getByRole("listitem")).toHaveText(
      ["Step 1: milk Moved", "Step 2: milk Refused", "Step 3: milk Moved"])
    expect(api4.log.filter(r => r.path === "/api/_trace").length).toBeGreaterThan(0)

    // The route document of the served build names the collection the console was built with, and
    // its routes are the default table's, whose paths the console calls.
    const routes = await (await fetch(api4.url + "api/_routes")).json()
    expect(routes.format).toBe("spec-routes/1")
    expect(routes.systems.TodoTask.collection).toBe("todotasks")
    expect(routes.routes.map(r => `${r.method} ${r.path}`)).toEqual([
      "GET /api/todotasks", "GET /api/todotasks/{id}", "POST /api/todotasks/{id}/{event}",
      "GET /api/todotasks/{id}/queries/{query}", "POST /api/todotasks/{id}/queries/{query}",
    ])

    // A command the instance does not list still answers: refused with no-outcome.
    const unlisted = await fetch(api4.url + "api/todotasks/milk/complete", {method: "POST",
      headers: {"content-type": "application/json"},
      body: JSON.stringify({facts: {}, args: {actor: {kind: "string", value: "bob"},
        expectedVersion: {kind: "int", value: 2, natural: true}}, out: {}})})
    expect(unlisted.status).toBe(200)
    expect(await unlisted.json()).toMatchObject({outcome: "refused", refusal: "no-outcome", from: "Done", to: "Done"})
  } finally {
    for (const context of contexts) await context.close()
    await api4.close()
    await service.stop()
  }
})

// The Go service keeps no answer by key, so a press that sent the request again would act twice. After
// a lost answer the page sends nothing before a read of the instances has arrived, which shows the
// step the service took (records/console-design.md D208).
test("after a lost answer of the real todo service a press sends no request before a read arrives", async ({browser}) => {
  const {service, api} = await startService4(env("UI_WEB_SERVICE4"), env("UI_WEB_CONSOLE4"))
  const contexts = []
  try {
    const [page] = await pagesOn(browser, api.url, contexts, 1)
    const milk = card(page, "milk")
    await expect(state(milk)).toHaveText("Absent")
    await page.route("**/api/todotasks/milk/add", async route => {
      await route.fetch()
      await route.abort("connectionreset")
    })
    let reads = 0
    await page.route("**/api/todotasks", route => {
      reads += 1
      return route.abort("connectionreset")
    })
    const add = form4(milk, "add")
    const posts = () => api.log.filter(r => r.method === "POST").map(r => r.path)
    for (const title of ["Milk", "Milk", "Oat milk"]) {
      const before = reads
      await submit(add, "add", {actor: "alice", title})
      await expect.poll(() => reads).toBeGreaterThan(before)
      await expect(add.getByRole("status")).toHaveText(/^It is not known whether the request took effect/)
    }
    expect(posts()).toEqual(["/api/todotasks/milk/add"])
    await expect(state(milk)).toHaveText("Absent")

    await page.unroute("**/api/todotasks")
    await page.clock.runFor(2000)
    await expect(state(milk)).toHaveText("Open")
    expect(posts()).toEqual(["/api/todotasks/milk/add"])
  } finally {
    for (const context of contexts) await context.close()
    await api.close()
    await service.stop()
  }
})

test("members a Choice gives reach the real console-kinds service on spec-service/4 with their closed set", async ({browser}) => {
  const {service, api} = await startService4(env("UI_WEB_SERVICE4_KINDS"), env("UI_WEB_CONSOLE4_KINDS"))
  const contexts = []
  try {
    const [page] = await pagesOn(browser, api.url, contexts, 1)
    const t1 = card(page, "t1")
    await expect(state(t1)).toHaveText("Absent")
    await admits(t1, ["open"])
    await submit(form4(t1, "open"), "open", {actor: "ann", title: "Fix the gate"})
    await expect(state(t1)).toHaveText("Open")
    await expect(t1.getByRole("form")).toHaveCount(7)
    await expect(t1.getByText("depends on your inputs", {exact: true})).toHaveCount(6)
    await expect(form4(t1, "open")).toHaveCount(0)

    const prioritize = form4(t1, "prioritize")
    await prioritize.getByLabel("High", {exact: true}).check()
    await submit(prioritize, "prioritize", {actor: "ann"})
    await expect(prioritize.getByRole("status")).toHaveText("Step 2: Open to Open")
    await expect(t1.getByText("priority = Priority.High", {exact: true})).toBeVisible()

    const entries = scope => scope.locator(":scope > ol > li")
    const add = scope => scope.locator(":scope > button").click()
    const plan = form4(t1, "plan")
    const levels = plan.getByRole("group", {name: "levels", exact: true})
    await add(levels)
    await entries(levels).nth(0).getByRole("radio", {name: "Low", exact: true}).check()
    await submit(plan, "plan", {actor: "ann"})
    await expect(plan.getByRole("status")).toHaveText("Step 3: Open to Open")

    const stock = form4(t1, "stock")
    const rates = stock.getByRole("group", {name: "rates", exact: true})
    await add(rates)
    await entries(rates).nth(0).getByRole("radio", {name: "High", exact: true}).check()
    await entries(rates).nth(0).getByLabel("rates value", {exact: true}).fill("1.25")
    await submit(stock, "stock", {actor: "ben"})
    await expect(stock.getByRole("status")).toHaveText("Step 4: Open to Open")

    const posts = api.log.filter(r => r.method === "POST").map(r => r.path)
    expect(posts).toEqual(["/api/tickets/t1/open", "/api/tickets/t1/prioritize", "/api/tickets/t1/plan", "/api/tickets/t1/stock"])
  } finally {
    for (const context of contexts) await context.close()
    await api.close()
    await service.stop()
  }
})

// The page over a program that Spec serves (D227): the service of writers/fixtures/jsx/gauges/program.spec
// and the page that `spec build` writes with that file among its sources. The proxy forwards the one
// read of the page; the readings are noted at the service itself.
test("a page draws lines and a table from the lets of a served program, and says what the program does not know", async ({browser}) => {
  const STATION = "/api/stations/meters%3A%3Astation"
  const service = await startService(env("UI_WEB_SERVICE4_GAUGES"))
  const dir = env("UI_WEB_GAUGES")
  const api = await startProxy(service, dir, {
    table: {routes: []},
    extra: {"/": ["text/html; charset=utf-8", join(dir, "gauges.html")]},
    reads: [STATION],
  })
  const contexts = []
  const note = async (gauge, at, value) => {
    const int = n => `{"kind": "int", "value": ${n}}`
    const body = `{"args": {"gauge": {"kind": "string", "value": "${gauge}"}, "at": ${int(at)}, "value": ${int(value)}}}`
    const answer = await fetch(`http://${service.addr}${STATION}/note`, {method: "POST", headers: {"content-type": "application/json"}, body})
    expect((await answer.json()).outcome).toBe("moved")
  }
  try {
    const [page] = await pagesOn(browser, api.url, contexts, 1)
    const poll = async (gauge, at, value) => {
      await note(gauge, at, value)
      await page.clock.runFor(2000)
    }
    const shares = page.locator("[id$=\".shares\"]")
    const empty = page.getByText("No gauge yet", {exact: true})
    const unknown = page.locator("main .ui-unknown")
    const figure = name => page.locator("[id$=\".gauge\"]").filter({has: page.getByText(name, {exact: true})})
    const row = name => shares.getByRole("row").filter({has: page.getByRole("cell", {name, exact: true})})
    const line = name => figure(name).locator("svg path")
    const entry = part => page.locator(`[id$=".entry.north${part}"]`)

    // Without a gauge the shares are an empty list, and the mean has no value. The map of the readings
    // is known and has no entry of north: its number is empty, and it has no line.
    await expect(empty).toBeVisible()
    await expect(unknown).toHaveText(["unknown"])
    await expect(entry(".value")).toHaveText("")
    await expect(entry(".label")).toHaveText("readings of north, one gauge of 0")
    await expect(entry(".line")).toBeHidden()
    await expect(page.getByRole("meter")).toHaveCount(0)

    // While no gauge reads above 0 the division of the shares stops: the program knows no list, which
    // is none without an entry.
    await poll("north", 1, 0)
    await expect(figure("north").getByText("0", {exact: true})).toBeVisible()
    await expect(empty).toBeHidden()
    await expect(shares.locator("tr.ui-unknown")).toHaveText("unknown")
    await expect(page.locator("[id$=\".bars\"] > .ui-unknown")).toHaveText("unknown")
    await expect(page.locator("[id$=\".ring\"] .ui-ring-sum")).toHaveText("unknown")
    await expect(page.getByRole("meter")).toHaveAttribute("value", "0")
    await page.screenshot({path: `${SHOTS}gauges-unknown.png`, fullPage: true})

    await poll("north", 2, 3)
    await poll("south", 1, 2)
    await poll("south", 2, 1)
    await expect(unknown).toHaveCount(0)
    await expect(row("north").getByRole("cell").nth(1)).toHaveText("75\u202f%")
    await expect(row("south").getByRole("cell").nth(1)).toHaveText("25\u202f%")
    await expect(line("north")).toHaveAttribute("d", /^M/)
    await expect(line("south")).toHaveAttribute("d", /^M/)
    await expect(entry(".value")).toHaveText("2")
    await expect(entry(".label")).toHaveText("readings of north, one gauge of 2")
    await expect(entry(".line").locator("path")).toHaveAttribute("d", /^M/)
    await expect(page.getByRole("meter")).toHaveAttribute("value", "2")
    await page.screenshot({path: `${SHOTS}gauges.png`, fullPage: true})

    // A number below 0 and one of more digits than a number of JavaScript holds.
    await poll("south", 3, -4)
    await poll("east", 3, "9007199254740993")
    await expect(figure("south").getByText("-4", {exact: true})).toBeVisible()
    await expect(figure("east").getByText("9007199254740993", {exact: true})).toBeVisible()

    // The page as one of a program that lacks the shares, the points of a gauge and the time of the
    // first reading: each is unknown, and the rest of the page stays.
    await page.route(`**${STATION}`, async route => {
      const answer = await route.fetch()
      const text = (await answer.text()).replace(/"shares":/, "\"parts\":").replace(/"begun":/, "\"start\":").replaceAll("\"field\":\"points\"", "\"field\":\"past\"")
      await route.fulfill({response: answer, body: text})
    })
    await page.clock.runFor(2000)
    await expect(shares.locator("tr.ui-unknown")).toHaveText("unknown")
    await expect(figure("east").locator(".ui-unknown")).toHaveText("unknown")
    await expect(line("east")).toBeHidden()
    await expect(page.locator("[id$=\".age\"]")).toHaveText("unknown")
    await expect(figure("east").getByText("9007199254740993", {exact: true})).toBeVisible()
    await expect(page.locator("main [role=alert]")).toHaveCount(0)
  } finally {
    for (const context of contexts) await context.close()
    await api.close()
    await service.stop()
  }
})

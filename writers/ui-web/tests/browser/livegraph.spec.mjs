// A graph known at run time alone in a browser (records/console-design.md D125), over the synthetic
// live graph pages of writers/fixtures/jsx/livegraph and the test server of server.mjs, which serves
// ui-layout's wasm module and its glue beside app.js as `task layout:wasm` writes them. A page's
// simulation, GET _/machine/Article/live, answers the graph with its marks, again every 200 ms: the
// page clock is installed, so a poll happens when the test runs the clock. The runtime clones the
// parts, measures the labels in Chromium's face, has the module place the graph, and marks it by id:
// every mark on live.html, the current node alone on current.html, whose call leaves the others
// out (D166).
import {readFileSync} from "node:fs"
import {expect, test} from "playwright/test"
import {ARTICLE} from "./article.mjs"
import {start} from "./server.mjs"

/** The Article with a node added: Retired, which Archived reaches by purge. */
const RETIRED = {
  nodes: [...ARTICLE.nodes, {id: "Retired", initial: false}],
  edges: [...ARTICLE.edges, {from: "Archived", to: "Retired", labels: ["purge"], transitions: [7]}],
}

const node = (page, id) => page.locator(`[data-node="${id}"]`)
const edge = (page, transitions) => page.locator(`[data-transitions="${transitions}"]`)

/**
 * The boxes the drawing shows, in its own units, as Chromium sets them: each label's, each node's
 * circle's, and each arrowhead's end point.
 */
const boxes = page => page.locator(".ui-graph svg").evaluate(svg => {
  const box = el => {
    const b = el.getBBox()
    return [b.x, b.y, b.x + b.width, b.y + b.height]
  }
  return {
    labels: [...svg.querySelectorAll("g.ui-edge > text")].map(box),
    circles: [...svg.querySelectorAll("circle")].map(box),
  }
})

const overlap = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]

test("the runtime places a live graph with ui-layout's wasm module, marks it, and draws a node added at run time", async ({browser}) => {
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft", enabled: [0]}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "live.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  await expect(graph.locator("[data-node]")).toHaveCount(5)
  await expect(graph.locator("[data-transitions]")).toHaveCount(6)
  await expect(graph.locator(".ui-graph-fault")).toBeHidden()
  await expect(node(page, "Draft")).toHaveAttribute("aria-label", "Draft, initial")
  await expect(edge(page, "2")).toHaveAttribute("aria-label", "Review to Review: comment")
  await expect(edge(page, "5 6")).toHaveAttribute("aria-label", "Published to Archived: archive, retire")
  await expect(edge(page, "5 6").locator("tspan")).toHaveText(["archive", "retire"])
  await expect(graph.locator("svg")).toHaveAttribute("viewBox", /^-?[0-9.]+ -?[0-9.]+ [0-9]+ [0-9]+$/)
  await expect(node(page, "Draft").locator("circle")).toHaveAttribute("r", /^[0-9]+$/)
  await expect(edge(page, "0").locator("path")).toHaveAttribute("marker-end", /^url\(#.+-m[57]\)$/)

  // Marks by id once it is drawn: Draft is current, only submit is enabled.
  await expect(node(page, "Draft")).toHaveClass("ui-node ui-initial ui-current")
  await expect(node(page, "Draft")).toHaveAttribute("aria-current", "step")
  await expect(edge(page, "0")).toHaveClass("ui-edge ui-enabled")
  for (const t of ["1", "2", "3", "4", "5 6"]) await expect(edge(page, t)).toHaveAttribute("aria-disabled", "true")

  // The labels, measured as Chromium sets them, keep clear of each other and of the circles.
  let b = await boxes(page)
  for (const [i, l] of b.labels.entries()) {
    for (const [j, m] of b.labels.entries()) expect(i === j || !overlap(l, m), `labels ${i} and ${j}`).toBe(true)
    for (const [j, c] of b.circles.entries()) expect(overlap(l, c), `label ${i} and circle ${j}`).toBe(false)
  }

  // A step marks without moving anything.
  const before = await graph.locator("svg").innerHTML()
  api.machine.live.Article = {graph: ARTICLE, state: "Review", enabled: [1, 2, 3], taken: 0}
  await page.clock.runFor(200)
  await expect(node(page, "Review")).toHaveClass("ui-node ui-current")
  await expect(edge(page, "0")).toHaveClass("ui-edge ui-taken")
  const after = await graph.locator("svg").innerHTML()
  const geometry = html => html.replace(/ (class|aria-current|aria-disabled)="[^"]*"/g, "")
  expect(geometry(after)).toEqual(geometry(before))

  // A node added at run time: the graph is placed again and drawn with it, then marked.
  api.machine.live.Article = {graph: RETIRED, state: "Archived", enabled: [7], taken: 5}
  await page.clock.runFor(200)
  await expect(graph.locator("[data-node]")).toHaveCount(6)
  await expect(graph.locator("[data-transitions]")).toHaveCount(7)
  await expect(node(page, "Retired")).toHaveAttribute("aria-label", "Retired")
  await expect(node(page, "Retired").locator("circle")).toHaveAttribute("cx", /^-?[0-9.]+$/)
  await expect(edge(page, "7")).toHaveAttribute("aria-label", "Archived to Retired: purge")
  await expect(node(page, "Archived")).toHaveClass("ui-node ui-current")
  await expect(edge(page, "7")).toHaveClass("ui-edge ui-enabled")
  await expect(edge(page, "5 6")).toHaveClass("ui-edge ui-taken")
  await expect(page.locator(".ui-current")).toHaveCount(1)
  b = await boxes(page)
  expect(b.circles.length).toBe(6)
  for (const [i, l] of b.labels.entries()) {
    for (const [j, m] of b.labels.entries()) expect(i === j || !overlap(l, m), `labels ${i} and ${j}`).toBe(true)
    for (const [j, c] of b.circles.entries()) expect(overlap(l, c), `label ${i} and circle ${j}`).toBe(false)
  }

  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("a live graph whose call leaves the enabled and the taken marks out marks its current node alone", async ({browser}) => {
  // Current.jsx gives MachineGraph its graph and its current state alone (records/console-design.md
  // D166): a mark left out is no mark, so the answer's enabled transitions and step mark no edge.
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft", enabled: [0], taken: 3}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "current.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  const edgeMarks = graph.locator(".ui-enabled, .ui-taken, [data-transitions][aria-disabled], [data-transitions][aria-current]")
  await expect(graph.locator("[data-node]")).toHaveCount(5)
  await expect(graph.locator("[data-transitions]")).toHaveCount(6)
  await expect(graph.locator(".ui-graph-fault")).toBeHidden()
  await expect(node(page, "Draft")).toHaveClass("ui-node ui-initial ui-current")
  await expect(node(page, "Draft")).toHaveAttribute("aria-current", "step")
  await expect(graph.locator(".ui-current")).toHaveCount(1)
  await expect(edgeMarks).toHaveCount(0)
  for (const t of ["0", "1", "2", "3", "4", "5 6"]) await expect(edge(page, t)).toHaveClass("ui-edge")

  // A step moves the current node's mark and still marks no edge.
  api.machine.live.Article = {graph: ARTICLE, state: "Review", enabled: [1, 2, 3], taken: 0}
  await page.clock.runFor(200)
  await expect(node(page, "Review")).toHaveClass("ui-node ui-current")
  await expect(node(page, "Review")).toHaveAttribute("aria-current", "step")
  await expect(node(page, "Draft")).toHaveClass("ui-node ui-initial")
  await expect(graph.locator("[aria-current]")).toHaveCount(1)
  await expect(edgeMarks).toHaveCount(0)

  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("the runtime's positions are the writer's for the same graph and metric", async ({browser}) => {
  const api = await start()
  const golden = JSON.parse(readFileSync(new URL("../golden/machine-page/article.positions.json", import.meta.url), "utf8"))
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.goto(api.url + "machines.html")
  const positions = await page.evaluate(async graph => {
    const app = await import("/app.js")
    const glue = await app.layoutModule()
    // The writer's build-time estimate (src/diagram.rs): 7.2 units a character, rounded up, 14 a line.
    const estimate = lines => {
      const width = Math.max(0, ...lines.map(l => Math.floor(([...l].length * 72 + 9) / 10)))
      return width === 0 ? {width: 0, height: 0} : {width, height: lines.length * 14}
    }
    return app.graphPositions(glue.graph_place(app.graphRequest(app.stateGraph(graph), estimate)))
  }, ARTICLE)
  expect(positions).toEqual(golden)
  await context.close()
  await api.close()
})

test("a layout module that does not load fails by name in the graph's place", async ({browser}) => {
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft", enabled: [0]}
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.route("**/graph.wasm", route => route.fulfill({status: 404, body: ""}))
  await page.goto(api.url + "live.html")
  const fault = page.getByRole("alert")
  await expect(fault).toHaveText("The diagram cannot be drawn: the layout module graph.wasm does not load: GET graph.wasm: HTTP 404")
  await expect(page.locator("[data-node]")).toHaveCount(0)
  await context.close()
  await api.close()
})

test("the layout module's load and first layout in Chromium are measured", async ({browser}) => {
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft", enabled: [0]}
  const context = await browser.newContext()
  const page = await context.newPage()
  // A page that never loads the module: its load and calls are timed alone.
  await page.goto(api.url + "machines.html")
  const t = await page.evaluate(async graph => {
    const app = await import("/app.js")
    const t0 = performance.now()
    const glue = await import("/graph.mjs")
    await glue.init(await fetch("/graph.wasm"))
    const t1 = performance.now()
    const request = app.graphRequest(app.stateGraph(graph), lines => ({width: lines.length ? 60 : 0, height: lines.length * 14}))
    glue.graph_place(request)
    const t2 = performance.now()
    for (let i = 0; i < 20; i++) glue.graph_place(request)
    const t3 = performance.now()
    return {load: t1 - t0, first: t2 - t1, next: (t3 - t2) / 20}
  }, ARTICLE)
  // The live page from its navigation to the first node drawn: the runtime, the first answer, the
  // module's load, the measurement and the layout.
  await page.goto(api.url + "live.html")
  await expect(page.locator("[data-node]")).toHaveCount(5)
  const drawn = await page.evaluate(() => performance.now())
  console.log(`layout module in Chromium: load ${t.load.toFixed(1)} ms, first layout ${t.first.toFixed(1)} ms, ` +
    `next layout ${t.next.toFixed(2)} ms; live page drawn ${drawn.toFixed(0)} ms after navigation`)
  for (const v of [t.load, t.first, t.next, drawn]) expect(Number.isFinite(v)).toBe(true)
  await context.close()
  await api.close()
})

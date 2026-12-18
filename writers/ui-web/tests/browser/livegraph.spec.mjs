// A graph known at run time alone in a browser (records/console-design.md D125), over the synthetic
// live graph pages of writers/fixtures/jsx/livegraph and the test server of server.mjs, which serves
// ui-layout's wasm module and its glue beside app.js as `task layout:wasm` writes them. A page's
// simulation, GET _/machine/Article/live, answers the graph with its marks, again every 200 ms: the
// page clock is installed, so a poll happens when the test runs the clock. The runtime clones the
// parts, measures the labels in Chromium's face, has the module place the graph, and marks it by id:
// every mark on live.html, the current node alone on current.html, whose call leaves the others
// out (D166). On hidden.html the graph's answer arrives while it is hidden, in the second panel of
// segmented tabs and in a closed disclosure, and it is drawn when it is rendered (D167).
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
const boxesIn = svg => svg.evaluate(svg => {
  const box = el => {
    const b = el.getBBox()
    return [b.x, b.y, b.x + b.width, b.y + b.height]
  }
  return {
    labels: [...svg.querySelectorAll("g.ui-edge > text")].map(box),
    circles: [...svg.querySelectorAll("circle")].map(box),
  }
})
const boxes = page => boxesIn(page.locator(".ui-graph svg"))

const overlap = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]

/** The labels of the drawing in `svg` are as wide as Chromium sets them and clear of each other and of the circles. */
async function expectMeasured(svg) {
  const b = await boxesIn(svg)
  expect(b.labels.length).toBeGreaterThan(0)
  for (const [i, l] of b.labels.entries()) {
    expect(l[2] - l[0], `the width of label ${i}`).toBeGreaterThan(0)
    for (const [j, m] of b.labels.entries()) expect(i === j || !overlap(l, m), `labels ${i} and ${j}`).toBe(true)
    for (const [j, c] of b.circles.entries()) expect(overlap(l, c), `label ${i} and circle ${j}`).toBe(false)
  }
}

/**
 * Hidden.html once its first answer is in and the layout module is loaded: the first tab shows the
 * state, the graph in the second tab's panel and the one in the closed disclosure got their value
 * while hidden (D167). The module's promise is the one each graph waits on, so its callbacks have
 * run when it is awaited here.
 */
async function hiddenPage(browser, api) {
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "hidden.html")
  await expect(page.locator(".kit-paragraph")).toHaveText("The article is in Draft.")
  await page.evaluate(async () => {
    const app = await import("/app.js")
    await app.layoutModule()
  })
  return {context, page, errors}
}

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

/**
 * A todo's machine as entaxis-studio's graph gives it: Active holds seven transitions to itself,
 * which the graph joins in one self-loop of seven labels, beside a loop of two at Absent
 * (records/console-design.md D169).
 */
const TODO = {
  nodes: [
    {id: "Absent", initial: true},
    {id: "Active", initial: false},
    {id: "Done", initial: false},
    {id: "Deleted", initial: false},
  ],
  edges: [
    {from: "Absent", to: "Active", labels: ["create"], transitions: [0]},
    {from: "Absent", to: "Absent", labels: ["create refused NotMember", "create refused EmptyTitle"], transitions: [1, 2]},
    {
      from: "Active",
      to: "Active",
      labels: ["edit", "edit refused NotMember", "edit refused EmptyTitle", "complete refused NotMember", "tag", "untag", "delete refused NotMember"],
      transitions: [3, 4, 5, 6, 7, 8, 9],
    },
    {from: "Active", to: "Done", labels: ["complete"], transitions: [10]},
    {from: "Active", to: "Deleted", labels: ["delete"], transitions: [11]},
  ],
}

/**
 * The drawing in `svg` as Chromium sets it: each edge's label box and each of its lines' boxes, and
 * the points of each self-loop's path, every unit of its length, with the half width of its stroke.
 */
const loopsIn = svg => svg.evaluate(svg => {
  const box = el => {
    const b = el.getBBox()
    return [b.x, b.y, b.x + b.width, b.y + b.height]
  }
  const edges = [...svg.querySelectorAll("g.ui-edge")]
  const ends = g => g.getAttribute("aria-label").split(":")[0].split(" to ")
  return {
    labels: edges.filter(g => g.querySelector("text")).map(g => ({
      edge: g.getAttribute("data-transitions"),
      box: box(g.querySelector("text")),
      lines: [...g.querySelectorAll("tspan")].map(box),
    })),
    loops: edges.filter(g => {
      const [from, to] = ends(g)
      return from === to
    }).map(g => {
      const path = g.querySelector("path")
      const length = path.getTotalLength()
      const points = []
      for (let s = 0; s <= length; s += 1) {
        const p = path.getPointAtLength(s)
        points.push([p.x, p.y])
      }
      return {edge: g.getAttribute("data-transitions"), half: Number(getComputedStyle(path).strokeWidth.replace("px", "")) / 2, points}
    }),
  }
})

test("undecided and failing guards mark a live graph, and a loop of seven labels keeps them off every loop", async ({browser}) => {
  // records/console-design.md D168, D169: the live graph takes its states from the answer, names
  // its edges by them and lists the marks in use in its legend; the self-loop of seven labels has
  // its label box, measured in Chromium's face, clear of every other label and of every loop's path.
  const api = await start()
  api.machine.live.Article = {graph: TODO, state: "Active", enabled: [10], maybe: [0, 3, 4, 5, 6, 7, 8, 9], failing: [11]}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "live.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  const svg = graph.locator("svg")
  await expect(graph.locator("[data-node]")).toHaveCount(4)
  await expect(graph.locator(".ui-graph-fault")).toBeHidden()
  const loop = edge(page, "3 4 5 6 7 8 9")
  await expect(loop).toHaveClass("ui-edge ui-maybe")
  await expect(loop).toHaveAttribute(
    "aria-label",
    "Active to Active: edit, edit refused NotMember, edit refused EmptyTitle, complete refused NotMember, tag, untag, delete refused NotMember, may be enabled",
  )
  await expect(loop).not.toHaveAttribute("aria-disabled")
  await expect(loop.locator("tspan")).toHaveCount(7)
  await expect(edge(page, "11")).toHaveClass("ui-edge ui-failing")
  await expect(edge(page, "11")).toHaveAttribute("aria-label", "Active to Deleted: delete, guard failed")
  await expect(edge(page, "11")).toHaveAttribute("aria-disabled", "true")
  await expect(edge(page, "10")).toHaveClass("ui-edge ui-enabled")
  await expect(edge(page, "1 2")).toHaveClass("ui-edge")
  await expect(edge(page, "1 2")).toHaveAttribute("aria-disabled", "true")
  await expect(page.locator('[role="graphics-symbol"][aria-label="Active to Deleted: delete, guard failed"]')).toHaveCount(1)
  await expect(graph.locator(".ui-graph-legend li:visible")).toHaveText(["current state", "enabled", "may be enabled", "guard failed"])

  // The label boxes as Chromium sets them: no two overlap, no two lines of one label overlap, and
  // none lies on a self-loop's path.
  const d = await loopsIn(svg)
  expect(d.loops.map(l => l.edge).sort()).toEqual(["1 2", "3 4 5 6 7 8 9"])
  const overlap = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3]
  for (const [i, l] of d.labels.entries()) {
    expect(l.box[2] - l.box[0], `the width of the label of ${l.edge}`).toBeGreaterThan(0)
    for (const [j, m] of d.labels.entries()) expect(i === j || !overlap(l.box, m.box), `labels ${l.edge} and ${m.edge}`).toBe(true)
    // A label's lines stand one line, 14 units, apart: each line's glyph box starts a line below
    // the one before (a box of the face's ascent and descent may reach a little past its line).
    for (const [a, x] of l.lines.entries()) {
      if (a > 0) expect(x[1] - l.lines[a - 1][1], `line ${a} of ${l.edge} below line ${a - 1}`).toBeGreaterThanOrEqual(13.5)
    }
    for (const loopPath of d.loops) {
      const on = loopPath.points.filter(([x, y]) => overlap(l.box, [x - loopPath.half, y - loopPath.half, x + loopPath.half, y + loopPath.half]))
      expect(on, `the label of ${l.edge} on the loop ${loopPath.edge}`).toEqual([])
    }
  }
  const seven = d.labels.find(l => l.edge === "3 4 5 6 7 8 9")
  expect(seven.lines.length).toBe(7)

  // Undecided guards decided: the loop's edit is enabled now, the others undecided no more.
  api.machine.live.Article = {graph: TODO, state: "Active", enabled: [3, 10], failing: [11]}
  await page.clock.runFor(200)
  await expect(loop).toHaveClass("ui-edge ui-enabled")
  await expect(loop).toHaveAttribute("aria-label", /^Active to Active: edit, .*, delete refused NotMember$/)
  await expect(graph.locator(".ui-graph-legend li:visible")).toHaveText(["current state", "enabled", "guard failed"])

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

test("a live graph whose answer arrives in a tab's hidden panel is drawn when its tab is chosen, a change while hidden too", async ({browser}) => {
  // Studio's case (D167): the panel of a tab not chosen is display:none, where no label measures,
  // so the graph waits, neither placed nor refused, and is drawn as the panel is shown, with no
  // poll since: the page clock does not run.
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft"}
  const {context, page, errors} = await hiddenPage(browser, api)
  const graph = page.locator('[aria-label="Article in a tab"]')
  const svg = graph.locator("svg")
  const fault = graph.locator(".ui-graph-fault")
  await expect(graph).toBeHidden()
  await expect(svg.locator("[data-node]")).toHaveCount(0)
  await expect(svg).not.toHaveAttribute("viewBox")
  await expect(fault).toHaveAttribute("hidden", "")
  await expect(fault).toHaveText("")

  await page.locator("label", {hasText: "Machine"}).click()
  await expect(page.getByRole("group", {name: "Article in a tab", exact: true})).toBeVisible()
  await expect(svg.locator("[data-node]")).toHaveCount(5)
  await expect(svg.locator("[data-transitions]")).toHaveCount(6)
  await expect(fault).toBeHidden()
  await expect(svg).toHaveAttribute("viewBox", /^-?[0-9.]+ -?[0-9.]+ [0-9]+ [0-9]+$/)
  await expect(svg.locator('[data-node="Draft"]')).toHaveClass("ui-node ui-initial ui-current")
  await expectMeasured(svg)

  // Hidden again, a node added: the drawing stays as it was while the new graph waits, and the
  // new graph is drawn and marked when the tab is chosen again.
  await page.locator("label", {hasText: "State"}).click()
  await expect(graph).toBeHidden()
  api.machine.live.Article = {graph: RETIRED, state: "Archived"}
  await page.clock.runFor(200)
  await expect(page.locator(".kit-paragraph")).toHaveText("The article is in Archived.")
  await page.evaluate(async () => {
    await (await import("/app.js")).layoutModule()
  })
  await expect(svg.locator("[data-node]")).toHaveCount(5)
  await expect(fault).toHaveText("")
  await page.locator("label", {hasText: "Machine"}).click()
  await expect(svg.locator("[data-node]")).toHaveCount(6)
  await expect(svg.locator("[data-transitions]")).toHaveCount(7)
  await expect(svg.locator('[data-node="Archived"]')).toHaveClass("ui-node ui-current")
  await expect(fault).toBeHidden()
  await expectMeasured(svg)

  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("a live graph whose answer arrives in a closed disclosure is drawn once it is opened, placed as in a tab", async ({browser}) => {
  // Chromium measures the content of a closed disclosure, which has a layout box, so the graph may
  // be drawn before it is opened; either way it shows no layout message and is drawn once opened.
  const api = await start()
  api.machine.live.Article = {graph: ARTICLE, state: "Draft"}
  const {context, page, errors} = await hiddenPage(browser, api)
  const graph = page.locator('[aria-label="Article in a disclosure"]')
  const svg = graph.locator("svg")
  const fault = graph.locator(".ui-graph-fault")
  await expect(page.locator("details")).not.toHaveAttribute("open")
  await expect(fault).toHaveAttribute("hidden", "")
  await expect(fault).toHaveText("")

  await page.locator("summary", {hasText: "Machine"}).click()
  await expect(page.getByRole("group", {name: "Article in a disclosure", exact: true})).toBeVisible()
  await expect(svg.locator("[data-node]")).toHaveCount(5)
  await expect(svg.locator("[data-transitions]")).toHaveCount(6)
  await expect(fault).toBeHidden()
  await expect(svg.locator('[data-node="Draft"]')).toHaveClass("ui-node ui-initial ui-current")
  await expectMeasured(svg)

  // The same graph in the tab, drawn when its tab is chosen, takes the same place.
  await page.locator("label", {hasText: "Machine"}).click()
  const tab = page.locator('[aria-label="Article in a tab"] svg')
  await expect(tab.locator("[data-node]")).toHaveCount(5)
  expect(await tab.getAttribute("viewBox")).toEqual(await svg.getAttribute("viewBox"))

  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("an empty label is no label, zero by zero, and its graph is drawn", async ({browser}) => {
  // ui-layout takes zero by zero for no label and refuses a box of no width and a line's height;
  // the browser sets an empty label no wider than nothing (D167).
  const api = await start()
  api.machine.live.Article = {
    graph: {
      nodes: [...ARTICLE.nodes, {id: "Retired", initial: false}],
      edges: [...ARTICLE.edges, {from: "Archived", to: "Retired", labels: [""], transitions: [7]}],
    },
    state: "Archived",
    enabled: [7],
  }
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "live.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  await expect(graph.locator("[data-node]")).toHaveCount(6)
  await expect(graph.locator("[data-transitions]")).toHaveCount(7)
  await expect(graph.locator(".ui-graph-fault")).toBeHidden()
  await expect(edge(page, "7")).toHaveAttribute("aria-label", "Archived to Retired: ")
  await expect(edge(page, "7").locator("tspan")).toHaveText([""])
  await expect(edge(page, "7").locator("path")).toHaveAttribute("d", /^M -?[0-9.]+ -?[0-9.]+ Q /)
  await expect(edge(page, "7")).toHaveClass("ui-edge ui-enabled")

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

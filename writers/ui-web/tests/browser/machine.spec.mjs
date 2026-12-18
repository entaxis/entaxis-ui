// The graph of a state machine in a browser (records/console-design.md D121 to D123), over the
// synthetic machine page of writers/fixtures/jsx/machine and the test server of server.mjs. The
// writer drew the Article's graph when it built the page, placed by ui-layout; its marks follow the
// simulation the page reads from GET _/machine/Article, again every 200 ms: the page clock is
// installed, so a poll happens when the test runs the clock. The runtime marks by id and moves
// nothing.
import {expect, test} from "playwright/test"
import {start} from "./server.mjs"

const node = (page, id) => page.locator(`[data-node="${id}"]`)
const edge = (page, transitions) => page.locator(`[data-transitions="${transitions}"]`)

/** The geometry of the drawing: every circle's centre and radius and every arc's path. */
const geometry = page => page.locator("svg").evaluate(svg => ({
  circles: [...svg.querySelectorAll("circle")].map(c => [c.getAttribute("cx"), c.getAttribute("cy"), c.getAttribute("r")]),
  arcs: [...svg.querySelectorAll("[data-transitions] > path")].map(p => p.getAttribute("d")),
  box: svg.getAttribute("viewBox"),
}))

test("the marks of a machine's graph follow the simulation by id, and nothing moves", async ({browser}) => {
  const api = await start()
  api.machine.sims.Article = {state: "Draft", enabled: [0]}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "machines.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  await expect(graph).toBeVisible()
  await expect(graph.locator("[data-node]")).toHaveCount(5)
  await expect(graph.locator("[data-transitions]")).toHaveCount(6)
  await expect(node(page, "Draft")).toHaveAttribute("aria-label", "Draft, initial")
  await expect(edge(page, "2")).toHaveAttribute("aria-label", "Review to Review: comment")

  // The first answer: Draft is current, only submit is enabled, no step is taken yet.
  await expect(node(page, "Draft")).toHaveClass("ui-node ui-initial ui-current")
  await expect(node(page, "Draft")).toHaveAttribute("aria-current", "step")
  await expect(edge(page, "0")).toHaveClass("ui-edge ui-enabled")
  await expect(edge(page, "0")).not.toHaveAttribute("aria-disabled")
  for (const t of ["1", "2", "3", "4", "5 6"]) await expect(edge(page, t)).toHaveAttribute("aria-disabled", "true")
  await expect(page.locator(".ui-taken")).toHaveCount(0)
  const before = await geometry(page)

  // A step: submit is taken to Review, where revise, comment and approve are enabled.
  api.machine.sims.Article = {state: "Review", enabled: [1, 2, 3], taken: 0}
  await page.clock.runFor(200)
  await expect(node(page, "Review")).toHaveClass("ui-node ui-current")
  await expect(node(page, "Review")).toHaveAttribute("aria-current", "step")
  await expect(node(page, "Draft")).toHaveClass("ui-node ui-initial")
  await expect(node(page, "Draft")).not.toHaveAttribute("aria-current")
  await expect(edge(page, "0")).toHaveClass("ui-edge ui-taken")
  await expect(edge(page, "0")).toHaveAttribute("aria-current", "true")
  await expect(edge(page, "0")).toHaveAttribute("aria-disabled", "true")
  for (const t of ["1", "2", "3"]) {
    await expect(edge(page, t)).toHaveClass("ui-edge ui-enabled")
    await expect(edge(page, t)).not.toHaveAttribute("aria-disabled")
  }
  for (const t of ["4", "5 6"]) await expect(edge(page, t)).toHaveAttribute("aria-disabled", "true")

  // The self-loop is taken: the edge of transition 2 is marked, its state stays current.
  api.machine.sims.Article = {state: "Review", enabled: [1, 2, 3], taken: 2}
  await page.clock.runFor(200)
  await expect(edge(page, "2")).toHaveClass("ui-edge ui-enabled ui-taken")
  await expect(edge(page, "0")).toHaveClass("ui-edge")
  await expect(edge(page, "0")).not.toHaveAttribute("aria-current")

  // The two transitions of one edge: either one enabled enables it.
  api.machine.sims.Article = {state: "Published", enabled: [6], taken: 4}
  await page.clock.runFor(200)
  await expect(node(page, "Published")).toHaveAttribute("aria-current", "step")
  await expect(edge(page, "5 6")).toHaveClass("ui-edge ui-enabled")
  await expect(edge(page, "4")).toHaveClass("ui-edge ui-taken")

  expect(await geometry(page)).toEqual(before)
  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("undecided and failing guards mark a graph drawn when the page is built, name its edges and fill its legend", async ({browser}) => {
  // records/console-design.md D168: an edge takes one state, failing before enabled before maybe;
  // its name says an undecided or a failed guard; an undecided edge may be enabled, so it is not
  // disabled; the legend lists the marks a node or an edge carries, and an index in two of the
  // state marks is refused by name.
  const api = await start()
  api.machine.sims.Article = {state: "Review", enabled: [1], maybe: [2, 3], failing: [4]}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.clock.install()
  await page.goto(api.url + "machines.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  const legend = graph.locator(".ui-graph-legend")
  await expect(edge(page, "2")).toHaveClass("ui-edge ui-maybe")
  await expect(edge(page, "2")).toHaveAttribute("aria-label", "Review to Review: comment, may be enabled")
  await expect(edge(page, "2")).not.toHaveAttribute("aria-disabled")
  await expect(edge(page, "3")).toHaveClass("ui-edge ui-maybe")
  await expect(edge(page, "4")).toHaveClass("ui-edge ui-failing")
  await expect(edge(page, "4")).toHaveAttribute("aria-label", "Approved to Published: publish, guard failed")
  await expect(edge(page, "4")).toHaveAttribute("aria-disabled", "true")
  await expect(edge(page, "1")).toHaveClass("ui-edge ui-enabled")
  await expect(edge(page, "1")).toHaveAttribute("aria-label", "Review to Draft: revise")
  await expect(page.locator('[role="graphics-symbol"][aria-label="Review to Review: comment, may be enabled"]')).toHaveCount(1)
  await expect(legend).toBeVisible()
  await expect(legend.locator("li:visible")).toHaveText(["current state", "enabled", "may be enabled", "guard failed"])

  // One edge of two transitions: the failing one wins over the enabled one.
  api.machine.sims.Article = {state: "Published", enabled: [5], failing: [6], taken: 4}
  await page.clock.runFor(200)
  await expect(edge(page, "5 6")).toHaveClass("ui-edge ui-failing")
  await expect(edge(page, "5 6")).toHaveAttribute("aria-label", "Published to Archived: archive, retire, guard failed")
  await expect(edge(page, "5 6")).not.toHaveAttribute("aria-disabled")
  await expect(edge(page, "2")).toHaveClass("ui-edge")
  await expect(edge(page, "2")).toHaveAttribute("aria-label", "Review to Review: comment")
  await expect(edge(page, "2")).toHaveAttribute("aria-disabled", "true")
  await expect(legend.locator("li:visible")).toHaveText(["current state", "last step", "guard failed"])

  // No mark carried: the legend is hidden.
  api.machine.sims.Article = {state: "Gone"}
  await page.clock.runFor(200)
  await expect(legend).toBeHidden()

  // An index in two of the state marks is refused by name, and the page says so.
  api.machine.sims.Article = {state: "Review", enabled: [2], maybe: [2]}
  await page.clock.runFor(200)
  await expect(page.locator(".kit-notice, [role=status]").filter({hasText: "Could not simulate Article"})).toContainText(
    "the transition 2 is in both the marks enabled and maybe of a graph: an index lies in at most one of enabled, maybe and failing",
  )

  expect(errors).toEqual([])
  await context.close()
  await api.close()
})

test("without its runtime the graph stays in the template of its Query, which the runtime places", async ({browser}) => {
  const api = await start()
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(api.url + "machines.html")
  // The graph is the content of the Query's template, which the runtime places.
  await expect(page.locator("template").first()).toBeAttached()
  await expect(page.getByRole("group", {name: "Article", exact: true})).toHaveCount(0)
  await context.close()
  await api.close()
})

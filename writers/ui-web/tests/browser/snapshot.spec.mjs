// A snapshot (records/console-design.md §4.5, D171): the console of spec's example todo-docker over
// the recorded answers of writers/fixtures/snapshot, written as a single file with the option
// snapshot, which tests/golden/snapshot/index.html holds byte for byte and `task writers:service`
// holds a real spec build to. Opened from a file:// URL with no server, in a context that routes
// every request and lets none out, it shows the recorded list of tasks and each task's card; a fire
// shows its recorded answer, a moved step, a refusal or a failure of the service, and a fire the
// recording does not answer shows the IR's message `unrecorded` with its method and path. No
// request leaves the page: the browser asks for the page's own file and nothing else.
import {expect, test} from "playwright/test"

const GOLDEN = new URL("../golden/snapshot/index.html", import.meta.url)

/** The card of the instance `id` in the grid of instances. */
const card = (page, id) => page.getByRole("listitem").filter({has: page.getByRole("heading", {name: id, exact: true})})
/** The value a card shows for a field: the group of its description list that names the field and holds the value. */
const value = (scope, field, shown) => scope.locator("dl > div")
  .filter({has: scope.page().locator("dt").getByText(field, {exact: true})})
  .filter({has: scope.page().locator("dd").getByText(shown, {exact: true})})
const state = scope => scope.locator('[id$=".head.state"]')

/** The form of an event in a card, its disclosure opened first by a click on its summary. */
async function form(scope, event) {
  await scope.locator("summary", {hasText: new RegExp(`^${event}$`)}).click()
  return scope.getByRole("form", {name: event, exact: true})
}

async function submit(f, event, values) {
  for (const [label, entry] of Object.entries(values)) await f.getByLabel(label, {exact: true}).fill(entry)
  await f.getByRole("button", {name: event, exact: true}).click()
}

test("from a file:// URL the snapshot shows the recorded tasks, fires from the recording and sends nothing", async ({browser}) => {
  expect(GOLDEN.protocol).toBe("file:")
  const context = await browser.newContext()
  // Every request is routed: one to the network is recorded and aborted; the page's own file loads.
  const routed = []
  await context.route("**/*", route => {
    const url = route.request().url()
    if (url === GOLDEN.href) return route.continue()
    routed.push(url)
    return route.abort()
  })
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const requests = []
  page.on("request", r => requests.push(r.url()))
  await page.goto(GOLDEN.href)
  await expect(page).toHaveTitle("Service console")

  // The list: the recorded instances, each a card with its state and its values.
  const live = JSON.parse(await page.locator("#ui-live").textContent())
  expect(live.snapshot.map(a => `${a.method} ${a.path}`)).toContain("GET api/todotasks")
  await expect(page.locator('[id$=".instances-head.read"]')).toHaveText("Ready")
  await expect(page.getByRole("list", {name: "api/todotasks"}).getByRole("listitem")).toHaveCount(2)
  const milk = card(page, "milk")
  const eggs = card(page, "eggs")
  await expect(state(milk)).toHaveText("Open")
  await expect(value(milk, "title", "Buy oat milk")).toBeVisible()
  await expect(value(milk, "version", "1")).toBeVisible()
  await expect(value(milk, "done", "false")).toBeVisible()
  await expect(state(eggs)).toHaveText("Done")
  await expect(value(eggs, "title", "Six eggs")).toBeVisible()

  // A fire takes its recorded answer whatever its body; the read after it answers as recorded.
  const complete = await form(milk, "complete")
  await submit(complete, "complete", {actor: "alice", expectedVersion: "1"})
  await expect(complete.getByRole("status")).toHaveText("Step 5: Open to Done")
  await expect(state(milk)).toHaveText("Open")
  const reopen = await form(eggs, "reopen")
  await submit(reopen, "reopen", {actor: "bob", expectedVersion: "1"})
  await expect(reopen.getByRole("status")).toHaveText("Step 6: refusal Stale")
  // A recorded failure of the service shows as the service's would.
  const remove = await form(milk, "delete")
  await submit(remove, "delete", {actor: "alice", expectedVersion: "1"})
  await expect(remove.getByRole("status")).toHaveText("Request failed: HTTP 503: unavailable: the service is restarting")
  // A fire the recording does not answer shows the IR's message by its method and path.
  const rename = await form(milk, "rename")
  await submit(rename, "rename", {actor: "alice", expectedVersion: "1", title: "Oat milk"})
  await expect(rename.getByRole("status")).toHaveText("Request failed: not recorded: POST api/todotasks/milk/rename")
  await expect(state(milk)).toHaveText("Open")

  // Nothing left the page: no request was routed out, and the browser asked for the page alone.
  expect(errors).toEqual([])
  expect(routed).toEqual([])
  expect(requests).toEqual([GOLDEN.href])
  await context.close()
})

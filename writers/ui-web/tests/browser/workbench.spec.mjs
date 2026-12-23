// A workbench as entaxis-studio shows one (records/console-design.md D140): the synthetic page of
// writers/fixtures/jsx/workbench, served by the test's own server (server.mjs) with the page clock
// installed. Its chips count the model's diagnostics and its table's caption the scenarios, each the
// runtime's count of the live list or map, which follows the data on the next poll; each chip's tone
// follows the comparison of its count with a natural through its mapping (D141). The number of the
// service's types and its tone were known when the page was built and show without JavaScript. Its rows
// of actions show a closed disclosure while it is available, known when the page was built or from the
// data (D173). The page is written as a screenshot at 1400 px in the dark mode to
// build/writers/ui-web/screenshots/.
import {expect, test as base} from "playwright/test"
import {fileURLToPath} from "node:url"
import {start} from "./server.mjs"
import {ARTICLE} from "./article.mjs"

const SHOTS = fileURLToPath(new URL("../../../../build/writers/ui-web/screenshots/", import.meta.url))

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
  },
})

test.describe.configure({mode: "parallel"})

/** The model's diagnostics and scenarios as a studio service answers them. */
function seed(api) {
  api.workbench.diagnostics = {
    errors: [],
    warnings: ["unused field `note`", "state `Paused` is unreachable"],
    obligations: {identity: "ticket.spec", contrastHolds: "theme.spec", toneName: "appearance.spec"},
    decided: {kind: "member", name: "0.8"},
  }
  api.workbench.scenarios = [
    {name: "open-and-close", status: "passed", steps: 4, took: {kind: "duration", ms: 1200}},
    {name: "reopen", status: "failed", steps: 6, took: {kind: "duration", ms: 2400}},
  ]
}

test("the chips count the live diagnostics, and their tones follow the counts", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const chip = id => page.locator(`[id="workbench.${id}"]`)
  await expect(chip("summary.errors")).toHaveText("0 errors")
  await expect(chip("summary.warnings")).toHaveText("2 warnings")
  await expect(chip("summary.obligations")).toHaveText("3 obligations")
  await expect(chip("summary.errors")).toHaveAttribute("data-tone", "ok")
  await expect(chip("summary.warnings")).toHaveAttribute("data-tone", "warn")
  await expect(chip("summary.obligations")).toHaveAttribute("data-tone", "warn")
  await expect(chip("scenarios.caption")).toHaveText("2 scenarios")
  api.workbench.diagnostics.errors.push("no initial state")
  api.workbench.diagnostics.warnings = []
  delete api.workbench.diagnostics.obligations.toneName
  api.workbench.scenarios.pop()
  await page.clock.runFor(2000)
  await expect(chip("summary.errors")).toHaveText("1 errors")
  await expect(chip("summary.warnings")).toHaveText("0 warnings")
  await expect(chip("summary.obligations")).toHaveText("2 obligations")
  await expect(chip("scenarios.caption")).toHaveText("1 scenarios")
  await expect(chip("summary.errors")).toHaveAttribute("data-tone", "error")
  await expect(chip("summary.warnings")).toHaveAttribute("data-tone", "ok")
  await expect(chip("summary.obligations")).toHaveAttribute("data-tone", "warn")
  // Each tone's color is its token's.
  for (const [id, tone] of [["summary.errors", "error"], ["summary.warnings", "ok"]]) {
    const color = await chip(id).evaluate(el => getComputedStyle(el).color)
    const ink = await page.evaluate(t => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${t}`).trim(), tone)
    expect(color.match(/[0-9]+/g).slice(0, 3).map(Number)).toEqual(ink.match(/[0-9]+/g).slice(0, 3).map(Number))
  }
})

test("the number of the service's types and its tone show without JavaScript", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(new URL("workbench.html", api.url).href)
  await expect(page.locator('[id="workbench.model.types"]')).toHaveText("2 types")
  await expect(page.locator('[id="workbench.model.types"]')).toHaveAttribute("data-tone", "info")
  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

/** The red, green and blue of a computed CSS color or of a token's value. */
const rgb = color => color.match(/[0-9]+/g).slice(0, 3).map(Number)

/** The value of the theme's token `name` on the page. */
const token = (page, name) => page.evaluate(n => getComputedStyle(document.documentElement).getPropertyValue(`--ui-${n}`).trim(), name)

// Undo and Redo (D142): each the kit's Form the screen calls with its scope and its action, its
// SubmitButton secondary, on the control color in ink as any other button; a submission sends no
// input and reloads the diagnostics at once, with no tick of the clock.
test("Undo and Redo are secondary buttons whose forms submit and reload the diagnostics", async ({page, api}) => {
  seed(api)
  api.workbench.past = [{errors: ["no initial state"], warnings: [], obligations: {}, decided: {kind: "member", name: "1.0"}}]
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const errors = page.locator('[id="workbench.summary.errors"]')
  await expect(errors).toHaveText("0 errors")
  for (const name of ["Undo", "Redo"]) {
    const form = page.getByRole("form", {name})
    const button = form.getByRole("button", {name})
    await expect(button).toHaveAttribute("type", "submit")
    await expect(button).toHaveAttribute("data-emphasis", "secondary")
    const [color, background] = await button.evaluate(el => [getComputedStyle(el).color, getComputedStyle(el).backgroundColor])
    expect(rgb(color)).toEqual(rgb(await token(page, "ink")))
    expect(rgb(background)).toEqual(rgb(await token(page, "control")))
  }
  await page.getByRole("button", {name: "Undo"}).click()
  await expect(errors).toHaveText("1 errors")
  await expect(errors).toHaveAttribute("data-tone", "error")
  await page.getByRole("button", {name: "Redo"}).click()
  await expect(errors).toHaveText("0 errors")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/undo", "{}"], ["/api/workbench/redo", "{}"]])
  expect(api.workbench.past.length).toBe(1)
})

// The scenarios (D143): a DataTable whose header cells hold their text and whose live rows, one per
// scenario keyed by its name, hold its name, its status as a chip whose tone its mapping gives, its
// steps and a quiet Run button, the kit's Form whose action POSTs the scenario's run without an input;
// the scenarios reload after it at once, with no tick of the clock.
test("each scenario's row holds its status chip and a quiet Run button that runs it", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const table = page.getByRole("table", {name: "2 scenarios"})
  await expect(table.getByRole("columnheader")).toHaveText(["Scenario", "Status", "Steps", "Time", "Run"])
  const rows = table.locator("tbody:not(.ui-table-empty) > tr")
  await expect(rows).toHaveCount(2)
  await expect(rows.first().getByRole("cell").nth(1).locator(".kit-badge")).toHaveAttribute("data-tone", "ok")
  const row = rows.filter({hasText: "reopen"})
  await expect(row.getByRole("cell")).toHaveText(["reopen", "failed", "6", "2400ms", "Run"])
  const chip = row.getByRole("cell").nth(1).locator(".kit-badge")
  await expect(chip).toHaveAttribute("data-tone", "error")
  const form = row.getByRole("cell").nth(4).getByRole("form", {name: "Run reopen", exact: true})
  const run = form.getByRole("button", {name: "Run reopen", exact: true})
  await expect(run).toHaveAttribute("type", "submit")
  await expect(run).toHaveAttribute("data-emphasis", "quiet")
  // Quiet: the accent, on no ground and without an outline.
  const [color, background, border] = await run.evaluate(el => {
    const s = getComputedStyle(el)
    return [s.color, s.backgroundColor, s.borderTopColor]
  })
  expect(rgb(color)).toEqual(rgb(await token(page, "accent")))
  expect(background).toBe("rgba(0, 0, 0, 0)")
  expect(border).toBe("rgba(0, 0, 0, 0)")
  await run.click()
  await expect(chip).toHaveText("passed")
  await expect(chip).toHaveAttribute("data-tone", "ok")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/scenarios/reopen/run", "{}"]])
})

// Each row's Run form and button are named by its scenario (D146): the screen's message runLabel,
// "Run {name}", which the runtime fills for each row, is the accessible name of both, so a role query
// by name finds each row's button, while the button shows Run, the start of its name. A row the data
// adds later is named so too, and no button is named Run alone.
test("a role query by name finds each row's Run button and its form", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const table = page.getByRole("table")
  await expect(table).toHaveAccessibleName("2 scenarios")
  const named = async names => {
    for (const name of names) {
      const row = table.locator("tbody:not(.ui-table-empty) > tr").filter({has: page.getByRole("cell", {name, exact: true})})
      const button = page.getByRole("button", {name: `Run ${name}`, exact: true})
      await expect(button).toHaveCount(1)
      await expect(button).toHaveText("Run")
      await expect(button).toHaveAccessibleName(`Run ${name}`)
      await expect(row.getByRole("button")).toHaveAccessibleName(`Run ${name}`)
      const form = page.getByRole("form", {name: `Run ${name}`, exact: true})
      await expect(form).toHaveCount(1)
      await expect(form.getByRole("button")).toHaveAccessibleName(`Run ${name}`)
    }
    await expect(page.getByRole("button", {name: "Run", exact: true})).toHaveCount(0)
    await expect(table.getByRole("button", {name: /^Run /})).toHaveCount(names.length)
  }
  await named(["open-and-close", "reopen"])
  api.workbench.scenarios.push({name: "archive", status: "unknown", steps: 2, took: {kind: "duration", ms: 0}})
  await page.clock.runFor(2000)
  await expect(table).toHaveAccessibleName("3 scenarios")
  await named(["open-and-close", "reopen", "archive"])
  api.workbench.outcome = "failed"
  await page.getByRole("button", {name: "Run open-and-close", exact: true}).click()
  await expect(table.getByRole("row", {name: /open-and-close/}).getByRole("cell").nth(1)).toHaveText("failed")
  const posts = api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  expect(posts).toEqual([["/api/workbench/scenarios/open-and-close/run", "{}"]])
})

// Decimal and duration literals (D148): the share of the obligations decided, a tagged decimal of
// spec-model/1, is ok at 0.75 and above and warn below; a scenario's time, a tagged duration, is warn
// above 1.5s, the literal the writer wrote as 1500 ms. Each chip shows its value's canonical text,
// and its tone follows the data on the next poll, exactly at the literal's value.
test("a chip's tone follows its comparison with a decimal or a duration literal", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const decided = page.locator('[id="workbench.summary.decided"]')
  const took = name => page.getByRole("row").filter({has: page.getByRole("cell", {name, exact: true})}).getByRole("cell").nth(3).locator(".kit-badge")
  const chips = async expected => {
    for (const [chip, text, tone] of expected) {
      await expect(chip).toHaveText(text)
      await expect(chip).toHaveAttribute("data-tone", tone)
    }
  }
  await chips([
    [decided, "0.8 decided", "ok"],
    [took("open-and-close"), "1200ms", "ok"],
    [took("reopen"), "2400ms", "warn"],
  ])
  api.workbench.diagnostics.decided = {kind: "member", name: "0.75"}
  api.workbench.scenarios[0].took = {kind: "duration", ms: 1500}
  api.workbench.scenarios[1].took = {kind: "duration", ms: 1501}
  await page.clock.runFor(2000)
  await chips([
    [decided, "0.75 decided", "ok"],
    [took("open-and-close"), "1500ms", "ok"],
    [took("reopen"), "1501ms", "warn"],
  ])
  api.workbench.diagnostics.decided = {kind: "member", name: "0.749999999"}
  api.workbench.scenarios[0].took = {kind: "text", value: "slow"}
  await page.clock.runFor(2000)
  // A value of another kind is no duration: its comparison is unknown, the mapping's default.
  await chips([
    [decided, "0.749999999 decided", "warn"],
    [took("open-and-close"), "slow", "neutral"],
  ])
})

// The seed (D145): an IntegerField in the kit's Form of a use on spec-model/2. An entry it does not
// take is named beside the field in the IR's message of its case, and never sent; a whole number is
// sent as the int contracts §1 writes, exact at both bounds of an Int, and the answer's Value of
// spec-model/2 shows as its text.
test("the seed's IntegerField names an entry it does not take and sends a whole number exactly", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const form = page.getByRole("form", {name: "Seed"})
  const field = form.getByLabel("Seed", {exact: true})
  const send = () => form.getByRole("button", {name: "Set seed"}).click()
  const error = form.getByRole("alert")
  const posts = () => api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  const form2 = "write digits, optionally after a minus, such as -12"
  for (const [entry, text] of [
    ["", `Seed: no whole number given; ${form2}`],
    ["1.5", `Seed: "1.5" is no whole number; ${form2}`],
    ["+12", `Seed: "+12" is no whole number; ${form2}`],
    ["9223372036854775808", 'Seed: "9223372036854775808" is above 9223372036854775807'],
    ["-9223372036854775809", 'Seed: "-9223372036854775809" is below -9223372036854775808'],
  ]) {
    await field.fill(entry)
    await send()
    await expect(error).toHaveText(text)
    await expect(field).toHaveAttribute("aria-invalid", "true")
    await expect(field).toHaveAccessibleDescription(`A whole number, such as -12 ${text}`)
  }
  expect(posts()).toEqual([])
  await field.fill("-9223372036854775808")
  await expect(field).not.toHaveAttribute("aria-invalid")
  await send()
  const set = page.locator('[id="workbench.model.seed.set"]')
  await expect(set).toHaveText("-9223372036854775808")
  await field.fill("9223372036854775807")
  await send()
  await expect(set).toHaveText("9223372036854775807")
  expect(posts()).toEqual([
    ["/api/workbench/seed", '{"args":{"seed":{"kind":"int","value":-9223372036854775808}}}'],
    ["/api/workbench/seed", '{"args":{"seed":{"kind":"int","value":9223372036854775807}}}'],
  ])
  expect(api.workbench.seed).toEqual({kind: "int", value: 9223372036854775807n})
})

// The plan (D150): a form of spec-model/2 whose Choices name their closed set (data-closed-set). A
// member is sent with its enum alone, as a list's item and as a map's key, as spec-service/4 takes
// it; a Choice that names none gives a member the runtime refuses by name on spec-model/2, in each
// place, and nothing is sent.
test("the plan sends each member with its closed set, alone, as a list's item and as a map's key", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const form = page.getByRole("form", {name: "Plan"})
  const group = (scope, name) => scope.getByRole("group", {name, exact: true})
  const entries = list => list.locator(":scope > ol > li")
  const add = list => list.locator(":scope > button").click()
  const radio = (scope, name) => scope.getByRole("radio", {name, exact: true})
  const levels = group(form, "Levels")
  const rates = group(form, "Rates")
  const posts = () => api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  const send = () => form.getByRole("button", {name: "Plan", exact: true}).click()
  const failed = page.locator('[id="workbench.plan.failed"]')

  await radio(group(form, "Priority"), "High").check()
  await add(levels)
  await add(levels)
  await radio(entries(levels).nth(0), "Low").check()
  await radio(entries(levels).nth(1), "High").check()
  await add(rates)
  await radio(entries(rates).nth(0), "High").check()
  await entries(rates).nth(0).getByLabel("Rate", {exact: true}).fill("3")
  await expect(form.locator("[data-closed-set]")).toHaveCount(4)

  // Without its closed set, each Choice's member is refused by name before a request.
  for (const [choice, what] of [
    [group(form, "Priority"), "args.priority: the member High"],
    [entries(levels).nth(1).locator("fieldset"), "args.levels item 2: the member High"],
    [entries(rates).nth(0).locator("fieldset"), "args.rates key 1: the member High"],
  ]) {
    await choice.evaluate(el => el.removeAttribute("data-closed-set"))
    await send()
    await expect(failed).toContainText(`${what} names no enum`)
    await choice.evaluate(el => el.setAttribute("data-closed-set", "WorkbenchPriority"))
  }
  expect(posts()).toEqual([])

  await send()
  await expect(page.locator('[id="workbench.plan.planned"]')).toHaveText("WorkbenchPriority.High")
  const member = name => ({kind: "member", type: "WorkbenchPriority", name})
  expect(posts().map(([path, body]) => [path, JSON.parse(body)])).toEqual([["/api/workbench/plan", {args: {
    priority: member("High"),
    levels: {kind: "list", items: [member("Low"), member("High")]},
    rates: {kind: "map", entries: [{key: member("High"), value: {kind: "int", value: 3}}]},
  }}]])
  expect(api.workbench.plan.priority).toEqual(member("High"))
})

// The generic fire form (D151): its parameters arrive in the data, each a Choice whose closed set is
// the parameter's enum, `param.typeName`, which the runtime writes on the fieldset and reads when it
// drafts. A parameter whose enum is empty gives a member the runtime refuses by name, and nothing is
// sent; once the data names its enum, the next poll writes it, the person's choices stay, and each
// member is sent with its enum, as spec-service/4 takes it.
test("a generic fire form sends each member with the enum the data names, and refuses one the data names none for", async ({page, api}) => {
  seed(api)
  api.workbench.params = [
    {name: "urgency", typeName: "todo::Urgency", members: ["Low", "High"]},
    {name: "phase", typeName: "", members: ["Open", "Closed"]},
  ]
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const form = page.getByRole("form", {name: "Fire"})
  const group = name => form.getByRole("group", {name, exact: true})
  const radio = (name, member) => group(name).getByRole("radio", {name: member, exact: true})
  const posts = () => api.log.filter(r => r.method === "POST").map(r => [r.path, r.body])
  const send = () => form.getByRole("button", {name: "Fire", exact: true}).click()
  const failed = page.locator('[id="workbench.fire.failed"]')

  await expect(group("urgency")).toHaveAttribute("data-closed-set", "todo::Urgency")
  await expect(group("phase")).toHaveAttribute("data-closed-set", "")
  await radio("urgency", "High").check()
  await radio("phase", "Open").check()
  await send()
  await expect(failed).toContainText("args.phase: the member Open names no enum")
  expect(posts()).toEqual([])

  api.workbench.params[1].typeName = "todo::Phase"
  await page.clock.runFor(2000)
  await expect(group("phase")).toHaveAttribute("data-closed-set", "todo::Phase")
  await expect(radio("urgency", "High")).toBeChecked()
  await expect(radio("phase", "Open")).toBeChecked()
  await send()
  await expect(page.locator('[id="workbench.fire.fired"]')).toHaveText("2")
  expect(posts().map(([path, body]) => [path, JSON.parse(body)])).toEqual([["/api/workbench/fire", {args: {
    urgency: {kind: "member", type: "todo::Urgency", name: "High"},
    phase: {kind: "member", type: "todo::Phase", name: "Open"},
  }}]])
})

/** The visible disclosures of the row of actions `id`, as their summaries. */
const shown = (page, id) => page.locator(`[id="workbench.${id}"] > details`).filter({visible: true}).locator(":scope > summary")

/** The red, green and blue of the computed `property` of `locator`'s element. */
const computed = async (locator, property) => rgb(await locator.evaluate((e, p) => getComputedStyle(e)[p], property))

/** The background of a summary, read again until it holds, since a summary's background is a transition. */
const background = locator => expect.poll(() => computed(locator, "backgroundColor"))

// A disclosure's availability (records/console-design.md D173): in a row of actions a disclosure given
// available={true} shows without a note and the first is the row's primary action, its summary on the
// accent and the others on the control color; one given available={false} or none is hidden, from the
// accessibility tree too, unless it is open, its summary then muted. A row whose notes alone say it
// keeps D116's rule: the disclosure that holds the Available note shows and is primary, the one that
// holds the Unavailable note is hidden.
test("disclosures available without a note show and the first is primary; one not available shows only open", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const accent = rgb(await token(page, "accent"))
  const control = rgb(await token(page, "control"))
  const events = page.locator('[id="workbench.events"]')
  await page.mouse.move(0, 0)
  await expect(shown(page, "events")).toHaveText(["add", "clear"])
  await background(shown(page, "events").first()).toEqual(accent)
  await background(shown(page, "events").nth(1)).toEqual(control)
  await expect(events.getByRole("group")).toHaveCount(2)
  for (const id of ["archive", "purge"]) await expect(page.locator(`[id="workbench.events.${id}"]`)).toBeHidden()

  const archive = page.locator('[id="workbench.events.archive"]')
  await archive.evaluate(details => { details.open = true })
  await expect(archive).toBeVisible()
  await expect(archive.getByText("Archives the list.", {exact: true})).toBeVisible()
  await expect(events.getByRole("group")).toHaveCount(3)
  await expect(shown(page, "events")).toHaveText(["add", "clear", "archive"])
  expect(await computed(archive.locator(":scope > summary"), "color")).toEqual(rgb(await token(page, "muted")))
  await background(archive.locator(":scope > summary")).toEqual(rgb(await token(page, "control-hover")))
  await background(shown(page, "events").first()).toEqual(accent)
  await archive.evaluate(details => { details.open = false })
  await expect(archive).toBeHidden()

  await expect(shown(page, "noted")).toHaveText(["open"])
  await background(shown(page, "noted").first()).toEqual(accent)
  await expect(page.getByText("Available in Draft", {exact: true})).toBeHidden()
  await shown(page, "noted").first().click()
  await expect(page.getByText("Available in Draft", {exact: true})).toBeVisible()
  await expect(page.locator('[id="workbench.noted.close"]')).toBeHidden()
})

// An availability from the data (D173): Publish is available while the diagnostics hold no error,
// its state data-available set and removed by the runtime on each poll; while it is, it is the row's
// primary action, and while it is not, Export, available always, is. Opened, Publish stays with its
// content once its availability ends, its summary muted, and closed it is hidden until the errors go.
test("a disclosure's availability from the data follows it on each poll", async ({page, api}) => {
  seed(api)
  await page.clock.install()
  await page.goto(new URL("workbench.html", api.url).href)
  const accent = rgb(await token(page, "accent"))
  const control = rgb(await token(page, "control"))
  const publish = page.locator('[id="workbench.release.publish"]')
  await expect(publish).toHaveAttribute("data-available", "")
  await expect(shown(page, "release")).toHaveText(["Publish", "Export"])
  await page.mouse.move(0, 0)
  await background(shown(page, "release").first()).toEqual(accent)
  await background(shown(page, "release").nth(1)).toEqual(control)

  await publish.locator(":scope > summary").click()
  await expect(publish.getByText("Publishes the model, which has no errors.", {exact: true})).toBeVisible()
  api.workbench.diagnostics.errors.push("no initial state")
  await page.clock.runFor(2000)
  await expect(page.locator('[id="workbench.summary.errors"]')).toHaveText("1 errors")
  await expect(publish).not.toHaveAttribute("data-available")
  await expect(publish.getByText("Publishes the model, which has no errors.", {exact: true})).toBeVisible()
  await expect(shown(page, "release")).toHaveText(["Publish", "Export"])
  await page.mouse.move(0, 0)
  expect(await computed(publish.locator(":scope > summary"), "color")).toEqual(rgb(await token(page, "muted")))
  await background(shown(page, "release").nth(1)).toEqual(accent)
  await publish.locator(":scope > summary").click()
  await expect(publish).toBeHidden()
  await expect(shown(page, "release")).toHaveText(["Export"])
  await page.mouse.move(0, 0)
  await background(shown(page, "release").first()).toEqual(accent)

  api.workbench.diagnostics.errors = []
  await page.clock.runFor(2000)
  await expect(publish).toHaveAttribute("data-available", "")
  await expect(shown(page, "release")).toHaveText(["Publish", "Export"])
  await page.mouse.move(0, 0)
  await background(shown(page, "release").first()).toEqual(accent)
  await background(shown(page, "release").nth(1)).toEqual(control)
})

test("the workbench at 1400 px in the dark mode", async ({browser, api}) => {
  seed(api)
  const context = await browser.newContext({colorScheme: "dark", viewport: {width: 1400, height: 900}})
  const page = await context.newPage()
  await page.goto(new URL("workbench.html", api.url).href)
  await expect(page.locator('[id="workbench.summary.warnings"]')).toHaveText("2 warnings")
  await expect(page.locator("tbody:not(.ui-table-empty) > tr")).toHaveCount(2)
  await page.screenshot({path: `${SHOTS}workbench-dark-1400.png`, fullPage: true})
  await context.close()
})

// D174. A wide data table scrolls within its own panel even before the
// first tab selection. A touch on any visible action reaches that action.
test.describe("touch in a workbench", () => {
  test.use({hasTouch: true, isMobile: true})

  test("a tab panel fits its viewport and each action has a full touch target", async ({page, api}) => {
    seed(api)
    api.machine.live.Article = {graph: ARTICLE, state: "Draft"}
    const errors = []
    page.on("pageerror", e => errors.push(e.message))
    await page.clock.install()
    const table = page.getByRole("table", {name: "Review history"})
    const viewports = [[257, 568], [320, 568], [844, 390], [390, 844]]
    const label = name => page.locator("label", {hasText: name})
    const fit = async phase => {
      const size = await page.evaluate(() => {
        const {scrollWidth, clientWidth} = document.documentElement
        const overflows = [...document.querySelectorAll("body *")].filter(el =>
          el.getBoundingClientRect().right > clientWidth + 0.5 && !el.closest("table, pre"))
          .map(el => [el.id || el.className || el.nodeName, el.getBoundingClientRect().right])
        return {pageWidth: scrollWidth, windowWidth: clientWidth, overflows}
      })
      expect.soft(size.pageWidth, phase + " " + JSON.stringify(size.overflows)).toBeLessThanOrEqual(size.windowWidth)
      const small = await page.locator("button, summary, a[href], select, textarea, input:not([type=radio]):not([type=checkbox]):not([type=hidden]), label[for]").evaluateAll(nodes =>
        nodes.filter(n => n.getClientRects().length && (n.offsetWidth < 44 || n.offsetHeight < 44))
          .map(n => [n.id || n.outerHTML.slice(0, 64), n.offsetWidth, n.offsetHeight]))
      expect.soft(small, phase).toEqual([])
    }
    for (const [width, height] of viewports) {
      await page.setViewportSize({width, height})
      await page.goto(api.url + "hidden.html")
      await expect(table).toBeVisible()
      expect.soft(await page.locator("html").getAttribute("lang")).toBe("en")
      expect(await page.evaluate(() => matchMedia("(pointer: coarse)").matches)).toBe(true)
      await fit("first tab at " + width)
      await page.screenshot({path: SHOTS + "touch-" + width + ".png"})
      if (width <= 320) {
        const scroll = await table.evaluate(el => {
          el.scrollLeft = el.scrollWidth
          const moved = el.scrollLeft
          el.scrollLeft = 0
          return moved
        })
        expect.soft(scroll).toBeGreaterThan(0)
      }
      await label("Machine").tap()
      await expect(table).toBeHidden()
      await expect(page.getByRole("group", {name: "Article in a tab", exact: true})).toBeVisible()
      await fit("second tab at " + width)
      await label("State").tap()
      await expect(table).toBeVisible()
      await page.locator("summary").tap()
      await expect(page.locator("details")).toHaveAttribute("open", "")
      await fit("first tab and open disclosure at " + width)
    }
    await page.goto(api.url + "workbench.html")
    const run = page.getByRole("button", {name: "Run reopen", exact: true})
    await expect(run).toBeVisible()
    for (const [width, height] of viewports) {
      await page.setViewportSize({width, height})
      expect(await page.evaluate(() => matchMedia("(pointer: coarse)").matches)).toBe(true)
      await fit("workbench at " + width)
      expect((await run.boundingBox()).height).toBeGreaterThanOrEqual(44)
      await page.screenshot({path: SHOTS + "actions-" + width + ".png"})
    }
    await run.tap()
    await expect(page.getByRole("row").filter({hasText: "reopen"})).toContainText("passed")
    expect(api.log.filter(r => r.method === "POST").map(r => r.path)).toEqual(["/api/workbench/scenarios/reopen/run"])
    expect(errors).toEqual([])
  })
})

// A word with hyphens breaks where a line ends; the badge of a cell keeps it whole.
test("a badge in a cell of a table stays on one line on a narrow page", async ({page, api}) => {
  seed(api)
  api.workbench.scenarios[1].status = "waiting-for-its-first-run"
  await page.setViewportSize({width: 420, height: 900})
  await page.goto(new URL("workbench.html", api.url).href)
  const badge = page.locator("td > .kit-badge").filter({hasText: "waiting"})
  await expect(badge).toBeVisible()
  const lines = await badge.evaluate(el => {
    const text = document.createRange()
    text.selectNodeContents(el)
    return new Set([...text.getClientRects()].map(r => r.top)).size
  })
  expect(lines).toBe(1)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(420)
})

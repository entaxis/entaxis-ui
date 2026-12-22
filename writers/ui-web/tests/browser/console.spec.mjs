// The console in a browser (records/console-design.md §5.4), over the synthetic service of
// writers/fixtures/console-kinds and the test server of server.mjs. Two browser contexts act as two
// actors, each with the page clock installed, so a poll happens when the test runs the clock. A
// third context, with JavaScript disabled, sees what the page shows without its runtime (D33).
import {expect, test as base} from "playwright/test"
import {start} from "./server.mjs"

const test = base.extend({
  api: async ({}, use) => {
    const api = await start()
    await use(api)
    await api.close()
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

test.describe.configure({mode: "parallel"})

/** The card of an instance: the list item that holds its heading. */
const card = (page, id) => page.getByRole("listitem").filter({has: page.getByRole("heading", {name: id, exact: true})})
/** The form of an event in a card, its disclosure opened first by a click on its summary. */
async function form(scope, event) {
  const summary = scope.locator("summary", {hasText: new RegExp(`^${event}$`)})
  if (!(await summary.evaluate(s => s.parentElement.open))) await summary.click()
  return scope.getByRole("form", {name: event, exact: true})
}
/** The form of an operation in a card of the console on spec-service/4, which stands open. */
const form4 = (scope, event) => scope.getByRole("form", {name: event, exact: true})
/** The value a card shows for a field: the group of its description list that names the field and holds the value. */
const value = (scope, field, shown) => scope.locator("dl > div")
  .filter({has: scope.page().locator("dt").getByText(field, {exact: true})})
  .filter({has: scope.page().locator("dd").getByText(shown, {exact: true})})
/** A field of a type in its Fields table: the row that holds its name and its type. */
const field = (scope, name, type) => scope.getByRole("list", {name: "Fields"}).getByRole("listitem")
  .filter({has: scope.page().getByText(name, {exact: true})})
  .filter({has: scope.page().getByText(type, {exact: true})})
const state = scope => scope.locator('[id$=".head.state"]')

// The texts the runtime shows are messages of the IR (records/console-design.md D83): a case reads
// the message of a control, a form or a Query from the live program of the page it acts on, which
// the writer rendered from the IR's texts (here the kit's and the console's English defaults), and
// fills its placeholders with the case's machine values as the runtime does: a label, an entry as
// its JSON text, a position, a limit, a status, a code. No case holds the text of a message.
const program = async page => JSON.parse(await page.locator("#ui-live").textContent())

/** The parts of a message, each a text or a placeholder {ph}, filled with `values`. */
function said(parts, values = {}) {
  return parts.map(p => {
    if (typeof p === "string") return p
    if (!Object.hasOwn(values, p.ph)) throw new Error(`no value for the placeholder {${p.ph}}`)
    return String(values[p.ph])
  }).join("")
}

/** The text of a message up to its first placeholder, as a pattern of the start of a text. */
const startOf = (before, parts) =>
  new RegExp("^" + (before + parts.slice(0, parts.findIndex(p => typeof p !== "string"))
    .join("")).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"))

/** What a form says after a request whose outcome is not known, up to the values of its cause `code`. */
const notKnown = (messages, code) => startOf(said(messages.unknown) + " (", messages[code])

/** The messages of the control the page `page` labels `label`, of its event forms, of its Query. */
const fieldMessages = async (page, label) => (await program(page)).bindings.find(b => b.messages && b.label === label).messages
const formMessages = async page => (await program(page)).bindings.find(b => b.submit && b.messages).messages
const queryMessages = async page => (await program(page)).bindings.find(b => b.query && b.messages).messages

/** The message of the case `code` of the entry `text` of the control labelled `label`. */
const entryMessage = (messages, code, label, text, values = {}) =>
  said(messages[code], {label, entry: JSON.stringify(text), ...values})

async function fill(f, values) {
  for (const [label, value] of Object.entries(values)) {
    if (value === true) await f.getByLabel(label, {exact: true}).check()
    else await f.getByLabel(label, {exact: true}).fill(value)
  }
}

async function submit(f, event, values) {
  await fill(f, values)
  await f.getByRole("button", {name: event, exact: true}).click()
}

test("two actors: one sees the other's move after the poll, and a refusal is shown by name", async ({actors: [a, b], api}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  await expect(state(card(b, "t1"))).toHaveText("Absent")

  const open = await form(card(a, "t1"), "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "t1"))).toHaveText("Open")
  await expect(value(card(a, "t1"), "title", "Fix login")).toBeVisible()

  await expect(state(card(b, "t1"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "t1"))).toHaveText("Open")
  await expect(value(card(b, "t1"), "title", "Fix login")).toBeVisible()

  const estimate = await form(card(b, "t1"), "estimate")
  await submit(estimate, "estimate", {actor: "carl", points: "3", urgent: true})
  await expect(estimate.getByRole("status")).toHaveText("Step 2: refusal NotOwner")

  const prioritize = await form(card(a, "t1"), "prioritize")
  await submit(prioritize, "prioritize", {actor: "ben", High: true})
  await expect(prioritize.getByRole("status")).toHaveText("Step 3: Open to Open")
  await expect(state(card(b, "t1"))).toHaveText("Open")
  await expect(value(card(b, "t1"), "priority", "High")).toHaveCount(0)
  await b.clock.runFor(2000)
  await expect(value(card(b, "t1"), "priority", "High")).toBeVisible()

  const posts = api.log.filter(r => r.method === "POST")
  expect(posts.map(r => r.path)).toEqual(["/api/tickets/t1/open", "/api/tickets/t1/estimate", "/api/tickets/t1/prioritize"])
  expect(JSON.parse(posts[1].body)).toEqual({
    facts: {},
    args: {actor: {kind: "text", value: "carl"}, points: {kind: "nat", value: 3}, urgent: {kind: "bool", value: true}},
    out: {},
  })
  expect(JSON.parse(posts[2].body).args.priority).toEqual({kind: "member", name: "High"})
  const keys = posts.map(r => r.headers["idempotency-key"])
  for (const key of keys) expect(key).toMatch(/^[0-9]+:[A-Za-z0-9_-]{16}$/)
  expect(new Set(keys).size).toBe(3)
})

test("decimal and duration entries: a bad one is named beside its field and blocks the POST; a good one is sent exactly as tagged values", async ({actors: [a, b], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const quote = await form(t1, "quote")
  const cost = quote.getByLabel("cost", {exact: true})
  const effort = quote.getByLabel("effort", {exact: true})
  const send = () => quote.getByRole("button", {name: "quote", exact: true}).click()
  const messages = quote.getByRole("alert")
  const posts = () => api.log.filter(r => r.method === "POST")
  const costMessages = await fieldMessages(a, "cost")
  const effortMessages = await fieldMessages(a, "effort")
  const costSays = (code, text, values) => entryMessage(costMessages, code, "cost", text, values)
  const effortSays = (code, text, values) => entryMessage(effortMessages, code, "effort", text, values)

  await expect(messages).toHaveCount(0)
  for (const [values, shown] of [
    [{actor: "ann", cost: "1.2.3", effort: "-5s"}, [costSays("malformed", "1.2.3"), effortSays("negative", "-5s")]],
    [{cost: "", effort: "90"}, [costSays("empty", ""), effortSays("malformed", "90")]],
    [{cost: "-0.5", effort: ""}, [costSays("negative", "-0.5"), effortSays("empty", "")]],
    [{cost: "0.0000000001", effort: "9223372036854775808ms"},
      [costSays("fraction", "0.0000000001", {digits: 9}), effortSays("above", "9223372036854775808ms", {limit: "9223372036854775807ms"})]],
    [{cost: "9223372036.854775808", effort: "1.5h"},
      [costSays("above", "9223372036.854775808", {limit: "9223372036.854775807"}), effortSays("malformed", "1.5h")]],
  ]) {
    await fill(quote, values)
    await send()
    await expect(messages).toHaveText(shown)
    await expect(cost).toHaveAttribute("aria-invalid", "true")
    await expect(effort).toHaveAttribute("aria-invalid", "true")
    await expect(cost).toBeFocused()
    await expect(cost).toHaveAccessibleDescription(`A decimal number, such as 12.5 ${shown[0]}`)
    await expect(quote.getByRole("status")).toHaveCount(0)
  }
  expect(posts().map(r => r.path)).toEqual(["/api/tickets/t1/open"])

  // A field in error is checked again as it changes: its message goes once its entry holds.
  await cost.fill("0012.50")
  await expect(messages).toHaveText([effortSays("malformed", "1.5h")])
  await expect(cost).not.toHaveAttribute("aria-invalid")
  await effort.fill("2562047788015h")
  await expect(messages).toHaveCount(0)
  await send()
  await expect(quote.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posts().map(r => r.path)).toEqual(["/api/tickets/t1/open", "/api/tickets/t1/quote"])
  expect(posts()[1].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"cost":{"kind":"member","name":"12.5"},' +
      '"effort":{"kind":"duration","ms":9223372036854000000}},"out":{}}',
  )
  await expect(value(t1, "cost", "12.5")).toBeVisible()
  await expect(value(t1, "effort", "9223372036854000000ms")).toBeVisible()
  await b.clock.runFor(2000)
  await expect(value(card(b, "t1"), "cost", "12.5")).toBeVisible()

  // Zero and the largest decimal, sent exactly.
  await fill(quote, {cost: "9223372036.854775807", effort: "0ms"})
  await send()
  await expect(quote.getByRole("status")).toHaveText("Step 3: Open to Open")
  expect(posts()[2].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"cost":{"kind":"member","name":"9223372036.854775807"},' +
      '"effort":{"kind":"duration","ms":0}},"out":{}}',
  )
  await fill(quote, {cost: "0", effort: "90m"})
  await send()
  await expect(quote.getByRole("status")).toHaveText("Step 4: Open to Open")
  expect(JSON.parse(posts()[3].body).args).toEqual({
    actor: {kind: "text", value: "ann"}, cost: {kind: "member", name: "0.0"}, effort: {kind: "duration", ms: 5400000},
  })
  await expect(value(t1, "effort", "5400000ms")).toBeVisible()

  // The server takes a decimal only as its canonical numeral and a duration only in ms, as the service does.
  const refused = async args => {
    const response = await a.request.post(api.url + "api/tickets/t1/quote", {
      headers: {"idempotency-key": "1:abcdefghijklmnop"},
      data: {facts: {}, args: {actor: {kind: "text", value: "ann"}, ...args}, out: {}},
    })
    return [response.status(), (await response.json()).error]
  }
  const duration = {kind: "duration", ms: 1}
  expect(await refused({cost: {kind: "member", name: "12.50"}, effort: duration})).toEqual([400, 'args.cost: {"kind":"member","name":"12.50"} is no Decimal'])
  expect(await refused({cost: {kind: "text", value: "12.5"}, effort: duration})).toEqual([400, 'args.cost: {"kind":"text","value":"12.5"} is no Decimal'])
  expect(await refused({cost: {kind: "member", name: "1.0"}, effort: {kind: "nat", value: 1}})).toEqual([400, 'args.effort: {"kind":"nat","value":1} is no Duration'])
  expect(await refused({cost: {kind: "member", name: "1.0"}})).toEqual([400, "args.effort is missing"])
})

test("optional values: an absent one is left out of args, a given one is sent as its value, a bad one blocks the POST by its label", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const comment = await form(t1, "comment")
  const send = () => comment.getByRole("button", {name: "comment", exact: true}).click()
  const posts = () => api.log.filter(r => r.method === "POST")
  const remark = comment.getByRole("checkbox", {name: "remark", exact: true})
  const budget = comment.getByRole("checkbox", {name: "budget", exact: true})
  const budgetValue = comment.getByLabel("budget value", {exact: true})
  // The option names its part by its message `value`, the part's entry by the part's messages.
  const budgetPart = said((await fieldMessages(a, "budget")).value, {label: "budget"})
  const budgetMessages = await fieldMessages(a, "budget value")

  // Absent: the options show their checkboxes only, and their keys are left out of args.
  await expect(comment.getByRole("group", {name: "remark", exact: true})).toBeVisible()
  await expect(remark).not.toBeChecked()
  await expect(comment.getByLabel("remark value", {exact: true})).toHaveCount(0)
  await expect(budgetValue).toHaveCount(0)
  await fill(comment, {actor: "ann"})
  await send()
  await expect(comment.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posts()[1].body).toBe('{"facts":{},"args":{"actor":{"kind":"text","value":"ann"}},"out":{}}')

  // Given: each shows the control of its value; a bad decimal is named by its label and blocks the POST.
  await remark.check()
  await budget.check()
  await fill(comment, {"remark value": "", "budget value": "1.2.3"})
  await send()
  await expect(comment.getByRole("alert")).toHaveText([entryMessage(budgetMessages, "malformed", budgetPart, "1.2.3")])
  await expect(budgetValue).toHaveAttribute("aria-invalid", "true")
  await expect(budgetValue).toBeFocused()
  await expect(comment.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posts()).toHaveLength(2)
  await budgetValue.fill("0012.50")
  await expect(comment.getByRole("alert")).toHaveCount(0)
  await send()
  await expect(comment.getByRole("status")).toHaveText("Step 3: Open to Open")
  expect(posts()[2].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"remark":{"kind":"text","value":""},' +
      '"budget":{"kind":"member","name":"12.5"}},"out":{}}',
  )

  // Unchecked again, an option drops its entry, and its key is left out once more; checked, it starts empty.
  await budget.uncheck()
  await expect(budgetValue).toHaveCount(0)
  await comment.getByLabel("remark value", {exact: true}).fill("late")
  await send()
  await expect(comment.getByRole("status")).toHaveText("Step 4: Open to Open")
  expect(posts()[3].body).toBe('{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"remark":{"kind":"text","value":"late"}},"out":{}}')
  await budget.check()
  await expect(budgetValue).toHaveValue("")

  // The server, as the service, takes an option left out and refuses one of another type.
  const post = async args => {
    const response = await a.request.post(api.url + "api/tickets/t1/comment", {
      headers: {"idempotency-key": "1:abcdefghijklmnop"},
      data: {facts: {}, args: {actor: {kind: "text", value: "ann"}, ...args}, out: {}},
    })
    return [response.status(), (await response.json()).error]
  }
  expect(await post({budget: {kind: "member", name: "12.50"}})).toEqual([400, 'args.budget: {"kind":"member","name":"12.50"} is no Option<Decimal>'])
  expect(await post({remark: {kind: "nat", value: 1}})).toEqual([400, 'args.remark: {"kind":"nat","value":1} is no Option<Text>'])
})

test("lists: items are added and removed, nested lists and choices hold their own entries, and the posted body is the exact tagged lists", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const plan = await form(t1, "plan")
  const send = () => plan.getByRole("button", {name: "plan", exact: true}).click()
  const posts = () => api.log.filter(r => r.method === "POST")
  const group = (scope, name) => scope.getByRole("group", {name, exact: true})
  const entries = list => list.locator(":scope > ol > li")
  const add = list => list.locator(":scope > button").click()
  const steps = group(plan, "steps")
  const costs = group(plan, "costs")
  const levels = group(plan, "levels")

  // Empty lists, sent as such.
  await expect(entries(steps)).toHaveCount(0)
  await fill(plan, {actor: "ann"})
  await send()
  await expect(plan.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posts()[1].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"steps":{"kind":"list","items":[]},' +
      '"costs":{"kind":"list","items":[]},"levels":{"kind":"list","items":[]}},"out":{}}',
  )

  // Add, fill, remove the first, add again: the items keep their order and values.
  await add(steps)
  await add(steps)
  await entries(steps).nth(0).getByLabel("steps item", {exact: true}).fill("cut")
  await entries(steps).nth(1).getByLabel("steps item", {exact: true}).fill("glue")
  await entries(steps).nth(0).getByRole("button", {name: "Remove", exact: true}).click()
  await add(steps)
  await entries(steps).nth(1).getByLabel("steps item", {exact: true}).fill("sand")
  await expect(entries(steps).nth(0).getByLabel("steps item", {exact: true})).toHaveValue("glue")

  // A list of lists of decimals: each outer entry holds an inner list of its own.
  await add(costs)
  await add(costs)
  const first = group(entries(costs).nth(0), "costs item")
  await add(first)
  await add(first)
  await entries(first).nth(0).getByLabel("costs item item", {exact: true}).fill("1.50")
  await entries(first).nth(1).getByLabel("costs item item", {exact: true}).fill("1.2.3")

  // Choices in entries are groups of their own.
  await add(levels)
  await add(levels)
  await entries(levels).nth(0).getByRole("radio", {name: "High", exact: true}).check()
  await entries(levels).nth(1).getByRole("radio", {name: "Low", exact: true}).check()
  await expect(entries(levels).nth(0).getByRole("radio", {name: "High", exact: true})).toBeChecked()

  // Entries, their values and their IDs survive a poll, and every ID stays unique.
  await a.clock.runFor(2000)
  await expect(entries(steps).nth(1).getByLabel("steps item", {exact: true})).toHaveValue("sand")
  const ids = await a.locator("[id]").evaluateAll(els => els.map(e => e.id))
  expect(new Set(ids).size).toBe(ids.length)

  // A bad decimal deep in a list is named by its label and position, and blocks the POST.
  const bad = entries(first).nth(1).getByLabel("costs item item", {exact: true})
  await send()
  // The list names an item by its message `item` and the item's position, at every depth.
  const outer = await fieldMessages(a, "costs")
  const inner = await fieldMessages(a, "costs item")
  const item = said(inner.item, {label: said(outer.item, {label: "costs", position: 1}), position: 2})
  await expect(plan.getByRole("alert")).toHaveText([entryMessage(await fieldMessages(a, "costs item item"), "malformed", item, "1.2.3")])
  await expect(bad).toBeFocused()
  expect(posts()).toHaveLength(2)
  await bad.fill("2")
  await expect(plan.getByRole("alert")).toHaveCount(0)
  await send()
  await expect(plan.getByRole("status")).toHaveText("Step 3: Open to Open")
  expect(posts()[2].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},' +
      '"steps":{"kind":"list","items":[{"kind":"text","value":"glue"},{"kind":"text","value":"sand"}]},' +
      '"costs":{"kind":"list","items":[{"kind":"list","items":[{"kind":"member","name":"1.5"},{"kind":"member","name":"2.0"}]},' +
      '{"kind":"list","items":[]}]},' +
      '"levels":{"kind":"list","items":[{"kind":"member","name":"High"},{"kind":"member","name":"Low"}]}},"out":{}}',
  )

  // The server, as the service, refuses a list of another item type.
  const response = await a.request.post(api.url + "api/tickets/t1/plan", {
    headers: {"idempotency-key": "1:abcdefghijklmnop"},
    data: {facts: {}, args: {
      actor: {kind: "text", value: "ann"}, steps: {kind: "list", items: []}, levels: {kind: "list", items: []},
      costs: {kind: "list", items: [{kind: "member", name: "1.5"}]},
    }, out: {}},
  })
  expect([response.status(), (await response.json()).error]).toEqual([400, 'args.costs: {"kind":"list","items":[{"kind":"member","name":"1.5"}]} is no List<List<Decimal>>'])
})

test("maps: entries of keys and values are added and removed, a key given twice is named and blocks the POST, and the posted body is the exact list of entries", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const stock = await form(t1, "stock")
  const send = () => stock.getByRole("button", {name: "stock", exact: true}).click()
  const posts = () => api.log.filter(r => r.method === "POST")
  const counts = stock.getByRole("group", {name: "counts", exact: true})
  const rates = stock.getByRole("group", {name: "rates", exact: true})
  const entries = map => map.locator(":scope > ol > li")
  const add = map => map.locator(":scope > button").click()
  const key = (map, i) => entries(map).nth(i).getByLabel(`${map === counts ? "counts" : "rates"} key`, {exact: true})
  const value = (map, i) => entries(map).nth(i).getByLabel(`${map === counts ? "counts" : "rates"} value`, {exact: true})

  // Empty maps, sent as empty lists.
  await fill(stock, {actor: "ann"})
  await send()
  await expect(stock.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posts()[1].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"counts":{"kind":"list","items":[]},' +
      '"rates":{"kind":"list","items":[]}},"out":{}}',
  )

  // A key given twice is named in the map's message, the map is invalid, the later key takes the focus, and nothing is posted.
  for (const [k, v] of [["milk", "2"], ["eggs", "12"], ["milk", "3"]]) {
    await add(counts)
    const i = await entries(counts).count() - 1
    await key(counts, i).fill(k)
    await value(counts, i).fill(v)
  }
  await send()
  const message = said((await fieldMessages(a, "counts")).duplicate, {label: "counts", key: '"milk"', earlier: 1, later: 3})
  await expect(stock.getByRole("alert")).toHaveText([message])
  await expect(counts).toHaveAttribute("aria-invalid", "true")
  await expect(counts).toHaveAccessibleDescription(message)
  await expect(key(counts, 2)).toBeFocused()
  expect(posts()).toHaveLength(2)

  // The map is checked again as its entries change: its message goes once its keys are distinct.
  await key(counts, 2).fill("flour")
  await expect(stock.getByRole("alert")).toHaveCount(0)
  await expect(counts).not.toHaveAttribute("aria-invalid")
  await entries(counts).nth(1).getByRole("button", {name: "Remove", exact: true}).click()

  // A closed-set key is a choice of the entry's own; values in their order, decimals as canonical numerals.
  await add(rates)
  await add(rates)
  await entries(rates).nth(0).getByRole("radio", {name: "High", exact: true}).check()
  await value(rates, 0).fill("1.50")
  await entries(rates).nth(1).getByRole("radio", {name: "Low", exact: true}).check()
  await value(rates, 1).fill("2")
  await expect(entries(rates).nth(0).getByRole("radio", {name: "High", exact: true})).toBeChecked()
  await send()
  await expect(stock.getByRole("status")).toHaveText("Step 3: Open to Open")
  expect(posts()[2].body).toBe(
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"counts":{"kind":"list","items":[' +
      '{"kind":"list","items":[{"kind":"text","value":"milk"},{"kind":"nat","value":2}]},' +
      '{"kind":"list","items":[{"kind":"text","value":"flour"},{"kind":"nat","value":3}]}]},' +
      '"rates":{"kind":"list","items":[' +
      '{"kind":"list","items":[{"kind":"member","name":"High"},{"kind":"member","name":"1.5"}]},' +
      '{"kind":"list","items":[{"kind":"member","name":"Low"},{"kind":"member","name":"2.0"}]}]}},"out":{}}',
  )

  // The same key twice, chosen: named, not posted.
  await entries(rates).nth(1).getByRole("radio", {name: "High", exact: true}).check()
  await send()
  await expect(stock.getByRole("alert")).toHaveText([said((await fieldMessages(a, "rates")).duplicate, {label: "rates", key: "High", earlier: 1, later: 2})])
  await expect(entries(rates).nth(1).getByRole("radio", {name: "Low", exact: true})).toBeFocused()
  expect(posts()).toHaveLength(3)

  // The server, as the service, refuses a map with a key given twice.
  const pairOf = (k, n) => ({kind: "list", items: [{kind: "text", value: k}, {kind: "nat", value: n}]})
  const response = await a.request.post(api.url + "api/tickets/t1/stock", {
    headers: {"idempotency-key": "1:abcdefghijklmnop"},
    data: {facts: {}, args: {
      actor: {kind: "text", value: "ann"}, rates: {kind: "list", items: []},
      counts: {kind: "list", items: [pairOf("milk", 1), pairOf("milk", 2)]},
    }, out: {}},
  })
  expect([response.status(), (await response.json()).error]).toEqual([400,
    'args.counts: {"kind":"list","items":[{"kind":"list","items":[{"kind":"text","value":"milk"},{"kind":"nat","value":1}]},' +
      '{"kind":"list","items":[{"kind":"text","value":"milk"},{"kind":"nat","value":2}]}]} is no Map<Text, Natural>'])
})

// An event the machine no longer takes reaches the service from a view another actor made stale: the
// page shows the event only from the states it leaves (records/console-design.md D116). The events of
// a type without a machine are available with no note (D173).
test("an event refused by the machine, a type without a machine and an event without inputs", async ({actors: [a, b]}) => {
  const open = await form(card(a, "t2"), "open")
  await submit(open, "open", {actor: "ann", title: ""})
  await expect(open.getByRole("status")).toHaveText("Step 1: refusal EmptyTitle")
  await submit(await form(card(b, "t2"), "open"), "open", {actor: "ann", title: "Moved by B"})
  await expect(state(card(b, "t2"))).toHaveText("Open")
  await submit(open, "open", {actor: "ann", title: "Too late"})
  await expect(open.getByRole("status")).toHaveText("Step 3: Refused in state Open")
  await expect(state(card(a, "t2"))).toHaveText("Open")
  await expect(open.getByText("No transition on open from Open", {exact: true})).toBeVisible()

  await a.locator("label", {hasText: /^Note$/}).click()
  const note = card(a, "n1")
  await expect(value(note, "text", "first")).toBeVisible()
  // A type without a machine: each event is available with no note, by its disclosure's state
  // data-available (records/console-design.md D173), and the first is the primary action.
  const events = note.locator(".kit-actions > details").filter({visible: true})
  await expect(events.locator(":scope > summary")).toHaveText(["write"])
  await expect(events.first()).toHaveAttribute("data-available", "")
  await expect(note.locator(".kit-available, .kit-unavailable")).toHaveCount(0)
  await a.mouse.move(0, 0)
  const background = locator => locator.evaluate(e => getComputedStyle(e).backgroundColor)
  expect(await background(events.first().locator(":scope > summary"))).toBe(await background(note.locator("button.kit-submit").first()))
  const write = await form(note, "write")
  await submit(write, "write", {text: "second", pinned: true})
  await expect(write.getByRole("status")).toHaveText(/^Step 4: Refused in state\s*$/)
})

test("a draft survives the polls that reload its list, with its focus", async ({actors: [a, b]}) => {
  const title = (await form(card(a, "t2"), "open")).getByLabel("title", {exact: true})
  await title.fill("half a title")
  await submit(await form(card(b, "t1"), "open"), "open", {actor: "ben", title: "From B"})
  await expect(state(card(b, "t1"))).toHaveText("Open")
  await expect(title).toBeFocused()
  await a.clock.runFor(2000)
  await expect(state(card(a, "t1"))).toHaveText("Open")
  await expect(title).toHaveValue("half a title")
  await expect(title).toBeFocused()
})

test("failures: a list keeps its last values, a submission shows the code and the error", async ({actors: [a], api}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  api.failing.get = true
  await a.clock.runFor(2000)
  const read = await queryMessages(a)
  await expect(a.getByText("Could not read api/tickets: " + said(read.http, {status: 503, code: "busy", error: "the queue is full"}))).toBeVisible()
  await expect(state(card(a, "t1"))).toHaveText("Absent")

  api.failing.post = true
  const open = await form(card(a, "t1"), "open")
  await submit(open, "open", {actor: "ann", title: "x"})
  const failed = await formMessages(a)
  await expect(open.getByRole("status")).toHaveText("Request failed: " + said(failed.http, {status: 503, code: "store-failed", error: "the store failed"}))

  api.failing.get = false
  api.failing.post = false
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read api\/tickets/)).toHaveCount(0)
})

test("an answer that lists an instance twice fails the read by the identity of its type and keeps the last values", async ({actors: [a], api}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  api.failing.twice = "t1"
  await a.clock.runFor(2000)
  const detail = 'List<ui::ServiceInstance>: the check `identity(name)` of ui::ServiceInstance fails: items 1 and 2 share "t1"'
  await expect(a.getByText("Could not read api/tickets: " + said((await queryMessages(a)).answer, {detail}))).toBeVisible()
  await expect(card(a, "t1")).toHaveCount(1)
  await expect(state(card(a, "t1"))).toHaveText("Absent")

  api.failing.twice = null
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read api\/tickets/)).toHaveCount(0)
  await expect(card(a, "t1")).toHaveCount(1)
})

test("a list keyed by position shows lines whose fields repeat and keeps each place's nodes through polls", async ({browser, api}) => {
  const initial = instance => ({step: 0, instance, event: "", from: "Absent", to: "Absent", outcome: "initial"})
  api.trace.push(initial("alice"), initial("bob"))
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.clock.install()
  await page.goto(api.url + "trace.html")
  const lines = page.getByRole("list", {name: "Trace"}).getByRole("listitem")
  await expect(lines).toHaveText(["Step 0: alice Initial", "Step 0: bob Initial"])
  const first = page.locator('[id="trace.lines.0.line"]')
  await first.evaluate(e => { e.kept = true })

  api.trace.push({step: 1, instance: "alice", event: "open", transition: "system:Ticket/operation:open/outcome:0", from: "Absent", to: "Open", outcome: "moved"})
  await page.clock.runFor(2000)
  await expect(lines).toHaveText(["Step 0: alice Initial", "Step 0: bob Initial", "Step 1: alice Moved"])
  expect(await first.evaluate(e => e.kept)).toBe(true)
  const ids = await page.locator("[id]").evaluateAll(elements => elements.map(e => e.id))
  expect(ids).toEqual(["ui-root", "trace", "trace.title", "trace.note", "trace.lines", "trace.lines.0.line", "trace.lines.1.line", "trace.lines.2.line", "ui-live"])

  api.trace.shift()
  await page.clock.runFor(2000)
  await expect(lines).toHaveText(["Step 0: bob Initial", "Step 1: alice Moved"])
  expect(await first.evaluate(e => e.kept)).toBe(true)
  await expect(page.locator('[id="trace.lines.2.line"]')).toHaveCount(0)
  expect(api.log.filter(r => r.path.startsWith("/api/")).map(r => `${r.method} ${r.path}`)).toEqual(Array(3).fill("GET /api/_trace"))
  await context.close()
})

test("a live source sends its query parameters as percent-encoded tagged values, which the server checks", async ({browser, api}) => {
  api.trace.push(
    {step: 0, instance: "alice", event: "", from: "Absent", to: "Absent", outcome: "initial"},
    {step: 1, instance: "alice", event: "open", transition: "system:Ticket/operation:open/outcome:0", from: "Absent", to: "Open", outcome: "moved"},
  )
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.clock.install()
  await page.goto(api.url + "trace.html")
  await expect(page.getByRole("heading", {name: "Session trace", level: 1})).toBeVisible()
  await expect(page.getByText("The last 50 steps", {exact: true})).toBeVisible()
  await expect(page.getByRole("list", {name: "Trace"}).getByRole("listitem")).toHaveText(["Step 0: alice Initial", "Step 1: alice Moved"])

  const reads = api.log.filter(r => r.path === "/api/_trace")
  expect(reads.length).toBe(1)
  const tagged = value => encodeURIComponent(JSON.stringify(value))
  expect(reads[0].query).toBe(`?limit=${tagged({kind: "int", value: 50})}&initial=${tagged({kind: "bool", value: true})}`)
  expect(reads[0].query).toBe("?limit=%7B%22kind%22%3A%22int%22%2C%22value%22%3A50%7D&initial=%7B%22kind%22%3A%22bool%22%2C%22value%22%3Atrue%7D")

  const refused = async query => {
    const response = await page.request.get(api.url + "api/_trace" + query)
    return [response.status(), (await response.json()).code]
  }
  expect(await refused(reads[0].query + `&limit=${tagged({kind: "int", value: 1})}`)).toEqual([400, "bad-input"])
  expect(await refused(`?limit=${tagged({kind: "nat", value: 50})}&initial=${tagged({kind: "bool", value: true})}`)).toEqual([400, "bad-input"])
  expect(await refused("?limit=50&initial=true")).toEqual([400, "bad-input"])
  expect(await refused(`?limit=${tagged({kind: "text", value: "50"})}&initial=${tagged({kind: "bool", value: true})}`)).toEqual([400, "bad-input"])
  const last = await page.request.get(api.url + `api/_trace?limit=${tagged({kind: "int", value: 1})}&initial=${tagged({kind: "bool", value: false})}`)
  expect(await last.json()).toEqual([{step: 1, instance: "alice", event: "open", transition: "system:Ticket/operation:open/outcome:0", from: "Absent", to: "Open", outcome: "moved"}])
  await context.close()
})

// The console built from spec-model/2 (tests/golden/console-kinds-v2) in front of the stand-in of
// spec-service/4 at /v2/: a Choice names its closed set, so the member it gives is sent as
// {kind: member, type, name}, alone, as a list's item and as a map's key (records/spec-0.3.md).
test("on spec-service/4 a picked member is sent with its closed set, alone, in a list and as a map's key", async ({browser, api}) => {
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.goto(api.url + "v2/")
  const t1 = card(page, "t1")
  await expect(state(t1)).toHaveText("Open")
  await expect(t1.getByText("priority = Priority.Low", {exact: true})).toBeVisible()
  const posted = () => api.log.filter(r => r.method === "POST").map(r => ({path: r.path, args: JSON.parse(r.body).args}))
  const member = name => ({kind: "member", type: "Priority", name})
  const entries = scope => scope.locator(":scope > ol > li")
  const add = scope => scope.locator(":scope > button").click()

  const prioritize = form4(t1, "prioritize")
  await submit(prioritize, "prioritize", {actor: "ann", High: true})
  await expect(prioritize.getByRole("status")).toHaveText("Step 1: Open to Open")
  expect(posted().at(-1)).toEqual({path: "/v2/api/tickets/t1/prioritize", args: {actor: {kind: "string", value: "ann"}, priority: member("High")}})

  const plan = form4(t1, "plan")
  const levels = plan.getByRole("group", {name: "levels", exact: true})
  await add(levels)
  await add(levels)
  await entries(levels).nth(0).getByRole("radio", {name: "Low", exact: true}).check()
  await entries(levels).nth(1).getByRole("radio", {name: "High", exact: true}).check()
  await submit(plan, "plan", {actor: "ann"})
  await expect(plan.getByRole("status")).toHaveText("Step 2: Open to Open")
  expect(posted().at(-1).args.levels).toEqual({kind: "list", items: [member("Low"), member("High")]})

  const stock = form4(t1, "stock")
  const rates = stock.getByRole("group", {name: "rates", exact: true})
  await add(rates)
  await entries(rates).nth(0).getByRole("radio", {name: "High", exact: true}).check()
  await entries(rates).nth(0).getByLabel("rates value", {exact: true}).fill("1.25")
  await submit(stock, "stock", {actor: "ben"})
  await expect(stock.getByRole("status")).toHaveText("Step 3: Open to Open")
  expect(posted().at(-1).args).toEqual({
    actor: {kind: "string", value: "ben"},
    counts: {kind: "map", entries: []},
    rates: {kind: "map", entries: [{key: member("High"), value: {kind: "decimal", value: "1.25"}}]},
  })

  // The stand-in refuses a member without its closed set, as spec-service/4 does.
  const refused = await page.request.post(api.url + "v2/api/tickets/t1/prioritize",
    {data: {args: {actor: {kind: "string", value: "ann"}, priority: {kind: "member", name: "High"}}}})
  expect(refused.status()).toBe(400)
  await context.close()
})

// The studio's routes lie under /_/studio, outside api/ (records/console-design.md D67): the page
// calls the paths its route plans name, GET _/studio/types and GET _/studio/sim/{type}, each type's
// name one escaped segment, and nothing under api/.
test("a page whose routes lie under _/studio reads its types and each type's simulation there", async ({browser, api}) => {
  api.studio.types.push({name: "todo::Task"}, {name: "Gate"})
  api.studio.sims["todo::Task"] = {steps: 3, state: "Done"}
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  await page.goto(api.url + "studio.html")
  await expect(page.getByRole("heading", {name: "Studio", level: 1})).toBeVisible()
  const types = page.getByRole("list", {name: "Types"}).getByRole("listitem")
  await expect(types).toHaveCount(2)
  await expect(types.nth(0)).toContainText("todo::Task")
  await expect(types.nth(0)).toContainText("3 steps to Done")
  await expect(types.nth(1)).toContainText("Gate")
  const simulated = said((await queryMessages(page)).http, {status: 404, code: "unknown-type", error: "no type Gate"})
  await expect(types.nth(1).getByRole("status")).toHaveText("Could not simulate Gate: " + simulated)
  const calls = api.log.filter(r => !r.path.endsWith(".html") && !r.path.startsWith("/app.")).map(r => `${r.method} ${r.path}`)
  expect(calls.sort()).toEqual(["GET /_/studio/sim/Gate", "GET /_/studio/sim/todo%3A%3ATask", "GET /_/studio/types"])
  expect(errors).toEqual([])
  await context.close()
})

// An action reads again what its uses name in `after` (records/console-design.md D207): the list, then
// the rows that still stand. A row it drops is not read, also when the action ends while the list's
// read is open and the row still shows.
test("an action reads the list again, then each row that stays, and never a row it drops", async ({page, api}) => {
  for (const name of ["Door", "Gate", "Lamp", "Task"]) {
    api.studio.types.push({name})
    api.studio.sims[name] = {steps: 2, state: "Open"}
  }
  const types = page.getByRole("list", {name: "Types"}).getByRole("listitem")
  const forget = page.getByRole("button", {name: "Forget the first type"})
  const calls = method => api.log.filter(r => r.method === method).map(r => r.path.replace("/_/studio/", ""))
  await page.goto(api.url + "studio.html")
  await expect(page.getByText("2 steps to Open")).toHaveCount(4)

  api.log.length = 0
  await forget.click()
  await expect(types).toHaveCount(3)
  await expect.poll(() => calls("GET")).toEqual(["types", "sim/Gate", "sim/Lamp", "sim/Task"])

  api.log.length = 0
  const held = []
  let holding = true
  await page.route("**/_/studio/types", route => holding ? void held.push(route) : route.continue())
  for (const presses of [1, 2]) {
    await forget.click()
    await expect.poll(() => calls("POST")).toHaveLength(presses)
    await expect(forget).toBeEnabled()
  }
  await expect(types).toHaveCount(3)
  holding = false
  expect(held).toHaveLength(1)
  await held[0].continue()
  await expect(types).toHaveCount(1)
  await expect.poll(() => calls("GET")).toEqual(["types", "types", "sim/Task"])
})

test("run errors: a read names a field in error by name, a step stopped with one shows it by name", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await expect(state(t1)).toHaveText("Absent")
  await expect(value(t1, "points", "0")).toBeVisible()

  api.failing.runErrors = {t1: {points: "number-overflow"}}
  await a.clock.runFor(2000)
  await expect(value(t1, "points", "run error number-overflow")).toBeVisible()
  await expect(value(t1, "points", "0")).toHaveCount(0)
  await expect(value(t1, "title", "empty")).toBeVisible()
  await expect(value(card(a, "t2"), "points", "0")).toBeVisible()

  api.failing.runError = "number-overflow"
  const open = await form(t1, "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  const stopped = {status: 500, code: "run-error", error: 'event "open" at instance "t1" stopped with a run error'}
  await expect(open.getByRole("status")).toHaveText("Run error number-overflow: " + said((await formMessages(a)).http, stopped))
  await expect(state(t1)).toHaveText("Absent")

  api.failing.runError = null
  api.failing.runErrors = {}
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(t1)).toHaveText("Open")
  await expect(value(t1, "points", "0")).toBeVisible()
  await expect(t1.getByText(/run error/i)).toHaveCount(0)
})

// The service spec 0078078 builds, the Go service, ends a step or a read that stops with a run error
// in a panic that closes the connection (run.md rev 5, The Go service): the page names no run error
// then, since it gets none, but shows the failure as one and keeps the last values; nothing is
// dropped silently.
test("a run error the Go service ends in a panic shows as a failure and keeps the last values", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await expect(state(t1)).toHaveText("Absent")
  api.failing.panic = true
  await a.clock.runFor(2000)
  await expect(a.getByText(startOf("Could not read api/tickets: ", (await queryMessages(a)).network))).toBeVisible()
  await expect(state(t1)).toHaveText("Absent")
  await expect(value(t1, "points", "0")).toBeVisible()

  const open = await form(t1, "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText(notKnown(await formMessages(a), "network"))
  await expect(state(t1)).toHaveText("Absent")

  api.failing.panic = false
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read api\/tickets/)).toHaveCount(0)
})

// The answer to a POST is lost on its way back: the service took the step and the page cannot know it
// (run.md rev 5, Retries; records/console-design.md D208). The page sends the request once, also for
// two clicks in one turn, says that the outcome is not known and keeps what the person entered. While
// the reads are lost too, a press reads and sends nothing. After a read the same entries go out under
// the key of the lost request, whose answer the service kept: the step is not taken twice, and the
// form says whose answer it shows. The next press is a request of its own.
test("after a lost answer no press sends before a read, and the same request takes no second step", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const comment = await form(t1, "comment")
  const press = comment.getByRole("button", {name: "comment", exact: true})
  const told = comment.getByRole("status")
  const messages = await formMessages(a)
  const comments = () => api.steps.filter(line => line.event === "comment").length
  const keys = () => api.log.filter(r => r.path.endsWith("/comment")).map(r => r.headers["idempotency-key"])
  await a.route("**/api/tickets/t1/comment", async route => {
    await route.fetch()
    await route.abort("connectionreset")
  })
  let reads = 0
  await a.route("**/api/tickets", route => {
    reads += 1
    return route.abort("connectionreset")
  })
  await fill(comment, {actor: "ann"})
  await press.evaluate(button => {
    button.click()
    button.click()
  })
  await expect(told).toHaveText(notKnown(messages, "network"))
  await expect(a.getByText(startOf("Could not read api/tickets: ", (await queryMessages(a)).network))).toBeVisible()
  await expect(comment.getByLabel("actor", {exact: true})).toHaveValue("ann")
  await a.unroute("**/api/tickets/t1/comment")
  const before = reads
  await press.click()
  await expect.poll(() => reads).toBeGreaterThan(before)
  await expect(told).toHaveText(notKnown(messages, "network"))
  expect([keys().length, comments()]).toEqual([1, 1])

  await a.unroute("**/api/tickets")
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read api\/tickets/)).toHaveCount(0)
  await press.click()
  await expect(told).toHaveCount(2)
  expect([keys().length, new Set(keys()).size, comments()]).toEqual([2, 1, 1])
  await expect(told).toHaveText([said(messages.repeated), "Step 2: Open to Open"])

  await press.click()
  await expect(told).toHaveText(["Step 3: Open to Open"])
  expect([keys().length, new Set(keys()).size, comments()]).toEqual([3, 2, 2])
})

// Other entries after the read are a request of their own. A key the service calls expired says
// nothing about the lost request either: the page drops it, and after a read the next press takes a
// new one. The title of the other ticket shows when the read after an answer has arrived.
test("after a lost answer other entries take a new key, and so does a press after an expired one", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const comment = await form(t1, "comment")
  const press = comment.getByRole("button", {name: "comment", exact: true})
  const messages = await formMessages(a)
  const keys = []
  const answers = [
    route => route.abort("connectionreset"),
    route => route.fulfill({status: 502, contentType: "text/html", body: "<p>Bad gateway</p>"}),
    route => route.fulfill({status: 422, json: {code: "key-expired", error: "outside the window", time: Date.now()}}),
    route => route.continue(),
  ]
  await a.route("**/api/tickets/t1/comment", route => {
    keys.push(route.request().headers()["idempotency-key"])
    return answers.shift()(route)
  })
  for (const [actor, cause] of [["ann", "network"], ["ben", "httpText"], ["ben", "http"]]) {
    const title = `read after request ${keys.length + 1}`
    api.collections.tickets.instances[1].values.title.value = title
    await fill(comment, {actor})
    await press.click()
    await expect(comment.getByRole("status")).toHaveText(notKnown(messages, cause))
    await expect(value(card(a, "t2"), "title", title)).toBeVisible()
  }
  await press.click()
  await expect(comment.getByRole("status")).toHaveText(["Step 2: Open to Open"])
  expect(keys.map(key => keys.indexOf(key))).toEqual([0, 1, 1, 3])
})

test("only the API's list and event paths leave the page, one list read per poll", async ({actors: [a, b], api}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  await expect(state(card(b, "t1"))).toHaveText("Absent")
  const reads = () => api.log.filter(r => r.method === "GET" && r.path === "/api/tickets").length
  expect(reads()).toBe(2)
  const polled = a.waitForResponse(response => response.url().endsWith("/api/tickets"))
  await a.clock.runFor(2000)
  await polled
  expect(reads()).toBe(3)
  await submit(await form(card(a, "t1"), "open"), "open", {actor: "ann", title: "x"})
  await expect(state(card(a, "t1"))).toHaveText("Open")
  expect(reads()).toBe(4)
  for (const r of api.log) {
    const ok = r.method === "GET"
      ? ["/", "/app.css", "/app.js", "/api/tickets", "/api/notes"].includes(r.path)
      : /^\/api\/tickets\/[^/]+\/[^/]+$/.test(r.path)
    expect(ok, `${r.method} ${r.path}`).toBe(true)
  }
})

test("every control has an accessible name and answers are status regions", async ({actors: [a]}) => {
  const t1 = card(a, "t1")
  for (const label of ["actor", "title"]) await expect((await form(t1, "open")).getByLabel(label, {exact: true})).toHaveCount(1)
  await expect((await form(t1, "open")).getByLabel("title", {exact: true})).not.toHaveAttribute("required", "")
  // The other events leave Open (records/console-design.md D116).
  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  for (const [event, labels] of [["estimate", ["actor", "points", "urgent"]], ["quote", ["actor", "cost", "effort"]], ["prioritize", ["actor", "Low", "High"]]]) {
    for (const label of labels) await expect((await form(t1, event)).getByLabel(label, {exact: true})).toHaveCount(1)
  }
  await expect((await form(t1, "estimate")).getByLabel("points", {exact: true})).toHaveAttribute("inputmode", "numeric")
  await expect((await form(t1, "prioritize")).getByLabel("High", {exact: true})).toHaveAttribute("required", "")
  await expect(a.getByRole("radio", {name: "Ticket"})).toBeChecked()
})

// An instance's events follow its state (records/console-design.md D116): a closed event shows only
// where a transition on it, refused or not, leaves the instance's state, the first shown is the
// primary action on the accent, and an open one stays with its answer once its event leaves the
// state, saying why it no longer applies.
test("an instance's events follow its state, the first shown is primary, and an open one keeps its answer", async ({actors: [a]}) => {
  const t1 = card(a, "t1")
  const shown = t1.locator(".kit-actions > details").filter({visible: true}).locator(":scope > summary")
  const background = locator => locator.evaluate(e => getComputedStyle(e).backgroundColor)
  const accent = await background(t1.locator("button.kit-submit").first())
  await expect(state(t1)).toHaveText("Absent")
  // A state takes its tone from the console's mapping (records/console-design.md D119).
  await expect(state(t1)).toHaveAttribute("data-tone", "neutral")
  await expect(shown).toHaveText(["open"])
  await a.mouse.move(0, 0)
  expect(await background(shown.first())).toBe(accent)

  const open = await form(t1, "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  await expect(state(t1)).toHaveAttribute("data-tone", "ok")
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(open.getByText("No transition on open from Open", {exact: true})).toBeVisible()
  await expect(shown).toHaveText(["open", "estimate", "quote", "comment", "plan", "stock", "prioritize", "close"])
  await t1.locator("summary", {hasText: /^open$/}).click()
  await expect(shown).toHaveText(["estimate", "quote", "comment", "plan", "stock", "prioritize", "close"])
  await a.mouse.move(0, 0)
  expect(await background(shown.first())).toBe(accent)
  expect(await background(shown.nth(1))).not.toBe(accent)
})

// Each event's disclosure in an instance card is named by its event and its instance
// (records/console-design.md D152): the group and its summary take the name `<event> <instance>`, the
// message disclosureName of EventForm, while the summary shows the event alone, so the cards'
// disclosures differ in a screen reader's list; a role query by the exact name finds each.
test("each event's disclosure is named by its event and its instance, its summary showing the event", async ({actors: [a]}) => {
  for (const id of ["t1", "t2"]) {
    const open = a.getByRole("group", {name: `open ${id}`, exact: true})
    await expect(open).toHaveCount(1)
    await expect(open.locator(":scope > summary")).toHaveText("open")
    await expect(open.locator(":scope > summary")).toHaveAccessibleName(`open ${id}`)
    await expect(card(a, id).locator("details").filter({visible: true})).toHaveCount(1)
  }
  await expect(a.getByRole("group", {name: "open", exact: true})).toHaveCount(0)
  await submit(await form(card(a, "t1"), "open"), "open", {actor: "ann", title: "Fix login"})
  for (const event of ["open", "estimate", "quote", "comment", "plan", "stock", "prioritize", "close"]) {
    const group = a.getByRole("group", {name: `${event} t1`, exact: true})
    await expect(group).toHaveCount(1)
    await expect(group.locator(":scope > summary")).toHaveText(event)
    await expect(group.locator(":scope > summary")).toHaveAccessibleName(`${event} t1`)
  }
  await expect(a.getByRole("group", {name: "estimate t2", exact: true})).toHaveCount(0)
})

// A value shows by its kind (records/console-design.md D117): a list as one chip per item, a flag as
// a chip, an empty text as the muted note the console names, any other value as its text.
test("a list shows as chips, a flag as a chip and an empty text as a muted note", async ({actors: [a]}) => {
  const t1 = card(a, "t1")
  const group = name => t1.locator("dl > div").filter({has: a.locator("dt").getByText(name, {exact: true})})
  await expect(group("owners").locator("dd")).toHaveText(["ann", "ben"])
  await expect(group("owners").locator("dd.kit-property-chip")).toHaveCount(2)
  await expect(group("urgent").locator("dd.kit-property-chip")).toHaveText("false")
  await expect(group("title").locator("dd.kit-property-note")).toHaveText("empty")
  await expect(group("cost").locator("dd")).toHaveText("0.0")
  await expect(group("priority").locator("dd")).toHaveText("Low")
  const [ann, ben] = [await group("owners").locator("dd").nth(0).boundingBox(), await group("owners").locator("dd").nth(1).boundingBox()]
  expect(ben.y).toBe(ann.y)
  expect(ben.x).toBeGreaterThan(ann.x + ann.width)

  await submit(await form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(group("title").locator("dd")).toHaveText("Fix login")
  await expect(group("title").locator("dd.kit-property-note")).toHaveCount(0)
})

// An event's form lies in a disclosure, closed at first (records/console-design.md D110): its summary
// opens it from the keyboard and keeps the focus, the form follows it in the tab order, a poll leaves
// it open with its draft, and the summary closes it again. The refusals the event may answer show in
// the opened form, not on the card.
test("an event's disclosure opens and closes from the keyboard, keeps its focus and stays open through a poll", async ({actors: [a]}) => {
  const t1 = card(a, "t1")
  const summary = t1.locator("summary", {hasText: /^open$/})
  const open = t1.getByRole("form", {name: "open", exact: true})
  await expect(state(t1)).toHaveText("Absent")
  await expect(open).toHaveCount(0)
  await expect(t1.getByText("NotOwner", {exact: true}).filter({visible: true})).toHaveCount(0)
  await summary.focus()
  await a.keyboard.press("Enter")
  await expect(open).toBeVisible()
  await expect(summary).toBeFocused()
  await expect(open.getByText("NotOwner", {exact: true})).toBeVisible()
  await a.keyboard.press("Tab")
  const actor = open.getByLabel("actor", {exact: true})
  await expect(actor).toBeFocused()
  await a.keyboard.type("ann")
  await a.clock.runFor(2000)
  await expect(open).toBeVisible()
  await expect(actor).toHaveValue("ann")
  await expect(actor).toBeFocused()
  await summary.focus()
  await a.keyboard.press("Space")
  await expect(open).toHaveCount(0)
  await expect(summary).toBeFocused()
  await a.keyboard.press("Enter")
  await expect(actor).toHaveValue("ann")
})

test("every element's ID is unique once the instances are shown", async ({actors: [a]}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  const ids = await a.locator("[id]").evaluateAll(elements => elements.map(e => e.id))
  expect(ids).toContain("console.main.types.Ticket.type.screen.live.instances.t1.instance.head.state")
  expect(ids.filter((id, i) => ids.indexOf(id) !== i)).toEqual([])
})

test("without JavaScript the page shows its production content and no live part", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(api.url)
  await expect(page.getByRole("heading", {name: "Service console", level: 1})).toBeVisible()
  await expect(page.getByRole("radio", {name: "Ticket"})).toBeChecked()
  await expect(page.getByRole("radio", {name: "Note"})).not.toBeChecked()

  const ticket = page.locator('[id="console.main.types.Ticket.type.screen"]')
  await expect(ticket.getByRole("heading", {name: "Ticket", level: 2})).toBeVisible()
  await expect(ticket.getByRole("list", {name: "Fields"}).getByRole("listitem")).toHaveCount(7)
  await expect(field(ticket, "owners", "List<Text>")).toBeVisible()
  await expect(ticket.getByRole("list", {name: "States"}).getByRole("listitem")).toHaveText(["Absent", "Open", "Closed"])
  await ticket.locator("summary", {hasText: /^Transitions$/}).click()
  await expect(ticket.getByRole("table").getByRole("row").filter({has: page.getByRole("cell")})).toHaveCount(17)
  await expect(field(ticket, "effort", "Duration")).toBeVisible()
  await expect(ticket.getByRole("row", {name: "Absent open Absent EmptyTitle", exact: true})).toBeVisible()

  await expect(page.getByRole("list", {name: "api/tickets"})).toHaveCount(0)
  await expect(page.getByRole("form")).toHaveCount(0)
  await expect(page.getByRole("status")).toHaveCount(0)

  await page.locator("label", {hasText: /^Note$/}).click()
  await expect(page.getByRole("radio", {name: "Note"})).toBeChecked()
  const note = page.locator('[id="console.main.types.Note.type.screen"]')
  await expect(note.getByRole("heading", {name: "Note", level: 2})).toBeVisible()
  await expect(field(note, "pinned", "Bool")).toBeVisible()
  await expect(ticket.getByRole("heading", {name: "Ticket", level: 2})).toBeHidden()

  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

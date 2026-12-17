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
const form = (scope, event) => scope.getByRole("form", {name: event, exact: true})
const state = scope => scope.locator('[id$=".head.state"]')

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

  const open = form(card(a, "t1"), "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(card(a, "t1"))).toHaveText("Open")
  await expect(card(a, "t1").getByText('title = "Fix login"')).toBeVisible()

  await expect(state(card(b, "t1"))).toHaveText("Absent")
  await b.clock.runFor(2000)
  await expect(state(card(b, "t1"))).toHaveText("Open")
  await expect(card(b, "t1").getByText('title = "Fix login"')).toBeVisible()

  const estimate = form(card(b, "t1"), "estimate")
  await submit(estimate, "estimate", {actor: "carl", points: "3", urgent: true})
  await expect(estimate.getByRole("status")).toHaveText("Step 2: refusal NotOwner")

  const prioritize = form(card(a, "t1"), "prioritize")
  await submit(prioritize, "prioritize", {actor: "ben", High: true})
  await expect(prioritize.getByRole("status")).toHaveText("Step 3: Open to Open")
  await expect(state(card(b, "t1"))).toHaveText("Open")
  await expect(card(b, "t1").getByText("priority = High")).toHaveCount(0)
  await b.clock.runFor(2000)
  await expect(card(b, "t1").getByText("priority = High")).toBeVisible()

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
  await submit(form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const quote = form(t1, "quote")
  const cost = quote.getByLabel("cost", {exact: true})
  const effort = quote.getByLabel("effort", {exact: true})
  const send = () => quote.getByRole("button", {name: "quote", exact: true}).click()
  const messages = quote.getByRole("alert")
  const posts = () => api.log.filter(r => r.method === "POST")
  const decimalForm = "write digits, optionally a point and digits, such as 12.5"
  const durationForm = "write a natural number and its unit ms, s, m or h, such as 90m"

  await expect(messages).toHaveCount(0)
  for (const [values, shown] of [
    [{actor: "ann", cost: "1.2.3", effort: "-5s"}, [`cost: "1.2.3" is no decimal; ${decimalForm}`, 'effort: "-5s" is negative; a duration is 0 or more']],
    [{cost: "", effort: "90"}, [`cost: no decimal given; ${decimalForm}`, `effort: "90" is no duration; ${durationForm}`]],
    [{cost: "-0.5", effort: ""}, ['cost: "-0.5" is negative; a decimal is 0 or more', `effort: no duration given; ${durationForm}`]],
    [{cost: "0.0000000001", effort: "9223372036854775808ms"}, ['cost: "0.0000000001" has more than 9 digits after the point', 'effort: "9223372036854775808ms" is above 9223372036854775807ms']],
    [{cost: "9223372036.854775808", effort: "1.5h"}, ['cost: "9223372036.854775808" is above 9223372036.854775807', `effort: "1.5h" is no duration; ${durationForm}`]],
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
  await expect(messages).toHaveText(['effort: "1.5h" is no duration; ' + durationForm])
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
  await expect(t1.getByText("cost = 12.5", {exact: true})).toBeVisible()
  await expect(t1.getByText("effort = 9223372036854000000ms", {exact: true})).toBeVisible()
  await b.clock.runFor(2000)
  await expect(card(b, "t1").getByText("cost = 12.5", {exact: true})).toBeVisible()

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
  await expect(t1.getByText("effort = 5400000ms", {exact: true})).toBeVisible()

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
  await submit(form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const comment = form(t1, "comment")
  const send = () => comment.getByRole("button", {name: "comment", exact: true}).click()
  const posts = () => api.log.filter(r => r.method === "POST")
  const remark = comment.getByRole("checkbox", {name: "remark", exact: true})
  const budget = comment.getByRole("checkbox", {name: "budget", exact: true})
  const budgetValue = comment.getByLabel("budget value", {exact: true})
  const decimalForm = "write digits, optionally a point and digits, such as 12.5"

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
  await expect(comment.getByRole("alert")).toHaveText([`budget value: "1.2.3" is no decimal; ${decimalForm}`])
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
  await submit(form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const plan = form(t1, "plan")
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
  await expect(plan.getByRole("alert")).toHaveText(['costs item 1 item 2: "1.2.3" is no decimal; write digits, optionally a point and digits, such as 12.5'])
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
  await submit(form(t1, "open"), "open", {actor: "ann", title: "Fix login"})
  await expect(state(t1)).toHaveText("Open")
  const stock = form(t1, "stock")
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
  const message = 'counts: the key "milk" is given twice, in entries 1 and 3; a map\'s keys are distinct'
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
  await expect(stock.getByRole("alert")).toHaveText(["rates: the key High is given twice, in entries 1 and 2; a map's keys are distinct"])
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

test("an event refused by the machine, a type without a machine and an event without inputs", async ({actors: [a]}) => {
  const open = form(card(a, "t2"), "open")
  await submit(open, "open", {actor: "ann", title: ""})
  await expect(open.getByRole("status")).toHaveText("Step 1: refusal EmptyTitle")
  const close = form(card(a, "t2"), "close")
  await close.getByRole("button", {name: "close", exact: true}).click()
  await expect(close.getByRole("status")).toHaveText("Step 2: Refused in state Absent")

  await a.locator("label", {hasText: /^Note$/}).click()
  const note = card(a, "n1")
  await expect(note.getByText('text = "first"')).toBeVisible()
  const write = form(note, "write")
  await submit(write, "write", {text: "second", pinned: true})
  await expect(write.getByRole("status")).toHaveText(/^Step 3: Refused in state\s*$/)
})

test("a draft survives the polls that reload its list, with its focus", async ({actors: [a, b]}) => {
  const title = form(card(a, "t2"), "open").getByLabel("title", {exact: true})
  await title.fill("half a title")
  await submit(form(card(b, "t1"), "open"), "open", {actor: "ben", title: "From B"})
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
  await expect(a.getByText("Could not read tickets: HTTP 503: busy: the queue is full")).toBeVisible()
  await expect(state(card(a, "t1"))).toHaveText("Absent")

  api.failing.post = true
  const open = form(card(a, "t1"), "open")
  await submit(open, "open", {actor: "ann", title: "x"})
  await expect(open.getByRole("status")).toHaveText("Request failed: HTTP 503: store-failed: the store failed")

  api.failing.get = false
  api.failing.post = false
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read tickets/)).toHaveCount(0)
})

test("an answer that lists an instance twice fails the read by the identity of its type and keeps the last values", async ({actors: [a], api}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  api.failing.twice = "t1"
  await a.clock.runFor(2000)
  await expect(a.getByText('Could not read tickets: bad answer: List<ui::ServiceInstance>: the check `identity(name)` of ui::ServiceInstance fails: items 1 and 2 share "t1"')).toBeVisible()
  await expect(card(a, "t1")).toHaveCount(1)
  await expect(state(card(a, "t1"))).toHaveText("Absent")

  api.failing.twice = null
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read tickets/)).toHaveCount(0)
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

  api.trace.push({step: 1, instance: "alice", event: "open", from: "Absent", to: "Open", outcome: "moved"})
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
  expect(api.log.filter(r => r.path.startsWith("/api/")).map(r => `${r.method} ${r.path}`)).toEqual(Array(3).fill("GET /api/trace"))
  await context.close()
})

test("a live source sends its query parameters as percent-encoded tagged values, which the server checks", async ({browser, api}) => {
  api.trace.push(
    {step: 0, instance: "alice", event: "", from: "Absent", to: "Absent", outcome: "initial"},
    {step: 1, instance: "alice", event: "open", from: "Absent", to: "Open", outcome: "moved"},
  )
  const context = await browser.newContext()
  const page = await context.newPage()
  await page.clock.install()
  await page.goto(api.url + "trace.html")
  await expect(page.getByRole("heading", {name: "Session trace", level: 1})).toBeVisible()
  await expect(page.getByText("The last 50 steps", {exact: true})).toBeVisible()
  await expect(page.getByRole("list", {name: "Trace"}).getByRole("listitem")).toHaveText(["Step 0: alice Initial", "Step 1: alice Moved"])

  const reads = api.log.filter(r => r.path === "/api/trace")
  expect(reads.length).toBe(1)
  const tagged = value => encodeURIComponent(JSON.stringify(value))
  expect(reads[0].query).toBe(`?limit=${tagged({kind: "nat", value: 50})}&initial=${tagged({kind: "bool", value: true})}`)
  expect(reads[0].query).toBe("?limit=%7B%22kind%22%3A%22nat%22%2C%22value%22%3A50%7D&initial=%7B%22kind%22%3A%22bool%22%2C%22value%22%3Atrue%7D")

  const refused = async query => {
    const response = await page.request.get(api.url + "api/trace" + query)
    return [response.status(), (await response.json()).code]
  }
  expect(await refused(reads[0].query + `&limit=${tagged({kind: "nat", value: 1})}`)).toEqual([400, "bad-input"])
  expect(await refused("?limit=50&initial=true")).toEqual([400, "bad-input"])
  expect(await refused(`?limit=${tagged({kind: "text", value: "50"})}&initial=${tagged({kind: "bool", value: true})}`)).toEqual([400, "bad-input"])
  const last = await page.request.get(api.url + `api/trace?limit=${tagged({kind: "nat", value: 1})}&initial=${tagged({kind: "bool", value: false})}`)
  expect(await last.json()).toEqual([{step: 1, instance: "alice", event: "open", from: "Absent", to: "Open", outcome: "moved"}])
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
  await expect(types.nth(1).getByRole("status")).toHaveText("Could not simulate Gate: HTTP 404: unknown-type: no type Gate")
  const calls = api.log.filter(r => !r.path.endsWith(".html") && !r.path.startsWith("/app.")).map(r => `${r.method} ${r.path}`)
  expect(calls.sort()).toEqual(["GET /_/studio/sim/Gate", "GET /_/studio/sim/todo%3A%3ATask", "GET /_/studio/types"])
  expect(errors).toEqual([])
  await context.close()
})

test("run errors: a read names a field in error by name, a step stopped with one shows it by name", async ({actors: [a], api}) => {
  const t1 = card(a, "t1")
  await expect(state(t1)).toHaveText("Absent")
  await expect(t1.getByText("points = 0", {exact: true})).toBeVisible()

  api.failing.runErrors = {t1: {points: "number-overflow"}}
  await a.clock.runFor(2000)
  await expect(t1.getByText("points: run error number-overflow", {exact: true})).toBeVisible()
  await expect(t1.getByText("points = 0", {exact: true})).toHaveCount(0)
  await expect(t1.getByText('title = ""', {exact: true})).toBeVisible()
  await expect(card(a, "t2").getByText("points = 0", {exact: true})).toBeVisible()

  api.failing.runError = "number-overflow"
  const open = form(t1, "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status"))
    .toHaveText('Run error number-overflow: HTTP 500: run-error: event "open" at instance "t1" stopped with a run error')
  await expect(state(t1)).toHaveText("Absent")

  api.failing.runError = null
  api.failing.runErrors = {}
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText("Step 1: Absent to Open")
  await expect(state(t1)).toHaveText("Open")
  await expect(t1.getByText("points = 0", {exact: true})).toBeVisible()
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
  await expect(a.getByText(/^Could not read tickets: network: /)).toBeVisible()
  await expect(state(t1)).toHaveText("Absent")
  await expect(t1.getByText("points = 0", {exact: true})).toBeVisible()

  const open = form(t1, "open")
  await submit(open, "open", {actor: "ann", title: "Fix login"})
  await expect(open.getByRole("status")).toHaveText(/^Request failed: network: /)
  await expect(state(t1)).toHaveText("Absent")

  api.failing.panic = false
  await a.clock.runFor(2000)
  await expect(a.getByText(/^Could not read tickets/)).toHaveCount(0)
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
  await submit(form(card(a, "t1"), "open"), "open", {actor: "ann", title: "x"})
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
  for (const [event, labels] of [["open", ["actor", "title"]], ["estimate", ["actor", "points", "urgent"]], ["quote", ["actor", "cost", "effort"]], ["prioritize", ["actor", "Low", "High"]]]) {
    for (const label of labels) await expect(form(t1, event).getByLabel(label, {exact: true})).toHaveCount(1)
  }
  await expect(form(t1, "estimate").getByLabel("points", {exact: true})).toHaveAttribute("inputmode", "numeric")
  await expect(form(t1, "prioritize").getByLabel("High", {exact: true})).toHaveAttribute("required", "")
  await expect(form(t1, "open").getByLabel("title", {exact: true})).not.toHaveAttribute("required", "")
  await expect(a.getByRole("radio", {name: "Ticket"})).toBeChecked()
})

test("every element's ID is unique once the instances are shown", async ({actors: [a]}) => {
  await expect(state(card(a, "t1"))).toHaveText("Absent")
  const ids = await a.locator("[id]").evaluateAll(elements => elements.map(e => e.id))
  expect(ids).toContain("console.types.Ticket.type.screen.live.instances.t1.instance.head.state")
  expect(ids.filter((id, i) => ids.indexOf(id) !== i)).toEqual([])
})

test("without JavaScript the page shows its production content and no live part", async ({browser, api}) => {
  const context = await browser.newContext({javaScriptEnabled: false})
  const page = await context.newPage()
  await page.goto(api.url)
  await expect(page.getByRole("heading", {name: "Service console", level: 1})).toBeVisible()
  await expect(page.getByRole("radio", {name: "Ticket"})).toBeChecked()
  await expect(page.getByRole("radio", {name: "Note"})).not.toBeChecked()

  const ticket = page.locator('[id="console.types.Ticket.type.screen"]')
  await expect(ticket.getByRole("heading", {name: "Ticket", level: 2})).toBeVisible()
  await expect(ticket.getByRole("list", {name: "Fields"}).getByRole("listitem")).toHaveCount(7)
  await expect(ticket.getByText("owners: List<Text>", {exact: true})).toBeVisible()
  await expect(ticket.getByRole("list", {name: "States"}).getByRole("listitem")).toHaveText(["Absent", "Open", "Closed"])
  await expect(ticket.getByRole("list", {name: "Transitions"}).getByRole("listitem")).toHaveCount(17)
  await expect(ticket.getByText("effort: Duration", {exact: true})).toBeVisible()
  await expect(ticket.getByText("Absent to Absent on open, refused EmptyTitle", {exact: true})).toBeVisible()

  await expect(page.getByRole("list", {name: "tickets"})).toHaveCount(0)
  await expect(page.getByRole("form")).toHaveCount(0)
  await expect(page.getByRole("status")).toHaveCount(0)

  await page.locator("label", {hasText: /^Note$/}).click()
  await expect(page.getByRole("radio", {name: "Note"})).toBeChecked()
  const note = page.locator('[id="console.types.Note.type.screen"]')
  await expect(note.getByRole("heading", {name: "Note", level: 2})).toBeVisible()
  await expect(note.getByText("pinned: Bool", {exact: true})).toBeVisible()
  await expect(ticket.getByRole("heading", {name: "Ticket", level: 2})).toBeHidden()

  expect(api.log.filter(r => r.path.startsWith("/api/"))).toEqual([])
  await context.close()
})

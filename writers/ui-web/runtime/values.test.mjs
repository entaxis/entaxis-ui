// The tagged values of spec-model/2 beside those of spec-model/1 (records/spec-0.3.md): their
// canonical text, the type-directed decoder and encoder, a draft's values in a body, a use's model
// and the page's unknown text. The values and their texts are writers/fixtures/plugin4/values.json,
// which writers/ui-web/tests/plugin4.rs holds to the Value and V1Value definitions of spec's
// schemas/4/spec-model.schema.json; the states and lines of real simulations are sim-v2-todo.json and
// sim-v2-kinds.json.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  HttpError, MODEL1, MODEL2, Member, Tagged, Unknown, ValueError, buildRequest, canonical, decodeAnswer, decodeJson,
  decodeValue, draftOf, encodeValue, equal, parseJson, queryString, requestBody, runErrorOf, same, seconds,
  stringifyJson, tagged, textOf,
} from "./app.js"

const fixture = name => new URL(`../../fixtures/plugin4/${name}`, import.meta.url)
// Read as the runtime reads an answer: an integer beyond 2^53 - 1 as a bigint.
const VALUES = parseJson(readFileSync(fixture("values.json"), "utf8"))
const SIM = parseJson(readFileSync(fixture("sim-v2-todo.json"), "utf8"))
const KINDS_SIM = parseJson(readFileSync(fixture("sim-v2-kinds.json"), "utf8"))
const V2 = {model: MODEL2, unknown: "unknown"}
const named = (name, ...args) => ({kind: "named", name, args})

test("each value of spec-model/2 has the canonical text contracts §1 writes", () => {
  const kinds = new Set()
  for (const {text, value} of VALUES.model2) {
    assert.equal(canonical(value, MODEL2), text, stringifyJson(value))
    kinds.add(value.kind)
  }
  assert.deepEqual([...kinds].sort(), ["bool", "decimal", "duration", "int", "list", "map", "member", "null", "number", "record", "ref", "string", "time"])
})

test("each value of spec-model/1 keeps its canonical text", () => {
  for (const {text, value} of VALUES.model1) assert.equal(canonical(value), text, stringifyJson(value))
})

test("a value the schema refuses is no value of spec-model/2, and the other model's value is refused by name", () => {
  for (const {value, why} of VALUES.invalid2) assert.throws(() => canonical(value, MODEL2), ValueError, why)
  for (const {value} of VALUES.model2.filter(v => !["bool", "member", "ref", "list"].includes(v.value.kind))) {
    assert.throws(() => canonical(value, MODEL1), /not a value of spec-model\/1/)
  }
  assert.throws(() => canonical({kind: "nat", value: 7}, MODEL2), /is no value of spec-model\/2/)
})

test("a Value field of an answer of a use on spec-model/2 holds the value and shows its text", () => {
  const types = {Entry: {fields: [{name: "value", type: named("Value"), required: true}]}}
  for (const {text, value} of VALUES.model2) {
    const entry = decodeAnswer(types, "Entry", {value}, [], V2)
    assert.ok(entry.value instanceof Tagged)
    assert.equal(entry.value.model, MODEL2)
    assert.equal(textOf(entry.value), text)
  }
  // The same answer read as spec-model/1 refuses spec-model/2's kinds.
  assert.throws(() => decodeAnswer(types, "Entry", {value: {kind: "int", value: 1}}), /Entry field value: not a value of spec-model\/1/)
})

test("an unknown value of spec-model/2 (JSON null) shows as the page's unknown text, and compares as unknown", () => {
  const types = {Entry: {fields: [{name: "value", type: named("Value"), required: true}]}}
  const entry = decodeAnswer(types, "Entry", {value: null}, [], {model: MODEL2, unknown: "nicht bekannt"})
  assert.ok(entry.value instanceof Unknown)
  assert.equal(textOf(entry.value), "nicht bekannt")
  assert.equal(same(entry.value, new Tagged({kind: "null"}, MODEL2)), undefined)
  // On spec-model/1 a JSON null is no value, as before.
  assert.throws(() => decodeAnswer(types, "Entry", {value: null}), ValueError)
  // The known absent value is spec-model/2's null, a value of its own.
  assert.equal(textOf(decodeJson({kind: "null"}, named("Value"), {}, "v", [], V2)), "null")
})

test("two tagged values are equal by model and canonical text", () => {
  const a = new Tagged({kind: "string", value: "a"}, MODEL2)
  assert.equal(same(a, new Tagged({kind: "string", value: "a"}, MODEL2)), true)
  assert.equal(same(a, new Tagged({kind: "string", value: "b"}, MODEL2)), false)
  assert.equal(same(new Tagged({kind: "text", value: "a"}), a), false)
  assert.equal(equal(new Tagged({kind: "int", value: 7}, MODEL2), new Tagged({kind: "int", value: 7, natural: false}, MODEL2)), true)
})

// The type of each kind of spec-model/2, with a plain JavaScript form and its tagged value.
const KINDS = [
  [named("Bool"), true, {kind: "bool", value: true}],
  [named("Int"), -7, {kind: "int", value: -7}],
  [named("Int"), 9223372036854775807n, {kind: "int", value: 9223372036854775807n}],
  [named("Natural"), 7, {kind: "int", value: 7, natural: true}],
  [named("Number"), 1.5, {kind: "number", value: 1.5}],
  [named("decimal"), "-1.50", {kind: "decimal", value: "-1.50"}],
  [named("String"), "tea", {kind: "string", value: "tea"}],
  [named("Path"), "a/b", {kind: "string", value: "a/b"}],
  [named("Duration"), "1.5", {kind: "duration", seconds: "1.5"}],
  [named("Time"), 1700000000000, {kind: "time", ms: 1700000000000}],
  [named("Phase"), "open", {kind: "member", type: "Phase", name: "open"}],
  [named("Task"), "front", {kind: "ref", name: "front"}],
  [named("List", named("String")), ["a", "b"], {kind: "list", items: [{kind: "string", value: "a"}, {kind: "string", value: "b"}]}],
  [named("Map", named("String"), named("Int")), new Map([["milk", 2]]), {kind: "map", entries: [{key: {kind: "string", value: "milk"}, value: {kind: "int", value: 2}}]}],
]
const SETS = {Phase: ["open", "closed"]}

test("the type-directed decoder and encoder of spec-model/2 hold each kind both ways", () => {
  for (const [type, js, value] of KINDS) {
    assert.deepEqual(encodeValue(js, type, SETS, undefined, V2), value, JSON.stringify(type))
    assert.deepEqual(decodeValue(value, type, SETS, undefined, V2), js, JSON.stringify(type))
  }
  const option = named("Option", named("String"))
  assert.equal(decodeValue({kind: "null"}, option, SETS, "o", V2), undefined)
  assert.equal(decodeValue(undefined, option, SETS, "o", V2), undefined)
  assert.equal(encodeValue(undefined, option, SETS, "o", V2), undefined)
  assert.ok(decodeValue(null, named("Int"), SETS, "i", V2) instanceof Unknown)
})

test("the decoder of spec-model/2 refuses a value of another kind, enum or model by name", () => {
  assert.throws(() => decodeValue({kind: "nat", value: 7}, named("Natural"), SETS, "count", V2), /count: .* is no value of spec-model\/2/)
  assert.throws(() => decodeValue({kind: "int", value: -1}, named("Natural"), SETS, "count", V2), /count: -1 is outside 0/)
  assert.throws(() => decodeValue({kind: "member", type: "Other", name: "open"}, named("Phase"), SETS, "phase", V2), /phase: .* is no member of Phase/)
  assert.throws(() => decodeValue({kind: "member", type: "Phase", name: "gone"}, named("Phase"), SETS, "phase", V2), /phase: "gone" is none of open, closed/)
  assert.throws(() => encodeValue("1.5", named("Number"), SETS, "weight", V2), /weight: "1.5" is no finite number/)
  assert.throws(() => encodeValue(1500, named("Duration"), SETS, "effort", V2), /effort: 1500 is no numeral of seconds/)
  assert.throws(() => encodeValue([["a", 1], ["a", 2]], named("Map", named("String"), named("Int")), SETS, "m", V2), /m keys: "a" occurs twice/)
})

test("the type-directed decoder and encoder of spec-model/1 are unchanged", () => {
  assert.deepEqual(encodeValue(7, named("Natural")), {kind: "nat", value: 7})
  assert.deepEqual(encodeValue("12.50", named("Decimal")), {kind: "member", name: "12.5"})
  assert.deepEqual(encodeValue(1500, named("Duration")), {kind: "duration", ms: 1500})
  assert.equal(decodeValue({kind: "text", value: "a"}, named("Text")), "a")
  assert.throws(() => decodeValue({kind: "string", value: "a"}, named("Text")), /expected a text value/)
})

test("a POST body of a use on spec-model/2 carries spec-model/2's values", () => {
  const inputs = [{name: "title", type: named("String")}, {name: "count", type: named("Natural")}, {name: "note", type: named("Option", named("String"))}]
  assert.equal(requestBody(inputs, {title: "tea", count: 2, note: undefined}, {}, V2),
    '{"facts":{},"args":{"title":{"kind":"string","value":"tea"},"count":{"kind":"int","value":2,"natural":true}},"out":{}}')
  assert.equal(requestBody([{name: "title", type: named("Text")}], {title: "tea"}),
    '{"facts":{},"args":{"title":{"kind":"text","value":"tea"}},"out":{}}')
})

test("a draft's values are sent in the use's model: a decimal and a duration of spec-model/2 in its form", () => {
  const controls = [
    {name: "title", kind: "text", value: "tea"},
    {name: "count", kind: "nat", value: "3"},
    {name: "cost", kind: "decimal", value: "12.50"},
    {name: "effort", kind: "duration", value: "90s"},
    {name: "done", kind: "bool", checked: true},
  ]
  const draft = draftOf(controls)
  const use = {method: "POST", path: ["api/tasks"], body: [["args", "record"]], answer: "T", after: []}
  assert.deepEqual(JSON.parse(buildRequest({...use, values: MODEL2}, {args: draft}).body), {args: {
    title: {kind: "string", value: "tea"},
    count: {kind: "int", value: 3},
    cost: {kind: "decimal", value: "12.5"},
    effort: {kind: "duration", seconds: "90"},
    done: {kind: "bool", value: true},
  }})
  assert.deepEqual(JSON.parse(buildRequest(use, {args: draft}).body).args.effort, {kind: "duration", ms: 90000})
  // A member a Choice gives carries no enum, which spec-model/2's member names.
  assert.throws(() => tagged(new Member("open"), "phase", MODEL2), /phase: the member open names no enum/)
  assert.deepEqual(tagged(new Member("open", "Phase"), "phase", MODEL2), {kind: "member", type: "Phase", name: "open"})
})

test("the seconds of a duration are the shortest exact numeral", () => {
  assert.deepEqual([500, 0, 7200000, 1500, 1, 90000].map(seconds), ["0.5", "0", "7200", "1.5", "0.001", "90"])
})

test("a query of a use on spec-model/2 carries its values", () => {
  const use = {query: [["limit", "nat", {n: "50"}], ["initial", "bool", {v: true}], ["who", "text", {f: "who"}]], values: MODEL2}
  const query = new URLSearchParams(queryString(use, {who: "ann"}).slice(1))
  assert.deepEqual([...query].map(([k, v]) => [k, JSON.parse(v)]), [
    ["limit", {kind: "int", value: 50}], ["initial", {kind: "bool", value: true}], ["who", {kind: "string", value: "ann"}]])
})

test("the state of a real simulation (spec sim --v2, todo-docker) decodes by its system's types", () => {
  const sets = {"TodoTask.state": ["Absent", "Open", "Done"]}
  const types = {members: named("List", named("String")), state: named("TodoTask.state"), title: named("String"), version: named("Natural"), done: named("Bool")}
  // The instances of TodoTask, which has a lifecycle; todoApi is the service's.
  const states = Object.entries(SIM.initial.state).filter(([, i]) => i.lifecycle !== undefined)
  assert.ok(states.length > 0)
  for (const [name, instance] of states) {
    const parts = {...instance.params, ...instance.state, ...instance.lets}
    for (const [field, value] of Object.entries(parts)) {
      const js = decodeValue(value, types[field], sets, `${name}.${field}`, V2)
      assert.deepEqual(encodeValue(js, types[field], sets, field, V2), value.kind === "int" ? {...value, natural: true} : value)
    }
    assert.equal(decodeValue(instance.state.state, types.state, sets, name, V2), instance.lifecycle)
  }
})

test("the state of a real simulation of console-kinds decodes by its types: decimals, durations, members", () => {
  const sets = {Priority: ["Low", "High"], "Ticket.state": ["Absent", "Open", "Closed"]}
  const types = {
    owners: named("List", named("String")), title: named("String"), points: named("Natural"), urgent: named("Bool"),
    priority: named("Priority"), cost: named("decimal"), effort: named("Duration"), state: named("Ticket.state"),
    text: named("String"), pinned: named("Bool"),
  }
  const seen = new Set()
  for (const state of [KINDS_SIM.initial.state, KINDS_SIM.step.state]) {
    for (const [name, instance] of Object.entries(state).filter(([n]) => n !== "kindsApi")) {
      for (const [field, value] of Object.entries({...instance.params, ...instance.state, ...instance.lets})) {
        const js = decodeValue(value, types[field], sets, `${name}.${field}`, V2)
        assert.deepEqual(encodeValue(js, types[field], sets, field, V2), value, `${name}.${field}`)
        seen.add(value.kind)
      }
    }
  }
  assert.deepEqual([...seen].sort(), ["bool", "decimal", "duration", "int", "list", "member", "string"])
  assert.equal(decodeValue(KINDS_SIM.initial.state.t1.state.effort, types.effort, sets, "effort", V2), "0")
  assert.equal(canonical(KINDS_SIM.initial.state.t1.state.effort, MODEL2), "0s")
})

test("a step's set texts are the canonical texts of the values the step leaves", () => {
  for (const sim of [SIM, KINDS_SIM]) {
    const {line, state} = sim.step
    const instance = state[line.instance]
    const parts = {...instance.params, ...instance.state, ...instance.lets}
    assert.ok(Object.keys(line.set ?? {}).length > 0, line.instance)
    for (const [field, text] of Object.entries(line.set)) assert.equal(canonical(parts[field], MODEL2), text, field)
  }
})

test("the set texts of a real trace hold a decimal and a duration as spec-model/2 writes them", () => {
  const quote = KINDS_SIM.trace.find(l => l.event === "quote" && l.outcome === "moved")
  assert.deepEqual(quote.set, {
    cost: canonical({kind: "decimal", value: "12.5"}, MODEL2),
    effort: canonical({kind: "duration", seconds: seconds(90000)}, MODEL2),
  })
})

// Real answers of spec-service/4 (service4-todo.json), decoded by the types of the console built for
// it (tests/golden/todo-docker-v2): what the console's uses instances4 and fire4 read.
const SERVICE4 = parseJson(readFileSync(fixture("service4-todo.json"), "utf8"))
const CONSOLE4 = JSON.parse(readFileSync(new URL("../tests/golden/todo-docker-v2/index.html", import.meta.url), "utf8")
  .match(/<script type="application\/json" id="ui-live">(.*?)<\/script>/s)[1])

test("the console on spec-service/4 decodes the service's instances: lifecycle, params, state, lets and the operations each admits", () => {
  const use = CONSOLE4.uses.instances4
  assert.equal(use.values, MODEL2)
  const opts = {model: use.values, unknown: CONSOLE4.unknown}
  const list = decodeAnswer(CONSOLE4.types, use.answer, SERVICE4.list.body, use.unread, opts)
  assert.equal(list.length, SERVICE4.list.body.length)
  const milk = list.find(i => i.name === "milk")
  assert.equal(milk.lifecycle, "Absent")
  assert.deepEqual(milk.params.map(e => [e.field, textOf(e.value)]), [["members", '["alice", "bob"]']])
  assert.deepEqual(milk.state.map(e => [e.field, textOf(e.value)]),
    [["state", "TodoTask.state.Absent"], ["title", '""'], ["version", "0"]])
  assert.deepEqual(milk.lets.map(e => [e.field, textOf(e.value)]), [["done", "false"]])
  assert.deepEqual(milk.commands.map(c => [c.name, c.unknown]),
    [["add", true], ["rename", false], ["complete", false], ["reopen", false], ["delete", false]])
  assert.deepEqual(milk.queries, [])
  const shown = decodeAnswer(CONSOLE4.types, "ui::ServiceInstance4", SERVICE4.show.body, use.unread, opts)
  assert.equal(shown.lifecycle, "Open")
  assert.deepEqual(shown.commands.filter(c => c.unknown).map(c => c.name), ["rename", "complete", "delete"])
  // A let nobody knows (JSON null) and a let that stopped, as the service gives them.
  const stopped = {...SERVICE4.show.body, lets: {done: null},
    runErrors: {done: {code: "number-overflow", message: "2 - 3", node: "system:TodoTask/let:done"}}}
  const decoded = decodeAnswer(CONSOLE4.types, "ui::ServiceInstance4", stopped, use.unread, opts)
  assert.equal(textOf(decoded.lets[0].value), "unknown")
  assert.deepEqual(decoded.runErrors, [{field: "done", runError: {code: "number-overflow", message: "2 - 3", node: "system:TodoTask/let:done"}}])
  // The same answer read as spec-model/1 refuses spec-model/2's kinds.
  assert.throws(() => decodeAnswer(CONSOLE4.types, use.answer, SERVICE4.list.body, use.unread), /not a value of spec-model\/1/)
})

test("the console on spec-service/4 sends bodies of spec-model/2 and reads the answer as a trace line; the service refuses spec-model/1's kinds", () => {
  const use = CONSOLE4.uses.fire4
  assert.equal(use.values, MODEL2)
  const request = buildRequest(use, {collection: "todotasks", id: "milk", event: "add", args: {actor: "alice", title: "Milk"}})
  assert.equal(request.path, "api/todotasks/milk/add")
  assert.deepEqual(JSON.parse(request.body), {facts: {}, args: {actor: {kind: "string", value: "alice"}, title: {kind: "string", value: "Milk"}}, out: {}})
  const line = decodeAnswer(CONSOLE4.types, use.answer, SERVICE4.add.body, [], {model: use.values})
  assert.deepEqual([line.step, line.outcome, line.from, line.to], [1, new Member("Moved"), "Absent", "Open"])
  const refused = decodeAnswer(CONSOLE4.types, use.answer, SERVICE4.refused.body, [], {model: use.values})
  assert.deepEqual([refused.outcome, refused.refusal], [new Member("Refused"), "NotMember"])
  assert.deepEqual([SERVICE4.v1Body.status, SERVICE4.v1Body.body.code], [400, "bad-input"])
  const failed = new HttpError("POST", "api/todotasks/milk/complete", SERVICE4.v1Body.status, JSON.stringify(SERVICE4.v1Body.body))
  assert.equal(runErrorOf(failed), "")
})

// A Choice names its closed set (data-closed-set) on a page built from spec-model/2: the member a
// draft holds carries it, and a body on spec-model/2 sends {kind: member, type, name}, also as a list's
// item and a map's key (console-kinds' prioritize, plan and stock); spec-model/1's body is unchanged.
test("a member a Choice gives is sent with its closed set on spec-model/2, alone on spec-model/1", () => {
  const M = {item: "{label} item", key: "{label} key", value: "{label} value", missing: "no {label}", duplicate: "{key} twice"}
  const choice = (name, value, closedSet) => ({name, kind: "member", value, checked: true, closedSet})
  const decimal = (name, value) => ({name, kind: "decimal", value, messages: {}})
  const controls = closedSet => [
    {name: "actor", kind: "text", value: "ann"},
    choice("priority", "High", closedSet),
    {name: "levels", kind: "list", label: "levels", messages: M, entries: [[choice("item", "Low", closedSet)], [choice("item", "High", closedSet)]]},
    {name: "rates", kind: "map", label: "rates", messages: M, entries: [[choice("key", "High", closedSet), decimal("value", "1.25")]]},
  ]
  const draft = draftOf(controls("Priority"))
  assert.deepEqual(draft.priority, new Member("High", "Priority"))
  const fire4 = CONSOLE4.uses.fire4
  const body = JSON.parse(buildRequest(fire4, {collection: "tickets", id: "t1", event: "x", args: draft}).body).args
  const member = name => ({kind: "member", type: "Priority", name})
  assert.deepEqual(body, {
    actor: {kind: "string", value: "ann"},
    priority: member("High"),
    levels: {kind: "list", items: [member("Low"), member("High")]},
    rates: {kind: "map", entries: [{key: member("High"), value: {kind: "decimal", value: "1.25"}}]},
  })
  for (const [name, value] of Object.entries(body)) assert.equal(typeof canonical(value, MODEL2), "string", name)

  // Without a closed set the member is spec-model/1's: refused on spec-model/2, sent alone on spec-model/1.
  const plain = draftOf(controls(undefined))
  assert.throws(() => buildRequest(fire4, {collection: "tickets", id: "t1", event: "x", args: plain}), /the member High names no enum/)
  const fire1 = {...fire4, values: undefined}
  assert.deepEqual(JSON.parse(buildRequest(fire1, {collection: "tickets", id: "t1", event: "x", args: plain}).body).args, {
    actor: {kind: "text", value: "ann"},
    priority: {kind: "member", name: "High"},
    levels: {kind: "list", items: [{kind: "member", name: "Low"}, {kind: "member", name: "High"}]},
    rates: {kind: "list", items: [{kind: "list", items: [{kind: "member", name: "High"}, {kind: "member", name: "1.25"}]}]},
  })
})

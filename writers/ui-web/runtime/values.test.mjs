// The tagged values of spec-model/2 beside those of spec-model/1 (records/console-design.md D144):
// their canonical text, the type-directed decoder and encoder, a draft's values in a body, a use's
// model and the page's unknown text. The values and their texts are
// writers/fixtures/plugin4/values.json, taken from spec's crates/model/tests/v2/expressions.json at
// w16-plugin-4 2346679 with contracts §1's number texts and the bounds of an int; the state of a real
// simulation is sim-v2-todo.json. The spec pin of these writers (5618d6e) has no schemas/4, so no
// test here holds the files to spec's Value and V1Value definitions (D144).
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  MODEL1, MODEL2, Member, Tagged, Unknown, ValueError, buildRequest, canonical, count, decodeAnswer, decodeJson,
  decodeValue, draftOf, encodeValue, equal, evaluate, order, parseJson, queryString, requestBody, same, seconds,
  stringifyJson, tagged, textOf,
} from "./app.js"

const fixture = name => new URL(`../../fixtures/plugin4/${name}`, import.meta.url)
// Read as the runtime reads an answer: an integer beyond 2^53 - 1 as a bigint.
const VALUES = parseJson(readFileSync(fixture("values.json"), "utf8"))
const SIM = parseJson(readFileSync(fixture("sim-v2-todo.json"), "utf8"))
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
    // A string shows as it is, as a text of spec-model/1 does (D117); every other kind as its
    // canonical text.
    assert.equal(textOf(entry.value), value.kind === "string" ? value.value : text)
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

test("a value of spec-model/2 equals a value of another type by its kind, its parts read as values of its model, and an int orders as a whole number (D117, D140, D141)", () => {
  const v = value => new Tagged(value, MODEL2)
  assert.equal(same(v({kind: "string", value: "tea"}), "tea"), true)
  assert.equal(same(v({kind: "string", value: ""}), ""), true)
  assert.equal(same(v({kind: "int", value: -7}), -7), true)
  assert.equal(same(v({kind: "int", value: 7}), 8), false)
  assert.equal(same(v({kind: "int", value: 9223372036854775807n}), 9223372036854775807n), true)
  assert.equal(same(v({kind: "bool", value: true}), true), true)
  assert.equal(same(v({kind: "member", type: "Phase", name: "open"}), new Member("open")), true)
  assert.equal(same(v({kind: "list", items: [{kind: "string", value: "a"}]}), ["a"]), true)
  // A kind without a plain form stays tagged, equal only to a value of its model and kind.
  assert.equal(same(v({kind: "decimal", value: "1.5"}), "1.5"), false)
  assert.equal(same(v({kind: "duration", seconds: "1.5"}), 1500), false)
  assert.equal(same(v({kind: "ref", name: "front"}), "front"), false)
  assert.equal(textOf(v({kind: "string", value: "tea"})), "tea")
  assert.equal(textOf(v({kind: "member", type: "Phase", name: "open"})), "Phase.open")

  const e = Object.assign(Object.create(null), {x: v({kind: "list", items: [{kind: "string", value: "a"}, {kind: "int", value: -2}]})})
  assert.equal(evaluate({p: ["x", "kind"]}, e), "list")
  const items = evaluate({p: ["x", "items"]}, e)
  assert.deepEqual(items.map(i => i.model), [MODEL2, MODEL2])
  assert.deepEqual(items.map(textOf), ["a", "-2"])
  assert.equal(count(e.x), 2)

  assert.equal(order(v({kind: "int", value: -1}), 0), -1)
  assert.equal(order(v({kind: "int", value: 9223372036854775807n}), 9223372036854775806n), 1)
  assert.equal(order(v({kind: "int", value: 3}), v({kind: "int", value: 3})), 0)
  assert.equal(order(v({kind: "duration", seconds: "1.5"}), 1), undefined)
  assert.equal(order(v({kind: "number", value: 1.5}), 1), undefined)
})

// The tagged values of spec-model/2 beside those of spec-model/1 (records/console-design.md D144,
// records/spec-0.3.md): their canonical text, the Value fields of an answer, a draft's values in a
// body, a use's model and the page's unknown text. The values and their texts are
// writers/fixtures/plugin4/values.json, which writers/ui-web/tests/plugin4.rs holds to the Value and
// V1Value definitions of spec's schemas/4/spec-model.schema.json; the states and lines of real
// simulations are sim-v2-todo.json and sim-v2-kinds.json.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  EntryError, EntryProblem, HttpError, MODEL1, MODEL2, Member, Tagged, Unknown, ValueError, buildRequest, canonical,
  count, decodeAnswer, decodeJson, draftOf, entryProblem, equal, evaluate, figureText, figureUnits, integerEntry, itemKeys, liveBooleans,
  order, parseJson, partsText, queryString, runErrorOf, same, seconds, stringifyJson, tagged,
  taggedRecord, textOf,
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
  assert.deepEqual([...kinds].sort(), ["bool", "decimal", "duration", "int", "list", "map", "member", "null", "number", "octets", "record", "ref", "secret", "string", "time"])
})

test("octets show their canonical text and keep their kind in a tagged request", () => {
  const value = {kind: "octets", value: "AP8"}
  const entry = decodeJson(value, named("Value"), {}, "bytes", [], V2)
  assert.equal(textOf(entry), '"AP8"')
  assert.deepEqual(tagged(entry, "bytes", MODEL2), value)
  assert.equal(canonical({kind: "map", entries: [{key: value, value}]}, MODEL2), '{["AP8"]: "AP8"}')
  for (const bad of ["AP8=", "AP9", "8", "++", "aA\n", 0]) {
    assert.throws(() => decodeJson({kind: "octets", value: bad}, named("Value"), {}, "bytes", [], V2), ValueError)
  }
})

test("a trace may display a mask but the page cannot exchange secret values", () => {
  const marker = {kind: "secret"}
  const list = {kind: "list", items: [marker]}
  const displayed = new Tagged(list, MODEL2)
  assert.equal(textOf(displayed), "[<secret>]")
  assert.equal(same(displayed, displayed), undefined)
  assert.throws(() => tagged(displayed, "a draft", MODEL2), /display only/)
  const invalid = {...marker, value: "unexpected"}
  const masked = err => err instanceof ValueError && !err.message.includes("unexpected")
  assert.throws(() => canonical(invalid, MODEL2), masked)
  assert.throws(() => canonical({kind: "record", extra: invalid}, MODEL2), masked)
  assert.throws(() => decodeJson(invalid, named("Value"), {}, "item", [], V2), masked)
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

// Decimal and duration literals (records/console-design.md D148): `{dec}` is a decimal's canonical
// numeral and `{dur}` a duration's milliseconds, as a field of Decimal and of Duration of
// spec-model/1 holds them. A comparison whose `of` names a decimal or a duration reads both sides as
// that kind, whatever their form: a numeral, the milliseconds of spec-model/1, the seconds of
// spec-model/2, a tagged value of either model; exactly, beyond 2^53. A value of another kind is
// unequal and unordered, an absent one or one nobody knows unknown.
test("a decimal and a duration literal compare like with like, in either model, exactly", () => {
  const t1 = value => new Tagged(value, MODEL1)
  const t2 = value => new Tagged(value, MODEL2)
  const e = Object.assign(Object.create(null), {r: {
    share: "0.8",
    m1: t1({kind: "member", name: "0.8"}),
    m2: t2({kind: "decimal", value: "0.80"}),
    low: t2({kind: "decimal", value: "-0.5"}),
    whole: t2({kind: "decimal", value: "2"}),
    top: "9223372036.854775807",
    ms: 2000,
    big: 9223372036854775807n,
    s2: "1.5",
    d1: t1({kind: "duration", ms: 2400}),
    d2: t2({kind: "duration", seconds: "2.4"}),
    text: "0.8x",
    count: 3,
    nobody: new Unknown("unknown"),
  }})
  const p = (...path) => ({p: ["r", ...path]})
  const dec = numeral => ({dec: numeral})
  const dur = ms => ({dur: ms})
  assert.equal(evaluate(dec("1.5"), e), "1.5")
  assert.equal(evaluate(dur("1500"), e), 1500)
  assert.equal(evaluate(dur("9223372036854775807"), e), 9223372036854775807n)
  const cases = [
    [{ge: [p("share"), dec("0.75")], of: "decimal"}, true],
    [{ge: [p("m1"), dec("0.75")], of: "decimal"}, true],
    [{ge: [p("m2"), dec("0.75")], of: "decimal"}, true],
    [{lt: [p("low"), dec("0.0")], of: "decimal"}, true],
    [{gt: [p("whole"), dec("1.999999999")], of: "decimal"}, true],
    [{gt: [p("top"), dec("9223372036.854775806")], of: "decimal"}, true],
    [{eq: [p("m2"), dec("0.8")], of: "decimal"}, true],
    [{eq: [p("share"), p("m1")], of: "decimal"}, true],
    [{ne: [p("share"), dec("0.8")], of: "decimal"}, false],
    [{gt: [p("ms"), dur("1500")], of: "duration"}, true],
    [{lt: [p("s2"), dur("1501")], of: "duration"}, true],
    [{eq: [p("s2"), dur("1500")], of: "duration"}, true],
    [{eq: [p("d1"), p("d2")], of: "duration"}, true],
    [{gt: [p("d2"), dur("2399")], of: "duration"}, true],
    [{le: [p("d1"), dur("2400")], of: "duration"}, true],
    [{gt: [p("big"), dur("9223372036854775806")], of: "duration"}, true],
    // Another kind: unequal and unordered; absent or nobody knows it: unknown.
    [{eq: [p("text"), dec("0.8")], of: "decimal"}, false],
    [{ne: [p("d1"), dec("0.8")], of: "decimal"}, true],
    [{gt: [p("text"), dec("0.5")], of: "decimal"}, undefined],
    [{gt: [p("count"), dec("0.5")], of: "decimal"}, undefined],
    [{lt: [p("m1"), dur("1")], of: "duration"}, undefined],
    [{eq: [p("missing"), dec("0.8")], of: "decimal"}, undefined],
    [{eq: [p("nobody"), dur("1500")], of: "duration"}, undefined],
    [{lt: [p("nobody"), dur("1500")], of: "duration"}, undefined],
  ]
  for (const [expr, expected] of cases) assert.equal(evaluate(expr, e), expected, stringifyJson(expr))
  // Without `of`, two tagged decimals or durations order by their values, a duration of either model.
  assert.equal(order(e.r.m1, e.r.low), 1)
  assert.equal(order(e.r.m2, e.r.m1), 0)
  assert.equal(order(e.r.d1, e.r.d2), 0)
  assert.equal(order(t2({kind: "duration", seconds: "0.5"}), e.r.d2), -1)
  assert.equal(order(e.r.d1, e.r.m1), undefined)
  assert.equal(order("0.8", "0.9"), undefined, "two texts")
  // A tone follows such a comparison through its mapping.
  const tone = {of: [{x: {gt: [p("d1"), dur("1500")], of: "duration"}}], cases: {true: "warn", false: "ok"}, default: "neutral"}
  assert.equal(evaluate(tone.of[0].x, e), true)
  // A literal of another form or a kind the program does not name is refused by name.
  for (const bad of [{dec: "1.50"}, {dec: "1"}, {dec: 1.5}, {dur: "1.5"}, {dur: "-1"}, {lt: [dec("1.5"), dec("2.0")], of: "number"}]) {
    assert.throws(() => evaluate(bad, e), ValueError, stringifyJson(bad))
  }
})

// An IntegerField (records/console-design.md D145): a whole number of spec-model/2's Int, typed as
// digits after an optional minus, read exactly as a bigint, or an EntryProblem of its case, which the
// IR's message of the case names. The messages are the kit's English defaults as the writer renders
// them into the workbench's page (tests/golden/workbench-page), whose seed is one.
const WORKBENCH = (() => {
  const page = readFileSync(new URL("../tests/golden/workbench-page/workbench.html", import.meta.url), "utf8")
  return parseJson(page.match(/<script type="application\/json" id="ui-live">(.*?)<\/script>/s)[1])
})()
const M_INTEGER = WORKBENCH.bindings.find(b => b.messages && b.label === "Seed").messages
const int = (name, value) => ({name, label: name, kind: "int", value, messages: M_INTEGER})

test("an integer entry is its whole number, read exactly as a bigint from -2^63 to 2^63 - 1", () => {
  for (const [entry, n] of [
    ["-12", -12n], ["0", 0n], ["-0", 0n], ["007", 7n], ["-007", -7n],
    ["9007199254740993", 9007199254740993n], ["-9007199254740993", -9007199254740993n],
    ["9223372036854775807", 9223372036854775807n], ["-9223372036854775808", -9223372036854775808n],
  ]) {
    assert.equal(integerEntry(entry), n, entry)
  }
})

test("an integer entry that is empty, not a whole number or out of range is refused by the message of its case", () => {
  const form = "write digits, optionally after a minus, such as -12"
  for (const [entry, code, text] of [
    ["", "empty", `seed: no whole number given; ${form}`],
    ["1.5", "malformed", `seed: "1.5" is no whole number; ${form}`],
    ["1.0", "malformed", `seed: "1.0" is no whole number; ${form}`],
    ["1e3", "malformed", `seed: "1e3" is no whole number; ${form}`],
    ["+1", "malformed", `seed: "+1" is no whole number; ${form}`],
    ["--1", "malformed", `seed: "--1" is no whole number; ${form}`],
    ["-", "malformed", `seed: "-" is no whole number; ${form}`],
    [" 1", "malformed", `seed: " 1" is no whole number; ${form}`],
    ["1 000", "malformed", `seed: "1 000" is no whole number; ${form}`],
    ["0x10", "malformed", `seed: "0x10" is no whole number; ${form}`],
    ["١٢", "malformed", `seed: "١٢" is no whole number; ${form}`],
    ["9223372036854775808", "above", 'seed: "9223372036854775808" is above 9223372036854775807'],
    ["-9223372036854775809", "below", 'seed: "-9223372036854775809" is below -9223372036854775808'],
    ["99999999999999999999", "above", 'seed: "99999999999999999999" is above 9223372036854775807'],
  ]) {
    assert.throws(() => integerEntry(entry), e => e instanceof EntryProblem && e.code === code, entry)
    assert.equal(entryProblem(int("seed", entry)), text, entry)
  }
  assert.equal(entryProblem(int("seed", "-12")), "")
})

test("a draft holds an integer as the int of spec-model/2, sent exactly on a use of spec-model/2 and refused by name on spec-model/1", () => {
  const draft = draftOf([int("seed", "-9223372036854775808"), {name: "note", kind: "text", value: "low"}])
  assert.ok(draft.seed instanceof Tagged)
  assert.equal(draft.seed.model, MODEL2)
  assert.equal(draft.seed.value.value, -9223372036854775808n)
  assert.equal(textOf(draft.seed), "-9223372036854775808")
  const use = {method: "POST", path: ["api/workbench/seed"], body: [["args", "record"]], answer: "S", after: []}
  assert.equal(buildRequest({...use, values: MODEL2}, {args: draft}).body,
    '{"args":{"seed":{"kind":"int","value":-9223372036854775808},"note":{"kind":"string","value":"low"}}}')
  assert.equal(buildRequest({...use, values: MODEL2}, {args: draftOf([int("seed", "9223372036854775807")])}).body,
    '{"args":{"seed":{"kind":"int","value":9223372036854775807}}}')
  // spec-model/1 has no int (contracts §1): its body refuses the draft's value by name.
  assert.throws(() => buildRequest(use, {args: draft}), /args\.seed: .* is a value of spec-model\/2, which a use of spec-model\/1 does not take/)
  assert.throws(() => taggedRecord(draft, "args"), ValueError)
  // A bad entry is never sent: the draft is an EntryError of the IR's message.
  assert.throws(() => draftOf([int("seed", "12.5")]),
    e => e instanceof EntryError && e.message === 'seed: "12.5" is no whole number; write digits, optionally after a minus, such as -12')
})


// A Choice names its closed set (data-closed-set, records/console-design.md D150): the member a draft
// holds carries it, and a body on spec-model/2 sends {kind: member, type, name}, alone, as a list's
// item and as a map's key, whose map the draft holds as a Map and sends as spec-model/2's map.
// Without a closed set the member is refused by name on spec-model/2 and sent alone on spec-model/1,
// whose map is the list of its entries, as before.
test("a member a Choice gives is sent with its closed set on spec-model/2, alone on spec-model/1", () => {
  const M = {item: ["{label} item"], key: ["{label} key"], value: ["{label} value"], missing: ["no {label}"], duplicate: ["{key} twice"]}
  const choice = (name, value, closedSet) => ({name, kind: "member", value, checked: true, closedSet})
  const nat = (name, value) => ({name, kind: "nat", value})
  const controls = closedSet => [
    choice("priority", "High", closedSet),
    {name: "levels", kind: "list", label: "levels", messages: M, entries: [[choice("item", "Low", closedSet)], [choice("item", "High", closedSet)]]},
    {name: "rates", kind: "map", label: "rates", messages: M, entries: [[choice("key", "High", closedSet), nat("value", "3")]]},
  ]
  const draft = draftOf(controls("WorkbenchPriority"))
  assert.deepEqual(draft.priority, new Member("High", "WorkbenchPriority"))
  assert.ok(draft.rates instanceof Map)
  const use = {method: "POST", path: ["api/workbench/plan"], body: [["args", "record"]], answer: "P", after: []}
  const member = name => ({kind: "member", type: "WorkbenchPriority", name})
  const body = JSON.parse(buildRequest({...use, values: MODEL2}, {args: draft}).body).args
  assert.deepEqual(body, {
    priority: member("High"),
    levels: {kind: "list", items: [member("Low"), member("High")]},
    rates: {kind: "map", entries: [{key: member("High"), value: {kind: "int", value: 3}}]},
  })
  for (const [name, value] of Object.entries(body)) assert.equal(typeof canonical(value, MODEL2), "string", name)
  // Without a closed set: refused by name on spec-model/2, in each place; spec-model/1 sends it alone.
  for (const [name, control] of Object.entries({priority: controls(undefined)[0], levels: controls(undefined)[1], rates: controls(undefined)[2]})) {
    const plain = draftOf([control])
    assert.throws(() => buildRequest({...use, values: MODEL2}, {args: plain}), /the member (High|Low) names no enum/, name)
  }
  const plain = draftOf(controls(undefined))
  assert.deepEqual(JSON.parse(buildRequest(use, {args: plain}).body).args, {
    priority: {kind: "member", name: "High"},
    levels: {kind: "list", items: [{kind: "member", name: "Low"}, {kind: "member", name: "High"}]},
    rates: {kind: "list", items: [{kind: "list", items: [{kind: "member", name: "High"}, {kind: "nat", value: 3}]}]},
  })
})

// A Choice's closed set known only at run time (D151): the workbench's generic fire form binds its
// fieldset's data-closed-set to the parameter's typeName, which the runtime writes as the data arrives
// and reads when the form drafts; the member drafted carries that text and is sent with it on
// spec-model/2, and one whose text is empty or absent is refused by name before any request.
test("a closed set the data names is the text of its binding, and an empty or absent one is refused by name", () => {
  const choice = WORKBENCH.bindings.find(b => b.a?.["data-closed-set"])
  const parts = choice.a["data-closed-set"]
  const [{x: {p: [param]}}] = parts
  const of = record => partsText(parts, {[param]: record})
  assert.equal(of({name: "urgency", typeName: "todo::Urgency"}), "todo::Urgency")
  assert.equal(of({name: "phase", typeName: ""}), "")
  assert.equal(of({name: "phase"}), "")
  const fire = WORKBENCH.uses.fire
  assert.equal(fire.values, MODEL2)
  const draft = closedSet => draftOf([{name: "urgency", kind: "member", value: "High", checked: true, closedSet}])
  assert.deepEqual(draft("todo::Urgency").urgency, new Member("High", "todo::Urgency"))
  assert.deepEqual(JSON.parse(buildRequest(fire, {args: draft(of({typeName: "todo::Urgency"}))}).body),
    {args: {urgency: {kind: "member", type: "todo::Urgency", name: "High"}}})
  for (const record of [{typeName: ""}, {}]) {
    assert.deepEqual(draft(of(record)).urgency, new Member("High"))
    assert.throws(() => buildRequest(fire, {args: draft(of(record))}), /args\.urgency: the member High names no enum/)
  }
})

// A disclosure's availability from the data (records/console-design.md D173): the workbench's Publish
// binds its details' data-available to the comparison of the count of the diagnostics' errors with 0,
// which the runtime sets while the comparison holds and removes on the change that ends it, or when the
// data holds no list; an unchanged value touches nothing. The page's other availabilities were known
// when it was built and are no binding.
test("a disclosure's data-available follows its binding on each change of the data", () => {
  const bound = WORKBENCH.bindings.filter(b => b.b?.["data-available"])
  assert.equal(bound.length, 1)
  const booleans = Object.entries(bound[0].b)
  const [, expr] = booleans[0]
  const scope = expr.istrue.eq[0].count.p[0]
  const attributes = new Set()
  let toggles = 0
  const details = {
    hasAttribute: name => attributes.has(name),
    toggleAttribute: (name, on) => {
      toggles++
      if (on) attributes.add(name)
      else attributes.delete(name)
      return on
    },
  }
  const data = errors => ({[scope]: {data: errors === undefined ? {} : {errors}}})
  const steps = [[[], true, 1], [[], true, 1], [["no initial state"], false, 2], [[], true, 3], [undefined, false, 4]]
  for (const [errors, on, times] of steps) {
    liveBooleans(details, booleans, data(errors))
    assert.equal(details.hasAttribute("data-available"), on, stringifyJson(errors ?? null))
    assert.equal(toggles, times, stringifyJson(errors ?? null))
  }
  liveBooleans(details, [["data-available", true]], {})
  assert.equal(details.hasAttribute("data-available"), true)
  liveBooleans(details, [["data-available", false]], {})
  assert.equal(details.hasAttribute("data-available"), false)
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
    [["state", "TodoTask.state.Absent"], ["title", ""], ["version", "0"]])
  assert.deepEqual(milk.lets.map(e => [e.field, textOf(e.value)]), [["done", "false"]])
  // What can move at Absent: add alone, unknown until its inputs are given.
  assert.deepEqual(milk.commands.map(c => [c.name, c.unknown]), [["add", true]])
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
  // The call of the form of add, its path the default table's fire route (records/spec-0.3.md).
  const {submit} = CONSOLE4.bindings.find(b => b.submit?.use === "fire4" && b.submit.args.event?.v === "add")
  assert.deepEqual(submit.args.path, {v: "api/todotasks/{id}/{event}"})
  const request = buildRequest(use, {id: "milk", event: "add", args: {actor: "alice", title: "Milk"}}, submit.path)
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
test("the console's fire4 sends a member a Choice gives with its closed set on spec-model/2, alone on spec-model/1", () => {
  const M = {item: ["{label} item"], key: ["{label} key"], value: ["{label} value"], missing: ["no {label}"], duplicate: ["{key} twice"]}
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
  const body = JSON.parse(buildRequest(fire4, {args: draft}, "api/tickets/t1/x").body).args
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
  assert.throws(() => buildRequest(fire4, {args: plain}, "api/tickets/t1/x"), /the member High names no enum/)
  const fire1 = {...fire4, values: undefined}
  assert.deepEqual(JSON.parse(buildRequest(fire1, {args: plain}, "api/tickets/t1/x").body).args, {
    actor: {kind: "text", value: "ann"},
    priority: {kind: "member", name: "High"},
    levels: {kind: "list", items: [{kind: "member", name: "Low"}, {kind: "member", name: "High"}]},
    rates: {kind: "list", items: [{kind: "list", items: [{kind: "member", name: "High"}, {kind: "member", name: "1.25"}]}]},
  })
})

// An instance of a system, as a service that Spec builds of it answers it (D227): the names a page
// reads, each by the type its program declares.
const list = item => named("List", item)
const text = value => ({kind: "string", value})
const whole = value => ({kind: "int", value})
const items = (...values) => ({kind: "list", items: values})
const record = (type, fields) => ({kind: "record", type, fields: Object.entries(fields).map(([field, value]) => ({field, value}))})
const STATION = {
  "meters::Station": {system: true, fields: [
    {name: "place", type: named("Option", named("Text")), of: "params"},
    {name: "phase", type: {kind: "enum", members: ["Open", "Shut"]}, of: "state"},
    {name: "gauges", type: list(named("meters::Gauge")), of: "lets"},
    {name: "costs", type: named("Map", named("Text"), named("Decimal")), of: "lets"},
  ]},
  "meters::Gauge": {fields: [
    {name: "name", type: named("Text"), required: true},
    {name: "value", type: named("Natural"), required: true},
    {name: "mood", type: named("meters::Mood"), required: false, default: "Calm"},
  ]},
  "meters::Mood": {members: ["Calm", "Loud"]},
}
const station = (lets, more = {}) => decodeAnswer(STATION, "meters::Station",
  {name: "meters::station", type: "meters::Station", lets, ...more}, [], V2)
const gauge = fields => record("meters::Gauge", fields)
const unknown = value => value instanceof Unknown && textOf(value) === "unknown"

test("what a page reads of an instance of a system is the value of its kind, a whole number to its last digit", () => {
  const read = station(
    {gauges: items(gauge({name: text("north"), value: whole(-5), mood: {kind: "member", type: "meters::Mood", name: "Loud"}, seen: whole(1)}),
      gauge({name: text("south"), value: whole(9007199254740993n), mood: {kind: "member", type: "meters::Mood", name: "Calm"}})),
    costs: {kind: "map", entries: [{key: text("north"), value: {kind: "decimal", value: "0.50"}}]}, other: {kind: "secret"}},
    {params: {place: {kind: "null"}}, state: {phase: {kind: "member", type: "meters::Station.phase", name: "Open"}}, commands: [{name: "note"}]},
  )
  assert.deepEqual(read.gauges.map(g => [g.name, textOf(g.value), textOf(g.mood)]), [["north", "-5", "Loud"], ["south", "9007199254740993", "Calm"]])
  assert.equal(figureText(figureUnits(textOf(read.gauges[1].value))), "9\u202f007\u202f199\u202f254\u202f740\u202f993")
  assert.equal(textOf(read.phase), "Open")
  assert.equal(read.place, undefined)
  assert.equal(read.costs.get("north"), "0.50")
  assert.deepEqual(Object.keys(read).sort(), ["costs", "gauges", "phase"], "what the page does not read stays unread")
})

test("a map with a text for each key is the record of its place, with the defaults of its type", () => {
  const given = entries => station({gauges: items({kind: "map", entries: Object.entries(entries).map(([key, value]) => ({key: text(key), value}))})}).gauges[0]
  const north = given({name: text("north"), value: whole(3)})
  assert.deepEqual([north.name, north.value, textOf(north.mood)], ["north", 3, "Calm"])
  assert.ok(unknown(given({name: text("north")}).value), "a field without a default")
  assert.throws(() => station({gauges: items({kind: "map", entries: [{key: whole(1), value: whole(3)}]})}), /the key 1 is no text/)
})

test("a value of another kind and an instance of another system are refused by name", () => {
  const cases = [
    [() => station({gauges: text("none")}), /^meters::Station gauges: a string is no List<meters::Gauge>$/],
    [() => station({gauges: items(gauge({name: whole(1)}))}), /^meters::Station gauges item 1 field name: a int is no Text$/],
    [() => station({}, {state: {phase: {kind: "member", type: "meters::Station.phase", name: "Lost"}}}), /Lost/],
    [() => station({}, {type: "meters::Harbour"}), /^meters::Station: the instance "meters::station" is one of "meters::Harbour"$/],
    [() => decodeAnswer(STATION, "meters::Station", [], [], V2), /is no instance of a system$/],
  ]
  for (const [read, message] of cases) assert.throws(read, err => err instanceof ValueError && message.test(err.message), String(message))
})

// The program that answers can be another one than the page was built over: a let or a field that it
// lacks is a value nobody knows, and the page around it stays.
test("a let or a field that the answer lacks, and a let that stopped, are unknown", () => {
  const older = station({gauges: items(gauge({name: text("north")}))})
  assert.equal(older.gauges[0].name, "north")
  assert.ok(unknown(older.gauges[0].value) && unknown(older.gauges[0].mood))
  assert.ok(unknown(older.costs) && unknown(older.phase) && unknown(older.place))
  const stopped = station({gauges: null}, {runErrors: {gauges: {code: "number-undefined", message: "idiv(0, 0)", node: "system:meters::Station/let:gauges"}}})
  assert.ok(unknown(stopped.gauges))
})

test("what a page reads of a list nobody knows is unknown, and an empty list is a known one", () => {
  const p = (...path) => ({p: path})
  const of = gauges => ({v: {data: station({gauges})}})
  for (const x of [p("v", "data", "gauges"), p("v", "data", "gauges", "value"), {count: p("v", "data", "gauges")}, {count: [p("v", "data", "gauges", "name"), {v: "north"}]}]) {
    assert.ok(unknown(evaluate(x, of(null))), stringifyJson(x))
  }
  assert.equal(evaluate({count: p("v", "data", "gauges")}, of(items())), 0)
  assert.equal(evaluate({gt: [{count: p("v", "data", "gauges")}, {n: "0"}]}, of(null)), undefined)
  const each = {as: "g", key: p("g", "name")}
  const keyed = gauges => itemKeys(each, station({gauges}).gauges, {})
  assert.deepEqual(keyed(items(gauge({name: text("north")}))).map(k => k.item.name), ["north"])
  assert.ok(unknown(keyed(items(gauge({name: text("north")}), gauge({value: whole(1)})))), "a key nobody knows")
})

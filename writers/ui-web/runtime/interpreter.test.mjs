// Unit tests of the pure functions with which the ui-web runtime fills a page: expressions, texts
// and instance paths, answers decoded by their declared types (run.md rev 3), drafts and requests,
// errors, and the phases of the live scopes of .model/live.spec. The page itself is tested in a
// browser (writers/ui-web/tests/browser).
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  EntryError, EntryProblem, HttpError, Member, NoAnswer, SCHEMA, Tagged, ValueError, buildRequest, client,
  decimalEntry, decodeAnswer, decodeJson, draftOf, durationEntry, entryChecks, entryProblem, equal, errorText,
  evaluate, failureOf, fill, formStep, graphMarks, graphPositions, graphRequest, holdChecks, idempotencyKey, inputText, itemKeys, keyOf, keySkew,
  liveAttribute, loadedStep, mappedTone, message, mount, outcomeUnknown, parseJson, partsText, queryString, readSince, runErrorOf, same, segment, sender,
  stateGraph, tagged, taggedRecord, textOf, barWidths, linePath, ringArcs, ringTotal, leaveMenus, shownRows,
  ages, clockText, spanText, columnTotal, figureNumeral, figureText, figureUnits, namesOf, rowOrder,
} from "./app.js"

const env = (values) => Object.assign(Object.create(null), values)
const p = (...path) => ({p: path})
const m = name => ({m: name})

test("a path reads through records and maps; anything else is unknown", () => {
  const e = env({v1: {phase: new Member("Ready"), data: [{id: "t1"}]}, v2: {set: new Map([["title", '"x"']])}})
  assert.deepEqual(evaluate(p("v1", "data"), e), [{id: "t1"}])
  assert.equal(evaluate(p("v2", "set", "title"), e), '"x"')
  assert.equal(evaluate(p("v1", "missing"), e), undefined)
  assert.equal(evaluate(p("v1", "data", "id"), e), undefined)
  assert.equal(evaluate(p("v9"), e), undefined)
})

test("comparison is three-valued and values of different kinds are unequal", () => {
  const e = env({v1: {phase: new Member("Failed"), refusal: undefined, step: 3, big: 9223372036854775807n, text: "Failed"}})
  assert.equal(evaluate({eq: [p("v1", "phase"), m("Failed")]}, e), true)
  assert.equal(evaluate({eq: [p("v1", "text"), m("Failed")]}, e), false)
  assert.equal(evaluate({ne: [p("v1", "refusal"), {v: ""}]}, e), undefined)
  assert.equal(evaluate({eq: [p("v1", "step"), {n: "3"}]}, e), true)
  assert.equal(evaluate({eq: [p("v1", "big"), {n: "9223372036854775807"}]}, e), true)
  assert.equal(evaluate({eq: [{none: true}, {none: true}]}, e), undefined)
  assert.equal(same(new Tagged({kind: "text", value: "a"}), new Tagged({kind: "text", value: "a"})), true)
  assert.equal(same([1, "a"], [1, "a"]), true)
  assert.equal(same([1, undefined], [1, "a"]), undefined)
})

// A Value equals a value of another type by its kind (contracts §3), and a path reads its kind and
// the items of a list (records/console-design.md D117).
test("a tagged value compares by its kind and a path reads its kind and its items", () => {
  const t = value => new Tagged(value)
  assert.equal(same(t({kind: "text", value: ""}), ""), true)
  assert.equal(same("", t({kind: "text", value: "a"})), false)
  assert.equal(same(t({kind: "bool", value: true}), true), true)
  assert.equal(same(t({kind: "text", value: "true"}), true), false)
  assert.equal(same(t({kind: "nat", value: 3}), 3), true)
  assert.equal(same(t({kind: "duration", ms: 2000}), 2000), true)
  assert.equal(same(t({kind: "member", name: "High"}), new Member("High")), true)
  assert.equal(same(t({kind: "member", name: "High"}), "High"), false)
  assert.equal(same(t({kind: "ref", name: "milk"}), "milk"), false)
  assert.equal(same(t({kind: "list", items: [{kind: "text", value: "a"}]}), ["a"]), true)
  assert.equal(same(t({kind: "text", value: ""}), undefined), undefined)

  const e = env({v: {
    list: t({kind: "list", items: [{kind: "text", value: "ann"}, {kind: "nat", value: 2}]}),
    text: t({kind: "text", value: ""}),
  }})
  assert.equal(evaluate(p("v", "list", "kind"), e), "list")
  assert.equal(evaluate({eq: [p("v", "text", "kind"), {v: "text"}]}, e), true)
  assert.deepEqual(evaluate(p("v", "list", "items"), e).map(textOf), ["ann", "2"])
  assert.equal(evaluate(p("v", "text", "items"), e), undefined)
  assert.equal(evaluate(p("v", "text", "value"), e), undefined)
  assert.equal(evaluate({eq: [p("v", "text"), {v: ""}]}, e), true)
})

// count of contracts §3 (records/console-design.md D140): the items of a list, also of a tagged one,
// and the entries of a map; unknown for an absent value and every other kind.
test("count counts a list's items and a map's entries; anything else is unknown", () => {
  const t = value => new Tagged(value)
  const e = env({v: {
    warnings: ["a", "b", "c"],
    none: [],
    open: new Map([["o1", "x"], ["o2", "y"]]),
    tagged: t({kind: "list", items: [{kind: "nat", value: 1}]}),
    text: "abc",
    record: {items: ["a"]},
    flag: t({kind: "text", value: "ab"}),
  }})
  assert.equal(evaluate({count: p("v", "warnings")}, e), 3)
  assert.equal(evaluate({count: p("v", "none")}, e), 0)
  assert.equal(evaluate({count: p("v", "open")}, e), 2)
  assert.equal(evaluate({count: p("v", "tagged")}, e), 1)
  for (const field of ["text", "record", "flag", "missing"]) {
    assert.equal(evaluate({count: p("v", field)}, e), undefined, field)
  }
  assert.equal(evaluate({eq: [{count: p("v", "warnings")}, {n: "3"}]}, e), true)
  // The number of items equal to a value (D178): of a list, and of a field of each item of one.
  const g = {gaps: [{id: "a", status: new Member("Open"), n: 1}, {id: "b", status: new Member("Done"), n: 2},
    {id: "c", status: new Member("Open")}], names: ["x", "y", "x"]}
  assert.equal(evaluate({count: [p("names"), {v: "x"}]}, g), 2)
  assert.equal(evaluate({count: [p("names"), {v: "z"}]}, g), 0)
  assert.equal(evaluate({count: [p("gaps", "status"), {m: "Open"}]}, g), 2)
  assert.equal(evaluate({count: [p("gaps", "status"), {v: "Open"}]}, g), 0, "a text is no member")
  assert.equal(evaluate({count: [p("gaps", "n"), {n: "2"}]}, g), undefined, "an item without a value")
  assert.equal(evaluate({count: [p("gaps"), {none: true}]}, g), undefined)
  assert.equal(evaluate({count: [p("nothing"), {v: "x"}]}, g), undefined)
  assert.throws(() => evaluate({count: [{v: "x"}, {v: "x"}]}, g), ValueError)
  assert.equal(textOf(evaluate({count: p("v", "open")}, e)), "2")
})

// The orderings of contracts §3 (records/console-design.md D141): two naturals, exact beyond 2^53,
// also tagged ones, or two durations; unknown for any other pair, an absent value among them.
test("lt, le, gt and ge order naturals and durations; any other pair is unknown", () => {
  const t = value => new Tagged(value)
  const e = env({v: {
    warnings: ["a", "b"],
    big: 9223372036854775807n,
    step: t({kind: "nat", value: 3}),
    wait: t({kind: "duration", ms: 2000}),
    long: t({kind: "duration", ms: 5000}),
    text: "2",
  }})
  const n = digits => ({n: digits})
  const cases = [
    [{gt: [{count: p("v", "warnings")}, n("0")]}, true],
    [{gt: [{count: p("v", "warnings")}, n("2")]}, false],
    [{ge: [{count: p("v", "warnings")}, n("2")]}, true],
    [{lt: [n("1"), n("2")]}, true],
    [{le: [n("2"), n("2")]}, true],
    [{lt: [n("9223372036854775806"), p("v", "big")]}, true],
    [{ge: [p("v", "step"), n("3")]}, true],
    [{lt: [p("v", "wait"), p("v", "long")]}, true],
    [{gt: [p("v", "wait"), n("1000")]}, undefined],
    [{lt: [p("v", "text"), n("3")]}, undefined],
    [{lt: [p("v", "missing"), n("3")]}, undefined],
    [{lt: [{v: true}, {v: false}]}, undefined],
  ]
  for (const [expr, expected] of cases) assert.equal(evaluate(expr, e), expected, JSON.stringify(expr))
  // A tone mapping reads the Boolean of a comparison by its text, an unknown one the default.
  const tone = of => ({of: [{x: {gt: [{count: p("v", of)}, n("0")]}}], cases: {true: "warn", false: "ok"}, default: "neutral"})
  assert.equal(mappedTone(tone("warnings"), partsText(tone("warnings").of, e)), "warn")
  assert.equal(mappedTone(tone("missing"), partsText(tone("missing").of, e)), "neutral")
})

test("and, or, not and implies follow the three-valued tables; istrue is never unknown", () => {
  const T = {v: true}
  const F = {v: false}
  const U = {none: true}
  const e = env({})
  assert.equal(evaluate({and: [F, U]}, e), false)
  assert.equal(evaluate({and: [T, U]}, e), undefined)
  assert.equal(evaluate({and: [T, T]}, e), true)
  assert.equal(evaluate({or: [T, U]}, e), true)
  assert.equal(evaluate({or: [F, U]}, e), undefined)
  assert.equal(evaluate({or: [F, F]}, e), false)
  assert.equal(evaluate({not: U}, e), undefined)
  assert.equal(evaluate({not: F}, e), true)
  assert.equal(evaluate({istrue: U}, e), false)
  assert.equal(evaluate({istrue: {v: "true"}}, e), false)
  assert.equal(evaluate({istrue: T}, e), true)
  assert.equal(evaluate({implies: [F, U]}, e), true)
  assert.equal(evaluate({implies: [U, T]}, e), true)
  assert.equal(evaluate({implies: [T, F]}, e), false)
  assert.equal(evaluate({implies: [T, U]}, e), undefined)
  assert.equal(evaluate({implies: [U, F]}, e), undefined)
  assert.equal(evaluate({implies: [T, T]}, e), true)
  assert.throws(() => evaluate({mul: [T, F]}, e), ValueError)
})

test("a run shows texts as they are and a value of the API as its canonical text", () => {
  assert.equal(textOf("milk"), "milk")
  assert.equal(textOf(new Tagged({kind: "text", value: 'say "hi"'})), 'say "hi"')
  assert.equal(textOf(new Tagged({kind: "list", items: [{kind: "text", value: "ann"}, {kind: "text", value: "ben"}]})), '["ann", "ben"]')
  assert.equal(textOf(new Tagged({kind: "nat", value: 9223372036854775807n})), "9223372036854775807")
  assert.equal(textOf(new Member("Moved")), "Moved")
  assert.equal(textOf(7), "7")
  assert.equal(textOf(false), "false")
  assert.equal(textOf(undefined), "")
  assert.equal(textOf(["a", "b"]), "[a, b]")
  assert.equal(textOf({id: "t1"}), "")
  assert.throws(() => new Tagged({kind: "text"}), ValueError)
})

test("parts join texts, expressions and the segments of an instance path", () => {
  const e = env({v1: {collection: "tickets", error: "HTTP 503: busy", id: "task::milk"}})
  assert.equal(partsText("plain", e), "plain")
  assert.equal(partsText(["Could not read ", {x: p("v1", "collection")}, ": ", {x: p("v1", "error")}], e), "Could not read tickets: HTTP 503: busy")
  assert.equal(partsText(["list.", {sx: [{x: p("v1", "id")}]}, ".item-input"], e), "list.task_3A_3Amilk.item-input")
  assert.equal(partsText([{sx: [{x: p("v1", "missing")}]}], e), "_")
  assert.equal(partsText([{sx: "a b"}], e), "a_20b")
  assert.throws(() => partsText([{path: 0}], e), ValueError)
  assert.throws(() => partsText([{q: 1}], e), ValueError)
})

test("a segment of an instance path keeps letters, digits and dashes and escapes every other byte", () => {
  assert.equal(segment("read-error"), "read-error")
  assert.equal(segment("t1"), "t1")
  assert.equal(segment("task::milk"), "task_3A_3Amilk")
  assert.equal(segment("a.b c_d"), "a_2Eb_20c_5Fd")
  assert.equal(segment("é"), "_C3_A9")
  assert.equal(segment(""), "_")
  assert.equal(keyOf("1"), "text:1")
  assert.equal(keyOf(1), "nat:1")
  assert.equal(keyOf(new Member("Open")), "member:Open")
  assert.equal(keyOf(undefined), undefined)
})

// Trace lines as studio's session answers them: step 0 is the initial line of each instance, so no
// field of a line identifies it and the list is keyed by position.
const TRACE = [
  {step: 0, instance: "alice", outcome: new Member("Initial")},
  {step: 0, instance: "bob", outcome: new Member("Initial")},
  {step: 1, instance: "alice", outcome: new Member("Moved")},
]

test("a list keyed by position keys each item by its index from 0, also where its fields repeat", () => {
  const byPosition = {each: p("v1", "data"), as: "v2", key: p("v3"), pos: "v3"}
  const keyed = itemKeys(byPosition, TRACE, env({}))
  assert.deepEqual(keyed.map(k => k.key), ["nat:0", "nat:1", "nat:2"])
  assert.deepEqual(keyed.map(k => [k.env.v2.instance, k.env.v3]), [["alice", 0], ["bob", 1], ["alice", 2]])
  assert.equal(partsText([{sx: [{x: p("v3")}]}], keyed[2].env), "2")
  assert.deepEqual(itemKeys(byPosition, [], env({})), [])
})

test("a list keyed by identity keys each item by it; a repeated or absent key fails by name", () => {
  const byName = {each: p("v1", "data"), as: "v2", key: p("v2", "name")}
  const keyed = itemKeys(byName, [{name: "milk"}, {name: "bread"}], env({}))
  assert.deepEqual(keyed.map(k => k.key), ["text:milk", "text:bread"])
  assert.throws(() => itemKeys({...byName, key: p("v2", "step")}, TRACE, env({})),
    e => e instanceof ValueError && e.message === "the key step \"0\" occurs twice in the list")
  assert.throws(() => itemKeys(byName, [{name: "milk"}, {}], env({})),
    e => e instanceof ValueError && e.message === "item 2 of the list has no key name")
  assert.throws(() => itemKeys({each: p("v1"), as: "v2", key: p("v2")}, ["a", "b", "a"], env({})),
    e => e instanceof ValueError && e.message === "the key \"a\" occurs twice in the list")
})

test("a live href goes to a document of the site or an anchor of the page; any other fails by name", () => {
  for (const href of ["guide.html", "guide.html#start", "#top", "", "docs/guide.html", "docs/a-b/c_d.html#e"]) assert.equal(liveAttribute("href", href), href)
  for (const href of ["https://example.org", "//example.org", "/index.html", "../index.html", "docs//guide.html", "docs/", "javascript:alert(1)"]) {
    assert.throws(() => liveAttribute("href", href), e => e instanceof ValueError && e.message === `the href ${JSON.stringify(href)} is no document of the site and no anchor of the page`, href)
  }
  assert.equal(liveAttribute("class", "https://example.org"), "https://example.org")
})

// The one rule of a bar's length (records/console-design.md D107), on the cases the writer's unit test
// holds (bar_widths in src/compile.rs): the value's share of the largest value, in percent with two
// digits after the point, rounded down; every bar 0 when the largest value is 0.
test("a bar is as long as its value's share of the largest value", () => {
  assert.deepEqual(barWidths(["42", "21", "0"]), ["100.00%", "50.00%", "0.00%"])
  assert.deepEqual(barWidths(["120", "90", "30"]), ["100.00%", "75.00%", "25.00%"])
  assert.deepEqual(barWidths(["1", "3"]), ["33.33%", "100.00%"])
  assert.deepEqual(barWidths(["2", "3"]), ["66.66%", "100.00%"])
  assert.deepEqual(barWidths(["1.5", "3", "0.000000001"]), ["50.00%", "100.00%", "0.00%"])
  assert.deepEqual(barWidths(["0", "0"]), ["0.00%", "0.00%"])
  assert.deepEqual(barWidths(["9223372036854775807", "1"]), ["100.00%", "0.00%"])
  assert.deepEqual(barWidths([]), [])
  for (const value of ["-1", "1.", ".5", "one", "1.0000000001", "9223372036854775808", "", undefined]) {
    assert.throws(() => barWidths(["1", value]),
      e => e instanceof ValueError && e.message === `the bar's value ${JSON.stringify(value)} is no number`, String(value))
  }
})

// The one rule of a ring's arcs and of its sum (records/console-design.md D181), on the cases the
// writer's unit tests hold (src/ring.rs).
test("the arcs of a ring fill it", () => {
  const of = values => ringArcs(values).map(a => `${a.start}+${a.length}`)
  assert.deepEqual(of(["2", "1", "1"]), ["0.00+50.00", "50.00+25.00", "75.00+25.00"])
  assert.deepEqual(of(["1", "1", "1"]), ["0.00+33.33", "33.33+33.33", "66.66+33.34"])
  assert.deepEqual(of(["0", "3"]), ["0.00+0.00", "0.00+100.00"])
  assert.deepEqual(of(["1.5", "0.5"]), ["0.00+75.00", "75.00+25.00"])
  assert.deepEqual(of(["0", "0"]), ["0.00+0.00", "0.00+0.00"])
  assert.deepEqual(of(["9223372036854775807", "1"]), ["0.00+99.99", "99.99+0.01"])
  assert.deepEqual(of([]), [])
  for (const value of ["-1", "1.", "one", "", undefined]) {
    assert.throws(() => ringArcs(["1", value]),
      e => e instanceof ValueError && e.message === `the part's value ${JSON.stringify(value)} is no number`, String(value))
  }
})

// The one rule of the line of a figure's past (records/console-design.md D219), on the cases the
// writer's unit test holds (src/line.rs).
test("a line is drawn of its points", () => {
  const cases = JSON.parse(readFileSync(new URL("../tests/line-cases.json", import.meta.url), "utf8"))
  for (const {name, points, path, past, error} of cases) {
    const of = () => linePath(points.map(([at, value]) => ({at, value: value ?? undefined})))
    if (error !== undefined) {
      assert.throws(of, e => e instanceof ValueError && e.message === error, name)
      continue
    }
    const line = of()
    assert.equal(line.path, path, name)
    assert.deepEqual(line.past && [line.past.first, line.past.last, line.past.lowest, line.past.highest], past ?? undefined, name)
  }
})

test("a thousand points are a short path", () => {
  const {path, past} = linePath(Array.from({length: 1000}, (_, i) => ({at: String(i), value: String(i * 7919 % 1000)})))
  assert.ok(path.match(/[ML]/g).length <= 804, path)
  assert.deepEqual(past, {first: "0", last: "81", lowest: "0", highest: "999"})
  assert.match(path, /^M0 1000L.*L200 919$/)
})

// The one rule of the names in a text (records/console-design.md D237), on the cases the writer's
// unit test holds (src/compile.rs).
test("a name in a text stands between two backquotes", () => {
  for (const {text, pieces} of JSON.parse(readFileSync(new URL("../tests/names-cases.json", import.meta.url), "utf8"))) {
    assert.deepEqual(namesOf(text), pieces, text)
  }
})

// The one rule of how long something took or has run (records/console-design.md D221), on the cases
// the writer's unit test holds (src/time.rs).
test("a span is its two largest units", () => {
  for (const {ms, took, runs} of JSON.parse(readFileSync(new URL("../tests/span-cases.json", import.meta.url), "utf8"))) {
    assert.equal(spanText(BigInt(ms), false), took, ms)
    assert.equal(spanText(BigInt(ms), true), runs, ms)
  }
})

test("a clock time has its date unless it is today", () => {
  const noon = new Date(2026, 11, 23, 12, 0, 0).getTime()
  assert.equal(clockText(new Date(2026, 11, 23, 9, 5, 7).getTime(), noon), "09:05:07")
  assert.equal(clockText(new Date(2026, 11, 22, 23, 59, 59).getTime(), noon), "2026-12-22 23:59:59")
  assert.throws(() => clockText(9223372036854775807n, noon), /outside the calendar/)
})

test("the ages of a page share one timer, which stops with the last of them", () => {
  let now = 0
  const waiting = []
  const clock = {now: () => now}
  const timers = {setTimeout: (f, ms) => waiting.push({f, ms}), clearTimeout: () => waiting.pop()}
  const all = ages({clock, timers})
  const said = []
  const [one, two] = [() => said.push("one"), () => said.push("two")]
  all.run(one)
  all.run(two)
  all.run(one)
  assert.deepEqual(waiting.map(t => t.ms), [1000])
  now = 1010
  waiting.shift().f()
  assert.deepEqual(said, ["one", "two"])
  // The next second counts from the first, not from the late call.
  assert.deepEqual(waiting.map(t => t.ms), [990])
  all.stop(one)
  assert.equal(waiting.length, 1)
  all.stop(two)
  assert.equal(waiting.length, 0)
  // Each age of one answer counts from the moment the page first held it.
  assert.equal(all.moment(5), 1010)
  now = 4000
  assert.equal(all.moment(5), 1010)
  assert.equal(all.moment(6), 4000)
})

// The one rule of a figure and of a total (records/console-design.md D222), on the cases the
// writer's unit tests hold (src/figure.rs).
const FIGURES = JSON.parse(readFileSync(new URL("../tests/figure-cases.json", import.meta.url), "utf8"))

test("a figure groups its thousands and rounds to its digits", () => {
  for (const {value, digits, text} of FIGURES.texts) assert.equal(figureText(figureUnits(value), digits ?? undefined), text, value)
  for (const text of FIGURES.none) assert.equal(figureUnits(text), undefined, text)
  assert.equal(figureUnits(undefined), undefined)
})

test("a total is exact, and none without a figure", () => {
  const said = units => figureNumeral(units)
  for (const {values, sum, largest} of FIGURES.sums) {
    assert.equal(said(columnTotal("sum", values.map(figureUnits))), sum)
    assert.equal(said(columnTotal("largest", values.map(figureUnits))), largest)
  }
  assert.equal(columnTotal("sum", []), undefined)
})

test("rows go by their figures or texts, one without a value last either way", () => {
  assert.deepEqual(rowOrder([3n, undefined, 12n, 3n], true), [2, 0, 3, 1])
  assert.deepEqual(rowOrder([3n, undefined, 12n, 3n], false), [0, 3, 2, 1])
  assert.deepEqual(rowOrder(["b 10", "a", "b 9"], false), [1, 2, 0])
  assert.deepEqual(rowOrder(["b", 4n, undefined], false), [1, 0, 2])
})

test("a decimal of an answer is a text, which keeps its digits", () => {
  const types = {Bill: {fields: [{name: "cost", type: {kind: "named", name: "Decimal"}, required: true}]}}
  const read = json => decodeAnswer(types, "Bill", parseJson(json))
  assert.equal(textOf(read(`{"cost": "0.42"}`).cost), "0.42")
  assert.throws(() => read(`{"cost": 0.42}`), /gives a Decimal as a text/)
  assert.throws(() => read(`{"cost": "much"}`), ValueError)
})

// A menu (records/console-design.md D183) closes when the click leaves it or chooses a link in it, and
// stays while the person clicks elsewhere in it.
test("a click outside a menu or on its link closes it", () => {
  const link = {closest: () => link}
  const text = {closest: () => null}
  const outside = {closest: () => null}
  const menu = () => ({open: true, contains: t => t === link || t === text})
  for (const [target, open] of [[link, false], [text, true], [outside, false]]) {
    const menus = [menu()]
    leaveMenus(menus, target)
    assert.equal(menus[0].open, open)
  }
})

// The rows two filters choose (records/console-design.md D187): a row shows when it has every chosen
// value among its texts of that facet, and the empty value chooses every row.
test("a row shows when it has the value every filter chose", () => {
  const rows = [{status: ["Open"], goal: ["speed", "size"]}, {status: ["Closed"], goal: ["size"]}, {status: ["Open"]}]
  assert.deepEqual(shownRows(rows, {}), [true, true, true])
  assert.deepEqual(shownRows(rows, {status: "", goal: ""}), [true, true, true])
  assert.deepEqual(shownRows(rows, {status: "Open", goal: ""}), [true, false, true])
  assert.deepEqual(shownRows(rows, {status: "Open", goal: "size"}), [true, false, false])
  assert.deepEqual(shownRows(rows, {status: "", goal: "size"}), [true, true, false])
  assert.deepEqual(shownRows(rows, {status: "open"}), [false, false, false])
  assert.deepEqual(shownRows(rows, {toString: "x"}), [false, false, false])
  assert.deepEqual(shownRows([], {status: "Open"}), [])
})


test("the sum of a ring is written as a number is", () => {
  assert.equal(ringTotal(["2", "1", "1"]), "4")
  assert.equal(ringTotal(["1.5", "0.25"]), "1.75")
  assert.equal(ringTotal(["0.5", "0.5"]), "1")
  assert.equal(ringTotal(["10", "0"]), "10")
  assert.equal(ringTotal([]), "0")
})

test("a live href of a page below the site's root directory goes up to the document it names", () => {
  const nested = {root: "../../"}
  assert.equal(liveAttribute("href", "index.html", nested), "../../index.html")
  assert.equal(liveAttribute("href", "docs/guide.html#top", nested), "../../docs/guide.html#top")
  assert.equal(liveAttribute("href", "#top", nested), "#top")
  assert.equal(liveAttribute("href", "", nested), "")
  assert.equal(liveAttribute("href", "https://example.org/a.html", {external: true, root: "../"}), "https://example.org/a.html")
  assert.throws(() => liveAttribute("href", "../x.html", nested), e => e instanceof ValueError && e.message.startsWith("the href"))
})

test("a live external address is an absolute http or https URL; any other fails by name", () => {
  const external = {external: true}
  for (const href of ["https://example.org", "http://example.org/", "https://docs.example.org:8443/a-b_c.html?q=1&r=%20#top", "https://example.org/a(b)!$'*+,;=~@:[x]"]) {
    assert.equal(liveAttribute("href", href, external), href)
  }
  for (const href of ["https://", "https://example..org", "https://user@example.org", "https://example.org:123456", "https://exa mple.org",
    "https://example.org/a b", "https://example.org/<x>", "HTTPS://example.org", "ftp://example.org", "javascript:alert(1)", "//example.org", "guide.html"]) {
    assert.throws(() => liveAttribute("href", href, external),
      e => e instanceof ValueError && e.message === `the external address ${JSON.stringify(href)} is no absolute http or https URL`, href)
  }
  assert.throws(() => liveAttribute("href", "https://example.org", {external: false}), e => e instanceof ValueError && e.message.startsWith("the href"))
})

// A local server's URL is an external address (records/console-design.md D108), on the cases the
// writer's unit test holds (external_link): the loopback addresses by name, IPv4 and IPv6; another
// scheme, a user name and another IPv6 address stay refused.
test("a live local server's URL is an external address; another scheme, a user name or IPv6 address fails by name", () => {
  const external = {external: true}
  for (const href of ["http://127.0.0.1:7431/", "http://127.0.0.1:7431/report?run=3#jobs", "http://localhost:7431/report",
    "https://localhost:8443", "http://[::1]:7431/", "http://[::1]:7431/logs/run.txt", "http://[::1]/", "http://[::1]"]) {
    assert.equal(liveAttribute("href", href, external), href)
  }
  for (const href of ["file:///tmp/report.csv", "file://localhost/report.csv", "ftp://127.0.0.1/report.csv", "ws://localhost:7431/",
    "javascript:alert(1)", "http://user@127.0.0.1:7431/", "http://user:secret@localhost:7431/", "http://@localhost/", "http://[::2]:7431/",
    "http://[fe80::1]/", "http://[0:0:0:0:0:0:0:1]/", "http://[::1", "http://[::1]x/", "http://[::1]:/", "http://[::1]:123456/", "http://::1/"]) {
    assert.throws(() => liveAttribute("href", href, external),
      e => e instanceof ValueError && e.message === `the external address ${JSON.stringify(href)} is no absolute http or https URL`, href)
  }
})

const named = (name, ...args) => args.length ? {kind: "named", name, args} : {kind: "named", name}
const TEXT = named("Text")
const NATURAL = named("Natural")
const BOOL = named("Bool")
const required = (name, type) => ({name, type, required: true})
const optional = (name, type, value) => value === undefined ? {name, type, required: false} : {name, type, required: false, default: value}

// The answer types of the console's uses as the writer declares them from .model/service.spec, with
// all their check clauses compiled into expressions of the program; none is left unchecked.
const check = (clause, test) => ({clause, test})
const filled = name => check(`${name} != ""`, {ne: [p(name), {v: ""}]})
const distinct = name => check(`unique(${name})`, {unique: p(name)})
const identity = name => check(`identity(${name})`, {identity: p(name)})
const TYPES = {
  "ui::ServiceInstance": {
    fields: [
      required("name", TEXT), optional("state", TEXT, ""), optional("values", named("List", named("ui::ValueEntry")), []),
      optional("runErrors", named("List", named("ui::RunErrorEntry")), []),
    ],
    checks: [filled("name"), distinct("values"), distinct("runErrors"), identity("name")],
  },
  "ui::ValueEntry": {fields: [required("field", TEXT), required("value", named("Value"))], checks: [filled("field"), identity("field")]},
  "ui::RunErrorEntry": {
    fields: [required("field", TEXT), required("runError", TEXT)],
    checks: [filled("field"), filled("runError"), identity("field")],
  },
}

// ui::TraceLine4 and ui::StepOutcome4 as the writer compiles them from .model/service.spec, the trace
// of spec-model/2 (G20) that spec-service/4 answers: the live program of the console's golden page on
// spec-service/4.
const CONSOLE = JSON.parse(readFileSync(new URL("../tests/golden/todo-docker-v2/index.html", import.meta.url), "utf8")
  .match(/<script type="application\/json" id="ui-live">(.*?)<\/script>/s)[1])
for (const name of ["ui::TraceLine4", "ui::StepOutcome4"]) TYPES[name] = CONSOLE.types[name]

// The trace lines the schema allows and refuses (writers/fixtures/plugin4, held to
// trace-line.schema.json by writers/ui-web/tests/plugin4.rs).
const TRACE_LINES = JSON.parse(readFileSync(new URL("../../fixtures/plugin4/trace-lines.json", import.meta.url), "utf8"))

const BREAD = {
  name: "bread", type: "TodoTask", state: "Open",
  values: {
    done: {kind: "bool", value: false},
    members: {kind: "list", items: [{kind: "text", value: "alice"}, {kind: "text", value: "bob"}]},
    title: {kind: "text", value: "Rye bread"},
    version: {kind: "nat", value: 2},
  },
}

const fails = (decode, cases) => {
  for (const [json, problem] of cases) {
    assert.throws(() => decode(json), e => e instanceof ValueError && problem.test(e.message), JSON.stringify(json))
  }
}

// The console's list names the key `type` unread (records/console-design.md D109): the API gives each
// instance its type, which no field of a record type can name, `type` being a keyword of spec.
const UNREAD = ["type"]

test("an instance of the list decodes by the fields of ui::ServiceInstance, its values in the answer's order", () => {
  const [instance] = decodeAnswer(TYPES, "List<ui::ServiceInstance>", [BREAD], UNREAD)
  assert.deepEqual(Object.keys(instance), ["name", "state", "values", "runErrors"])
  assert.equal(instance.name, "bread")
  assert.equal(instance.state, "Open")
  assert.deepEqual(instance.values.map(v => v.field), ["done", "members", "title", "version"])
  assert.deepEqual(instance.values.map(v => textOf(v.value)), ["false", '["alice", "bob"]', "Rye bread", "2"])
  const one = json => decodeAnswer(TYPES, "ui::ServiceInstance", json, UNREAD)
  assert.equal(one({name: "n1", type: "Note", state: "", values: {}}).state, "")
  assert.deepEqual(one({name: "n1"}), {name: "n1", state: "", values: [], runErrors: []})
  fails(one, [
    [null, /^ui::ServiceInstance: null is no object of ui::ServiceInstance$/],
    [[], /^ui::ServiceInstance: \[\] is no object of ui::ServiceInstance$/],
    [{type: "T"}, /^ui::ServiceInstance: no field name \(Text\) of ui::ServiceInstance$/],
    [{name: "a", state: 3}, /^ui::ServiceInstance field state: 3 is no text$/],
    [{name: "a", values: "x"}, /^ui::ServiceInstance field values: "x" is no list of ui::ValueEntry$/],
    [{name: "a", values: {x: {kind: "text"}}}, /^ui::ServiceInstance field values entry "x": not a value of spec-model\/1/],
    [{name: "a", values: [{field: "x"}]}, /^ui::ServiceInstance field values item 1: no field value \(Value\) of ui::ValueEntry$/],
    [{name: "a", values: [{field: "x", value: "plain"}]}, /^ui::ServiceInstance field values item 1 field value: not a value of spec-model\/1/],
    [{name: "a", runErrors: {total: 7}}, /^ui::ServiceInstance field runErrors entry "total": 7 is no text$/],
  ])
})

test("a derived field in error is no value of the instance and is named in its runErrors (run.md rev 5)", () => {
  const [acct] = decodeAnswer(TYPES, "List<ui::ServiceInstance>", parseJson(
    '[{"name":"acct","type":"Account","state":"Open","values":{"balance":{"kind":"nat","value":9223372036854775807}},' +
    '"runErrors":{"doubled":"number-overflow","ratio":"number-undefined"}}]'), UNREAD)
  assert.deepEqual(acct.values.map(v => [v.field, textOf(v.value)]), [["balance", "9223372036854775807"]])
  assert.deepEqual(acct.runErrors, [{field: "doubled", runError: "number-overflow"}, {field: "ratio", runError: "number-undefined"}])
})

test("each line spec sim --v2 writes for todo-docker and console-kinds decodes as a ui::TraceLine4 and holds its checks", () => {
  const read = name => JSON.parse(readFileSync(new URL(`../../fixtures/plugin4/${name}`, import.meta.url), "utf8"))
  const [todo, kinds] = [read("sim-v2-todo.json"), read("sim-v2-kinds.json")]
  const outcomes = {moved: "Moved", refused: "Refused", unknown: "Unknown", answered: "Answered", initial: "Initial"}
  for (const json of [...todo.trace, todo.step.line, ...kinds.trace, kinds.step.line]) {
    const line = decodeAnswer(TYPES, "ui::TraceLine4", json)
    assert.deepEqual(line.outcome, new Member(outcomes[json.outcome]))
    assert.equal(line.transition, json.transition)
    assert.equal(line.refusal, json.refusal)
  }
})

test("a trace line decodes by the fields of ui::TraceLine4, its outcome a StepOutcome4 member", () => {
  const line = json => decodeAnswer(TYPES, "ui::TraceLine4", json)
  const [initial, moved, refused, answered, , unknown] = TRACE_LINES.valid.filter(e => !e.irRefuses).map(e => line(e.line))
  assert.deepEqual(moved.outcome, new Member("Moved"))
  assert.equal(moved.transition, "system:Presence/operation:goOffline/outcome:0")
  assert.equal(moved.refusal, undefined)
  assert.equal(moved.set.get("seen"), "3")
  assert.deepEqual(moved.violations, [])
  assert.equal(initial.transition, undefined)
  assert.deepEqual(initial.unknown, ["let.full"])
  assert.deepEqual(refused.outcome, new Member("Refused"))
  assert.equal(refused.refusal, "Away")
  assert.deepEqual(answered.outcome, new Member("Answered"))
  assert.equal(answered.answer.get("count"), "2")
  assert.deepEqual(unknown.open, ["monotoneCursorWithinList(state.cursor)"])
  assert.equal(line(parseJson('{"step":9223372036854775807,"instance":"a","event":"e","transition":"system:A/operation:e","from":"A","to":"A","outcome":"refused","refusal":"no-outcome"}')).step, 9223372036854775807n)
  const step = {step: 1, instance: "a", event: "e", transition: "system:A/operation:e/outcome:0", from: "A", to: "B", outcome: "moved"}
  fails(line, [
    [{...step, outcome: "ambiguous"}, /^ui::TraceLine4 field outcome: "ambiguous" is none of Moved, Refused, Unknown, Answered, Initial$/],
    [{...step, step: -1}, /^ui::TraceLine4 field step: -1 is outside 0 to/],
    [{...step, set: {n: 5}}, /^ui::TraceLine4 field set entry "n": 5 is no text$/],
    [{...step, to: undefined}, /^ui::TraceLine4: no field to \(Text\) of ui::TraceLine4$/],
    [{...step, unknown: "x"}, /^ui::TraceLine4 field unknown: "x" is no list of Text$/],
  ])
})

test("every trace line the schema allows decodes, but a line of a run of cases; every one it refuses fails", () => {
  const line = json => decodeAnswer(TYPES, "ui::TraceLine4", json)
  for (const {line: json, irRefuses} of TRACE_LINES.valid) {
    if (irRefuses) assert.throws(() => line(json), new RegExp(`the key "${irRefuses}" is no field of ui::TraceLine4`))
    else line(json)
  }
  for (const {line: json, why, irAccepts} of [...TRACE_LINES.invalid, ...TRACE_LINES.contract]) {
    if (irAccepts) line(json)
    else assert.throws(() => line(json), ValueError, why)
  }
})

test("an answer is held to its type's checks: an empty name, and a refusal or a transition where the trace has none, fail by name", () => {
  const one = json => decodeAnswer(TYPES, "ui::ServiceInstance", json)
  const line = json => decodeAnswer(TYPES, "ui::TraceLine4", json)
  const moved = {step: 3, instance: "bread", event: "rename", transition: "system:TodoTask/operation:rename/outcome:0", from: "Open", to: "Open", outcome: "moved"}
  const refused = {...moved, transition: "system:TodoTask/operation:rename/require:1", outcome: "refused", refusal: "Stale"}
  const initial = {step: 0, instance: "bread", event: "", from: "Absent", to: "Absent", outcome: "initial"}
  assert.equal(line(refused).refusal, "Stale")
  assert.equal(line({...refused, outcome: "unknown"}).refusal, "Stale")
  assert.equal(line(moved).refusal, undefined)
  assert.equal(line(initial).step, 0)
  fails(one, [
    [{name: ""}, /^ui::ServiceInstance: the check `name != ""` of ui::ServiceInstance fails$/],
    [{name: "a", values: {"": {kind: "text", value: "x"}}}, /^ui::ServiceInstance field values entry "": the check `field != ""` of ui::ValueEntry fails$/],
    [{name: "a", runErrors: {total: ""}}, /^ui::ServiceInstance field runErrors entry "total": the check `runError != ""` of ui::RunErrorEntry fails$/],
  ])
  const check = clause => new RegExp(`^ui::TraceLine4: the check \`${clause.replace(/[()]/g, "\\$&")}\` of ui::TraceLine4 fails$`)
  fails(line, [
    [{...moved, refusal: "Stale"}, check("present(refusal) implies outcome == Refused or outcome == Unknown")],
    [{...refused, refusal: undefined}, check("outcome == Refused implies present(refusal)")],
    [{...moved, transition: undefined}, check("outcome != Initial implies present(transition)")],
    [{...initial, transition: "system:TodoTask/operation:add"}, check("outcome == Initial implies absent(transition)")],
    [{...moved, event: ""}, check('outcome != Initial implies event != ""')],
    [{...moved, unknown: ["let.full", "let.full"]}, check("unique(unknown)")],
    [{...moved, open: ["a", "a"]}, check("unique(open)")],
    [{...moved, violations: ["cursor <= limit", "cursor <= limit"]}, check("unique(violations)")],
    [{...refused, refusal: ""}, check('refusal != ""')],
    [{...moved, transition: ""}, check('transition != ""')],
    [{...moved, instance: ""}, check('instance != ""')],
    [{...refused, to: "Closed"}, check("outcome != Moved implies to == from")],
    [{...moved, step: 0}, check("step == 0 implies outcome == Initial")],
    [{...initial, event: "add"}, check('outcome == Initial implies step == 0 and event == ""')],
  ])
  fails(json => decodeAnswer(TYPES, "List<ui::ServiceInstance>", json), [
    [[{name: "a"}, {name: ""}], /^List<ui::ServiceInstance> item 2: the check `name != ""` of ui::ServiceInstance fails$/],
  ])
})

test("unique holds when no two items are equal, also records and tagged values; identity across each list", () => {
  const one = json => decodeAnswer(TYPES, "ui::ServiceInstance", json)
  const list = json => decodeAnswer(TYPES, "List<ui::ServiceInstance>", json)
  assert.deepEqual(one({name: "a", values: {x: {kind: "nat", value: 1}, y: {kind: "nat", value: 1}}}).values.map(v => v.field), ["x", "y"])
  assert.deepEqual(list([{name: "a"}, {name: "b"}]).map(i => i.name), ["a", "b"])
  fails(one, [
    [{name: "a", values: [{field: "x", value: {kind: "nat", value: 1}}, {field: "x", value: {kind: "nat", value: 2}}]}, /^ui::ServiceInstance field values: the check `identity\(field\)` of ui::ValueEntry fails: items 1 and 2 share "x"$/],
    [{name: "a", values: {x: {kind: "nat", value: 1}, y: {kind: "nat", value: 2}}, runErrors: [{field: "z", runError: "e"}, {field: "z", runError: "e"}]},
      /^ui::ServiceInstance field runErrors: the check `identity\(field\)` of ui::RunErrorEntry fails: items 1 and 2 share "z"$/],
  ])
  const SHOP_LINES = {
    "shop::Order": {fields: [required("id", TEXT), optional("lines", named("List", named("shop::Line")), [])], checks: [distinct("lines")]},
    "shop::Line": {fields: [required("sku", TEXT), required("count", NATURAL)]},
  }
  const order = json => decodeAnswer(SHOP_LINES, "shop::Order", json)
  assert.equal(order({id: "o1", lines: [{sku: "a", count: 1}, {sku: "a", count: 2}]}).lines.length, 2)
  fails(order, [
    [{id: "o1", lines: [{sku: "a", count: 1}, {sku: "b", count: 1}, {sku: "a", count: 1}]}, /^shop::Order: the check `unique\(lines\)` of shop::Order fails$/],
  ])
  fails(list, [
    [[{name: "a"}, {name: "b"}, {name: "a", state: "Open"}], /^List<ui::ServiceInstance>: the check `identity\(name\)` of ui::ServiceInstance fails: items 1 and 3 share "a"$/],
  ])
  const runErrors = named("List", named("ui::RunErrorEntry"))
  fails(json => decodeJson(json, runErrors, TYPES, "runErrors"), [
    [[{field: "total", runError: "number-overflow"}, {field: "total", runError: "number-undefined"}],
      /^runErrors: the check `identity\(field\)` of ui::RunErrorEntry fails: items 1 and 2 share "total"$/],
  ])
  const ORDERS = {"shop::Order": {fields: [required("id", TEXT), optional("note", named("Option", TEXT))], checks: [identity("note")]}}
  fails(json => decodeAnswer(ORDERS, "shop::Order", json), [[{id: "o1"}, /^shop::Order: the check `identity\(note\)` of shop::Order fails$/]])
  assert.equal(equal({a: [1, new Member("X")], b: new Map([["k", "v"]])}, {b: new Map([["k", "v"]]), a: [1, new Member("X")]}), true)
  assert.equal(equal({a: 1}, {a: 1, b: undefined}), false)
  assert.equal(equal(new Tagged({kind: "nat", value: 2}), new Tagged({kind: "nat", value: 2})), true)
  assert.equal(equal(9223372036854775807n, 9223372036854775807n), true)
  assert.equal(equal("1", 1), false)
})

test("present and absent are decided on a decoded record; a clause outside the compiled expressions is listed unchecked", () => {
  const e = env({refusal: undefined, outcome: new Member("Refused"), title: ""})
  assert.equal(evaluate({present: p("refusal")}, e), false)
  assert.equal(evaluate({absent: p("refusal")}, e), true)
  assert.equal(evaluate({present: p("title")}, e), true)
  assert.equal(evaluate({unique: p("refusal")}, e), undefined)
  assert.equal(evaluate(TYPES["ui::TraceLine4"].checks[13].test, e), true)
  const shop = {"shop::Order": {fields: [required("total", NATURAL)], checks: [], unchecked: ["total > 0"]}}
  assert.deepEqual(decodeAnswer(shop, "shop::Order", {total: 0}), {total: 0})
  assert.deepEqual(holdChecks({total: 0}, "shop::Order", shop["shop::Order"]), {total: 0})
})

// A record type other than the console's: an order of a shop, with a nested record type given as an
// array and as an object keyed by its first field, an inline enum, a closed set, an option and a map.
const SHOP = {
  "shop::Order": {fields: [
    required("id", TEXT), required("total", NATURAL), optional("paid", BOOL, false),
    required("status", {kind: "enum", members: ["Open", "Shipped"]}), required("carrier", named("shop::Carrier")),
    optional("lines", named("List", named("shop::Line")), []), optional("note", named("Option", TEXT)),
    optional("stock", named("Map", TEXT, NATURAL), {}),
  ]},
  "shop::Line": {fields: [required("sku", TEXT), required("count", NATURAL)]},
  "shop::Carrier": {members: ["Post", "Courier"]},
}

test("any record type decodes by its declared fields and the keys its use names unread", () => {
  const SHOP_ANSWER = '[{"id":"o1","total":9223372036854775807,"status":"shipped","carrier":"Post","lines":[{"sku":"a","count":2,"price":"3.0"}],' +
    '"stock":{"a":4},"secret":"x"},{"id":"o2","total":0,"paid":true,"status":"Open","carrier":"courier","lines":{"b":1,"c":3},' +
    '"note":"leave at the door"}]'
  const [o1, o2] = decodeAnswer(SHOP, "List<shop::Order>", parseJson(SHOP_ANSWER), ["price", "secret"])
  assert.deepEqual(o1, {
    id: "o1", total: 9223372036854775807n, paid: false, status: new Member("Shipped"), carrier: new Member("Post"),
    lines: [{sku: "a", count: 2}], stock: new Map([["a", 4]]),
  })
  assert.equal(Object.hasOwn(o1, "note"), false)
  assert.deepEqual(o2, {
    id: "o2", total: 0, paid: true, status: new Member("Open"), carrier: new Member("Courier"),
    lines: [{sku: "b", count: 1}, {sku: "c", count: 3}], note: "leave at the door", stock: new Map(),
  })
  assert.deepEqual(decodeJson({x: 1}, named("Map", TEXT, NATURAL), SHOP, "m"), new Map([["x", 1]]))
  // A key neither the type nor the use names fails by the key and its place, at any depth.
  fails(text => decodeAnswer(SHOP, "List<shop::Order>", parseJson(text)), [[SHOP_ANSWER,
    /^List<shop::Order> item 1: the key "secret" is no field of shop::Order, which has id, total, paid, status, carrier, lines, note, stock$/]])
  fails(text => decodeAnswer(SHOP, "List<shop::Order>", parseJson(text), ["secret"]), [[SHOP_ANSWER,
    /^List<shop::Order> item 1 field lines item 1: the key "price" is no field of shop::Line, which has sku, count$/]])
  // A field of an Option type given null is absent, as serde writes None (records/console-design.md
  // D135); null is no value of any other type.
  const o3 = decodeAnswer(SHOP, "shop::Order", parseJson('{"id":"o3","total":1,"status":"Open","carrier":"Post","note":null}'))
  assert.equal(Object.hasOwn(o3, "note"), false)
  // The null of an Option opens no door to a key the type does not name, which stays refused by its
  // name beside it, also given null, nor to a null for a field of another type (D109).
  fails(text => decodeAnswer(SHOP, "shop::Order", parseJson(text)), [
    ['{"id":"o3","total":1,"status":"Open","carrier":"Post","note":null,"notes":null}',
      /^shop::Order: the key "notes" is no field of shop::Order, which has id, total, paid, status, carrier, lines, note, stock$/],
    ['{"id":"o3","total":1,"status":"Open","carrier":null,"note":null}', /^shop::Order field carrier: null is none of Post, Courier$/],
  ])
})

// Data a page reads is held to its declared type (records/console-design.md D109): a misspelled key
// is refused by its name and its place, before the field it misses, in a list's item, a field's
// record and a trace line; a key the use names unread passes, and no other.
test("a misspelled key of an answer fails by its name and its place", () => {
  const list = (json, unread = UNREAD) => decodeAnswer(TYPES, "List<ui::ServiceInstance>", json, unread)
  fails(list, [
    [[BREAD, {...BREAD, name: "rye", stat: "Open"}],
      /^List<ui::ServiceInstance> item 2: the key "stat" is no field of ui::ServiceInstance, which has name, state, values, runErrors$/],
    [[{nmae: "bread"}], /^List<ui::ServiceInstance> item 1: the key "nmae" is no field of ui::ServiceInstance, which has name, state, values, runErrors$/],
    [[{name: "a", values: [{field: "x", value: {kind: "nat", value: 1}, vlaue: 2}]}],
      /^List<ui::ServiceInstance> item 1 field values item 1: the key "vlaue" is no field of ui::ValueEntry, which has field, value$/],
  ])
  fails(json => list(json, []), [[[BREAD], /^List<ui::ServiceInstance> item 1: the key "type" is no field of ui::ServiceInstance/]])
  fails(json => list(json, ["state"]), [[[BREAD], /^List<ui::ServiceInstance> item 1: the key "type" is no field/]])
  const line = json => decodeAnswer(TYPES, "ui::TraceLine4", json)
  const moved = {step: 7, instance: "queue", event: "join", transition: "system:Queue/operation:join/outcome:0", from: "Open", to: "Open", outcome: "moved"}
  assert.equal(line({...moved, answer: {position: "3"}}).answer.get("position"), "3")
  fails(line, [[{...moved, refusl: "Full"}, /^ui::TraceLine4: the key "refusl" is no field of ui::TraceLine4, which has step, instance, event, transition, from, to, outcome, refusal, set, answer, violations, unknown, open$/]])
})

test("a missing or mistyped declared field fails by its name", () => {
  const base = {id: "o1", total: 1, status: "Open", carrier: "Post"}
  const order = json => decodeAnswer(SHOP, "shop::Order", json)
  assert.equal(order(base).id, "o1")
  fails(order, [
    [{id: "o1", status: "Open", carrier: "Post"}, /^shop::Order: no field total \(Natural\) of shop::Order$/],
    [{...base, paid: "yes"}, /^shop::Order field paid: "yes" is no Boolean$/],
    [{...base, status: "Lost"}, /^shop::Order field status: "Lost" is none of Open, Shipped$/],
    [{...base, carrier: 3}, /^shop::Order field carrier: 3 is none of Post, Courier$/],
    [{...base, lines: [{sku: "a", count: 1}, {sku: "b"}]}, /^shop::Order field lines item 2: no field count \(Natural\) of shop::Line$/],
    [{...base, lines: {a: "one"}}, /^shop::Order field lines entry "a": "one" is no JSON integer$/],
    [{...base, id: null}, /^shop::Order field id: null is no text$/],
    [{...base, paid: null}, /^shop::Order field paid: null is no Boolean$/],
    [{...base, stock: []}, /^shop::Order field stock: \[\] is no object$/],
    [{...base, total: 1.5}, /^shop::Order field total: 1.5 is no natural number/],
  ])
  fails(json => decodeAnswer(SHOP, "List<shop::Order>", json), [[base, /^List<shop::Order>: .* is no list of shop::Order$/]])
  fails(json => decodeAnswer(SHOP, "shop::Carrier", json), [["Post", /^the program declares no record type shop::Carrier$/]])
  fails(json => decodeAnswer(SHOP, "ui::Offer", json), [[{}, /^the program declares no record type ui::Offer$/]])
  fails(json => decodeJson(json, named("Map", NATURAL, NATURAL), SHOP, "m"), [[{a: 1}, /^m: a map keyed by Natural/]])
  fails(json => decodeJson(json, named("Decimal"), SHOP, "d"), [[1.5, /^d: .*gives a Decimal as a text/]])
})

test("a draft takes each named control by its kind", () => {
  const draft = draftOf([
    {name: "actor", kind: "text", value: "ann"},
    {name: "title", kind: "text", value: ""},
    {name: "points", kind: "nat", value: "3"},
    {name: "big", kind: "nat", value: "9223372036854775807"},
    {name: "empty", kind: "nat", value: ""},
    {name: "urgent", kind: "bool", checked: true},
    {name: "pinned", kind: "bool", checked: false},
    {name: "priority", kind: "member", value: "Low", checked: false},
    {name: "priority", kind: "member", value: "High", checked: true},
    {name: "", kind: "text", value: "unnamed"},
  ])
  assert.deepEqual({...draft}, {actor: "ann", title: "", points: 3, big: 9223372036854775807n, urgent: true, pinned: false, priority: new Member("High")})
  assert.equal(Object.getPrototypeOf(draft), null)
  assert.throws(() => draftOf([{name: "n", kind: "nat", value: "-1"}]), ValueError)
})

test("a draft is sent as tagged values; a member as a member", () => {
  assert.deepEqual(tagged("ann"), {kind: "text", value: "ann"})
  assert.deepEqual(tagged(9223372036854775807n), {kind: "nat", value: 9223372036854775807n})
  assert.deepEqual(tagged(true), {kind: "bool", value: true})
  assert.deepEqual(tagged(new Member("High")), {kind: "member", name: "High"})
  assert.deepEqual(tagged(["a"]), {kind: "list", items: [{kind: "text", value: "a"}]})
  assert.deepEqual(tagged(new Tagged({kind: "ref", name: "milk"})), {kind: "ref", name: "milk"})
  assert.throws(() => tagged({a: 1}), /no tagged value/)
  assert.throws(() => tagged(undefined), /no tagged value/)
  assert.deepEqual(taggedRecord(draftOf([{name: "a", kind: "text", value: "x"}])), {a: {kind: "text", value: "x"}})
  assert.throws(() => taggedRecord("x"), /no record/)
})

const LIST = {method: "GET", path: ["api/", {f: "collection"}], body: [], answer: "List<ui::ServiceInstance>", after: ["fire"], refresh: 2000}
const FIRE = {
  method: "POST", path: ["api/", {f: "collection"}, "/", {f: "id"}, "/", {f: "event"}],
  body: [["facts", "empty"], ["args", "record"], ["out", "empty"]], answer: "ui::TraceLine4", after: [], timeout: 10000,
}

test("a request is the use's route with its arguments: segments escaped, the body tagged", () => {
  assert.deepEqual(buildRequest(LIST, {collection: "tickets"}), {method: "GET", path: "api/tickets"})
  const draft = draftOf([{name: "actor", kind: "text", value: "ann"}, {name: "priority", kind: "member", value: "High", checked: true}])
  assert.deepEqual(buildRequest(FIRE, {collection: "tickets", id: "t 1/x", event: "prioritize", args: draft}), {
    method: "POST",
    path: "api/tickets/t%201%2Fx/prioritize",
    body: '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"priority":{"kind":"member","name":"High"}},"out":{}}',
  })
  assert.equal(buildRequest(FIRE, {collection: "tickets", id: "t1", event: "close"}).body, '{"facts":{},"args":{},"out":{}}')
  assert.equal(buildRequest({...LIST, path: "api/all"}, {}).path, "api/all")
  for (const id of [undefined, "", ".", "..", {}]) {
    assert.throws(() => buildRequest(FIRE, {collection: "tickets", id, event: "close"}), /path segment id/)
  }
})

// The console's uses take whole paths from the service's route table (records/console-design.md
// D160): the use names no path, and each call gives its own, filled when the page was built; its
// placeholders take escaped segments as a use's do.
test("a call of a use without a path of its own takes the path the call gives", () => {
  const list = {method: "GET", body: [], answer: "List<ui::ServiceInstance>", after: ["fire"]}
  const fire = {method: "POST", body: [["facts", "empty"], ["args", "record"], ["out", "empty"]], answer: "ui::TraceLine", after: []}
  assert.deepEqual(buildRequest(list, {path: "api/todos"}, "api/todos"), {method: "GET", path: "api/todos"})
  assert.deepEqual(buildRequest(list, {}, ["v2/items"]), {method: "GET", path: "v2/items"})
  const done = ["todos/", {f: "id"}, "/actions/done"]
  assert.deepEqual(buildRequest(fire, {id: "milk 1", event: "complete"}, done), {
    method: "POST", path: "todos/milk%201/actions/done", body: '{"facts":{},"args":{},"out":{}}',
  })
  const any = ["api/todotasks/", {f: "id"}, "/", {f: "event"}]
  assert.equal(buildRequest(fire, {id: "milk", event: "complete"}, any).path, "api/todotasks/milk/complete")
  assert.equal(buildRequest({...list, path: "api/all"}, {}, ["api/own"]).path, "api/own")
  assert.throws(() => buildRequest(list, {}), /names no path and its call gives none/)
  assert.throws(() => buildRequest(fire, {event: "complete"}, done), /path segment id/)
})

// Any relative path a route plan names (records/console-design.md D67): the studio's routes under
// _/studio, one with a placeholder, which takes one escaped segment.
test("a request goes to any relative path of its use, none under api/ assumed", () => {
  const types = {method: "GET", path: "_/studio/types", body: [], answer: "List<StudioType>", after: []}
  const sim = {method: "GET", path: ["_/studio/sim/", {f: "type"}], body: [], answer: "StudioSim", after: []}
  assert.deepEqual(buildRequest(types, {}), {method: "GET", path: "_/studio/types"})
  assert.deepEqual(buildRequest(sim, {type: "todo::Task"}), {method: "GET", path: "_/studio/sim/todo%3A%3ATask"})
  assert.equal(buildRequest(sim, {type: "a b/c"}).path, "_/studio/sim/a%20b%2Fc")
  for (const type of [undefined, "", ".", ".."]) assert.throws(() => buildRequest(sim, {type}), /path segment type/)
})

// Entries of a decimal and a duration field (records/console-design.md D76): what a person types,
// read exactly as contracts §1 writes the value, or an EntryProblem of its case, which the IR's
// message of the case names (D83). The English messages are the kit's defaults as the writer
// renders them into the console's page (tests/golden/console-kinds); the German ones those of the
// synthetic screen of writers/fixtures/jsx/messages (tests/golden/messages-page).
const program = rel => {
  const page = readFileSync(new URL(rel, import.meta.url), "utf8")
  return parseJson(page.match(/<script type="application\/json" id="ui-live">(.*?)<\/script>/s)[1])
}
const KINDS = program("../tests/golden/console-kinds/index.html")
const GERMAN = program("../tests/golden/messages-page/messages.html")

/** The messages of the binding of the page `prog` that fills the label `label`. */
function messagesOf(prog, label) {
  const binding = prog.bindings.find(b => b.messages && b.label === label)
  assert.ok(binding, `the messages of ${label}`)
  return binding.messages
}

/** The messages of the page's form and of its Query. */
const formMessages = prog => prog.bindings.find(b => b.messages?.timeout).messages
const queryMessages = prog => prog.bindings.find(b => b.query && b.messages).messages

const M_DECIMAL = messagesOf(KINDS, "cost")
const M_DURATION = messagesOf(KINDS, "effort")
const M_NATURAL = messagesOf(KINDS, "points")
const M_OPTION = messagesOf(KINDS, "budget")
const M_LIST = messagesOf(KINDS, "steps")
const M_MAP = messagesOf(KINDS, "counts")
const M_FORM = formMessages(KINDS)
const M_QUERY = queryMessages(KINDS)

const dec = (name, value) => ({name, label: name, kind: "decimal", value, messages: M_DECIMAL})
const dur = (name, value) => ({name, label: name, kind: "duration", value, messages: M_DURATION})
const nat = (name, value) => ({name, label: name, kind: "nat", value, messages: M_NATURAL})

test("the IR's message of a case is filled with its machine values; a placeholder without one is refused", () => {
  assert.equal(fill(["HTTP ", {ph: "status"}, ": ", {ph: "code"}], {status: 503, code: "busy"}), "HTTP 503: busy")
  assert.equal(fill(["keine Antwort"], {}), "keine Antwort")
  assert.equal(message(M_DECIMAL, "negative", {label: "cost", entry: '"-1"'}), 'cost: "-1" is negative; a decimal is 0 or more')
  assert.throws(() => fill([{ph: "entry"}], {label: "cost"}), /the placeholder \{"ph":"entry"\} has no value/)
  assert.throws(() => message(M_DECIMAL, "unknown", {}), /no message "unknown"/)
  assert.throws(() => fill("text", {}), ValueError)
})

test("a decimal entry is its canonical numeral, read exactly; zero and the largest decimal too", () => {
  for (const [entry, numeral] of [
    ["12.50", "12.5"], ["7", "7.0"], ["0", "0.0"], ["000.000", "0.0"], ["007.250", "7.25"],
    ["0.000000001", "0.000000001"], ["0.1000000000", "0.1"], ["12.000000001", "12.000000001"],
    ["9223372036.854775807", "9223372036.854775807"], ["9223372036", "9223372036.0"],
    ["9007199254740993", undefined],
  ]) {
    if (numeral === undefined) {
      assert.throws(() => decimalEntry(entry), e => e instanceof EntryProblem && e.code === "above" &&
        e.values.entry === '"9007199254740993"' && e.values.limit === "9223372036.854775807")
    } else assert.equal(decimalEntry(entry), numeral, entry)
  }
})

test("a decimal entry that is empty, negative, malformed, too fine or too large is refused by the message of its case", () => {
  const form = "write digits, optionally a point and digits, such as 12.5"
  for (const [entry, code, message] of [
    ["", "empty", `cost: no decimal given; ${form}`],
    ["-1.5", "negative", 'cost: "-1.5" is negative; a decimal is 0 or more'],
    ["-0", "negative", 'cost: "-0" is negative; a decimal is 0 or more'],
    ["1.2.3", "malformed", `cost: "1.2.3" is no decimal; ${form}`],
    ["1.", "malformed", `cost: "1." is no decimal; ${form}`],
    [".5", "malformed", `cost: ".5" is no decimal; ${form}`],
    ["1e3", "malformed", `cost: "1e3" is no decimal; ${form}`],
    ["1,5", "malformed", `cost: "1,5" is no decimal; ${form}`],
    [" 1.5", "malformed", `cost: " 1.5" is no decimal; ${form}`],
    ["+1.5", "malformed", `cost: "+1.5" is no decimal; ${form}`],
    ["١٢", "malformed", `cost: "١٢" is no decimal; ${form}`],
    ["0.0000000001", "fraction", 'cost: "0.0000000001" has more than 9 digits after the point'],
    ["9223372036.854775808", "above", 'cost: "9223372036.854775808" is above 9223372036.854775807'],
    ["9223372037", "above", 'cost: "9223372037" is above 9223372036.854775807'],
  ]) {
    assert.throws(() => decimalEntry(entry), e => e instanceof EntryProblem && e.code === code, entry)
    assert.equal(entryProblem(dec("cost", entry)), message, entry)
  }
  assert.equal(entryProblem(dec("cost", "12.5")), "")
})

test("a duration entry is its milliseconds by its unit, exact beyond 2^53 - 1 up to 2^63 - 1 ms", () => {
  for (const [entry, ms] of [
    ["90m", 5400000], ["2s", 2000], ["500ms", 500], ["1h", 3600000], ["0ms", 0], ["0h", 0], ["007s", 7000],
    ["2562047788015h", 9223372036854000000n], ["9223372036854775807ms", 9223372036854775807n],
    ["9007199254740991ms", 9007199254740991], ["9007199254740992ms", 9007199254740992n],
  ]) {
    assert.equal(durationEntry(entry), ms, entry)
  }
})

test("a duration entry that is empty, negative, without its unit, malformed or too long is refused by the message of its case", () => {
  const form = "write a natural number and its unit ms, s, m or h, such as 90m"
  for (const [entry, code, message] of [
    ["", "empty", `effort: no duration given; ${form}`],
    ["-5s", "negative", 'effort: "-5s" is negative; a duration is 0 or more'],
    ["5", "malformed", `effort: "5" is no duration; ${form}`],
    ["5 s", "malformed", `effort: "5 s" is no duration; ${form}`],
    ["5S", "malformed", `effort: "5S" is no duration; ${form}`],
    ["1.5s", "malformed", `effort: "1.5s" is no duration; ${form}`],
    ["5min", "malformed", `effort: "5min" is no duration; ${form}`],
    ["2d", "malformed", `effort: "2d" is no duration; ${form}`],
    ["s", "malformed", `effort: "s" is no duration; ${form}`],
    ["9223372036854775808ms", "above", 'effort: "9223372036854775808ms" is above 9223372036854775807ms'],
    ["2562047788016h", "above", 'effort: "2562047788016h" is above 9223372036854775807ms'],
  ]) {
    assert.throws(() => durationEntry(entry), e => e instanceof EntryProblem && e.code === code, entry)
    assert.equal(entryProblem(dur("effort", entry)), message, entry)
  }
  assert.equal(entryProblem(dur("effort", "90m")), "")
  for (const kind of ["text", "nat", "bool", "member"]) assert.equal(entryProblem({name: "x", kind, value: "-1"}), "", kind)
})

test("a draft holds a decimal and a duration as their tagged values, sent exactly; a bad entry is never sent", () => {
  const draft = draftOf([
    {name: "actor", kind: "text", value: "ann"},
    dec("cost", "0012.50"),
    dur("effort", "2562047788015h"),
  ])
  assert.deepEqual(draft.cost, new Tagged({kind: "member", name: "12.5"}))
  assert.deepEqual(draft.effort, new Tagged({kind: "duration", ms: 9223372036854000000n}))
  assert.deepEqual(taggedRecord(draft), {
    actor: {kind: "text", value: "ann"},
    cost: {kind: "member", name: "12.5"},
    effort: {kind: "duration", ms: 9223372036854000000n},
  })
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "quote", args: draft}).body,
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"cost":{"kind":"member","name":"12.5"},' +
      '"effort":{"kind":"duration","ms":9223372036854000000}},"out":{}}',
  )
  const zero = draftOf([dec("cost", "0"), dur("effort", "0ms")])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "quote", args: zero}).body,
    '{"facts":{},"args":{"cost":{"kind":"member","name":"0.0"},"effort":{"kind":"duration","ms":0}},"out":{}}',
  )
  const large = draftOf([dec("cost", "9223372036.854775807")])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "quote", args: large}).body,
    '{"facts":{},"args":{"cost":{"kind":"member","name":"9223372036.854775807"}},"out":{}}',
  )
  for (const control of [dec("x", "-1.5"), dec("x", ""), dec("x", "1.2.3"), dur("x", "-5s"), dur("x", ""), dur("x", "5")]) {
    assert.throws(() => draftOf([control]), e => e instanceof EntryError && e.message.startsWith("x: "), `${control.kind} ${control.value}`)
  }
  assert.throws(() => draftOf([{name: "when", kind: "date", value: "today"}]), /^ValueError: the control when holds a value of no kind the draft reads: "date"$/)
})

test("a natural above the largest is refused by the message of its case; any other text is no natural", () => {
  assert.deepEqual(draftOf([nat("points", "9223372036854775807")]).points, 9223372036854775807n)
  assert.throws(() => draftOf([nat("points", "9223372036854775808")]),
    e => e instanceof EntryError && e.message === 'points: "9223372036854775808" is above 9223372036854775807')
  assert.throws(() => draftOf([nat("points", "-1")]), ValueError)
})

// Optional values (records/console-design.md D77): an option holds the controls of its one entry
// while it is given, its value the part `value`; without an entry it gives no value, and the key is
// left out of `args` (contracts §2), never sent as null or as an empty value.
const option = (name, ...entries) => ({name, label: name, kind: "option", entries, messages: M_OPTION})
const part = (name, kind, value, extra = {}) => ({name, kind, value, messages: {decimal: M_DECIMAL, duration: M_DURATION, nat: M_NATURAL}[kind], ...extra})

test("a given option is the value of its entry's part, an absent one leaves its key out of args", () => {
  const given = draftOf([
    {name: "actor", kind: "text", value: "ann"},
    option("remark", [{name: "value", kind: "text", value: ""}]),
    option("budget", [part("value", "decimal", "0012.50")]),
  ])
  assert.deepEqual(Object.keys(given), ["actor", "remark", "budget"])
  assert.equal(given.remark, "")
  assert.deepEqual(given.budget, new Tagged({kind: "member", name: "12.5"}))
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "comment", args: given}).body,
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"remark":{"kind":"text","value":""},' +
      '"budget":{"kind":"member","name":"12.5"}},"out":{}}',
  )
  const absent = draftOf([{name: "actor", kind: "text", value: "ann"}, option("remark"), option("budget")])
  assert.deepEqual(Object.keys(absent), ["actor"])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "comment", args: absent}).body,
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"}},"out":{}}',
  )
  const one = draftOf([option("remark"), option("budget", [part("value", "decimal", "9223372036.854775807")])])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "comment", args: one}).body,
    '{"facts":{},"args":{"budget":{"kind":"member","name":"9223372036.854775807"}},"out":{}}',
  )
  const others = draftOf([
    option("flag", [{name: "value", kind: "bool", checked: false}]),
    option("count", [part("value", "nat", "9223372036854775807")]),
    option("level", [{name: "value", kind: "member", value: "Low", checked: false}, {name: "value", kind: "member", value: "High", checked: true}]),
    option("wait", [part("value", "duration", "90m")]),
  ])
  assert.deepEqual(taggedRecord(others), {
    flag: {kind: "bool", value: false},
    count: {kind: "nat", value: 9223372036854775807n},
    level: {kind: "member", name: "High"},
    wait: {kind: "duration", ms: 5400000},
  })
})

test("a given option whose entry is not taken, or holds no value, is refused by the option's messages", () => {
  const form = "write digits, optionally a point and digits, such as 12.5"
  for (const [entry, message] of [
    [[part("value", "decimal", "1.2.3")], `budget value: "1.2.3" is no decimal; ${form}`],
    [[part("value", "decimal", "")], `budget value: no decimal given; ${form}`],
    [[part("value", "decimal", "-1")], 'budget value: "-1" is negative; a decimal is 0 or more'],
    [[part("value", "nat", "")], "budget value: no value given"],
    [[{name: "value", kind: "member", value: "Low", checked: false}], "budget value: no value given"],
    [[{name: "other", kind: "text", value: "x"}], "budget value: no value given"],
    [[], "budget value: no value given"],
  ]) {
    assert.throws(() => draftOf([option("budget", entry)]), e => e instanceof EntryError && e.message === message, message)
  }
  assert.throws(
    () => draftOf([option("budget", [{name: "value", kind: "text", value: "a"}], [{name: "value", kind: "text", value: "b"}])]),
    /^ValueError: the option budget holds one value, not 2$/,
  )
})

// Lists (records/console-design.md D78): a list holds one entry per item, its value the part `item`
// of each entry in their order; a list without an entry is the empty list, sent as such.
const list = (name, ...entries) => ({name, label: name, kind: "list", entries, messages: M_LIST})
const decimal = value => [part("item", "decimal", value)]

test("a list is the items of its entries in their order, the empty list without one, sent as a tagged list", () => {
  const draft = draftOf([
    {name: "actor", kind: "text", value: "ann"},
    list("steps", [{name: "item", kind: "text", value: "cut"}], [{name: "item", kind: "text", value: ""}]),
    list("costs"),
    list("levels", [{name: "item", kind: "member", value: "High", checked: true}]),
  ])
  assert.deepEqual(draft.steps, ["cut", ""])
  assert.deepEqual(draft.costs, [])
  assert.deepEqual(draft.levels, [new Member("High")])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "plan", args: draft}).body,
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},' +
      '"steps":{"kind":"list","items":[{"kind":"text","value":"cut"},{"kind":"text","value":""}]},' +
      '"costs":{"kind":"list","items":[]},"levels":{"kind":"list","items":[{"kind":"member","name":"High"}]}},"out":{}}',
  )
})

test("a list of lists of decimals nests tagged lists, each decimal its canonical numeral, empty inner lists kept", () => {
  const draft = draftOf([
    list("costs",
      [list("item", decimal("1.50"), decimal("0"))],
      [list("item")],
      [list("item", decimal("9223372036.854775807"))]),
  ])
  assert.deepEqual(draft.costs, [
    [new Tagged({kind: "member", name: "1.5"}), new Tagged({kind: "member", name: "0.0"})],
    [],
    [new Tagged({kind: "member", name: "9223372036.854775807"})],
  ])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "plan", args: draft}).body,
    '{"facts":{},"args":{"costs":{"kind":"list","items":[' +
      '{"kind":"list","items":[{"kind":"member","name":"1.5"},{"kind":"member","name":"0.0"}]},' +
      '{"kind":"list","items":[]},' +
      '{"kind":"list","items":[{"kind":"member","name":"9223372036.854775807"}]}]}},"out":{}}',
  )
  const durations = draftOf([list("waits", [part("item", "duration", "9223372036854775807ms")])])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "plan", args: durations}).body,
    '{"facts":{},"args":{"waits":{"kind":"list","items":[{"kind":"duration","ms":9223372036854775807}]}},"out":{}}',
  )
})

test("an item that is not taken, or an entry without its item, is named by the list's message and the item's position", () => {
  const form = "write digits, optionally a point and digits, such as 12.5"
  for (const [controls, message] of [
    [[list("costs", [list("item", decimal("1"), decimal("1.2.3"))])], `costs item 1 item 2: "1.2.3" is no decimal; ${form}`],
    [[list("costs", [list("item")], [list("item", decimal(""))])], `costs item 2 item 1: no decimal given; ${form}`],
    [[list("steps", [part("item", "nat", "")])], "steps item 1: no value given"],
    [[list("levels", [{name: "item", kind: "member", value: "Low", checked: false}])], "levels item 1: no value given"],
    [[list("steps", [], [{name: "other", kind: "text", value: "x"}])], "steps item 1: no value given"],
  ]) {
    assert.throws(() => draftOf(controls), e => e instanceof EntryError && e.message === message, message)
  }
})

test("the checks before a submit name an item by the list's message and its position, at every depth", () => {
  const bad = part("item", "decimal", "-2")
  const good = part("item", "decimal", "2")
  assert.deepEqual(entryChecks([list("costs", [list("item", [good])], [list("item", [good], [bad])]), list("steps")]), [
    {control: good, message: ""},
    {control: good, message: ""},
    {control: bad, message: 'costs item 2 item 2: "-2" is negative; a decimal is 0 or more'},
  ])
})

// Maps (records/console-design.md D79): a map holds one entry per key and value, its value a Map of
// each entry's key to its value in their order (D150), sent on spec-model/1 as the list of each
// entry's [key, value] (contracts §1, a Map); two entries of one key are refused by name, never sent,
// nor merged.
const map = (name, ...entries) => ({name, label: name, kind: "map", entries, messages: M_MAP})
const pair = (key, value) => [key, value]
const textKey = value => ({name: "key", kind: "text", value})
const natValue = value => part("value", "nat", value)

test("a map holds its entries' keys and values in their order, sent as the list of its entries, the empty map without one", () => {
  const draft = draftOf([
    {name: "actor", kind: "text", value: "ann"},
    map("counts", pair(textKey("milk"), natValue("2")), pair(textKey("eggs"), natValue("12"))),
    map("rates"),
  ])
  assert.deepEqual(draft.counts, new Map([["milk", 2], ["eggs", 12]]))
  assert.deepEqual(draft.rates, new Map())
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "stock", args: draft}).body,
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"counts":{"kind":"list","items":[' +
      '{"kind":"list","items":[{"kind":"text","value":"milk"},{"kind":"nat","value":2}]},' +
      '{"kind":"list","items":[{"kind":"text","value":"eggs"},{"kind":"nat","value":12}]}]},' +
      '"rates":{"kind":"list","items":[]}},"out":{}}',
  )
  const nested = draftOf([
    map("rates",
      pair({name: "key", kind: "member", value: "High", checked: true}, part("value", "decimal", "1.50")),
      pair({name: "key", kind: "member", value: "Low", checked: true}, list("value", decimal("0"), decimal("2")))),
  ])
  assert.equal(
    buildRequest(FIRE, {collection: "tickets", id: "t1", event: "stock", args: nested}).body,
    '{"facts":{},"args":{"rates":{"kind":"list","items":[' +
      '{"kind":"list","items":[{"kind":"member","name":"High"},{"kind":"member","name":"1.5"}]},' +
      '{"kind":"list","items":[{"kind":"member","name":"Low"},{"kind":"list","items":[{"kind":"member","name":"0.0"},{"kind":"member","name":"2.0"}]}]}]}},"out":{}}',
  )
})

test("a map with a key held by two entries is refused by its message, also when the keys differ only in how they were written", () => {
  for (const [controls, message] of [
    [[map("counts", pair(textKey("milk"), natValue("2")), pair(textKey("eggs"), natValue("1")), pair(textKey("milk"), natValue("3")))],
      'counts: the key "milk" is given twice, in entries 1 and 3; a map\'s keys are distinct'],
    [[map("counts", pair(textKey(""), natValue("2")), pair(textKey(""), natValue("2")))],
      'counts: the key "" is given twice, in entries 1 and 2; a map\'s keys are distinct'],
    [[map("rates", pair(part("key", "decimal", "1.50"), natValue("1")), pair(part("key", "decimal", "01.5"), natValue("2")))],
      "rates: the key 1.5 is given twice, in entries 1 and 2; a map's keys are distinct"],
    [[map("rates", pair({name: "key", kind: "member", value: "Low", checked: true}, natValue("1")), pair({name: "key", kind: "member", value: "Low", checked: true}, natValue("2")))],
      "rates: the key Low is given twice, in entries 1 and 2; a map's keys are distinct"],
    [[map("counts", pair(textKey("milk"), natValue("")))], "counts value 1: no value given"],
    [[map("counts", [natValue("1")])], "counts key 1: no value given"],
    [[map("rates", pair(part("key", "decimal", "1.2.3"), natValue("1")))],
      'rates key 1: "1.2.3" is no decimal; write digits, optionally a point and digits, such as 12.5'],
  ]) {
    assert.throws(() => draftOf(controls), e => e instanceof EntryError && e.message === message, message)
  }
  // A map with distinct keys of equal values is taken.
  assert.deepEqual(draftOf([map("counts", pair(textKey("a"), natValue("1")), pair(textKey("b"), natValue("1")))]).counts, new Map([["a", 1], ["b", 1]]))
})

test("the checks before a submit name a map's duplicate key and focus the later entry's key, after its entries' own checks", () => {
  const first = part("key", "decimal", "1.50")
  const later = part("key", "decimal", "1.5")
  const value = part("value", "decimal", "-1")
  const rates = map("rates", [first, part("value", "decimal", "1")], [later, value])
  const checks = entryChecks([rates])
  assert.deepEqual(checks.map(c => c.message), [
    "", "", "", 'rates value 2: "-1" is negative; a decimal is 0 or more',
    "rates: the key 1.5 is given twice, in entries 1 and 2; a map's keys are distinct",
  ])
  assert.equal(checks[4].control, rates)
  assert.equal(checks[4].focus, later)
  // A key that is not taken is no duplicate; distinct keys leave the map's message empty.
  later.value = "x"
  assert.deepEqual(entryChecks([rates]).at(-1), {control: rates, message: ""})
  later.value = "2"
  assert.deepEqual(entryChecks([rates]).at(-1), {control: rates, message: ""})
  assert.deepEqual(entryChecks([map("counts")]), [{control: map("counts"), message: ""}])
})

test("the checks before a submit name an option's entry by the option's message, and pass over an absent one", () => {
  const budget = part("value", "decimal", "-0.5")
  const cost = dec("cost", "1.5")
  const checks = entryChecks([cost, option("budget", [budget]), option("wait"), {name: "actor", kind: "text", value: ""}])
  assert.deepEqual(checks, [
    {control: cost, message: ""},
    {control: budget, message: 'budget value: "-0.5" is negative; a decimal is 0 or more'},
  ])
  budget.value = "0.5"
  assert.deepEqual(entryChecks([option("budget", [budget])]), [{control: budget, message: ""}])
})

// The same cases with the German messages of the synthetic screen (records/console-design.md D83):
// each message is the screen's text, its placeholders filled with the machine values of the case,
// the label the screen gives, the entry as a JSON text, a position, a limit, a status; nothing of
// the runtime's own wording remains.
const DE = {
  decimal: messagesOf(GERMAN, "Betrag"),
  item: messagesOf(GERMAN, "Schritte (Teil)"),
  duration: messagesOf(GERMAN, "Dauer"),
  term: messagesOf(GERMAN, "Frist"),
  natural: messagesOf(GERMAN, "Anzahl"),
  amount: messagesOf(GERMAN, "Menge"),
  list: messagesOf(GERMAN, "Schritte"),
  map: messagesOf(GERMAN, "Bestand"),
  option: messagesOf(GERMAN, "Notiz"),
  form: formMessages(GERMAN),
  query: queryMessages(GERMAN),
}

test("every entry message of the German screen is its text with the case's values", () => {
  const betrag = value => ({name: "betrag", label: "Betrag", kind: "decimal", value, messages: DE.decimal})
  for (const [value, message] of [
    ["", "Betrag: keine Dezimalzahl angegeben"],
    ["-1.5", 'Betrag: "-1.5" ist negativ'],
    ["1.2.3", 'Betrag: "1.2.3" ist keine Dezimalzahl'],
    ["0.0000000001", 'Betrag: "0.0000000001" hat mehr als 9 Nachkommastellen'],
    ["9223372037", 'Betrag: "9223372037" liegt über 9223372036.854775807'],
  ]) {
    assert.equal(entryProblem(betrag(value)), message, value)
    assert.throws(() => draftOf([betrag(value)]), e => e instanceof EntryError && e.message === message, value)
  }
  const dauer = value => ({name: "dauer", label: "Dauer", kind: "duration", value, messages: DE.duration})
  for (const [value, message] of [
    ["", "Dauer: keine Dauer angegeben"],
    ["-5s", 'Dauer: "-5s" ist negativ'],
    ["90", 'Dauer: "90" ist keine Dauer mit Einheit'],
    ["2562047788016h", 'Dauer: "2562047788016h" liegt über 9223372036854775807ms'],
  ]) {
    assert.equal(entryProblem(dauer(value)), message, value)
  }
  assert.throws(() => draftOf([{name: "anzahl", label: "Anzahl", kind: "nat", value: "9223372036854775808", messages: DE.natural}]),
    e => e instanceof EntryError && e.message === 'Anzahl: "9223372036854775808" liegt über 9223372036854775807')
})

test("every part of the German screen is named by its holder's message, with its position", () => {
  const schritte = (...entries) => ({name: "schritte", label: "Schritte", kind: "list", entries, messages: DE.list})
  const schritt = value => [{name: "item", kind: "decimal", value, messages: DE.item}]
  assert.deepEqual(entryChecks([schritte(schritt("1"), schritt("-2"))]).map(c => c.message), ["", 'Schritte, Eintrag 2: "-2" ist negativ'])
  assert.throws(() => draftOf([schritte([])]), e => e instanceof EntryError && e.message === "Schritte, Eintrag 1: kein Wert angegeben")
  const bestand = (...entries) => ({name: "bestand", label: "Bestand", kind: "map", entries, messages: DE.map})
  const menge = value => ({name: "value", kind: "nat", value, messages: DE.amount})
  const artikel = value => ({name: "key", kind: "text", value})
  const twice = bestand([artikel("milk"), menge("2")], [artikel("eggs"), menge("1")], [artikel("milk"), menge("3")])
  assert.throws(() => draftOf([twice]),
    e => e instanceof EntryError && e.message === 'Bestand: der Schlüssel "milk" steht doppelt, in den Einträgen 1 und 3')
  assert.equal(entryChecks([twice]).at(-1).message, 'Bestand: der Schlüssel "milk" steht doppelt, in den Einträgen 1 und 3')
  assert.throws(() => draftOf([bestand([menge("1")])]), e => e instanceof EntryError && e.message === "Bestand, Schlüssel 1: kein Wert angegeben")
  assert.throws(() => draftOf([bestand([artikel("milk"), menge("")])]), e => e instanceof EntryError && e.message === "Bestand, Wert 1: kein Wert angegeben")
  assert.throws(() => draftOf([bestand([artikel("milk"), menge("9223372036854775808")])]),
    e => e instanceof EntryError && e.message === 'Bestand, Wert 1: "9223372036854775808" liegt über 9223372036854775807')
  const notiz = (...entries) => ({name: "notiz", label: "Notiz", kind: "option", entries, messages: DE.option})
  const frist = value => [{name: "value", kind: "duration", value, messages: DE.term}]
  assert.deepEqual(entryChecks([notiz(frist("-5s"))]).map(c => c.message), ['Notiz, Wert: "-5s" ist negativ'])
  assert.throws(() => draftOf([notiz([])]), e => e instanceof EntryError && e.message === "Notiz, Wert: kein Wert angegeben")
})

test("every failure message of the German screen's form and read is its text with the failure's values", () => {
  const body = '{"code":"bad-input","error":"args.actor is no tagged value"}'
  for (const [e, form, read] of [
    [new HttpError("POST", "api/entries", 400, body),
      "Senden mit Status 400 abgewiesen, bad-input: args.actor is no tagged value",
      "Lesen mit Status 400 abgewiesen, bad-input: args.actor is no tagged value"],
    [new HttpError("GET", "api/entries", 503, "busy"), "Senden mit Status 503 abgewiesen: busy", "Lesen mit Status 503 abgewiesen: busy"],
    [new HttpError("GET", "api/entries", 502, ""), "Senden mit Status 502 ohne Antworttext abgewiesen", "Lesen mit Status 502 ohne Antworttext abgewiesen"],
    [new ValueError("not a list: {}"), "Antwort unlesbar: not a list: {}", "Antwort unlesbar: not a list: {}"],
    [new TypeError("Failed to fetch"), "Netzwerk nicht erreichbar: Failed to fetch", "Netzwerk nicht erreichbar: Failed to fetch"],
  ]) {
    assert.equal(errorText(e, DE.form), form)
    assert.equal(errorText(e, DE.query), read)
  }
  assert.equal(errorText(new NoAnswer(), DE.form), "Keine Antwort; der Ausgang ist unbekannt")
  assert.equal(inputText(new EntryError('Betrag: "-1" ist negativ'), DE.form), 'Eingabe nicht gesendet: Betrag: "-1" ist negativ')
  assert.equal(inputText(new ValueError("the path segment id is \"\""), DE.query), 'Anfrage nicht gebaut: the path segment id is ""')
})
// A GET with query parameters (spec batch 2b, A-8): a stepper's trace, the last `limit` lines of an
// instance, with its initial lines.
const TRACE_USE = {
  method: "GET", path: "api/_trace", body: [], answer: "List<ui::TraceLine4>", after: [],
  query: [["limit", "nat", {f: "limit"}], ["initial", "bool", {v: true}], ["instance", "text", {f: "instance"}]],
}

const queryOf = path => path.slice(path.indexOf("?") + 1).split("&").map(p => p.split("=").map(decodeURIComponent))

test("a GET sends each query parameter once, as the percent-encoded JSON text of one tagged value", () => {
  const request = buildRequest(TRACE_USE, {limit: 50, instance: "task::milk & eggs=2?"})
  assert.equal(request.method, "GET")
  assert.equal(request.path,
    "api/_trace?limit=%7B%22kind%22%3A%22nat%22%2C%22value%22%3A50%7D" +
    "&initial=%7B%22kind%22%3A%22bool%22%2C%22value%22%3Atrue%7D" +
    "&instance=%7B%22kind%22%3A%22text%22%2C%22value%22%3A%22task%3A%3Amilk%20%26%20eggs%3D2%3F%22%7D")
  assert.equal(request.body, undefined)
  const params = queryOf(request.path)
  assert.deepEqual(params.map(([name]) => name), ["limit", "initial", "instance"])
  assert.deepEqual(params.map(([, value]) => parseJson(value)), [
    {kind: "nat", value: 50}, {kind: "bool", value: true}, {kind: "text", value: "task::milk & eggs=2?"},
  ])
  const big = queryOf(buildRequest(TRACE_USE, {limit: 9223372036854775807n, instance: "é"}).path)
  assert.equal(big[0][1], '{"kind":"nat","value":9223372036854775807}')
  assert.equal(parseJson(big[0][1]).value, 9223372036854775807n)
  assert.match(buildRequest(TRACE_USE, {limit: 1, instance: "é"}).path, /%22%C3%A9%22%7D$/)
  const constants = {...TRACE_USE, query: [["n", "nat", {n: "7"}], ["t", "text", {v: "a b"}]]}
  assert.deepEqual(queryOf(buildRequest(constants, {}).path), [["n", '{"kind":"nat","value":7}'], ["t", '{"kind":"text","value":"a b"}']])
  assert.equal(buildRequest({...TRACE_USE, query: []}, {}).path, "api/_trace")
  assert.equal(queryString({...TRACE_USE, query: undefined}, {}), "")
})

test("a query of a service is GET api/<c>/{id}/queries/{query}, each argument the JSON text of one tagged value", () => {
  // spec docs/queries.md §4.3 and §2.6, docs/e2e.md §4 at 0078078: the URLs as the service reads them.
  const use = {
    method: "GET", path: ["api/", {f: "collection"}, "/", {f: "id"}, "/queries/", {f: "query"}], body: [],
    answer: "QueryLine", after: [], query: [["actor", "text", {f: "actor"}]],
  }
  assert.equal(buildRequest(use, {collection: "todolists", id: "home", query: "list", actor: "bob"}).path,
    "api/todolists/home/queries/list?actor=%7B%22kind%22%3A%22text%22%2C%22value%22%3A%22bob%22%7D")
  assert.equal(buildRequest(use, {collection: "todoitems", id: "home.items[t1]", query: "summary", actor: "alice"}).path,
    "api/todoitems/home.items%5Bt1%5D/queries/summary?actor=%7B%22kind%22%3A%22text%22%2C%22value%22%3A%22alice%22%7D")
})

test("a query parameter without a value or with a value of another kind fails by name", () => {
  fails(args => buildRequest(TRACE_USE, args), [
    [{instance: "a"}, /^the query parameter limit has no value$/],
    [{limit: "50", instance: "a"}, /^the query parameter limit: "50" is no Natural$/],
    [{limit: -1, instance: "a"}, /^the query parameter limit: -1 is outside 0 to/],
    [{limit: 1, instance: 7}, /^the query parameter instance: 7 is no Text$/],
  ])
  fails(args => buildRequest({...TRACE_USE, query: [["flag", "bool", {f: "flag"}]]}, args), [
    [{flag: "true"}, /^the query parameter flag: "true" is no Bool$/],
  ])
  fails(args => buildRequest({...TRACE_USE, query: [["at", "duration", {f: "at"}]]}, args), [
    [{at: 1}, /^the query parameter at has no kind "duration"$/],
  ])
})

test("an Idempotency-Key is the time and a nonce of 8 to 48 safe characters", () => {
  const key = idempotencyKey(1765980000000, Uint8Array.from({length: 16}, (_, i) => i * 17))
  assert.match(key, /^1765980000000:[A-Za-z0-9_-]{16}$/)
  assert.ok(key.length <= 64)
  assert.match(key, /^[0-9]{1,15}:[A-Za-z0-9_-]{8,48}$/)
  assert.equal(idempotencyKey(5, [0, 63, 64, 255]), "5:A_A_")
})

test("a key-expired answer gives the instance's time less the clock; any other failure nothing", () => {
  const expired = new HttpError("POST", "api/todotasks/bread/rename", 422,
    '{"code":"key-expired","error":"the Idempotency-Key\'s time is outside the window of instance \\"bread\\"","time":1765972800000}')
  assert.equal(keySkew(expired, 1765972000000), 800000)
  assert.equal(keySkew(expired, 1765973000000), -200000)
  assert.equal(errorText(expired, M_FORM), 'HTTP 422: key-expired: the Idempotency-Key\'s time is outside the window of instance "bread"')
  assert.equal(keySkew(new HttpError("POST", "api/t/x/e", 422, '{"code":"key-reused","error":"another body"}'), 0), undefined)
  assert.equal(keySkew(new HttpError("POST", "api/t/x/e", 400, '{"code":"key-expired","error":"x","time":5}'), 0), undefined)
  assert.equal(keySkew(new HttpError("POST", "api/t/x/e", 422, '{"code":"key-expired","error":"x","time":"5"}'), 0), undefined)
  assert.equal(keySkew(new HttpError("POST", "api/t/x/e", 422, "not JSON"), 0), undefined)
  assert.equal(keySkew(new NoAnswer(), 0), undefined)
})

// A failure is the case the IR's messages of the form or the Query name (records/console-design.md
// D83), with its machine values: the status, the API's code and error, the answer's text, the
// browser's reason, the decoder's diagnostic. Without the messages, a scope's error is the case's code.
test("a failure is its case with its values, shown as the form's or the Query's message of the case", () => {
  const bad = new HttpError("POST", "api/t/x/e", 400, '{"code":"bad-input","error":"args.actor is no tagged value"}')
  assert.deepEqual(failureOf(bad), {code: "http", values: {status: 400, code: "bad-input", error: "args.actor is no tagged value"}})
  assert.deepEqual(failureOf(new HttpError("GET", "api/t", 503, "x".repeat(300))), {code: "httpText", values: {status: 503, text: "x".repeat(200)}})
  assert.deepEqual(failureOf(new HttpError("GET", "api/t", 502, "")), {code: "httpEmpty", values: {status: 502}})
  assert.deepEqual(failureOf(new NoAnswer()), {code: "timeout", values: {}})
  assert.deepEqual(failureOf(new ValueError("not a list: {}")), {code: "answer", values: {detail: "not a list: {}"}})
  assert.deepEqual(failureOf(new TypeError("Failed to fetch")), {code: "network", values: {reason: "Failed to fetch"}})
  assert.equal(errorText(bad, M_FORM), "HTTP 400: bad-input: args.actor is no tagged value")
  assert.equal(errorText(new HttpError("GET", "api/t", 503, "x".repeat(300)), M_QUERY), "HTTP 503: " + "x".repeat(200))
  assert.equal(errorText(new HttpError("GET", "api/t", 502, ""), M_QUERY), "HTTP 502")
  assert.equal(errorText(new NoAnswer(), M_FORM), "no answer; the outcome is unknown")
  assert.equal(errorText(new ValueError("not a list: {}"), M_QUERY), "bad answer: not a list: {}")
  assert.equal(errorText(new TypeError("Failed to fetch"), M_FORM), "network: Failed to fetch")
  assert.equal(inputText(new EntryError('cost: "-1" is negative; a decimal is 0 or more'), M_FORM),
    'bad input: cost: "-1" is negative; a decimal is 0 or more')
  assert.equal(errorText(bad), "http")
  assert.equal(errorText(new NoAnswer(), M_QUERY), "timeout")
  assert.equal(inputText(new ValueError("x")), "input")
})

test("a step stopped with a named run error keeps the run error's code; any other failure none", () => {
  const stopped = new HttpError("POST", "api/accounts/acct/move", 500,
    '{"code":"run-error","error":"event \\"move\\" at instance \\"acct\\" stopped with a run error","runError":"number-overflow","effect":"none"}')
  assert.equal(runErrorOf(stopped), "number-overflow")
  assert.equal(errorText(stopped, M_FORM), 'HTTP 500: run-error: event "move" at instance "acct" stopped with a run error')
  assert.equal(runErrorOf(new HttpError("POST", "api/t/x/e", 500, '{"code":"panic","error":"the request ended in a panic of the module"}')), "")
  assert.equal(runErrorOf(new HttpError("POST", "api/t/x/e", 500, "not JSON")), "")
  assert.equal(runErrorOf(new NoAnswer()), "")
  assert.equal(runErrorOf(new ValueError("x")), "")
  // spec-service/4 gives the run error as {code, message, node} (spec docs/build.md §5.1).
  const stopped4 = new HttpError("POST", "api/accounts/acct/move", 500,
    '{"code":"run-error","error":"move stopped with a run error","runError":{"code":"number-overflow","message":"2 - 3","node":"system:Account/operation:move"},"effect":"none"}')
  assert.equal(runErrorOf(stopped4), "number-overflow")
  assert.equal(runErrorOf(new HttpError("POST", "api/t/x/e", 500, '{"code":"run-error","error":"x","runError":{"message":"no code"}}')), "")
})

// What the page does not know of a request (records/console-design.md D208; run.md rev 5, Errors: `effect`).
test("the outcome of a request is not known without an answer, by its effect, or by a gateway that answers for the service", () => {
  const failed = (status, body) => new HttpError("POST", "api/t/x/e", status, body)
  const unknown = [new NoAnswer(), new TypeError("Failed to fetch"), failed(502, ""), failed(503, "<p>busy</p>"), failed(504, "not JSON"),
    failed(504, '{"code":"store-unknown","error":"x","effect":"unknown"}'), failed(500, '{"code":"panic","error":"x","effect":"unknown"}')]
  const known = [failed(503, '{"code":"store-failed","error":"x","effect":"none"}'), failed(503, '{"code":"busy","error":"x"}'), failed(500, ""),
    failed(422, '{"code":"key-reused","error":"x"}'), failed(404, "404 page not found"), new ValueError("no list"), new EntryError("cost"), new SyntaxError("no JSON"),
    Object.assign(new TypeError("the run echo is not running"), {unsent: true})]
  assert.deepEqual(unknown.map(outcomeUnknown), unknown.map(() => true))
  assert.deepEqual(known.map(outcomeUnknown), known.map(() => false))
})

test("the state was read since a loss once every source the command names has an answer to a later read", () => {
  const queries = [{use: {after: ["fire"]}, answered: 4}, {use: {after: ["fire"]}, answered: 3}, {use: {}, answered: 0}]
  assert.equal(readSince(queries, "fire", 2), true)
  assert.equal(readSince(queries, "fire", 3), false)
  assert.equal(readSince(queries, "save", 9), true)
})

// spec's Go service at the pin handles no Idempotency-Key and sends no Spec-Service header, both the
// runner's alone (records/console-design.md A-9, D75): its answers carry Content-Type and nothing
// more. The console still sends a key, which the service ignores, and requires no header of the
// answer; a run error, which the service answers as 500 run-error once spec ends its panic, still
// shows by name.
test("an answer without an echoed Idempotency-Key or a Spec-Service header is accepted; a run error still shows by name", async () => {
  const goAnswer = (status, json) => new Response(JSON.stringify(json), {status, headers: {"content-type": "application/json"}})
  const answers = [
    goAnswer(200, {step: 1, instance: "milk", event: "add", transition: "system:TodoTask/operation:add/outcome:0", from: "Absent", to: "Open", outcome: "moved", set: {title: '"Milk"'}}),
    goAnswer(500, {code: "run-error", error: 'event "add" at instance "milk" stopped with a run error', runError: "number-overflow", effect: "none"}),
  ]
  for (const answer of answers) {
    assert.equal(answer.headers.get("idempotency-key"), null)
    assert.equal(answer.headers.get("spec-service"), null)
  }
  const requests = []
  const fetch = async (path, init) => {
    requests.push({path, init})
    return answers.shift()
  }
  const timers = {setTimeout: () => 1, clearTimeout: () => {}}
  const send = sender(client(fetch), {timers, now: () => 1765980000000, random: n => new Uint8Array(n).fill(7)})
  const use = {timeout: 10000}
  const request = {path: "api/todotasks/milk/add", body: '{"facts":{},"args":{},"out":{}}'}

  const line = decodeAnswer(TYPES, "ui::TraceLine4", await send(request, use))
  assert.deepEqual([line.step, line.from, line.to, line.outcome], [1, "Absent", "Open", new Member("Moved")])
  assert.equal(line.set.get("title"), '"Milk"')

  const failed = await send(request, use).then(() => assert.fail("a 500 is a failure"), e => e)
  assert.ok(failed instanceof HttpError && failed.status === 500)
  assert.equal(runErrorOf(failed), "number-overflow")
  assert.equal(errorText(failed, M_FORM), 'HTTP 500: run-error: event "add" at instance "milk" stopped with a run error')

  assert.deepEqual(requests.map(r => [r.init.method, r.path]), [["POST", "api/todotasks/milk/add"], ["POST", "api/todotasks/milk/add"]])
  for (const r of requests) assert.equal(r.init.headers["idempotency-key"], "1765980000000:HHHHHHHHHHHHHHHH")
})

const loaded = () => ({phase: new Member("Loading"), data: undefined, error: ""})

test("a Loaded scope steps as .model/live.spec: a failure keeps the data, disposal ends it", () => {
  let s = loadedStep(loaded(), {event: "answered", data: [1]})
  assert.deepEqual([s.phase.name, s.data, s.error], ["Ready", [1], ""])
  s = loadedStep(s, {event: "failed", error: "HTTP 503"})
  assert.deepEqual([s.phase.name, s.data, s.error], ["Failed", [1], "HTTP 503"])
  s = loadedStep(s, {event: "answered", data: [2]})
  assert.deepEqual([s.phase.name, s.data, s.error], ["Ready", [2], ""])
  assert.equal(loadedStep(s, {event: "failed", error: ""}), null)
  s = loadedStep(s, {event: "dispose"})
  assert.equal(s.phase.name, "Disposed")
  assert.equal(loadedStep(s, {event: "answered", data: [3]}), null)
})

const idle = () => ({phase: new Member("Idle"), answer: undefined, error: "", runError: "", note: ""})

test("a FormScope steps as .model/live.spec: Busy while pending, nothing after disposal", () => {
  let s = formStep(idle(), {event: "submit"})
  assert.equal(s.phase.name, "Pending")
  assert.deepEqual(formStep(s, {event: "submit"}), {refused: "Busy"})
  assert.equal(formStep(idle(), {event: "answered", data: 1}), null)
  s = formStep(s, {event: "failed", error: "HTTP 500: panic: x"})
  assert.deepEqual([s.phase.name, s.error, s.runError], ["Failed", "HTTP 500: panic: x", ""])
  s = formStep(s, {event: "submit"})
  assert.deepEqual([s.phase.name, s.error, s.runError], ["Pending", "", ""])
  s = formStep(s, {event: "failed", error: "HTTP 500: run-error: x", runError: "number-overflow"})
  assert.deepEqual([s.phase.name, s.error, s.runError], ["Failed", "HTTP 500: run-error: x", "number-overflow"])
  s = formStep(formStep(s, {event: "submit"}), {event: "failed", error: "network: x", note: "not known"})
  assert.deepEqual([s.phase.name, s.error, s.note], ["Failed", "network: x", "not known"])
  s = formStep(s, {event: "submit"})
  assert.deepEqual([s.phase.name, s.error, s.runError], ["Pending", "", ""])
  s = formStep(s, {event: "answered", data: "line"})
  assert.deepEqual([s.phase.name, s.answer, s.note], ["Answered", "line", ""])
  s = formStep(formStep(s, {event: "submit"}), {event: "answered", data: "line", note: "from before"})
  assert.equal(s.note, "from before")
  assert.equal(formStep(s, {event: "submit"}).note, "")
  s = formStep(formStep(s, {event: "submit"}), {event: "dispose"})
  assert.equal(s.phase.name, "Disposed")
  assert.equal(formStep(s, {event: "answered", data: "late"}), null)
  assert.equal(formStep(s, {event: "submit"}), null)
})

test("a live value takes the tone of its case in the IR's mapping, any other value the mapping's default", () => {
  const tone = {of: [{x: p("v1", "state")}], cases: {Open: "ok", Closed: "error"}, default: "neutral"}
  assert.equal(mappedTone(tone, "Open"), "ok")
  assert.equal(mappedTone(tone, "Closed"), "error")
  assert.equal(mappedTone(tone, "Mystery"), "neutral")
  assert.equal(mappedTone(tone, ""), "neutral")
  // A key of an object's prototype is no case of the mapping.
  for (const text of ["toString", "__proto__", "constructor", "hasOwnProperty"]) assert.equal(mappedTone(tone, text), "neutral")
  assert.equal(mappedTone({cases: {}, default: "warn"}, "Open"), "warn")
})

test("the tones page's live program maps each state to its tone, its default for any other", () => {
  const html = readFileSync(new URL("../tests/golden/tones-page/tones.html", import.meta.url), "utf8")
  const json = html.match(/<script type="application\/json" id="ui-live">(.*)<\/script>/s)[1]
  const program = JSON.parse(json)
  const tones = program.bindings.filter(b => b.tone).map(b => b.tone)
  assert.equal(tones.length, 1)
  const [tone] = tones
  assert.deepEqual(tone.cases, {Absent: "warn", Closed: "error", Open: "ok"})
  assert.equal(tone.default, "neutral")
  assert.equal(mappedTone(tone, "Absent"), "warn")
  assert.equal(mappedTone(tone, "Paused"), "neutral")
})

test("a program of another schema is refused before anything is bound", () => {
  assert.equal(SCHEMA, "ui-web/12")
  for (let older = 4; older < 12; older += 1) {
    assert.throws(() => mount({schema: `ui-web/${older}`, root: []}, null, {}), /no ui-web\/12/)
  }
})

test("a program's root is a way up to the site's root directory, or it is refused before anything is bound", () => {
  for (const root of ["/", "../x", "./", "..", "https://example.org/", 1]) {
    assert.throws(() => mount({schema: SCHEMA, root, bindings: []}, null, {}),
      e => e instanceof ValueError && e.message.startsWith("the program's root") && e.message.endsWith("is no way up to the site's root directory"), String(root))
  }
})

test("the address of a program's data lies on the page's server, or it is refused before anything is bound", () => {
  for (const data of ["", "../", "svc/", "/svc", "//host/", "/a/../b/", "https://example.org/", 1]) {
    assert.throws(() => mount({schema: SCHEMA, data, bindings: []}, null, {}),
      e => e instanceof ValueError && e.message.startsWith("the address of the program's data") && e.message.endsWith("is no address on the page's server"), String(data))
  }
})

// The marks of a state graph (records/console-design.md D121): each live binding evaluated in the
// scope, the enabled transitions and the taken one as decimal texts, which the runtime compares with
// the indices an edge holds (data-transitions); an absent value or a mark without a binding marks
// nothing.
test("stateGraph reads a live graph as the drawing needs it, and refuses one that is none by name", () => {
  const graph = {
    nodes: [{id: "Draft", initial: true}, {id: "Review"}],
    edges: [{from: "Draft", to: "Review", labels: ["submit"], transitions: [0]}, {from: "Review", to: "Review", labels: [], transitions: [9007199254740993n, 1]}],
  }
  assert.deepEqual(stateGraph(graph), {
    nodes: [{id: "Draft", initial: true}, {id: "Review", initial: false}],
    edges: [
      {from: 0, to: 1, fromId: "Draft", toId: "Review", labels: ["submit"], transitions: ["0"]},
      {from: 1, to: 1, fromId: "Review", toId: "Review", labels: [], transitions: ["9007199254740993", "1"]},
    ],
  })
  assert.equal(stateGraph(undefined), undefined)
  assert.throws(() => stateGraph([]), /is no ui::StateGraph/)
  assert.throws(() => stateGraph({nodes: [{id: "A"}, {id: "A"}], edges: []}), /the id "A" of node 2 is the id of an earlier node/)
  assert.throws(() => stateGraph({nodes: [{id: "A"}], edges: [{from: "A", to: "B"}]}), /edge 1 names "B", which is no node of the graph/)
  assert.throws(() => stateGraph({nodes: [{id: "A"}], edges: [{from: "A", to: "A", transitions: [-1]}]}), /the transitions of edge 1 are no naturals/)
})

test("graphRequest asks graph_place for the measured boxes, no width offered, the largest node box", () => {
  const graph = stateGraph({
    nodes: [{id: "Draft", initial: true}, {id: "Published"}],
    edges: [{from: "Draft", to: "Published", labels: ["archive", "retire"], transitions: [5, 6]}, {from: "Published", to: "Published", labels: [], transitions: [7]}],
  })
  const asked = []
  const measure = (lines, kind) => {
    asked.push([kind, lines])
    const width = Math.max(0, ...lines.map(l => l.length * 7))
    return width === 0 ? {width: 0, height: 0} : {width, height: lines.length * 14}
  }
  assert.deepEqual(graphRequest(graph, measure), {
    width: 0,
    nodes: 2,
    node: {present: true, value: {width: 63, height: 14}},
    links: [{from: 0, to: 1, label: {width: 49, height: 28}}, {from: 1, to: 1, label: {width: 0, height: 0}}],
  })
  assert.deepEqual(asked, [["node", ["Draft"]], ["node", ["Published"]], ["edge", ["archive", "retire"]], ["edge", []]])
})

test("graphPositions makes every Int of graph_place's answer a Number and names an answer without positions", () => {
  const fit = present => ({status: present ? "default" : "unsupported", layout: {present, value: {radius: 37n}}, room: 0n, clearance: 0n, reason: present ? "" : "pitch-limit"})
  const value = {fit: fit(true), layout: {radius: 37n}, nodes: [{cell: {column: 0n, row: 0n}, center: {x: 61.5, y: 53}}], edges: [], bounds: {x: -16n, y: 0n, width: 90n, height: 106n}, unplaced: -1n}
  assert.deepEqual(graphPositions({error: "", value}), {
    fit: {status: "default", layout: {present: true, value: {radius: 37}}, room: 0, clearance: 0, reason: ""},
    layout: {radius: 37}, nodes: [{cell: {column: 0, row: 0}, center: {x: 61.5, y: 53}}], edges: [],
    bounds: {x: -16, y: 0, width: 90, height: 106}, unplaced: -1,
  })
  assert.throws(() => graphPositions({error: "graph_place(): link 0 joins node 0 and node 3, of 2 nodes", value}), /link 0 joins node 0 and node 3/)
  assert.throws(() => graphPositions({error: "", value: {...value, fit: fit(false)}}), /refuses the graph as unsupported \(pitch-limit\)/)
  assert.throws(() => graphPositions({error: "", value: {...value, unplaced: 2n}}), /the label of edge 3 finds no clear place within the widenings \(label-limit\)/)
})

test("graphMarks evaluates the live marks of a graph", () => {
  const marks = {current: p("v1", "data", "state"), enabled: p("v1", "data", "enabled"), taken: p("v1", "data", "taken")}
  const sim = data => env({v1: {data}})
  const none = {current: undefined, enabled: undefined, taken: undefined, maybe: undefined, failing: undefined}
  assert.deepEqual(graphMarks(marks, sim({state: "Review", enabled: [1, 2, 3], taken: 0})),
    {...none, current: "Review", enabled: new Set(["1", "2", "3"]), taken: "0"})
  assert.deepEqual(graphMarks(marks, sim({state: "Draft", enabled: [9007199254740993n], taken: undefined})),
    {...none, current: "Draft", enabled: new Set(["9007199254740993"])})
  assert.deepEqual(graphMarks(marks, sim(undefined)), none)
  assert.deepEqual(graphMarks({taken: p("v1", "data", "taken")}, sim({state: "Draft", enabled: [], taken: 2n})),
    {...none, taken: "2"})
})

test("graphMarks evaluates the transitions whose guard is undecided or failed", () => {
  // records/console-design.md D168: `maybe` and `failing` are the indices of transitions, as
  // `enabled` is; a mark without a binding or whose value is absent is undefined.
  const marks = {
    enabled: p("v1", "data", "enabled"),
    maybe: p("v1", "data", "maybe"),
    failing: p("v1", "data", "failing"),
  }
  const sim = data => env({v1: {data}})
  assert.deepEqual(graphMarks(marks, sim({enabled: [1], maybe: [2, 3], failing: [9007199254740993n]})), {
    current: undefined,
    enabled: new Set(["1"]),
    taken: undefined,
    maybe: new Set(["2", "3"]),
    failing: new Set(["9007199254740993"]),
  })
  assert.deepEqual(graphMarks(marks, sim({enabled: [], maybe: undefined})), {
    current: undefined,
    enabled: new Set(),
    taken: undefined,
    maybe: undefined,
    failing: undefined,
  })
  const known = parseJson('{"maybe": {"v": [4, 9223372036854775807]}, "failing": {"v": []}}')
  assert.deepEqual(graphMarks(known, env({})), {
    current: undefined,
    enabled: undefined,
    taken: undefined,
    maybe: new Set(["4", "9223372036854775807"]),
    failing: new Set(),
  })
})

test("graphMarks refuses by name a transition in two of the marks enabled, maybe and failing", () => {
  // records/console-design.md D168: an index lies in at most one of the three; the writer refuses
  // two marks it knows that share one, and the runtime the others when it reads them.
  const marks = {
    enabled: p("v1", "data", "enabled"),
    maybe: p("v1", "data", "maybe"),
    failing: p("v1", "data", "failing"),
  }
  const sim = data => env({v1: {data}})
  const refused = (data, text) => assert.throws(() => graphMarks(marks, sim(data)), e => e instanceof ValueError && e.message === text)
  refused({enabled: [1, 2], maybe: [2]},
    "the transition 2 is in both the marks enabled and maybe of a graph: an index lies in at most one of enabled, maybe and failing")
  refused({enabled: [5], failing: [7, 5]},
    "the transition 5 is in both the marks enabled and failing of a graph: an index lies in at most one of enabled, maybe and failing")
  refused({maybe: [9007199254740993n], failing: [9007199254740993n]},
    "the transition 9007199254740993 is in both the marks maybe and failing of a graph: an index lies in at most one of enabled, maybe and failing")
  // A literal the writer wrote beside a live mark is held to the same rule.
  assert.throws(() => graphMarks({enabled: {v: [3]}, maybe: p("v1", "data", "maybe")}, sim({maybe: [3]})),
    /the transition 3 is in both the marks enabled and maybe of a graph/)
  // Apart, they are read.
  assert.doesNotThrow(() => graphMarks(marks, sim({enabled: [1], maybe: [2], failing: [3]})))
})

test("graphMarks evaluates the marks known when the page is built, as the writer's literals", () => {
  // A graph known at run time alone (records/console-design.md D166): the writer writes such a mark
  // as a literal, the enabled transitions as the List<Natural> the runtime holds, read with the program.
  const none = {current: undefined, enabled: undefined, taken: undefined, maybe: undefined, failing: undefined}
  const marks = parseJson('{"current": {"v": "Review"}, "enabled": {"v": [1, 3, 9223372036854775807]}, "taken": {"n": "0"}}')
  assert.deepEqual(graphMarks(marks, env({})),
    {...none, current: "Review", enabled: new Set(["1", "3", "9223372036854775807"]), taken: "0"})
  assert.deepEqual(graphMarks({enabled: {v: []}}, env({})), {...none, enabled: new Set()})
})

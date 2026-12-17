// Unit tests of the pure functions with which the ui-web runtime fills a page: expressions, texts
// and instance paths, the decoders of the service API's answers (run.md rev 3), drafts and requests,
// errors, and the phases of the live scopes of .model/live.spec. The page itself is tested in a
// browser (writers/ui-web/tests/browser).
import assert from "node:assert/strict"
import {test} from "node:test"
import {
  HttpError, Member, NoAnswer, SCHEMA, Tagged, ValueError, buildRequest, decodeAnswer,
  decodeInstance, decodeTraceLine, draftOf, errorText, evaluate, formStep, idempotencyKey, keyOf,
  liveAttribute, loadedStep, mount, partsText, same, segment, tagged, taggedRecord, textOf,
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

test("and, or and not follow the three-valued tables; istrue is never unknown", () => {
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
  assert.throws(() => evaluate({lt: [T, F]}, e), ValueError)
})

test("a run shows texts as they are and a value of the API as its canonical text", () => {
  assert.equal(textOf("milk"), "milk")
  assert.equal(textOf(new Tagged({kind: "text", value: 'say "hi"'})), '"say \\"hi\\""')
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

test("a live href goes to a document of the site or an anchor of the page; any other fails by name", () => {
  for (const href of ["guide.html", "guide.html#start", "#top", ""]) assert.equal(liveAttribute("href", href), href)
  for (const href of ["https://example.org", "//example.org", "/index.html", "docs/guide.html", "javascript:alert(1)"]) {
    assert.throws(() => liveAttribute("href", href), e => e instanceof ValueError && e.message.startsWith(`the href "${href}" is no document`), href)
  }
  assert.equal(liveAttribute("class", "https://example.org"), "https://example.org")
})

const BREAD = {
  name: "bread", type: "TodoTask", state: "Open",
  values: {
    done: {kind: "bool", value: false},
    members: {kind: "list", items: [{kind: "text", value: "alice"}, {kind: "text", value: "bob"}]},
    title: {kind: "text", value: "Rye bread"},
    version: {kind: "nat", value: 2},
  },
}

test("an instance of the list is decoded as a ui::ServiceInstance in the answer's order", () => {
  const instance = decodeInstance(BREAD)
  assert.equal(instance.id, "bread")
  assert.equal(instance.state, "Open")
  assert.deepEqual(instance.values.map(v => v.field), ["done", "members", "title", "version"])
  assert.deepEqual(instance.values.map(v => textOf(v.value)), ["false", '["alice", "bob"]', '"Rye bread"', "2"])
  assert.equal(decodeInstance({name: "n1", type: "Note", state: "", values: {}}).state, "")
  assert.deepEqual(decodeInstance({name: "n1"}), {id: "n1", state: "", values: []})
  for (const bad of [null, [], {type: "T"}, {name: ""}, {name: "a", state: 3}, {name: "a", values: []}, {name: "a", values: {x: {kind: "text"}}}]) {
    assert.throws(() => decodeInstance(bad), /not an instance/, JSON.stringify(bad))
  }
})

test("a trace line is decoded with its outcome a StepOutcome member", () => {
  const moved = decodeTraceLine({step: 7, instance: "bread", event: "rename", from: "Open", to: "Open", outcome: "moved", set: {title: '"Rye bread"'}})
  assert.deepEqual(moved.outcome, new Member("Moved"))
  assert.equal(moved.refusal, undefined)
  assert.equal(moved.set.get("title"), '"Rye bread"')
  assert.deepEqual(moved.violations, [])
  const stale = decodeTraceLine({step: 8, instance: "bread", event: "rename", from: "Open", to: "Open", outcome: "moved", refusal: "Stale"})
  assert.equal(stale.refusal, "Stale")
  const refused = decodeTraceLine({step: 9, instance: "bread", event: "add", from: "Open", to: "Open", outcome: "refused", violations: ["title != \"\""]})
  assert.deepEqual(refused.outcome, new Member("Refused"))
  assert.deepEqual(refused.violations, ['title != ""'])
  assert.throws(() => decodeTraceLine({step: 1, instance: "a", event: "e", from: "A", to: "B", outcome: "jumped"}), /not a trace line/)
})

test("an answer is decoded by its use's answer type", () => {
  const list = decodeAnswer("List<ui::ServiceInstance>", [BREAD])
  assert.equal(list[0].id, "bread")
  assert.equal(decodeAnswer("ui::TraceLine", {step: 1, instance: "a", event: "e", from: "A", to: "B", outcome: "moved"}).to, "B")
  assert.throws(() => decodeAnswer("List<ui::ServiceInstance>", BREAD), /not a list/)
  assert.throws(() => decodeAnswer("ui::Offer", {}), /decodes no ui::Offer/)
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
  body: [["facts", "empty"], ["args", "record"], ["out", "empty"]], answer: "ui::TraceLine", after: [], timeout: 10000,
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

test("an Idempotency-Key is the time and a nonce of 8 to 48 safe characters", () => {
  const key = idempotencyKey(1765980000000, Uint8Array.from({length: 16}, (_, i) => i * 17))
  assert.match(key, /^1765980000000:[A-Za-z0-9_-]{16}$/)
  assert.ok(key.length <= 64)
  assert.equal(idempotencyKey(5, [0, 63, 64, 255]), "5:A_A_")
})

test("a failure shows the status and the code and error of the answer, or what went wrong", () => {
  assert.equal(errorText(new HttpError("POST", "api/t/x/e", 400, '{"code":"bad-input","error":"args.actor is no tagged value"}')),
    "HTTP 400: bad-input: args.actor is no tagged value")
  assert.equal(errorText(new HttpError("GET", "api/t", 503, "x".repeat(300))), "HTTP 503: " + "x".repeat(200))
  assert.equal(errorText(new HttpError("GET", "api/t", 502, "")), "HTTP 502")
  assert.equal(errorText(new NoAnswer()), "no answer; the outcome is unknown")
  assert.equal(errorText(new ValueError("not a list: {}")), "bad answer: not a list: {}")
  assert.equal(errorText(new TypeError("Failed to fetch")), "network: Failed to fetch")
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

const idle = () => ({phase: new Member("Idle"), answer: undefined, error: ""})

test("a FormScope steps as .model/live.spec: Busy while pending, nothing after disposal", () => {
  let s = formStep(idle(), {event: "submit"})
  assert.equal(s.phase.name, "Pending")
  assert.deepEqual(formStep(s, {event: "submit"}), {refused: "Busy"})
  assert.equal(formStep(idle(), {event: "answered", answer: 1}), null)
  s = formStep(s, {event: "failed", error: "HTTP 500: panic: x"})
  assert.deepEqual([s.phase.name, s.error], ["Failed", "HTTP 500: panic: x"])
  s = formStep(s, {event: "submit"})
  assert.deepEqual([s.phase.name, s.error], ["Pending", ""])
  s = formStep(s, {event: "answered", answer: "line"})
  assert.deepEqual([s.phase.name, s.answer], ["Answered", "line"])
  s = formStep(formStep(s, {event: "submit"}), {event: "dispose"})
  assert.equal(s.phase.name, "Disposed")
  assert.equal(formStep(s, {event: "answered", answer: "late"}), null)
  assert.equal(formStep(s, {event: "submit"}), null)
})

test("a program of another schema is refused before anything is bound", () => {
  assert.equal(SCHEMA, "ui-web/2")
  assert.throws(() => mount({schema: "ui-web/1", root: []}, null, {}), /no ui-web\/2/)
})

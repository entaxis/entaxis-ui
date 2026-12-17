// Unit tests of the ui-web runtime's pure functions. The values and lines are those the todo demo's
// services (todo, expenses, callbacks) and the spec repository's docker todo answer: every field
// and input type they use, then every other type of spec-model/1.
import assert from "node:assert/strict"
import {test} from "node:test"
import {
  HttpError, POLL_MS, ValueError, argValue, canonical, client, decodeValue, encodeValue,
  parseJson, poller, readTraceLine, requestBody, send, stringifyJson, traceOutcome, traceText,
} from "./app.js"

const named = (name, ...args) => args.length ? {kind: "named", name, args} : {kind: "named", name}
const TEXT = named("Text")
const BOOL = named("Bool")
const NATURAL = named("Natural")
const LIST_TEXT = named("List", TEXT)
const text = value => ({kind: "text", value})
const nat = value => ({kind: "nat", value})
const bool = value => ({kind: "bool", value})
const list = (...items) => ({kind: "list", items})
const member = name => ({kind: "member", name})

const flush = () => new Promise(resolve => setImmediate(resolve))

function deferred() {
  let resolve, reject
  const promise = new Promise((a, b) => { resolve = a; reject = b })
  return {promise, resolve, reject}
}

function fakeTimers() {
  let next = 1
  const pending = new Map()
  return {
    pending,
    setTimeout(fn, ms) {
      pending.set(next, {fn, ms})
      return next++
    },
    clearTimeout(id) {
      pending.delete(id)
    },
    fire() {
      const [[id, timer]] = pending
      pending.delete(id)
      timer.fn()
    },
  }
}

function fakeFetch(answers) {
  const calls = []
  const fetch = async (path, init) => {
    calls.push({path, init})
    const [status, body] = answers.shift()
    return {ok: status >= 200 && status < 300, status, text: async () => body}
  }
  return {fetch, calls}
}

test("parseJson keeps naturals beyond 2^53 - 1 exact", () => {
  const json = parseJson('{"small":42,"safe":9007199254740991,"big":9007199254740993,"max":9223372036854775807}')
  assert.equal(json.small, 42)
  assert.equal(json.safe, 9007199254740991)
  assert.equal(json.big, 9007199254740993n)
  assert.equal(json.max, 9223372036854775807n)
})

test("stringifyJson writes bigints as integers and reads back through parseJson", () => {
  const value = {facts: {}, args: {n: 9223372036854775807n, s: "a\"b", b: true, l: [1, "x"]}, gone: undefined}
  const text = stringifyJson(value)
  assert.equal(text, '{"facts":{},"args":{"n":9223372036854775807,"s":"a\\"b","b":true,"l":[1,"x"]}}')
  assert.deepEqual(parseJson(text), {facts: {}, args: {n: 9223372036854775807n, s: "a\"b", b: true, l: [1, "x"]}})
})

test("canonical gives the text of a trace line's set for every kind", () => {
  assert.equal(canonical(nat(5)), "5")
  assert.equal(canonical(nat(9223372036854775807n)), "9223372036854775807")
  assert.equal(canonical({kind: "duration", ms: 2000}), "2000ms")
  assert.equal(canonical(text("text")), '"text"')
  assert.equal(canonical(text('say "hi"\\\n')), '"say \\"hi\\"\\\\\\n"')
  assert.equal(canonical(member("Live")), "Live")
  assert.equal(canonical({kind: "ref", name: "milk"}), "milk")
  assert.equal(canonical(bool(false)), "false")
  assert.equal(canonical(list(nat(1), nat(2))), "[1, 2]")
  assert.equal(canonical(list(list(text("milk"), nat(2)))), '[["milk", 2]]')
  assert.equal(canonical(member("0.25")), "0.25")
  assert.throws(() => canonical({kind: "float", value: 1}), ValueError)
})

test("the values of a docker todo task decode by their field types", () => {
  const answer = parseJson('{"name":"bread","type":"TodoTask","state":"Open","events":["rename","complete","delete"],' +
    '"values":{"done":{"kind":"bool","value":false},"members":{"kind":"list","items":[{"kind":"text","value":"alice"},' +
    '{"kind":"text","value":"bob"}]},"title":{"kind":"text","value":"Rye bread"},"version":{"kind":"nat","value":2}}}')
  const fields = {members: LIST_TEXT, title: TEXT, version: NATURAL, done: BOOL}
  const decoded = Object.fromEntries(Object.entries(fields).map(([name, type]) => [name, decodeValue(answer.values[name], type)]))
  assert.deepEqual(decoded, {members: ["alice", "bob"], title: "Rye bread", version: 2, done: false})
})

test("the values of the todo demo's three services decode by their field types", () => {
  assert.deepEqual(decodeValue(list(text("ann"), text("ben")), LIST_TEXT), ["ann", "ben"])
  assert.deepEqual(decodeValue(list(), LIST_TEXT), [])
  assert.equal(decodeValue(text(""), TEXT), "")
  assert.equal(decodeValue(text("555-0100"), TEXT), "555-0100")
  assert.equal(decodeValue(bool(true), BOOL), true)
  assert.equal(decodeValue(nat(0), NATURAL), 0)
  assert.equal(decodeValue(nat(900), NATURAL), 900)
  assert.throws(() => decodeValue(text("900"), NATURAL), /expected a nat value/)
  assert.throws(() => decodeValue(nat("900"), NATURAL), /no JSON integer/)
  assert.throws(() => decodeValue(bool("true"), BOOL), /no Boolean/)
  assert.throws(() => decodeValue(list(text("ann"), nat(1)), LIST_TEXT), /item 2: expected a text value/)
})

test("a state is a member of its machine's inline enum", () => {
  const states = {kind: "enum", members: ["Absent", "Submitted", "FirstApproved", "Approved", "Rejected", "Paid"]}
  assert.equal(decodeValue(member("FirstApproved"), states), "FirstApproved")
  assert.deepEqual(encodeValue("Paid", states), member("Paid"))
  assert.throws(() => decodeValue(member("Open"), states), /none of Absent/)
  assert.throws(() => encodeValue("paid", states), ValueError)
})

test("a natural reaches 2^63 - 1 and nothing beyond", () => {
  assert.equal(decodeValue(nat(9007199254740991), NATURAL), 9007199254740991)
  assert.equal(decodeValue(nat(9007199254740992n), NATURAL), 9007199254740992n)
  assert.equal(decodeValue(nat(9223372036854775807n), NATURAL), 9223372036854775807n)
  assert.throws(() => decodeValue(nat(9223372036854775808n), NATURAL), /outside 0 to/)
  assert.throws(() => decodeValue(nat(-1), NATURAL), /outside 0 to/)
  assert.throws(() => decodeValue(nat(1.5), NATURAL), /no natural number/)
  assert.throws(() => decodeValue(nat(2 ** 60), NATURAL), /no natural number/)
  assert.deepEqual(encodeValue("0042", NATURAL), nat(42))
  assert.deepEqual(encodeValue(9223372036854775807n, NATURAL), nat(9223372036854775807n))
  assert.deepEqual(encodeValue(5n, NATURAL), nat(5))
  assert.throws(() => encodeValue("4 2", NATURAL), ValueError)
  assert.throws(() => encodeValue("", NATURAL), ValueError)
})

test("a duration is its milliseconds", () => {
  const DURATION = named("Duration")
  assert.equal(decodeValue({kind: "duration", ms: 2000}, DURATION), 2000)
  assert.deepEqual(encodeValue(2000, DURATION), {kind: "duration", ms: 2000})
  assert.throws(() => decodeValue(nat(2000), DURATION), /expected a duration value/)
})

test("a decimal is the member named by its canonical numeral", () => {
  const DECIMAL = named("Decimal")
  assert.equal(decodeValue(member("0.25"), DECIMAL), "0.25")
  assert.equal(decodeValue(member("1.0"), DECIMAL), "1.0")
  assert.deepEqual(encodeValue("1.50", DECIMAL), member("1.5"))
  assert.deepEqual(encodeValue("3.000", DECIMAL), member("3.0"))
  assert.deepEqual(encodeValue("007.5", DECIMAL), member("7.5"))
  assert.deepEqual(encodeValue("9223372036.854775807", DECIMAL), member("9223372036.854775807"))
  assert.throws(() => encodeValue("9223372036.854775808", DECIMAL), /above/)
  assert.throws(() => encodeValue("1.0000000001", DECIMAL), /more than 9 digits/)
  assert.throws(() => encodeValue("3", DECIMAL), /no decimal numeral/)
  assert.throws(() => encodeValue(0.5, DECIMAL), /no decimal numeral/)
  assert.throws(() => decodeValue(member("1.50"), DECIMAL), /no canonical numeral/)
})

test("a closed set's member and an instance are names", () => {
  const sets = {TodoRefusal: ["NotMember", "EmptyTitle"], "task::Level": ["Low", "High"]}
  assert.equal(decodeValue(member("EmptyTitle"), named("TodoRefusal"), sets), "EmptyTitle")
  assert.deepEqual(encodeValue("High", named("task::Level"), sets), member("High"))
  assert.throws(() => encodeValue("Stale", named("TodoRefusal"), sets), /none of NotMember, EmptyTitle/)
  assert.equal(decodeValue({kind: "ref", name: "milk"}, named("Todo"), sets), "milk")
  assert.deepEqual(encodeValue("bread", named("Todo"), sets), {kind: "ref", name: "bread"})
  assert.throws(() => decodeValue(member("milk"), named("Todo"), sets), /expected a ref value/)
  assert.throws(() => encodeValue("", named("Todo"), sets), /names no instance/)
})

test("Path and Digest values are texts", () => {
  for (const type of [named("Path"), named("Digest")]) {
    assert.equal(decodeValue(text("data/a"), type), "data/a")
    assert.deepEqual(encodeValue("sha256:00", type), text("sha256:00"))
  }
})

test("a set holds each item once", () => {
  const SET = named("Set", TEXT)
  assert.deepEqual(decodeValue(list(text("a"), text("b")), SET), ["a", "b"])
  assert.deepEqual(encodeValue(["a", "b"], SET), list(text("a"), text("b")))
  assert.throws(() => decodeValue(list(text("a"), text("a")), SET), /"a" occurs twice/)
  assert.throws(() => encodeValue(["a", "a"], SET), /"a" occurs twice/)
})

test("a map is the list of its [key, value] lists, in order", () => {
  const MAP = named("Map", TEXT, NATURAL)
  const wire = list(list(text("milk"), nat(2)), list(text("eggs"), nat(1)))
  const map = decodeValue(wire, MAP)
  assert.ok(map instanceof Map)
  assert.deepEqual([...map], [["milk", 2], ["eggs", 1]])
  assert.deepEqual(encodeValue(map, MAP), wire)
  assert.deepEqual(encodeValue([["milk", 2], ["eggs", 1]], MAP), wire)
  assert.deepEqual(encodeValue(new Map(), MAP), list())
  assert.throws(() => decodeValue(list(list(text("milk"), nat(2)), list(text("milk"), nat(3))), MAP), /occurs twice/)
  assert.throws(() => decodeValue(list(list(text("milk"))), MAP), /no \[key, value\] list/)
  assert.throws(() => encodeValue([["milk", 2], ["milk", 3]], MAP), /occurs twice/)
})

test("an option is its value or absent", () => {
  const OPTION = named("Option", TEXT)
  assert.equal(decodeValue(undefined, OPTION), undefined)
  assert.equal(decodeValue(text("x"), OPTION), "x")
  assert.equal(encodeValue(undefined, OPTION), undefined)
  assert.equal(encodeValue(null, OPTION), undefined)
  assert.deepEqual(encodeValue("x", OPTION), text("x"))
})

test("a value of another JavaScript type or a malformed type is refused", () => {
  assert.throws(() => encodeValue(1, TEXT), /is no text/)
  assert.throws(() => encodeValue("true", BOOL), /is no Boolean/)
  assert.throws(() => encodeValue("a", LIST_TEXT), /is no array/)
  assert.throws(() => encodeValue([], named("List")), /takes 1 type argument/)
  assert.throws(() => encodeValue("x", named("Text", TEXT)), /takes 0 type arguments/)
  assert.throws(() => encodeValue([], named("Map", TEXT)), /takes 2 type arguments/)
  assert.throws(() => encodeValue("x", {kind: "signature", params: []}), /no type/)
})

test("every type encodes and decodes back to the same value", () => {
  const sets = {Level: ["Low", "High"]}
  const samples = [
    [TEXT, "Buy milk"], [named("Path"), "a/b"], [named("Digest"), "sha256:ab"], [BOOL, true], [NATURAL, 7],
    [NATURAL, 9223372036854775807n], [named("Duration"), 1500], [named("Decimal"), "12.345"],
    [named("Level"), "Low"], [{kind: "enum", members: ["Open", "Done"]}, "Done"], [named("Todo"), "milk"],
    [LIST_TEXT, ["ann", "ben"]], [named("List", LIST_TEXT), [["a"], []]], [named("Set", NATURAL), [3, 1]],
    [named("Option", NATURAL), 4], [named("Option", NATURAL), undefined],
  ]
  for (const [type, js] of samples) {
    const wire = parseJson(stringifyJson(encodeValue(js, type, sets)) ?? "null") ?? undefined
    assert.deepEqual(decodeValue(wire, type, sets), js, stringifyJson(type))
  }
  const map = new Map([["k", ["x"]]])
  assert.deepEqual(decodeValue(encodeValue(map, named("Map", TEXT, LIST_TEXT)), named("Map", TEXT, LIST_TEXT)), map)
})

test("an argument is the tagged value of its input, of every type", () => {
  assert.deepEqual(argValue("ann", TEXT), text("ann"))
  assert.deepEqual(argValue("data/a", named("Path")), text("data/a"))
  assert.deepEqual(argValue("900", NATURAL), nat(900))
  assert.deepEqual(argValue(9223372036854775807n, NATURAL), nat(9223372036854775807n))
  assert.deepEqual(argValue(false, BOOL), bool(false))
  assert.deepEqual(argValue(["docker", "ps"], LIST_TEXT), list(text("docker"), text("ps")))
  assert.deepEqual(argValue([1, "2"], named("List", NATURAL)), list(nat(1), nat(2)))
  assert.deepEqual(argValue([true], named("Set", BOOL)), list(bool(true)))
  assert.deepEqual(argValue([], LIST_TEXT), list())
  const sets = {Level: ["Low"]}
  assert.deepEqual(argValue(1000, named("Duration")), {kind: "duration", ms: 1000})
  assert.deepEqual(argValue("1.50", named("Decimal")), member("1.5"))
  assert.deepEqual(argValue("Low", named("Level"), sets), member("Low"))
  assert.deepEqual(argValue("Low", {kind: "enum", members: ["Low"]}), member("Low"))
  assert.deepEqual(argValue("milk", named("Todo")), {kind: "ref", name: "milk"})
  assert.deepEqual(argValue([["a", "b"]], named("Map", TEXT, TEXT)), list(list(text("a"), text("b"))))
  assert.deepEqual(argValue([["a"]], named("List", LIST_TEXT)), list(list(text("a"))))
  assert.deepEqual(argValue("x", named("Option", TEXT)), text("x"))
  assert.equal(argValue(undefined, named("Option", TEXT)), undefined)
  assert.throws(() => argValue("High", named("Level"), sets), /none of Low/)
  assert.throws(() => argValue(1, TEXT), /is no text/)
})

test("the body of an event's POST has every input in signature order as a tagged value, no facts and no results", () => {
  const create = [{name: "actor", type: TEXT}, {name: "title", type: TEXT}]
  assert.equal(requestBody(create, {title: "Bread", actor: "ann"}),
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ann"},"title":{"kind":"text","value":"Bread"}},"out":{}}')
  assert.equal(requestBody([{name: "actor", type: TEXT}, {name: "done", type: BOOL}], {actor: "ben", done: true}),
    '{"facts":{},"args":{"actor":{"kind":"text","value":"ben"},"done":{"kind":"bool","value":true}},"out":{}}')
  const submit = [{name: "actor", type: TEXT}, {name: "amount", type: NATURAL}]
  assert.equal(requestBody(submit, {actor: "dan", amount: "900"}),
    '{"facts":{},"args":{"actor":{"kind":"text","value":"dan"},"amount":{"kind":"nat","value":900}},"out":{}}')
  assert.equal(requestBody(submit, {actor: "dan", amount: 9223372036854775807n}),
    '{"facts":{},"args":{"actor":{"kind":"text","value":"dan"},"amount":{"kind":"nat","value":9223372036854775807}},"out":{}}')
  assert.equal(requestBody([{name: "level", type: named("Level")}], {level: "Low"}, {Level: ["Low"]}),
    '{"facts":{},"args":{"level":{"kind":"member","name":"Low"}},"out":{}}')
  assert.equal(requestBody([{name: "note", type: named("Option", TEXT)}], {note: undefined}), '{"facts":{},"args":{},"out":{}}')
  assert.equal(requestBody([], {}), '{"facts":{},"args":{},"out":{}}')
  assert.throws(() => requestBody(submit, {actor: "dan"}), /no value for the input amount/)
  assert.throws(() => requestBody(submit, {actor: "dan", amount: 1, extra: 2}), /no input extra/)
  assert.throws(() => requestBody(submit, {actor: "dan", amount: "-1"}), /amount: .* no natural number/)
})

const LINES = {
  moved: '{"event":"create","from":"Absent","instance":"bread","outcome":"moved","set":{"title":"\\"Bread\\""},"step":3,"to":"Active"}',
  refusal: '{"event":"create","from":"Absent","instance":"bread","outcome":"moved","refusal":"NotMember","step":1,"to":"Absent"}',
  refused: '{"step":7,"instance":"bread","event":"create","from":"Active","to":"Active","outcome":"refused"}',
  violations: '{"step":3,"instance":"bobView","event":"SnapshotInstalled","from":"Synchronizing","to":"Live","outcome":"moved","violations":["monotoneCursorWithinList(cursor)"]}',
  initial: '{"step":0,"instance":"aliceView","event":"","from":"Offline","to":"Offline","outcome":"initial","violations":["cursor <= limit"]}',
  set: '{"step":5,"instance":"r1","event":"attempt","from":"Held","to":"Held","outcome":"moved","set":{"misses":"1","holder":"\\"ann\\""}}',
}

test("a trace line is read with its optional refusal, set and violations", () => {
  assert.deepEqual(readTraceLine(parseJson(LINES.refusal)),
    {step: 1, instance: "bread", event: "create", from: "Absent", to: "Absent", outcome: "moved", refusal: "NotMember"})
  assert.deepEqual(readTraceLine(parseJson(LINES.moved)).set, {title: '"Bread"'})
  assert.deepEqual(readTraceLine(parseJson(LINES.initial)).violations, ["cursor <= limit"])
  assert.equal(readTraceLine(parseJson(LINES.refused)).refusal, undefined)
  const bad = [
    '{"step":1,"instance":"b","event":"e","from":"A","to":"A","outcome":"refused","refusal":"NotMember"}',
    '{"instance":"b","event":"e","from":"A","to":"A","outcome":"moved"}',
    '{"step":1,"instance":"b","event":"e","from":"A","to":"A","outcome":"done"}',
    '{"step":1,"instance":"b","event":"e","from":"A","to":"B","outcome":"moved","set":{"n":5}}',
    '{"step":1,"instance":"b","event":"e","from":"A","outcome":"moved"}',
    '[]',
    '{"status":500,"error":"boom"}',
  ]
  for (const line of bad) assert.throws(() => readTraceLine(parseJson(line)), /not a trace line/, line)
})

test("a refusal is named; outcome refused means no transition", () => {
  assert.deepEqual(traceOutcome(readTraceLine(parseJson(LINES.refusal))), {kind: "refusal", refusal: "NotMember"})
  assert.deepEqual(traceOutcome(readTraceLine(parseJson(LINES.refused))), {kind: "refused"})
  assert.deepEqual(traceOutcome(readTraceLine(parseJson(LINES.moved))), {kind: "moved"})
  assert.deepEqual(traceOutcome(readTraceLine(parseJson(LINES.initial))), {kind: "initial"})
  for (const outcome of ["ambiguous", "unknown"]) {
    const line = readTraceLine({step: 2, instance: "i", event: "e", from: "A", to: "A", outcome})
    assert.deepEqual(traceOutcome(line), {kind: outcome})
  }
})

test("a trace line reads as one sentence", () => {
  const sentence = key => traceText(readTraceLine(parseJson(LINES[key])))
  assert.equal(sentence("moved"), 'step 3 bread.create: Absent -> Active, moved; set title = "Bread"')
  assert.equal(sentence("refusal"), "step 1 bread.create: Absent -> Absent, refused NotMember")
  assert.equal(sentence("refused"), "step 7 bread.create: Active -> Active, refused: no transition")
  assert.equal(sentence("violations"),
    "step 3 bobView.SnapshotInstalled: Synchronizing -> Live, moved; violates monotoneCursorWithinList(cursor)")
  assert.equal(sentence("set"), 'step 5 r1.attempt: Held -> Held, moved; set holder = "ann", misses = 1')
})

test("GET reads a relative path uncached and keeps big naturals exact", async () => {
  const {fetch, calls} = fakeFetch([[200, '[{"name":"milk","values":{"n":{"kind":"nat","value":9223372036854775807}}}]']])
  const items = await client(fetch).get("api/todos")
  assert.equal(items[0].values.n.value, 9223372036854775807n)
  assert.deepEqual(calls, [{path: "api/todos", init: {method: "GET", headers: {accept: "application/json"}, cache: "no-store"}}])
})

test("POST sends the body as JSON; an answer other than 2xx is an HttpError", async () => {
  const {fetch, calls} = fakeFetch([[200, LINES.refusal], [404, "no instance toast"]])
  const api = client(fetch)
  const body = '{"facts":{},"args":{"actor":"dan","title":"Bread"},"out":{}}'
  assert.equal((await api.post("api/todos/bread/create", body)).refusal, "NotMember")
  assert.deepEqual(calls[0].init, {method: "POST", headers: {accept: "application/json", "content-type": "application/json"}, body})
  await assert.rejects(api.get("api/todos/toast"), e => e instanceof HttpError && e.status === 404 &&
    e.body === "no instance toast" && e.message === "GET api/todos/toast: HTTP 404: no instance toast")
})

test("a rooted path, another host's or one with a scheme is refused before any request", async () => {
  const {fetch, calls} = fakeFetch([])
  const api = client(fetch)
  for (const path of ["/api/todos", "http://example.invalid/api/todos", "//host/api", "mailto:a@b", "", 7]) {
    await assert.rejects(api.get(path), /is no relative path/)
  }
  assert.equal(calls.length, 0)
  for (const root of ["/", "..", "../x/", 7]) assert.throws(() => client(fetch, root), /no way up/)
})

// The page calls any relative path its uses name, none under api/ assumed (records/console-design.md
// D67): entaxis-studio's routes lie under _/studio. A page below the site's root goes up first.
test("any relative path is called, from a page below the site's root up first", async () => {
  const {fetch, calls} = fakeFetch([[200, "[]"], [200, "{}"], [200, "[]"], [500, '{"code":"x","error":"y"}']])
  await client(fetch).get("_/studio/types")
  await client(fetch).get("_/studio/sim/todo%3A%3ATask")
  await client(fetch).get("todos")
  await assert.rejects(client(fetch, "../../").get("_/studio/types"),
    e => e instanceof HttpError && e.path === "../../_/studio/types" && e.status === 500)
  assert.deepEqual(calls.map(c => c.path), ["_/studio/types", "_/studio/sim/todo%3A%3ATask", "todos", "../../_/studio/types"])
})

test("the poller loads at start and again every interval after a load ends", async () => {
  const timers = fakeTimers()
  const data = []
  let n = 0
  const poll = poller({load: async () => ++n, onData: d => data.push(d), onError: assert.fail, every: 250, timers})
  await poll.start()
  assert.deepEqual(data, [1])
  assert.deepEqual([...timers.pending.values()].map(t => t.ms), [250])
  timers.fire()
  await flush()
  assert.deepEqual(data, [1, 2])
  assert.equal(timers.pending.size, 1)
  assert.equal(POLL_MS, 2000)
})

test("a reload replaces the pending interval, so one timer is live", async () => {
  const timers = fakeTimers()
  const data = []
  let n = 0
  const poll = poller({load: async () => ++n, onData: d => data.push(d), onError: assert.fail, timers})
  await poll.start()
  const first = [...timers.pending.keys()]
  await poll.reload()
  assert.deepEqual(data, [1, 2])
  assert.equal(timers.pending.size, 1)
  assert.notDeepEqual([...timers.pending.keys()], first)
})

test("a reload asked for during a load runs once after it, never beside it", async () => {
  const timers = fakeTimers()
  const loads = []
  let active = 0
  let most = 0
  const load = () => {
    active++
    most = Math.max(most, active)
    const d = deferred()
    loads.push(d)
    return d.promise.finally(() => active--)
  }
  const data = []
  const poll = poller({load, onData: d => data.push(d), onError: assert.fail, timers})
  const started = poll.start()
  const again = poll.reload()
  poll.reload()
  assert.equal(loads.length, 1)
  loads[0].resolve("first")
  await flush()
  assert.equal(loads.length, 2)
  assert.equal(timers.pending.size, 0)
  loads[1].resolve("second")
  await Promise.all([started, again])
  assert.deepEqual(data, ["first", "second"])
  assert.equal(most, 1)
  assert.equal(timers.pending.size, 1)
})

test("a reload asked for as a load ends is not lost", async () => {
  const timers = fakeTimers()
  const data = []
  let n = 0
  const onData = d => {
    data.push(d)
    if (d === 1) queueMicrotask(() => poll.reload())
  }
  const poll = poller({load: async () => ++n, onData, onError: assert.fail, timers})
  await poll.start()
  await flush()
  assert.deepEqual(data, [1, 2])
  assert.equal(timers.pending.size, 1)
})

test("a failed load goes to onError and polling goes on until stopped", async () => {
  const timers = fakeTimers()
  const errors = []
  const data = []
  let n = 0
  const load = async () => {
    if (++n === 1) throw new HttpError("GET", "api/todos", 502, "")
    return n
  }
  const poll = poller({load, onData: d => data.push(d), onError: e => errors.push(e.message), timers})
  await poll.start()
  assert.deepEqual(errors, ["GET api/todos: HTTP 502"])
  timers.fire()
  await flush()
  assert.deepEqual(data, [2])
  poll.stop()
  assert.equal(timers.pending.size, 0)
  await poll.reload()
  assert.deepEqual(data, [2, 3])
  assert.equal(timers.pending.size, 0)
})

test("send answers the trace line and reloads after the POST, also after a failed one", async () => {
  const timers = fakeTimers()
  let reloads = 0
  const poll = poller({load: async () => ++reloads, onData: () => {}, onError: assert.fail, timers})
  const {fetch, calls} = fakeFetch([[200, LINES.moved], [409, "busy"], [200, '{"status":500}']])
  const api = client(fetch)
  const body = requestBody([{name: "actor", type: TEXT}, {name: "title", type: TEXT}], {actor: "ann", title: "Bread"})
  const line = await send(api, poll, "api/todos/bread/create", body)
  assert.equal(traceText(line), 'step 3 bread.create: Absent -> Active, moved; set title = "Bread"')
  assert.equal(reloads, 1)
  await assert.rejects(send(api, poll, "api/todos/bread/create", body), HttpError)
  assert.equal(reloads, 2)
  await assert.rejects(send(api, poll, "api/todos/bread/create", body), /not a trace line/)
  assert.equal(reloads, 3)
  assert.deepEqual(calls.map(c => [c.init.method, c.path]), Array(3).fill(["POST", "api/todos/bread/create"]))
})

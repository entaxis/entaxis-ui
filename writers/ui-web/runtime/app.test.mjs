// Unit tests of the ui-web runtime's transport: JSON with exact integers, the canonical text of the
// tagged values of spec-model/1, the requests of the client and the poller.
import assert from "node:assert/strict"
import {test} from "node:test"
import {
  HttpError, POLL_MS, ValueError, canonical, client, pageTimes, parseJson, poller, recordedFetch, stageMessage, stringifyJson,
} from "./app.js"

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

test("GET reads a relative path uncached and keeps big naturals exact", async () => {
  const {fetch, calls} = fakeFetch([[200, '[{"name":"milk","values":{"n":{"kind":"nat","value":9223372036854775807}}}]']])
  const items = await client(fetch).get("api/todos")
  assert.equal(items[0].values.n.value, 9223372036854775807n)
  assert.deepEqual(calls, [{path: "api/todos", init: {method: "GET", headers: {accept: "application/json"}, cache: "no-store"}}])
})

test("POST sends the body as JSON; an answer other than 2xx is an HttpError", async () => {
  const {fetch, calls} = fakeFetch([[200, '{"outcome":"refused","refusal":"Away"}'], [404, "no instance toast"]])
  const api = client(fetch)
  const body = '{"facts":{},"args":{"actor":"dan","title":"Bread"},"out":{}}'
  assert.equal((await api.post("api/todos/bread/create", body)).refusal, "Away")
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
  for (const root of ["..", "../x/", "/svc", "//host/", "/../", "/a/./b/", "/a b/", "https://example.org/", 7]) {
    assert.throws(() => client(fetch, root), e => e instanceof ValueError &&
      e.message.endsWith("is no way up to the site's root directory and no address on its server"), String(root))
  }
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

// A page served below a folder names the address its data is read from (records/console-design.md D216).
test("a path is called from the address the page names for its data", async () => {
  const {fetch, calls} = fakeFetch([[200, "[]"], [200, "{}"]])
  await client(fetch, "/").get("api/parcels")
  await client(fetch, "/svc/v1.2/").post("api/parcels/close", "{}")
  assert.deepEqual(calls.map(c => c.path), ["/api/parcels", "/svc/v1.2/api/parcels/close"])
})

test("a recorded answer is given for its method and path, and a request without one was never sent", async () => {
  const api = client(recordedFetch({"GET api/a?x=1": [200, '{"n":1}'], "POST api/a": [409, ""]}))
  assert.deepEqual(await api.get("api/a?x=1"), {n: 1})
  await assert.rejects(api.post("api/a", "{}"), e => e instanceof HttpError && e.status === 409 && e.body === "")
  await assert.rejects(api.get("api/a"), e => e.unsent && e.message === "no answer is recorded for GET api/a")
})

test("a page counts the renders of its answers and measures the first and the last", () => {
  const entry = {loadEventEnd: 0}
  let now = 40.04
  let changes = 0
  const times = pageTimes({now: () => now, getEntriesByType: type => type === "navigation" ? [entry] : []}, () => changes++)
  assert.deepEqual(times.read(), {load: undefined, firstRender: undefined, lastRender: undefined, renders: 0})
  for (const took of [2.26, 0]) {
    const began = times.now()
    now += took
    times.rendered(began)
  }
  entry.loadEventEnd = 55
  assert.deepEqual([times.read(), changes], [{load: "55.0", firstRender: "42.3", lastRender: "0.0", renders: 2}, 2])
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

test("a reload asked for during a load is forgotten once the poller stops", async () => {
  const loads = []
  const load = () => {
    loads.push(deferred())
    return loads.at(-1).promise
  }
  const poll = poller({load, onData() {}, onError: assert.fail, timers: fakeTimers()})
  poll.start()
  poll.reload()
  poll.stop()
  loads[0].resolve("last")
  await poll.ended()
  assert.equal(loads.length, 1)
})

test("a page takes three messages of the frame of a drawing and no other", () => {
  const entries = {travel: "list.travel.panel"}
  assert.deepEqual(stageMessage({type: "ready"}, entries), {ready: true})
  assert.deepEqual(stageMessage({type: "failed"}, entries), {failed: true})
  assert.deepEqual(stageMessage({type: "select", id: "travel"}, entries), {go: "list.travel.panel"})
  for (const said of [
    null, undefined, "ready", 7, [], {}, {type: "go", id: "travel"}, {type: "select"}, {type: "select", id: 7},
    {type: "select", id: ["travel"]}, {type: "select", id: "office"}, {type: "select", id: "toString"},
    {type: "select", id: "__proto__"}, {type: "select", id: "list.travel.panel"},
  ]) assert.equal(stageMessage(said, entries), undefined, JSON.stringify(said))
})

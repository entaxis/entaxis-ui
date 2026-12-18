// Unit tests of a snapshot (records/console-design.md §4.5, D171): the runtime answers every request
// of a program that holds recorded answers from them, by its method and its path from the site's
// root directory, and sends none. The answers are those of writers/fixtures/snapshot/answers.json,
// the recorded run of spec's example todo-docker that the console's golden snapshot holds. The page
// itself is opened from disk in a browser (writers/ui-web/tests/browser/snapshot.spec.mjs).
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"
import {
  HttpError, Member, NotRecorded, SCHEMA, ValueError, decodeAnswer, errorText, failureOf, loadedStep, mount,
  parseJson, poller, readTraceLine, recorded, send, sender,
} from "./app.js"

const DOCUMENT = parseJson(readFileSync(new URL("../../fixtures/snapshot/answers.json", import.meta.url), "utf8"))
const ANSWERS = DOCUMENT.answers

/** The IR's messages of the console's Query (console/screens/TypeScreen.jsx), as the program holds them. */
const MESSAGES = {
  http: ["HTTP ", {ph: "status"}, ": ", {ph: "code"}, ": ", {ph: "error"}],
  network: ["network: ", {ph: "reason"}],
  unrecorded: ["not recorded: ", {ph: "method"}, " ", {ph: "path"}],
}

/** The declared types of the console's read, as the program holds them. */
const TYPES = {
  "ui::ServiceInstance": {fields: [
    {name: "name", type: {kind: "named", name: "Text"}, required: true},
    {name: "state", type: {kind: "named", name: "Text"}, required: false, default: ""},
    {name: "values", type: {kind: "named", name: "List", args: [{kind: "named", name: "ui::ValueEntry"}]}, required: false, default: []},
  ]},
  "ui::ValueEntry": {fields: [
    {name: "field", type: {kind: "named", name: "Text"}, required: true},
    {name: "value", type: {kind: "named", name: "Value"}, required: true},
  ]},
}

/** A fetch that fails the test when it is called: a snapshot sends nothing. */
const NO_FETCH = () => assert.fail("a snapshot sends no request")

function fakeTimers() {
  const pending = new Map()
  let next = 1
  return {
    pending,
    setTimeout(fn, ms) {
      pending.set(next, {fn, ms})
      return next++
    },
    clearTimeout(id) {
      pending.delete(id)
    },
  }
}

test("the fixture is a document of recorded-answers/1", () => {
  assert.equal(DOCUMENT.format, "recorded-answers/1")
  assert.deepEqual(ANSWERS.map(a => `${a.method} ${a.path} ${a.status}`), [
    "GET api/todotasks 200",
    "GET api/todotasks/milk 200",
    "POST api/todotasks/milk/complete 200",
    "POST api/todotasks/eggs/reopen 200",
    "POST api/todotasks/milk/delete 503",
  ])
})

test("a read is answered from its recorded answer and decodes as a fetched one", async () => {
  const api = recorded(ANSWERS)
  const json = await api.get("api/todotasks")
  const list = decodeAnswer(TYPES, "List<ui::ServiceInstance>", json, ["type"])
  assert.deepEqual(list.map(i => [i.name, i.state]), [["milk", "Open"], ["eggs", "Done"]])
  assert.deepEqual(list[0].values.map(v => v.field), ["done", "members", "title", "version"])
  // Each answer is a fresh parse of the recorded body: a change of one leaves the next whole.
  json[0].name = "changed"
  assert.equal((await api.get("api/todotasks"))[0].name, "milk")
  // The recorded answer of one instance, which the console does not call, answers its own path.
  assert.equal((await api.get("api/todotasks/milk")).state, "Open")
})

test("a page below the site's root asks by its path from the root, and a big natural stays exact", async () => {
  const api = recorded([{method: "GET", path: "api/big", status: 200, body: parseJson('{"n": 9223372036854775807}')}], "../../")
  assert.deepEqual(await api.get("api/big"), {n: 9223372036854775807n})
})

test("a request no answer records fails by name, the IR's message unrecorded with its method and path", async () => {
  const api = recorded(ANSWERS)
  for (const [method, call, path] of [["GET", api.get, "api/todotasks/eggs"], ["POST", api.post, "api/todotasks/milk/rename"]]) {
    const e = await call(path, "{}").then(() => assert.fail("answered"), e => e)
    assert.ok(e instanceof NotRecorded)
    assert.deepEqual(failureOf(e), {code: "unrecorded", values: {method, path}})
    assert.equal(errorText(e, MESSAGES), `not recorded: ${method} ${path}`)
    // A page whose IR names no message of the case shows its code.
    assert.equal(errorText(e, {}), "unrecorded")
  }
  // The method is part of the request: a GET of a POST's path is not recorded.
  await assert.rejects(api.get("api/todotasks/milk/complete"), NotRecorded)
  // So is the query: a read with another one is another request.
  await assert.rejects(api.get("api/todotasks?limit=1"), NotRecorded)
})

test("a recorded answer of another status fails as the service's would", async () => {
  const api = recorded([...ANSWERS, {method: "GET", path: "api/gone", status: 404}])
  const e = await api.post("api/todotasks/milk/delete", "{}").then(() => assert.fail("answered"), e => e)
  assert.ok(e instanceof HttpError)
  assert.deepEqual(failureOf(e), {code: "http", values: {status: 503, code: "unavailable", error: "the service is restarting"}})
  assert.equal(errorText(e, MESSAGES), "HTTP 503: unavailable: the service is restarting")
  const empty = await api.get("api/gone").then(() => assert.fail("answered"), e => e)
  assert.deepEqual(failureOf(empty), {code: "httpEmpty", values: {status: 404}})
})

test("a fire is answered from its recorded answer whatever its body, and the reads after it reload from the recording", async () => {
  const api = recorded(ANSWERS)
  const timers = fakeTimers()
  const io = {timers, now: () => 1000, random: n => new Uint8Array(n)}
  const reads = []
  const poll = poller({load: () => api.get("api/todotasks"), onData: d => reads.push(d.length), onError: e => reads.push(e), every: null, timers})
  const fire = sender(api, io)
  const body = '{"facts":{},"args":{"actor":{"kind":"text","value":"alice"}},"out":{}}'
  const line = readTraceLine(await fire({path: "api/todotasks/milk/complete", body}, {timeout: 10000}))
  assert.deepEqual(line, {step: 5, instance: "milk", event: "complete", from: "Open", to: "Done", outcome: "moved", set: {version: "2"}})
  // A refusal of the recording is a trace line too.
  const refused = await send({post: (path, b) => fire({path, body: b}, {})}, poll, "api/todotasks/eggs/reopen", "{}")
  assert.equal(refused.refusal, "Stale")
  assert.deepEqual(reads, [2])
  // The timer of the fire's timeout is cleared with its answer; no other is set.
  assert.equal(timers.pending.size, 0)
  // A fire the recording does not answer fails by name, and the read after it reloads all the same.
  await assert.rejects(send(api, poll, "api/todotasks/milk/rename", "{}"), NotRecorded)
  assert.deepEqual(reads, [2, 2])
})

test("a snapshot's query reads once, then only after a command: a recording does not change", async () => {
  const api = recorded(ANSWERS)
  const timers = fakeTimers()
  let state = {phase: new Member("Loading"), data: undefined, error: ""}
  const poll = poller({
    load: () => api.get("api/todotasks"),
    onData: json => { state = loadedStep(state, {event: "answered", data: decodeAnswer(TYPES, "List<ui::ServiceInstance>", json, ["type"])}) },
    onError: e => { state = loadedStep(state, {event: "failed", error: errorText(e, MESSAGES)}) },
    every: null,
    timers,
  })
  await poll.start()
  assert.equal(state.phase.name, "Ready")
  assert.equal(state.data.length, 2)
  assert.equal(timers.pending.size, 0)
  // A read whose path is not recorded fails with the IR's message: the view is never silently empty.
  const missing = poller({
    load: () => api.get("api/notes"),
    onData: () => assert.fail("answered"),
    onError: e => { state = loadedStep(state, {event: "failed", error: errorText(e, MESSAGES)}) },
    every: null,
    timers,
  })
  await missing.start()
  assert.equal(state.phase.name, "Failed")
  assert.equal(state.error, "not recorded: GET api/notes")
})

test("a rooted path or one with a scheme is refused before any answer, as a client refuses it", async () => {
  const api = recorded(ANSWERS)
  for (const path of ["/api/todotasks", "https://example.org/api/todotasks", "", 3]) {
    await assert.rejects(api.get(path), e => e instanceof ValueError && e.message.endsWith("is no relative path"), String(path))
  }
  assert.throws(() => recorded(ANSWERS, "/"), /is no way up to the site's root directory/)
})

test("recorded answers that break the format are refused before any request", () => {
  const get = path => ({method: "GET", path, status: 200, body: []})
  assert.throws(() => recorded({answers: []}), /the recorded answers .* are no list/)
  assert.throws(() => recorded([get("api/x"), get("api/x")]), /the recorded answer 2 answers GET api\/x a second time/)
  for (const bad of [null, "GET api/x", {method: "PUT", path: "api/x", status: 200}, {method: "GET", status: 200},
    {method: "GET", path: "api/x", status: "200"}, {method: "GET", path: "api/x", status: 700}]) {
    assert.throws(() => recorded([bad]), /the recorded answer 1, .*, holds no method, path and status/, JSON.stringify(bad))
  }
})

test("mounting a snapshot's program sends nothing and refuses broken answers before anything is bound", () => {
  const root = {childNodes: []}
  const view = mount({schema: SCHEMA, snapshot: ANSWERS, bindings: []}, root, {fetch: NO_FETCH, timers: fakeTimers()})
  view.update()
  view.dispose()
  assert.throws(() => mount({schema: SCHEMA, snapshot: {}, bindings: []}, root, {fetch: NO_FETCH}), ValueError)
  // A program without recorded answers calls its service.
  assert.doesNotThrow(() => mount({schema: SCHEMA, bindings: []}, root, {fetch: NO_FETCH}))
})

// Unit tests of the runtime's runs in the page (records/run-host-design.md §4): the machine of
// .model/live.spec RunState (runStep), the ends and failures a run's scope shows (runEnd,
// startFailure, runErrorText), the files held to their digests and the page module held to its
// version (verifiedFile, hostModule), a run on a stand-in of entaxis-host's page module
// (runHandle: start, output by lines and by microtask, the kept window, admission, listeners,
// stop and its grace), and the fetch of a use whose base is a run (runFetch). The page itself is
// tested in a browser (tests/browser/run.spec.mjs).
import assert from "node:assert/strict"
import {test} from "node:test"
import {
  HOST_VERSION, Member, RunFailure, hostModule, runEnd, runErrorText, runFetch, runHandle, runIdle, runStep, sha256,
  startFailure, verifiedFile,
} from "./app.js"

const phase = s => s.phase.name

test("the run's machine takes the steps of RunState and no other", () => {
  let s = runIdle()
  assert.equal(runStep(s, {event: "stop"}), null)
  assert.equal(runStep(s, {event: "started"}), null)
  s = runStep(s, {event: "start"})
  assert.equal(phase(s), "Starting")
  assert.equal(runStep(s, {event: "start"}), null)
  assert.equal(runStep(s, {event: "wrote", output: [], dropped: 0}), null)
  s = runStep(s, {event: "started"})
  assert.equal(phase(s), "Running")
  s = runStep(s, {event: "listened", names: ["api"]})
  s = runStep(s, {event: "admitted", open: ["process"]})
  s = runStep(s, {event: "wrote", output: [{seq: 0, stream: new Member("Stdout"), text: "a"}], dropped: 2})
  assert.deepEqual([s.listening, s.open, s.output.length, s.dropped], [["api"], ["process"], 1, 2])
  assert.equal(runStep(s, {event: "start"}), null)
  s = runStep(s, {event: "stop"})
  assert.equal(phase(s), "Stopping")
  assert.equal(runStep(s, {event: "stop"}), null)
  s = runStep(s, {event: "wrote", output: [], dropped: 3})
  assert.equal(s.dropped, 3)
  s = runStep(s, {event: "ended", status: 0, refusal: "", failure: null})
  assert.equal(phase(s), "Ended")
  assert.equal(runStep(s, {event: "failed", failure: new RunFailure("trap", {detail: "x"})}), null)
  // A start after the end clears the window, the listeners, the open keys and the end.
  s = runStep({...s, status: 3, refusal: "http_respond"}, {event: "start"})
  assert.deepEqual([phase(s), s.status, s.refusal, s.failure, s.output, s.dropped, s.listening, s.open],
    ["Starting", 0, "", null, [], 0, [], []])
  // A failure needs its failure; a start after it clears it.
  assert.equal(runStep(s, {event: "failed"}), null)
  s = runStep(s, {event: "failed", failure: new RunFailure("load", {detail: "x"})})
  assert.equal(phase(s), "Failed")
  s = runStep(s, {event: "start"})
  assert.deepEqual([phase(s), s.failure], ["Starting", null])
})

test("an end is an exit, a refusal, a trap or a refused start", () => {
  assert.deepEqual(runEnd({status: 3}), {status: 3, refusal: "", failure: null})
  const refused = runEnd({status: 70, refused: {primitive: "http_respond", refused: "not-granted", detail: "api"}})
  assert.equal(refused.refusal, "http_respond")
  assert.deepEqual([refused.failure.code, refused.failure.values], ["refused", {primitive: "http_respond", refused: "not-granted", detail: "api"}])
  const trap = runEnd({status: 70, error: "terminated by the page"})
  assert.deepEqual([trap.status, trap.failure.code, trap.failure.values], [70, "trap", {detail: "terminated by the page"}])
  for (const code of ["not-granted", "over-granted", "requirement-mismatch", "host-mismatch", "unknown-provider"]) {
    const start = runEnd({status: 78, code, error: `refused (${code}): x`})
    assert.deepEqual([start.failed.code, start.failed.values], ["start", {code, detail: `refused (${code}): x`}])
  }
})

test("a scope shows a failure in its own message, or its code when it names none", () => {
  const f = new RunFailure("start", {code: "host-mismatch", detail: "d"})
  assert.equal(runErrorText(f, {start: ["cannot start (", {ph: "code"}, "): ", {ph: "detail"}]}), "cannot start (host-mismatch): d")
  assert.equal(runErrorText(f, {}), "start")
  assert.equal(runErrorText(null, {}), "")
  const isolation = startFailure(Object.assign(new Error("refused (not-isolated): no"), {code: "not-isolated"}))
  assert.deepEqual([isolation.code, isolation.values], ["isolation", {detail: "refused (not-isolated): no"}])
  const other = startFailure(Object.assign(new Error("bad"), {code: "bad-options"}))
  assert.deepEqual([other.code, other.values], ["start", {code: "bad-options", detail: "bad"}])
})

// A fetch of the site's files from a table of name to bytes.
const files = table => async path => table.has(path)
  ? {ok: true, status: 200, arrayBuffer: async () => table.get(path).buffer}
  : {ok: false, status: 404}

test("a file of the run is held to the digest the page names", async () => {
  const bytes = new TextEncoder().encode("abc")
  const digest = await sha256(bytes)
  assert.equal(digest, "sha256:ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")
  const fetch = files(new Map([["../echo.wasm", bytes]]))
  assert.deepEqual(await verifiedFile(fetch, "../", "echo.wasm", digest), bytes)
  await assert.rejects(verifiedFile(fetch, "../", "echo.wasm", "sha256:00"),
    e => e instanceof RunFailure && e.code === "load" && e.values.detail === `echo.wasm has the digest ${digest}, not sha256:00 of the page`)
  await assert.rejects(verifiedFile(fetch, "", "echo.wasm", digest),
    e => e.code === "load" && e.values.detail === "echo.wasm: HTTP 404")
})

test("the page module is loaded after its files hold their digests, and held to its version", async () => {
  const glue = new TextEncoder().encode("glue")
  const digests = {"entaxis_host_web.js": await sha256(glue)}
  const fetch = files(new Map([["entaxis_host_web.js", glue]]))
  let imports = 0
  const io = {fetch, import: async path => { imports++; assert.equal(path, "entaxis-host-web.js"); return {VERSION: HOST_VERSION, start() {}} }}
  const module = await hostModule("", digests, io)
  assert.equal(module.VERSION, HOST_VERSION)
  await hostModule("", digests, io)
  assert.equal(imports, 1, "loaded once per page")
  const other = {fetch, import: async () => ({VERSION: "entaxis-host-web/2", start() {}})}
  await assert.rejects(hostModule("", digests, other),
    e => e.code === "start" && e.values.code === "host-mismatch" && e.values.detail.includes('"entaxis-host-web/2"'))
  assert.equal(other.loaded, undefined, "the next start tries again")
  const changed = {fetch, import: async () => assert.fail("imported a module whose files changed")}
  await assert.rejects(hostModule("", {"entaxis_host_web.js": "sha256:00"}, changed), e => e.code === "load")
})

/**
 * A stand-in of entaxis-host's page module: `start` records its options and answers a run whose
 * ends, admission and listeners the test settles.
 */
function fakeHost() {
  const host = {starts: [], runs: []}
  host.module = {
    VERSION: HOST_VERSION,
    async start(options) {
      host.starts.push(options)
      if (host.refuse) throw host.refuse
      const run = {stops: 0, terminated: 0, fetches: [], listeners: new Map()}
      run.ended = new Promise(r => { run.end = r })
      run.admitted = new Promise(r => { run.admit = r })
      run.listening = name => {
        if (!run.listeners.has(name)) {
          let resolve
          run.listeners.set(name, {promise: new Promise(r => { resolve = r }), resolve: () => resolve({listener: name})})
        }
        return run.listeners.get(name).promise
      }
      run.listen = name => { run.listening(name); run.listeners.get(name).resolve() }
      run.stop = () => { run.stops++ }
      run.terminate = () => { run.terminated++; run.end({status: 70, error: "terminated by the page"}) }
      run.fetch = async (listener, request) => {
        run.fetches.push({listener, request})
        return {status: 200, headers: [], body: JSON.stringify({target: request.target})}
      }
      run.output = options.onOutput
      host.runs.push(run)
      return run
    },
  }
  return host
}

/** Timers the test fires by hand. */
function handTimers() {
  const pending = new Map()
  let next = 1
  return {
    pending,
    setTimeout(f, ms) { pending.set(next, {f, ms}); return next++ },
    clearTimeout(id) { pending.delete(id) },
    fire() { for (const [id, {f}] of [...pending]) { pending.delete(id); f() } },
  }
}

const SPEC = {
  name: "echo", form: "compiled", program: {path: "echo-api.wasm", digest: "sha256:x"},
  grant: {stdio: {}, process: {envNames: ["NAME"]}, httpIn: {listeners: ["api"]}},
  args: [], env: {NAME: "page"}, stdin: "", routes: {api: []}, listeners: ["api"],
  autostart: true, keep: 3, stopGrace: 10000,
}

function handle(host, spec = SPEC, timers = handTimers()) {
  const microtasks = []
  const h = runHandle(spec, {
    host: async () => host.module,
    program: async () => new Uint8Array([0, 97, 115, 109]),
    interpreter: "cir_run_web.js",
    timers,
    microtask: f => microtasks.push(f),
  })
  return {h, timers, flush() { while (microtasks.length) microtasks.shift()() }}
}

const settled = () => new Promise(r => setImmediate(r))

test("a start hands the host the program, the grant as the page's requirement, and the run's options", async () => {
  const host = fakeHost()
  const {h} = handle(host)
  const heard = []
  h.watch(s => heard.push(s.event))
  await h.start()
  assert.equal(phase(h.state), "Running")
  const o = host.starts[0]
  assert.deepEqual(o.program, {wasm: new Uint8Array([0, 97, 115, 109])})
  assert.deepEqual(o.requirement, SPEC.grant)
  assert.deepEqual([o.grant, o.args, o.env, o.stdin, o.routes], [SPEC.grant, [], {NAME: "page"}, "", {api: []}])
  const interpreted = fakeHost()
  await handle(interpreted, {...SPEC, form: "interpreted"}).h.start()
  assert.deepEqual(interpreted.starts[0].program, {interpreter: "cir_run_web.js", module: new Uint8Array([0, 97, 115, 109])})
  host.runs[0].listen("api")
  host.runs[0].admit({open: [{key: "process", why: "names computed at run time"}]})
  await settled()
  assert.deepEqual([h.state.listening, h.state.open], [["api"], ["process"]])
  assert.deepEqual(heard.slice(0, 2), ["start", "started"])
  assert.deepEqual(heard.slice(2).sort(), ["admitted", "listened"])
})

test("output arrives by lines, once per microtask, the last `keep` kept and the rest counted", async () => {
  const host = fakeHost()
  const {h, flush} = handle(host)
  let wrote = 0
  h.watch(s => { if (s.event === "wrote") wrote++ })
  await h.start()
  const out = host.runs[0].output
  out("stderr", "starting\nNA")
  out("stdout", "ME=page\n")
  out("stderr", "ME\n")
  out("channel", "admitted open: process\n")
  assert.equal(wrote, 0)
  flush()
  assert.equal(wrote, 1, "one update for the burst")
  assert.deepEqual(h.state.output.map(l => [l.seq, l.stream.name, l.text]),
    [[1, "Stdout", "ME=page"], [2, "Stderr", "NAME"], [3, "Channel", "admitted open: process"]])
  assert.equal(h.state.dropped, 1)
  // A partial line is written out at the end, before the end.
  out("stdout", "stopped")
  host.runs[0].end({status: 0})
  await settled()
  assert.deepEqual([phase(h.state), h.state.status, h.state.output.at(-1).text, h.state.dropped], ["Ended", 0, "stopped", 2])
})

test("stop asks the host to stop, and terminates the run after its grace", async () => {
  const host = fakeHost()
  const {h, timers} = handle(host)
  await h.start()
  h.stop()
  assert.equal(phase(h.state), "Stopping")
  assert.equal(host.runs[0].stops, 1)
  assert.deepEqual([...timers.pending.values()].map(t => t.ms), [10000])
  timers.fire()
  await settled()
  assert.equal(host.runs[0].terminated, 1)
  assert.equal(phase(h.state), "Ended")
  assert.deepEqual([h.state.status, h.state.failure.code, h.state.failure.values], [70, "trap", {detail: "terminated by the page"}])
  // A run that ends within its grace is not terminated.
  const quick = fakeHost()
  const q = handle(quick)
  await q.h.start()
  q.h.stop()
  quick.runs[0].end({status: 0})
  await settled()
  assert.equal(q.timers.pending.size, 0)
  assert.equal(quick.runs[0].terminated, 0)
  assert.deepEqual([phase(q.h.state), q.h.state.failure], ["Ended", null])
})

test("a refused start fails the run with the start message, and a start after it begins anew", async () => {
  const host = fakeHost()
  const {h} = handle(host)
  await h.start()
  host.runs[0].output("stdout", "x\n")
  host.runs[0].end({status: 78, code: "over-granted", error: "refused (over-granted): process"})
  await settled()
  assert.equal(phase(h.state), "Failed")
  assert.deepEqual(h.state.failure.values, {code: "over-granted", detail: "refused (over-granted): process"})
  assert.equal(h.state.output.length, 1)
  await h.start()
  assert.deepEqual([phase(h.state), h.state.output, h.state.failure], ["Running", [], null])
  host.refuse = Object.assign(new Error("refused (not-isolated): no"), {code: "not-isolated"})
  const isolated = handle(host)
  await isolated.h.start()
  assert.deepEqual([phase(isolated.h.state), isolated.h.state.failure.code], ["Failed", "isolation"])
  const unloaded = runHandle(SPEC, {
    host: async () => { throw new RunFailure("load", {detail: "entaxis-host-web.js: HTTP 404"}) },
    program: async () => new Uint8Array(),
    timers: handTimers(),
    microtask: f => f(),
  })
  await unloaded.start()
  assert.deepEqual([phase(unloaded.state), unloaded.state.failure.code], ["Failed", "load"])
})

test("a use whose base is a run calls its fetch once it listens, and fails as network when it does not run", async () => {
  const host = fakeHost()
  const {h} = handle(host)
  const fetch = runFetch(h, "api")
  await assert.rejects(fetch("api/items", {method: "GET"}), e => e instanceof TypeError && e.message === "the run echo is not running")
  const starting = h.start()
  const answer = fetch("api/items?x=1", {method: "POST", headers: {"idempotency-key": "k"}, body: "{}"})
  await starting
  host.runs[0].listen("api")
  const res = await answer
  assert.deepEqual([res.ok, res.status, await res.text()], [true, 200, '{"target":"/api/items?x=1"}'])
  assert.deepEqual(host.runs[0].fetches[0], {listener: "api", request: {method: "POST", target: "/api/items?x=1", headers: {"idempotency-key": "k"}, body: "{}"}})
  // A waiting request fails once the run ends.
  const other = runFetch(h, "admin")("x", {})
  host.runs[0].end({status: 0})
  await assert.rejects(other, e => e instanceof TypeError)
  // An abort drops the answer.
  const again = fakeHost()
  const a = handle(again)
  await a.h.start()
  const controller = new AbortController()
  const late = runFetch(a.h, "api")("api/items", {signal: controller.signal})
  controller.abort(new Error("timeout"))
  await assert.rejects(late, /timeout/)
})

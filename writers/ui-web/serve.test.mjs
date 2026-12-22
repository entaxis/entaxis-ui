// Tests of the development server serve.mjs: it serves a temporary directory and forwards /api to a
// stub upstream on another loopback port, whose requests and answers are held to pass through
// unchanged: method, path and query, status and reason, headers but the hop-by-hop ones, and bodies
// byte for byte, a chunked one and a large one included; every answer of its own isolates the page
// (records/run-host-design.md §6), and without an upstream every path is a file.
import assert from "node:assert/strict"
import {spawn} from "node:child_process"
import {randomBytes} from "node:crypto"
import {mkdir, mkdtemp, readFile, rm, writeFile} from "node:fs/promises"
import http from "node:http"
import {tmpdir} from "node:os"
import path from "node:path"
import {after, before, test} from "node:test"
import {fileURLToPath} from "node:url"
import {ISOLATION, createServer, endToEnd, seed, upstreamOf} from "./serve.mjs"

const DATE = "Thu, 01 Jan 2026 00:00:00 GMT"
const BINARY = Buffer.from(Array.from({length: 256}, (_, i) => i))

let dir, root, upstream, upstreamPort, server, port
const seen = []

const listen = target => new Promise(resolve => target.listen(0, "127.0.0.1", () => resolve(target.address().port)))
const close = target => new Promise(resolve => {
  target.close(resolve)
  target.closeAllConnections()
})

function read(stream) {
  return new Promise((resolve, reject) => {
    const chunks = []
    stream.on("data", chunk => chunks.push(chunk))
    stream.on("end", () => resolve(Buffer.concat(chunks)))
    stream.on("error", reject)
  })
}

/** One request to 127.0.0.1:`to`, its headers sent as the flat list `headers` exactly. */
function request(to, {method = "GET", path: target = "/", headers = ["Host", "demo.test"], body} = {}) {
  return new Promise((resolve, reject) => {
    const req = http.request({host: "127.0.0.1", port: to, method, path: target, headers, setHost: false}, async res => {
      resolve({status: res.statusCode, reason: res.statusMessage, raw: res.rawHeaders, headers: res.headers, body: await read(res)})
    })
    req.on("error", reject)
    req.end(body)
  })
}

before(async () => {
  dir = await mkdtemp(path.join(tmpdir(), "serve-test-"))
  root = path.join(dir, "site")
  await mkdir(path.join(root, "sub"), {recursive: true})
  await writeFile(path.join(root, "index.html"), "<!doctype html><title>console</title>\n")
  await writeFile(path.join(root, "app.js"), "export const x = 1\n")
  await writeFile(path.join(root, "app.css"), "body { margin: 0 }\n")
  await writeFile(path.join(root, "data.bin"), BINARY)
  await writeFile(path.join(root, "sub", "index.html"), "<p>sub</p>\n")
  await writeFile(path.join(dir, "secret.txt"), "outside the root\n")

  upstream = http.createServer(async (req, res) => {
    const body = await read(req)
    seen.push({method: req.method, url: req.url, raw: req.rawHeaders, body})
    const url = new URL(req.url, "http://stub.invalid")
    if (url.pathname.startsWith("/api/echo")) {
      const answer = Buffer.concat([Buffer.from("echo:"), body])
      res.writeHead(201, "Made Here", [
        "Content-Type", "application/octet-stream", "X-Stub", "one", "Set-Cookie", "a=1", "Set-Cookie", "b=2",
        "Date", DATE, "Content-Length", String(answer.length),
      ])
      res.end(answer)
    } else if (url.pathname === "/api/chunked") {
      res.writeHead(200, ["Content-Type", "text/plain; charset=utf-8", "Date", DATE])
      res.write("one,")
      res.write("two,")
      res.end("three")
    } else if (url.pathname === "/api/todotasks/milk") {
      res.writeHead(404, ["Content-Type", "application/json", "Date", DATE])
      res.end('{"code":"unknown-instance","message":"no milk"}')
    } else if (url.pathname === "/api/todotasks/milk/add") {
      res.writeHead(500, ["Content-Type", "application/json", "Date", DATE])
      res.end('{"code":"run-error","message":"stopped"}')
    } else if (url.pathname === "/api") {
      res.writeHead(200, ["Content-Type", "text/plain", "Date", DATE])
      res.end("root of the api")
    } else {
      res.writeHead(418, ["Date", DATE])
      res.end()
    }
  })
  upstreamPort = await listen(upstream)
  server = createServer({root, prefix: "/api", upstream: `127.0.0.1:${upstreamPort}`})
  port = await listen(server)
})

after(async () => {
  await close(server)
  await close(upstream)
  await rm(dir, {recursive: true, force: true})
})

test("a file of the root comes with its type, its exact bytes and no-store", async () => {
  for (const [target, file, type] of [
    ["/", "index.html", "text/html; charset=utf-8"],
    ["/index.html", "index.html", "text/html; charset=utf-8"],
    ["/app.js", "app.js", "text/javascript; charset=utf-8"],
    ["/app.css", "app.css", "text/css; charset=utf-8"],
    ["/data.bin", "data.bin", "application/octet-stream"],
    ["/sub/", "sub/index.html", "text/html; charset=utf-8"],
  ]) {
    const res = await request(port, {path: target})
    assert.equal(res.status, 200, target)
    assert.equal(res.headers["content-type"], type, target)
    assert.equal(res.headers["cache-control"], "no-store", target)
    for (const [name, value] of Object.entries(ISOLATION)) assert.equal(res.headers[name], value, `${target} ${name}`)
    assert.deepEqual(res.body, await readFile(path.join(root, file)), target)
  }
  const head = await request(port, {method: "HEAD", path: "/"})
  assert.equal(head.status, 200)
  assert.equal(head.headers["content-length"], String((await readFile(path.join(root, "index.html"))).length))
  assert.equal(head.body.length, 0)
  assert.equal(seen.length, 0, "no file request reaches the upstream")
})

test("a directory without its slash is redirected; a missing file, a path outside the root and a POST are refused", async () => {
  const sub = await request(port, {path: "/sub?x=1"})
  assert.equal(sub.status, 308)
  assert.equal(sub.headers.location, "/sub/?x=1")
  assert.equal((await request(port, {path: "/missing.html"})).status, 404)
  assert.equal((await request(port, {path: "/%2e%2e/secret.txt"})).status, 404)
  assert.equal((await request(port, {path: "/..%2fsecret.txt"})).status, 404)
  assert.equal((await request(port, {path: "/%E0%A4%A"})).status, 400)
  const post = await request(port, {method: "POST", path: "/", headers: ["Host", "demo.test", "Content-Length", "2"], body: "{}"})
  assert.equal(post.status, 405)
  assert.equal(post.headers.allow, "GET, HEAD")
  assert.equal((await request(port, {path: "/apix"})).status, 404, "/apix is no path under /api")
  assert.equal(seen.length, 0)
})

test("a request under the prefix reaches the upstream unchanged, and its answer comes back unchanged", async () => {
  seen.length = 0
  const body = Buffer.concat([Buffer.from('{"args":{"title":{"kind":"text","value":"Milk ü"}}}'), BINARY])
  const headers = [
    "Host", "demo.test", "Content-Type", "application/json", "Idempotency-Key", "1:abcdefgh",
    "X-Custom", "a, b", "Cookie", "k=v", "X-Custom", "second", "Content-Length", String(body.length),
  ]
  const res = await request(port, {method: "POST", path: "/api/echo/milk/add?x=1&y=%20z", headers, body})
  assert.equal(seen.length, 1)
  assert.equal(seen[0].method, "POST")
  assert.equal(seen[0].url, "/api/echo/milk/add?x=1&y=%20z")
  assert.deepEqual(endToEnd(seen[0].raw), headers)
  assert.deepEqual(seen[0].body, body)

  assert.equal(res.status, 201)
  assert.equal(res.reason, "Made Here")
  assert.deepEqual(endToEnd(res.raw), [
    "Content-Type", "application/octet-stream", "X-Stub", "one", "Set-Cookie", "a=1", "Set-Cookie", "b=2",
    "Date", DATE, "Content-Length", String(body.length + 5),
  ])
  assert.deepEqual(res.body, Buffer.concat([Buffer.from("echo:"), body]))
  assert.equal(res.headers["cache-control"], undefined, "a forwarded answer gets no header of the server's")
  assert.equal(res.headers["cross-origin-embedder-policy"], undefined, "nor the isolation, a same-origin answer")
})

test("the page is cross-origin isolated: COOP, COEP and CORP on its files and on the server's refusals", async () => {
  assert.deepEqual(ISOLATION, {
    "cross-origin-opener-policy": "same-origin",
    "cross-origin-embedder-policy": "require-corp",
    "cross-origin-resource-policy": "same-origin",
  })
  for (const target of ["/missing.html", "/sub"]) {
    const res = await request(port, {path: target})
    for (const [name, value] of Object.entries(ISOLATION)) assert.equal(res.headers[name], value, `${target} ${name}`)
  }
})

test("without an upstream every path is a file, the prefix's too", async () => {
  await mkdir(path.join(root, "api"), {recursive: true})
  await writeFile(path.join(root, "api", "items.json"), "[]\n")
  const alone = createServer({root})
  const at = await listen(alone)
  const from = seen.length
  const file = await request(at, {path: "/api/items.json"})
  const missing = await request(at, {path: "/api/todotasks"})
  const wasm = await request(at, {path: "/data.bin"})
  await close(alone)
  await rm(path.join(root, "api"), {recursive: true})
  assert.deepEqual([file.status, file.body.toString(), file.headers["cross-origin-embedder-policy"]], [200, "[]\n", "require-corp"])
  assert.equal(missing.status, 404)
  assert.deepEqual(wasm.body, BINARY)
  assert.equal(seen.length, from, "nothing reaches the upstream")
})

test("a large body passes both ways byte for byte", async () => {
  seen.length = 0
  const body = randomBytes(3 * 1024 * 1024)
  const res = await request(port, {
    method: "PUT", path: "/api/echo/large", headers: ["Host", "demo.test", "Content-Length", String(body.length)], body,
  })
  assert.equal(res.status, 201)
  assert.deepEqual(seen[0].body, body)
  assert.deepEqual(res.body, Buffer.concat([Buffer.from("echo:"), body]))
})

test("a chunked answer, error statuses with their bodies and the prefix itself pass through", async () => {
  const chunked = await request(port, {path: "/api/chunked"})
  assert.equal(chunked.status, 200)
  assert.equal(chunked.headers["transfer-encoding"], "chunked")
  assert.deepEqual(endToEnd(chunked.raw), ["Content-Type", "text/plain; charset=utf-8", "Date", DATE])
  assert.equal(chunked.body.toString(), "one,two,three")

  const missing = await request(port, {path: "/api/todotasks/milk"})
  assert.equal(missing.status, 404)
  assert.equal(missing.reason, "Not Found")
  assert.equal(missing.body.toString(), '{"code":"unknown-instance","message":"no milk"}')

  const failed = await request(port, {method: "POST", path: "/api/todotasks/milk/add", headers: ["Host", "demo.test", "Content-Length", "0"]})
  assert.equal(failed.status, 500)
  assert.equal(failed.headers["content-type"], "application/json")
  assert.equal(failed.body.toString(), '{"code":"run-error","message":"stopped"}')

  const prefix = await request(port, {path: "/api"})
  assert.equal(prefix.status, 200)
  assert.equal(prefix.body.toString(), "root of the api")

  const teapot = await request(port, {method: "DELETE", path: "/api/other"})
  assert.equal(teapot.status, 418)
  assert.equal(seen.at(-1).method, "DELETE")
})

test("an upstream that does not answer is a 502 naming it", async () => {
  const closed = http.createServer()
  const free = await listen(closed)
  await close(closed)
  const lonely = createServer({root, upstream: `127.0.0.1:${free}`})
  const at = await listen(lonely)
  const res = await request(at, {path: "/api/todotasks"})
  await close(lonely)
  assert.equal(res.status, 502)
  assert.match(res.body.toString(), new RegExp(`upstream 127\\.0\\.0\\.1:${free}: ECONNREFUSED`))
})

test("endToEnd drops the hop-by-hop fields and those Connection names; upstreamOf takes host:port only", () => {
  assert.deepEqual(
    endToEnd(["Connection", "keep-alive, X-Hop", "Keep-Alive", "timeout=5", "X-Hop", "1", "Transfer-Encoding", "chunked",
      "TE", "trailers", "Upgrade", "h2c", "X-End", "2", "content-type", "text/plain"]),
    ["X-End", "2", "content-type", "text/plain"],
  )
  assert.equal(upstreamOf("127.0.0.1:7431").origin, "http://127.0.0.1:7431")
  assert.equal(upstreamOf("http://localhost:9").origin, "http://localhost:9")
  for (const bad of ["127.0.0.1", "https://127.0.0.1:1", "http://127.0.0.1:1/api", "http://u@127.0.0.1:1"]) {
    assert.throws(() => upstreamOf(bad), /is no http/, bad)
  }
})

test("a seed or a command without an upstream is refused by name", async () => {
  for (const extra of [["--seed", "seed.json"], ["--", process.execPath, "-e", ""]]) {
    const serve = spawn(process.execPath, [
      fileURLToPath(new URL("serve.mjs", import.meta.url)), "--root", root, "--port", "0", ...extra,
    ], {stdio: ["ignore", "ignore", "pipe"]})
    const err = read(serve.stderr)
    const code = await new Promise(resolve => serve.on("exit", resolve))
    assert.equal(code, 1)
    assert.equal((await err).toString(), "serve: a seed and a command after -- are the upstream's: they need --upstream\n")
  }
})

test("the command after -- is the upstream: started with the server and stopped with it", async () => {
  const closed = http.createServer()
  const free = await listen(closed)
  await close(closed)
  const stub = `require("http").createServer((q, s) => s.end("from the command " + q.url))`
    + `.listen(${free}, "127.0.0.1", () => console.log("pid " + process.pid))`
  const serve = spawn(process.execPath, [
    fileURLToPath(new URL("serve.mjs", import.meta.url)), "--root", root, "--upstream", `127.0.0.1:${free}`, "--port", "0",
    "--", process.execPath, "-e", stub,
  ], {stdio: ["ignore", "pipe", "inherit"]})
  const lines = await new Promise((resolve, reject) => {
    let out = ""
    serve.on("exit", code => reject(new Error(`serve ended with ${code}: ${out}`)))
    serve.stdout.on("data", chunk => {
      out += chunk
      const got = out.split("\n").filter(Boolean)
      if (got.length >= 2) resolve(got)
    })
  })
  serve.removeAllListeners("exit")
  const listening = lines.map(l => /^serve: http:\/\/127\.0\.0\.1:([0-9]+)\//.exec(l)).find(Boolean)
  const child = Number(lines.map(l => /^pid ([0-9]+)$/.exec(l)).find(Boolean)[1])
  const res = await request(Number(listening[1]), {path: "/api/x?y=1"})
  assert.equal(res.body.toString(), "from the command /api/x?y=1")

  const code = await new Promise(resolve => {
    serve.on("exit", resolve)
    serve.kill("SIGTERM")
  })
  assert.equal(code, 0)
  assert.throws(() => process.kill(child, 0), {code: "ESRCH"}, "the upstream command ended with the server")
})

// A seed (records/console-design.md D115): its requests reach the upstream once, in order, as JSON;
// the first waits for an upstream that does not listen yet; an answer that is no 2xx ends it by name.
test("a seed sends its requests once, in order, as JSON, and an answer that is no 2xx ends it by name", async () => {
  const from = seen.length
  const sent = await seed([
    {path: "/api/echo/one", body: {args: {actor: {kind: "text", value: "alice"}}}},
    {method: "PUT", path: "/api/echo/two", headers: {"idempotency-key": "1:abcdefghijklmnop"}, body: {n: 2}},
  ], `127.0.0.1:${upstreamPort}`)
  assert.equal(sent, 2)
  const got = seen.slice(from)
  assert.deepEqual(got.map(r => [r.method, r.url, r.body.toString()]), [
    ["POST", "/api/echo/one", JSON.stringify({args: {actor: {kind: "text", value: "alice"}}})],
    ["PUT", "/api/echo/two", JSON.stringify({n: 2})],
  ])
  const header = (r, name) => r.raw[r.raw.findIndex((h, i) => i % 2 === 0 && h.toLowerCase() === name) + 1]
  assert.equal(header(got[0], "content-type"), "application/json")
  assert.equal(header(got[1], "idempotency-key"), "1:abcdefghijklmnop")
  await assert.rejects(
    seed([{path: "/api/echo/three"}, {path: "/api/todotasks/milk/add", body: {}}], `127.0.0.1:${upstreamPort}`),
    /seed request 2, POST \/api\/todotasks\/milk\/add: 500 \{"code":"run-error","message":"stopped"\}/,
  )
  await assert.rejects(seed([{path: "api/x"}], `127.0.0.1:${upstreamPort}`), /seed request 1 has no path starting with \//)
})

test("a seed waits for an upstream that starts after it, and gives up on one that never listens", async () => {
  const free = http.createServer()
  const late = await listen(free)
  await close(free)
  const got = []
  const sending = seed([{path: "/api/todotasks/milk/add", body: {k: 1}}], `127.0.0.1:${late}`, {tries: 50, wait: 20})
  await new Promise(resolve => setTimeout(resolve, 100))
  const upstreamLate = http.createServer(async (req, res) => {
    got.push([req.method, req.url, (await read(req)).toString()])
    res.writeHead(200, {"content-type": "application/json"})
    res.end("{}")
  })
  await new Promise(resolve => upstreamLate.listen(late, "127.0.0.1", resolve))
  assert.equal(await sending, 1)
  assert.deepEqual(got, [["POST", "/api/todotasks/milk/add", "{\"k\":1}"]])
  await close(upstreamLate)
  await assert.rejects(seed([{path: "/api/x"}], `127.0.0.1:${late}`, {tries: 3, wait: 5}), /seed request 1, POST \/api\/x: ECONNREFUSED/)
})

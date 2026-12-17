// A development server, not a test harness and not a deployment: it serves one directory at / and
// forwards one path prefix to an upstream HTTP server, so that the files `spec build --target ui-web`
// writes and the service they call share one origin (records/console-design.md §2.5, step 3). The
// service owns its prefix (run.md): a forwarded request keeps its method, path, query, headers and
// body, and its answer its status, reason, headers and body, byte for byte; only the hop-by-hop
// headers of RFC 9110 §7.6.1 stay with each connection. A file is answered with
// `Cache-Control: no-store`, so a rebuilt page shows on the next load. A command after `--` is the
// upstream itself: started before the server listens and stopped when it stops, and the server ends
// when it ends. No dependencies.
//
//   node serve.mjs --root <dir> --upstream <host:port> [--prefix /api] [--host 127.0.0.1] [--port 7430] [-- <command>...]
import {spawn} from "node:child_process"
import http from "node:http"
import {readFile, stat} from "node:fs/promises"
import path from "node:path"
import {pathToFileURL} from "node:url"
import {parseArgs} from "node:util"

const TYPES = {
  ".css": "text/css; charset=utf-8",
  ".html": "text/html; charset=utf-8",
  ".ico": "image/x-icon",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json",
  ".mjs": "text/javascript; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
  ".wasm": "application/wasm",
}

const HOP_BY_HOP = ["connection", "keep-alive", "proxy-connection", "te", "trailer", "transfer-encoding", "upgrade"]

/** The flat raw header list `raw` without the hop-by-hop fields, those named by Connection too. */
export function endToEnd(raw) {
  const drop = new Set(HOP_BY_HOP)
  for (let i = 0; i < raw.length; i += 2) {
    if (raw[i].toLowerCase() === "connection") {
      for (const name of raw[i + 1].split(",")) drop.add(name.trim().toLowerCase())
    }
  }
  const kept = []
  for (let i = 0; i < raw.length; i += 2) {
    if (!drop.has(raw[i].toLowerCase())) kept.push(raw[i], raw[i + 1])
  }
  return kept
}

function answer(res, status, text, headers = {}) {
  const body = Buffer.from(text)
  res.writeHead(status, {
    "content-type": "text/plain; charset=utf-8",
    "content-length": body.length,
    "cache-control": "no-store",
    ...headers,
  })
  res.end(body)
}

/** Whether the request path `pathname` lies under `prefix`: the prefix itself or below it. */
function under(pathname, prefix) {
  return pathname === prefix || pathname.startsWith(prefix + "/")
}

function forward(req, res, upstream) {
  const outgoing = http.request({
    host: upstream.hostname,
    port: upstream.port,
    method: req.method,
    path: req.url,
    headers: endToEnd(req.rawHeaders),
    setHost: false,
  }, reply => {
    res.writeHead(reply.statusCode, reply.statusMessage, endToEnd(reply.rawHeaders))
    reply.pipe(res)
  })
  outgoing.on("error", error => {
    if (res.headersSent) res.destroy()
    else answer(res, 502, `serve: upstream ${upstream.host}: ${error.code ?? error.message}\n`)
  })
  res.on("close", () => {
    if (!res.writableFinished) outgoing.destroy()
  })
  req.pipe(outgoing)
}

async function file(req, res, root, url) {
  if (req.method !== "GET" && req.method !== "HEAD") {
    answer(res, 405, `serve: ${req.method} of a file\n`, {allow: "GET, HEAD"})
    return
  }
  let name
  try {
    name = decodeURIComponent(url.pathname)
  } catch {
    answer(res, 400, "serve: the path is not percent-encoded UTF-8\n")
    return
  }
  let target = path.join(root, name)
  if (name.includes("\0") || (target !== root && !target.startsWith(root + path.sep))) {
    answer(res, 404, "404 page not found\n")
    return
  }
  let info = await stat(target).catch(() => null)
  if (info?.isDirectory()) {
    if (!url.pathname.endsWith("/")) {
      answer(res, 308, "", {location: url.pathname + "/" + url.search})
      return
    }
    target = path.join(target, "index.html")
    info = await stat(target).catch(() => null)
  }
  if (!info?.isFile()) {
    answer(res, 404, "404 page not found\n")
    return
  }
  const body = await readFile(target)
  res.writeHead(200, {
    "content-type": TYPES[path.extname(target).toLowerCase()] ?? "application/octet-stream",
    "content-length": body.length,
    "cache-control": "no-store",
  })
  res.end(req.method === "HEAD" ? undefined : body)
}

/** The upstream `text` names, `host:port` or `http://host:port`, as a URL. */
export function upstreamOf(text) {
  const url = new URL(text.includes("://") ? text : `http://${text}`)
  if (url.protocol !== "http:" || !url.port || url.pathname !== "/" || url.search || url.username) {
    throw new Error(`the upstream ${JSON.stringify(text)} is no http://<host>:<port>`)
  }
  return url
}

/**
 * The server: requests under `prefix` (`/api`: `/api` and `/api/...`) go to `upstream`
 * (`host:port`), every other one is a file of the directory `root`.
 */
export function createServer({root, prefix = "/api", upstream}) {
  const dir = path.resolve(root)
  const target = upstreamOf(upstream)
  const base = prefix.replace(/\/+$/, "")
  if (!base.startsWith("/")) throw new Error(`the prefix ${JSON.stringify(prefix)} does not start with /`)
  return http.createServer((req, res) => {
    const url = new URL(req.url, "http://serve.invalid")
    if (under(url.pathname, base)) {
      forward(req, res, target)
      return
    }
    file(req, res, dir, url).catch(error => {
      if (res.headersSent) res.destroy()
      else answer(res, 500, `serve: ${error.message}\n`)
    })
  })
}

const STOP = ["SIGINT", "SIGTERM", "SIGHUP"]

/**
 * Start the upstream `command` and end this process with it. A stop signal to this process stops
 * it (Ctrl-C reaches both), and its end by a stop signal is a stop, not a failure.
 */
function runUpstream(command) {
  let stopping = false
  const child = spawn(command[0], command.slice(1), {stdio: ["ignore", "inherit", "inherit"]})
  child.on("error", error => {
    console.error(`serve: cannot start ${command[0]}: ${error.message}`)
    process.exit(1)
  })
  child.on("exit", (code, signal) => {
    if (stopping || STOP.includes(signal)) process.exit(0)
    console.error(`serve: the upstream ${command[0]} ended (${signal ?? `exit ${code}`})`)
    process.exit(1)
  })
  process.on("exit", () => child.kill())
  for (const signal of STOP) {
    process.on(signal, () => {
      stopping = true
      child.kill()
    })
  }
}

async function main() {
  const {values, positionals} = parseArgs({
    allowPositionals: true,
    options: {
      root: {type: "string"},
      upstream: {type: "string"},
      prefix: {type: "string", default: "/api"},
      host: {type: "string", default: "127.0.0.1"},
      port: {type: "string", default: "7430"},
    },
  })
  if (!values.root || !values.upstream) {
    throw new Error("usage: node serve.mjs --root <dir> --upstream <host:port> [--prefix /api] [--host 127.0.0.1] [--port 7430] [-- <command>...]")
  }
  const info = await stat(values.root).catch(() => null)
  if (!info?.isDirectory()) throw new Error(`the root ${values.root} is no directory`)
  const server = createServer(values)
  if (positionals.length) runUpstream(positionals)
  await new Promise((resolve, reject) => {
    server.once("error", reject)
    server.listen(Number(values.port), values.host, resolve)
  })
  const {address, port} = server.address()
  const prefix = values.prefix.replace(/\/+$/, "")
  console.log(`serve: http://${address}:${port}/ serves ${path.resolve(values.root)}; ${prefix}/ goes to ${upstreamOf(values.upstream).origin}`)
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  main().catch(error => {
    console.error(`serve: ${error.message}`)
    process.exit(1)
  })
}

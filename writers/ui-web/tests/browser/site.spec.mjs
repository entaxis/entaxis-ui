// The live graph page as a real `spec build --target ui-web` writes it (records/console-design.md
// D165): `task writers:service` builds writers/fixtures/jsx/livegraph with the spec command line and
// spec-ui, which answers ui-layout's wasm module and its glue beside the page, and names the built
// site in UI_WEB_SITE. The test serves that directory as it is, and the page's simulation, GET
// _/machine/Article/live, answers the Article's graph with its marks. The runtime loads graph.mjs
// and graph.wasm from the built site, has the module place the graph and marks it. Without
// UI_WEB_SITE the test fails.
import http from "node:http"
import {readFileSync} from "node:fs"
import {join, normalize} from "node:path"
import {expect, test} from "playwright/test"
import {ARTICLE} from "./article.mjs"

const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json",
  ".wasm": "application/wasm",
}

/** A server of the built site `dir` and of the page's simulation; its log holds each request's path and status. */
async function serve(dir) {
  const log = []
  const server = http.createServer((req, res) => {
    const path = new URL(req.url, "http://localhost").pathname
    if (req.method === "GET" && path === "/_/machine/Article/live") {
      log.push({path, status: 200})
      res.writeHead(200, {"content-type": "application/json"})
      res.end(JSON.stringify({graph: ARTICLE, state: "Draft", enabled: [0]}))
      return
    }
    const file = normalize(path)
    const type = TYPES[file.slice(file.lastIndexOf("."))]
    let body
    try {
      body = type && !file.includes("..") ? readFileSync(join(dir, file)) : null
    } catch {
      body = null
    }
    log.push({path, status: req.method === "GET" && body !== null ? 200 : 404})
    if (req.method !== "GET" || body === null) {
      res.writeHead(404, {"content-type": "text/plain; charset=utf-8"})
      res.end("404 page not found\n")
      return
    }
    res.writeHead(200, {"content-type": type})
    res.end(body)
  })
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve))
  return {
    url: `http://127.0.0.1:${server.address().port}/`,
    log,
    close: () => new Promise(resolve => {
      server.close(resolve)
      server.closeAllConnections()
    }),
  }
}

test("the built site of the live graph page carries ui-layout's wasm module, which places and marks the graph", async ({browser}) => {
  const dir = process.env.UI_WEB_SITE
  if (!dir) throw new Error("UI_WEB_SITE is not set: run `task writers:service`")
  const site = await serve(dir)
  const context = await browser.newContext()
  const page = await context.newPage()
  const errors = []
  page.on("pageerror", e => errors.push(e.message))
  const modules = []
  page.on("response", r => {
    const path = new URL(r.url()).pathname
    if (path === "/graph.mjs" || path === "/graph.wasm") modules.push([path, r.status(), r.headers()["content-type"]])
  })
  await page.goto(site.url + "live.html")

  const graph = page.getByRole("group", {name: "Article", exact: true})
  await expect(graph.locator("[data-node]")).toHaveCount(5)
  await expect(graph.locator("[data-transitions]")).toHaveCount(6)
  await expect(graph.locator(".ui-graph-fault")).toBeHidden()
  await expect(graph.locator("svg")).toHaveAttribute("viewBox", /^-?[0-9.]+ -?[0-9.]+ [0-9]+ [0-9]+$/)
  await expect(page.locator('[data-node="Draft"]')).toHaveClass("ui-node ui-initial ui-current")
  await expect(page.locator('[data-transitions="0"]')).toHaveClass("ui-edge ui-enabled")

  // The module and its glue came from the built site, once each.
  expect(modules).toEqual([
    ["/graph.mjs", 200, "text/javascript; charset=utf-8"],
    ["/graph.wasm", 200, "application/wasm"],
  ])
  const files = site.log.filter(r => r.status === 200 && r.path !== "/_/machine/Article/live").map(r => r.path).sort()
  expect(files).toEqual(["/app.css", "/app.js", "/graph.mjs", "/graph.wasm", "/live.html"])
  expect(errors).toEqual([])
  await context.close()
  await site.close()
})

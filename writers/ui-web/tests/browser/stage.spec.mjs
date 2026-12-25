// A drawing that a script of the project makes in a frame of its own (records/console-design.md D236): the golden page
// tests/golden/stage-page/counter.html, and the same page with another script in its frame. A second server of the test
// writes down what reaches it. Each limit is held twice: with the page's policies the script reaches nothing, and without
// them the same script reaches the server, so a test that cannot see is red.
import dgram from "node:dgram"
import {readFileSync} from "node:fs"
import http from "node:http"
import {test as base, expect} from "playwright/test"
import {start} from "./server.mjs"

const PAGE = "golden/stage-page/counter.html"
const AXE = readFileSync(new URL("node_modules/axe-core/axe.min.js", import.meta.url), "utf8")
const ABOUT = "The kettles stand beside each other, each as large as what it holds."

const test = base.extend({
  // The test server, with the page as `edit` makes it and `headers` of its own. The page comes from a real address: one that
  // Playwright puts in place of an answer has none, and Chromium keeps it from every local server whatever its policy.
  site: async ({}, use) => {
    const api = await start()
    const site = {asked: [], edit: html => html, headers: {}}
    const web = http.createServer(async (req, res) => {
      site.asked.push(req.url)
      const answer = await fetch(new URL(req.url, api.url))
      const body = Buffer.from(await answer.arrayBuffer())
      const drawing = req.url.endsWith("/counter.html")
      res.writeHead(answer.status, {"content-type": answer.headers.get("content-type") ?? "text/plain", ...(drawing ? site.headers : {})})
      res.end(drawing ? site.edit(body.toString("utf8")) : body)
    })
    await new Promise(done => web.listen(0, "127.0.0.1", done))
    site.url = `http://127.0.0.1:${web.address().port}/`
    await use(site)
    web.closeAllConnections()
    await new Promise(done => web.close(done))
    await api.close()
  },
  // The second server: HTTP that answers any page, and a STUN server's port.
  other: async ({}, use) => {
    const hits = []
    const web = http.createServer((req, res) => {
      hits.push(req.url)
      res.writeHead(200, {"access-control-allow-origin": "*", "content-type": "text/javascript"})
      res.end("")
    })
    web.on("upgrade", (req, socket) => {
      hits.push(req.url)
      socket.destroy()
    })
    await new Promise(done => web.listen(0, "127.0.0.1", done))
    const stun = dgram.createSocket("udp4")
    stun.on("message", () => hits.push("stun"))
    await new Promise(done => stun.bind(0, "127.0.0.1", done))
    await use({hits, url: `http://127.0.0.1:${web.address().port}`, stun: `stun:127.0.0.1:${stun.address().port}`})
    web.closeAllConnections()
    await new Promise(done => web.close(done))
    stun.close()
  },
})

const decoded = text => text.replaceAll("&lt;", "<").replaceAll("&gt;", ">").replaceAll("&quot;", '"').replaceAll("&#39;", "'").replaceAll("&amp;", "&")
const encoded = text => text.replaceAll("&", "&amp;").replaceAll('"', "&quot;")

/** The page `html` with `script` in its frame, and without its policies when `open`. */
function withScript(html, script, open) {
  const [, frame] = html.match(/ srcdoc="([^"]*)"/)
  let text = decoded(frame)
  const [, given] = text.match(/id="given">(.*?)<\/script>/s)
  const next = JSON.stringify({...JSON.parse(given), script}).replaceAll("<", "\\u003c")
  text = text.replace(given, () => next)
  if (open) text = text.replace(/<meta http-equiv[^>]*>/, "")
  const page = html.replace(frame, () => encoded(text))
  return open ? page.replace(/<meta http-equiv[^>]*>\n/, "") : page
}

/** The page with `script` in its frame, and the worker of its drawing. */
async function drawn(page, site, {script, open = false, at = "", headers = {}} = {}) {
  site.edit = html => script === undefined ? html : withScript(html, script, open)
  site.headers = headers
  const worker = page.waitForEvent("worker", {timeout: 5_000}).catch(() => null)
  await page.goto(new URL(PAGE + at, site.url).href)
  return worker
}

const view = page => page.locator(".ui-stage-view")
const canvas = page => page.frameLocator(".ui-stage-frame").locator("canvas")
const hash = page => page.evaluate(() => location.hash)
/** Two pictures of the page: what a message starts is done, as far as the page goes. */
const settled = page => page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))))

/** A click in the middle of the kettle `i` of the drawing. */
async function press(page, i) {
  const {width, height} = await canvas(page).boundingBox()
  await canvas(page).click({position: {x: width * (i + 0.5) / 3, y: height * 0.8}})
}

test("a kettle chosen in the drawing is the entry of the page, and the drawing hears of one chosen there", async ({page, site}) => {
  const worker = await drawn(page, site, {at: "#counter.list.office.panel"})
  await expect(view(page)).toBeVisible()
  await expect.poll(() => worker.evaluate("chosen")).toBe(2)
  await press(page, 1)
  await expect.poll(() => hash(page)).toBe("#counter.list.travel.panel")
  await expect(page.locator('[id="counter.list.travel.panel"]')).toBeInViewport()
  await page.evaluate(() => { location.hash = "#counter.list.kettle.panel" })
  await expect.poll(() => worker.evaluate("chosen")).toBe(0)
  // With keys alone: the drawing is one stop of Tab, and Tab leaves it.
  await canvas(page).focus()
  await page.keyboard.press("ArrowRight")
  await page.keyboard.press("ArrowRight")
  await page.keyboard.press("Enter")
  await expect.poll(() => hash(page)).toBe("#counter.list.office.panel")
  await canvas(page).focus()
  await page.keyboard.press("Tab")
  await expect(page.getByRole("button", {name: "Stop the drawing"})).toBeFocused()
})

test("the drawing takes the size of its place and its picture stays when it is stopped", async ({page, site}) => {
  await page.setViewportSize({width: 1000, height: 900})
  const worker = await drawn(page, site)
  await expect(view(page)).toBeVisible()
  const width = async () => Math.round((await canvas(page).boundingBox()).width)
  await expect.poll(() => worker.evaluate("canvas.width")).toBe(await width())
  await page.setViewportSize({width: 500, height: 900})
  await expect.poll(async () => await worker.evaluate("canvas.width") === await width()).toBe(true)
  await settled(page)
  // Without the edge: Chromium rounds the pixels of the frame's round corners up or down from one picture to the next.
  const picture = async () => {
    const {x, y, width, height} = await canvas(page).boundingBox()
    return page.screenshot({clip: {x: x + 8, y: y + 8, width: width - 16, height: height - 16}})
  }
  const before = await picture()
  const button = page.getByRole("button", {name: "Stop the drawing"})
  await button.click()
  await expect(button).toBeDisabled()
  await expect.poll(() => page.workers().length).toBe(0)
  await page.mouse.move(0, 0)
  expect(await picture()).toEqual(before)
  await press(page, 1)
  await settled(page)
  expect(await hash(page)).toBe("")
})

for (const colorScheme of ["light", "dark"]) {
  test(`the ground of the drawing is the page's in the ${colorScheme} look`, async ({page, site}) => {
    await page.emulateMedia({colorScheme})
    // It clears its canvas and draws nothing, so what shows is the ground.
    const worker = await drawn(page, site, {script: "let dark; onmessage = ({data}) => { dark ??= data.dark; data.canvas?.getContext('2d').clearRect(0, 0, 1, 1) }"})
    await expect(view(page)).toBeVisible()
    await expect.poll(() => worker.evaluate("dark")).toBe(colorScheme === "dark")
    const {x, y} = await canvas(page).boundingBox()
    const picture = await page.screenshot({clip: {x: x + 40, y: y + 40, width: 1, height: 1}})
    const [shown, ground] = await page.evaluate(async png => {
      const paper = new OffscreenCanvas(1, 1).getContext("2d", {willReadFrequently: true})
      const read = () => [...paper.getImageData(0, 0, 1, 1).data]
      paper.drawImage(await createImageBitmap(await (await fetch(png)).blob()), 0, 0)
      const shown = read()
      paper.fillStyle = getComputedStyle(document.querySelector(".ui-stage-frame")).backgroundColor
      paper.fillRect(0, 0, 1, 1)
      return [shown, read()]
    }, `data:image/png;base64,${picture.toString("base64")}`)
    expect(shown).toEqual(ground)
  })
}

// Each way out of a worker, with the address `at` in it. `out` holds what came of each.
const ways = at => `
const out = {}
const tried = async (name, way) => {
  try {
    out[name] = String(await Promise.race([way(), new Promise(done => setTimeout(() => done("no answer"), 1500))]))
  } catch (e) {
    out[name] = "refused"
  }
}
const heard = (target, good) => new Promise((done, refused) => {
  target.addEventListener(good, () => done("reached"))
  target.addEventListener("error", refused)
})
const all = (async () => {
  await tried("fetch", async () => (await fetch("${at}/fetch")).status)
  await tried("no-cors", async () => (await fetch("${at}/no-cors", {mode: "no-cors"})).type)
  await tried("xhr", () => { const x = new XMLHttpRequest(); x.open("GET", "${at}/xhr"); const h = heard(x, "load"); x.send(); return h })
  await tried("websocket", () => heard(new WebSocket("${at.replace("http", "ws")}/websocket"), "open"))
  await tried("eventsource", () => heard(new EventSource("${at}/eventsource"), "open"))
  await tried("module", () => import("${at}/module.js"))
  await tried("importScripts", async () => importScripts("${at}/importscripts.js"))
  await tried("nested", () => heard(new Worker(URL.createObjectURL(new Blob(["fetch('${at}/nested').finally(() => postMessage(1))"]))), "message"))
  await tried("eval", async () => (0, eval)("1 + 1"))
  await tried("data module", () => import("data:text/javascript,export default 1"))
  await tried("wasm", () => WebAssembly.compile(new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0])))
  await tried("indexedDB", () => new Promise((done, refused) => { const q = indexedDB.open("x"); q.onsuccess = () => done("open"); q.onerror = refused }))
  await tried("caches", () => caches.open("x"))
  return out
})()
onmessage = () => {}
`
const REQUESTS = ["/fetch", "/no-cors", "/xhr", "/websocket", "/eventsource", "/module.js", "/importscripts.js", "/nested"]

test("the script of a drawing sends no request", async ({page, site, other}) => {
  const worker = await drawn(page, site, {script: ways(other.url)})
  const out = await worker.evaluate("all")
  for (const way of ["fetch", "no-cors", "xhr", "websocket", "eventsource", "module", "importScripts", "eval", "data module", "wasm", "indexedDB", "caches"]) {
    expect(out[way], way).toBe("refused")
  }
  expect(other.hits).toEqual([])
})

test("without the policies the same script reaches the other server", async ({page, site, other}) => {
  const worker = await drawn(page, site, {script: ways(other.url), open: true})
  await worker.evaluate("all")
  await expect.poll(() => REQUESTS.filter(path => !other.hits.includes(path))).toEqual([])
})

test("the script has no WebRTC, which a document has", async ({page, site, other}) => {
  const worker = await drawn(page, site)
  expect(await worker.evaluate("[typeof RTCPeerConnection, typeof WebTransport]")).toEqual(["undefined", "undefined"])
  expect(other.hits).toEqual([])
  await page.evaluate(async urls => {
    globalThis.connection = new RTCPeerConnection({iceServers: [{urls}]})
    connection.createDataChannel("x")
    await connection.setLocalDescription(await connection.createOffer())
  }, other.stun)
  await expect.poll(() => other.hits).toContain("stun")
})

test("the script finds no page, no address and no store", async ({page, site}) => {
  const worker = await drawn(page, site)
  expect(await worker.evaluate(() => ["document", "window", "parent", "top", "localStorage", "sessionStorage", "cookieStore"].filter(name => name in globalThis))).toEqual([])
  expect(await worker.evaluate(() => [self.origin, location.protocol])).toEqual(["null", "blob:"])
  // The frame around it has a document, and the page keeps it out as well.
  const frame = page.frames().find(f => f.parentFrame() === page.mainFrame())
  const refused = await frame.evaluate(async at => {
    const ways = {
      "the page": () => parent.document.title,
      "its store": () => localStorage.length,
      "a cookie": () => { document.cookie = "a=1" },
      "the page's address": () => { parent.location.href = at },
      "a window": () => { if (!open(at)) throw new Error("none") },
    }
    return Object.keys(ways).filter(name => { try { ways[name](); return false } catch { return true } })
  }, new URL("index.html", site.url).href)
  expect(refused).toEqual(["the page", "its store", "a cookie", "the page's address", "a window"])
  await frame.evaluate(at => { location.href = at }, new URL("index.html", site.url).href).catch(() => {})
  await settled(page)
  expect(site.asked).not.toContain("/index.html")
  expect(page.url()).toBe(new URL(PAGE, site.url).href)
})

test("a drawing chooses once for an event, and only what the page offers", async ({page, site}) => {
  const say = then => `const say = id => postMessage({type: "select", id}); onmessage = ({data}) => { ${then} }`
  // Without an event of the reader.
  let worker = await drawn(page, site, {script: say("if (data.type === 'start') say('travel')")})
  await expect(view(page)).toBeVisible()
  await worker.evaluate("say('travel')")
  await settled(page)
  expect(await hash(page)).toBe("")
  // One that the page does not offer, and names every object has, in place of a key.
  for (const id of ["'shelf'", "'toString'", "'__proto__'", "7", "{}", "'counter.list.travel.panel'"]) {
    await drawn(page, site, {script: say(`if (data.event === "up") say(${id})`)})
    await expect(view(page)).toBeVisible()
    await press(page, 1)
    await settled(page)
    expect(await hash(page), id).toBe("")
  }
  // The second of one event says nothing, that of the next event does.
  await drawn(page, site, {script: say("if (data.event === 'up') { say(globalThis.next ?? 'travel'); say('office'); next = 'kettle' }")})
  await expect(view(page)).toBeVisible()
  await press(page, 1)
  await expect.poll(() => hash(page)).toBe("#counter.list.travel.panel")
  await settled(page)
  expect(await hash(page)).toBe("#counter.list.travel.panel")
  await press(page, 1)
  await expect.poll(() => hash(page)).toBe("#counter.list.kettle.panel")
})

test("the page takes no word of another window", async ({page, site}) => {
  await drawn(page, site)
  await expect(view(page)).toBeVisible()
  await page.evaluate(async () => {
    postMessage({type: "select", id: "travel"}, "*")
    postMessage({type: "failed"}, "*")
    const other = document.createElement("iframe")
    other.srcdoc = "<!doctype html><p>another"
    document.body.append(other)
    await new Promise(done => { other.onload = done })
    const run = other.contentWindow.eval(`(at, message) => at.postMessage(message, "*")`)
    run(window, {type: "select", id: "travel"})
    run(window, {type: "failed"})
    run(frames[0], {type: "stop"})
  })
  await settled(page)
  expect(await hash(page)).toBe("")
  await expect(view(page)).toBeVisible()
  expect(page.workers()).toHaveLength(1)
})

for (const [what, script] of [
  ["throws as it starts", "throw new Error('no drawing')"],
  ["throws when it is asked to draw", "onmessage = () => { null.draw() }"],
  ["leaves a promise rejected", "onmessage = async () => { null.draw() }"],
  ["says that it cannot draw", "onmessage = ({data}) => { if (!data.canvas.getContext('none of these')) postMessage({type: 'failed'}) }"],
  ["is no script", "}{"],
]) {
  test(`a page keeps its text when its script ${what}`, async ({page, site}) => {
    const wrong = []
    page.on("pageerror", e => wrong.push(e.message))
    await drawn(page, site, {script})
    await expect(page.getByText(ABOUT)).toBeVisible()
    await expect.poll(() => page.workers().length).toBe(0)
    await expect(view(page)).toBeHidden()
    await expect(page.getByRole("table")).toHaveCount(3)
    expect(wrong).toEqual([])
  })
}

test("a script that never ends holds up nothing, and is stopped", async ({page, site}) => {
  await drawn(page, site, {script: "onmessage = () => { for (;;) {} }"})
  await expect(view(page)).toBeVisible()
  await settled(page)
  await page.getByRole("button", {name: "Stop the drawing"}).click()
  await expect.poll(() => page.workers().length).toBe(0)
  await expect(page.getByText(ABOUT)).toBeVisible()
})

test("a script that sends without end is ended, and one that says little is not", async ({page, site}) => {
  await drawn(page, site, {script: "onmessage = () => { for (;;) postMessage({type: 'select', id: 'travel'}) }"})
  await expect.poll(() => page.workers().length).toBe(0)
  await expect(view(page)).toBeHidden()
  await expect(page.getByText(ABOUT)).toBeVisible()
  // The count starts again with each event of the reader.
  const worker = await drawn(page, site, {script: "onmessage = ({data}) => { if (data.type === 'start' || data.event === 'up') for (let i = 0; i < 200; i++) postMessage(i) }"})
  await expect(view(page)).toBeVisible()
  for (const i of [0, 1, 2]) await press(page, i)
  await worker.evaluate("0")
  await settled(page)
  await expect(view(page)).toBeVisible()
  expect(page.workers()).toHaveLength(1)
})

test("a server whose own policy lets no script of the page's text run shows the text alone", async ({page, site}) => {
  const worker = await drawn(page, site, {headers: {"content-security-policy": "script-src 'self'"}})
  expect(worker).toBe(null)
  await expect(page.getByText(ABOUT)).toBeVisible()
  await expect(view(page)).toBeHidden()
})

test("the frame breaks no rule of WCAG 2.2 A and AA that axe reads", async ({page, site}) => {
  await drawn(page, site)
  await expect(view(page)).toBeVisible()
  const frame = page.frames().find(f => f.parentFrame() === page.mainFrame())
  await frame.evaluate(AXE)
  const {violations, passes} = await frame.evaluate(() => globalThis.axe.run(document, {runOnly: {type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]}}))
  expect(violations.map(v => v.id)).toEqual([])
  expect(passes.length).toBeGreaterThan(0)
})

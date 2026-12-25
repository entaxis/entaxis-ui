// The loader of a Stage's frame (records/console-design.md D236), the one
// script the policy of the frame lets run in its document. It starts the
// script of the project in a worker, which has no document, gives it the
// canvas and the value, and passes on what the reader does over the canvas.
//
// To the script: `start` {canvas, value, width, height, scale, dark, still,
// show}, then `size` {width, height, scale}, `look` {dark, still}, `pointer`
// {event: "down" | "move" | "up" | "leave", x, y, buttons}, `wheel` {delta, x,
// y}, `key` {key, shift} and `show` {id}. Every measure is in pixels of the
// canvas, `scale` of them for one of the page. `still` says that the reader
// wants no motion.
//
// From the script: `select` {id}, passed on once for a key or for a pointer
// that goes up, and `failed`, when it cannot draw. An error it does not catch
// is `failed` too, and so is a script that goes on sending what nobody takes.
"use strict"
const given = JSON.parse(document.getElementById("given").textContent)
const canvas = document.querySelector("canvas")
const darkness = matchMedia("(prefers-color-scheme: dark)")
const stillness = matchMedia("(prefers-reduced-motion: reduce)")
// How many messages nobody takes a script may send between two events of the
// reader. One that sends without end would keep the reader's own waiting.
const UNTAKEN = 300
const KEYS = new Set(["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home", "End", "Enter", " ", "+", "-", "0"])
let worker = null
let state = "waiting"
let may = false
let untaken = 0
let show
let size
let move
document.documentElement.style.blockSize = "100%"
Object.assign(document.body.style, {margin: "0", blockSize: "100%", overflow: "hidden"})
Object.assign(canvas.style, {display: "block", inlineSize: "100%", blockSize: "100%", touchAction: "pan-y"})

const say = message => parent.postMessage(message, "*")

function tell(message) {
  if (state === "drawing") worker.postMessage(message)
}

// What the reader does over the canvas.
function done(message) {
  untaken = 0
  tell(message)
}

function end(next) {
  worker?.terminate()
  state = next
}

function failed() {
  if (state === "ended") return
  end("ended")
  say({type: "failed"})
}

function look() {
  const dark = given.schemes.length > 1 ? darkness.matches : given.schemes[0] === "dark"
  return {dark, still: stillness.matches}
}

function measured() {
  const scale = devicePixelRatio
  const pixels = length => Math.round(length * scale)
  return {width: pixels(canvas.clientWidth), height: pixels(canvas.clientHeight), scale}
}

function start() {
  try {
    canvas.width = size.width
    canvas.height = size.height
    const surface = canvas.transferControlToOffscreen()
    // A promise the script leaves rejected ends as an error of the worker.
    const text = `${given.script}\n;addEventListener("unhandledrejection", e => { e.preventDefault(); setTimeout(() => { throw e.reason }) })`
    worker = new Worker(URL.createObjectURL(new Blob([text], {type: "text/javascript"})))
    worker.onerror = event => {
      event.preventDefault()
      failed()
    }
    worker.onmessage = ({data}) => {
      if (state !== "drawing") return
      if (data?.type === "select" && typeof data.id === "string" && may) {
        may = false
        say({type: "select", id: data.id})
      } else if (data?.type === "failed" || ++untaken > UNTAKEN) failed()
    }
    worker.postMessage({type: "start", canvas: surface, value: given.value, ...size, ...look(), show}, [surface])
    state = "drawing"
  } catch {
    failed()
  }
}

new ResizeObserver(() => {
  const now = measured()
  if (state === "ended" || !now.width || !now.height) return
  if (size && now.width === size.width && now.height === size.height) return
  size = now
  if (state === "waiting") start()
  else tell({type: "size", ...size})
}).observe(canvas)

for (const query of [darkness, stillness]) query.addEventListener("change", () => tell({type: "look", ...look()}))

function pointer(event, name) {
  const scale = devicePixelRatio
  return {type: "pointer", event: name, x: event.offsetX * scale, y: event.offsetY * scale, buttons: event.buttons}
}

// The last move of a picture's time, so a script that is slow is not sent more than it can draw.
function moved() {
  if (move) done(move)
  move = undefined
}

canvas.addEventListener("pointerdown", event => {
  canvas.setPointerCapture(event.pointerId)
  moved()
  done(pointer(event, "down"))
})
canvas.addEventListener("pointermove", event => {
  if (!move) requestAnimationFrame(moved)
  move = pointer(event, "move")
})
canvas.addEventListener("pointerup", event => {
  moved()
  may = true
  done(pointer(event, "up"))
})
for (const name of ["pointercancel", "pointerleave"]) {
  canvas.addEventListener(name, event => {
    moved()
    done(pointer(event, "leave"))
  })
}
// A wheel turns the page, and the drawing when Control or Command is held.
canvas.addEventListener("wheel", event => {
  if (!event.ctrlKey && !event.metaKey) return
  event.preventDefault()
  const scale = devicePixelRatio
  done({type: "wheel", delta: event.deltaY, x: event.offsetX * scale, y: event.offsetY * scale})
}, {passive: false})
canvas.addEventListener("keydown", event => {
  if (event.ctrlKey || event.metaKey || event.altKey || !KEYS.has(event.key)) return
  event.preventDefault()
  may = true
  done({type: "key", key: event.key, shift: event.shiftKey})
})

addEventListener("message", ({source, data}) => {
  if (source !== parent) return
  if (data?.type === "hello" && state !== "ended") say({type: "ready"})
  if (data?.type === "stop") end("ended")
  if (data?.type === "show") {
    show = data.id
    tell({type: "show", id: show})
  }
})
say({type: "ready"})

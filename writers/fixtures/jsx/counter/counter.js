// The drawing of the synthetic page counter.html: a kettle for each system it gets, as large as its
// volume. It stands for the script a project writes, so it knows nothing of ui-web but the messages
// that writers/ui-web/runtime/stage.js names.
let canvas
let ink
let kettles = []
let chosen = -1

function draw() {
  const {width, height} = canvas
  const step = width / kettles.length
  const most = Math.cbrt(Math.max(...kettles.map(k => k.volume)))
  const base = height * 0.85
  ink.clearRect(0, 0, width, height)
  ink.fillStyle = "#8a8f98"
  ink.fillRect(0, base, width, height * 0.02)
  kettles.forEach((kettle, i) => {
    const size = Math.cbrt(kettle.volume) / most * Math.min(step, height) * 0.4
    kettle.at = {x: step * (i + 0.5), y: base - size, size}
    ink.fillStyle = kettle.colour === "white" ? "#e8e4da" : "#9fb4c7"
    ink.beginPath()
    ink.arc(kettle.at.x, kettle.at.y, size, 0, 2 * Math.PI)
    ink.fill()
    ink.lineWidth = Math.max(2, height * 0.012)
    ink.strokeStyle = i === chosen ? "#d97706" : "#5b6470"
    ink.stroke()
  })
}

function choose(i, say) {
  chosen = i
  draw()
  if (say && i >= 0) postMessage({type: "select", id: kettles[i].key})
}

onmessage = ({data}) => {
  if (data.type === "start") {
    canvas = data.canvas
    ink = canvas.getContext("2d")
    kettles = data.value.map(({key, parameters}) => {
      const read = Object.fromEntries(parameters.map(p => [p.name, p.value.value]))
      return {key, volume: Number(read.volume), colour: read.colour}
    })
    choose(kettles.findIndex(k => k.key === data.show), false)
  }
  if (data.type === "size") {
    canvas.width = data.width
    canvas.height = data.height
    draw()
  }
  if (data.type === "show") choose(kettles.findIndex(k => k.key === data.id), false)
  if (data.type === "pointer" && data.event === "up") {
    const hit = kettles.findIndex(({at}) => Math.hypot(data.x - at.x, data.y - at.y) <= at.size)
    if (hit >= 0) choose(hit, true)
  }
  if (data.type === "key") {
    const step = {ArrowLeft: -1, ArrowRight: 1}[data.key]
    if (step) choose((Math.max(chosen, step < 0 ? 0 : -1) + step + kettles.length) % kettles.length, false)
    if (data.key === "Enter") choose(chosen, true)
  }
}

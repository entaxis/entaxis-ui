// Isolated browser contract. No account, microphone, signalling gateway or TURN listener.
import assert from "node:assert/strict"
import {readFile, writeFile} from "node:fs/promises"
import {execFileSync} from "node:child_process"
import {join} from "node:path"
import {createRequire} from "node:module"

const require = createRequire(import.meta.url)
const {chromium} = require("playwright")
const script = await readFile("build/phone.mjs", "utf8")
const origin = "https://desk.example.test"
const sdp = ["v=0", "o=- 10 1 IN IP4 192.0.2.1", "s=-", "t=0 0", "m=audio 23000 UDP/TLS/RTP/SAVPF 0",
  "c=IN IP4 192.0.2.1", "a=rtcp-mux", "a=sendrecv", "a=ice-ufrag:test", "a=ice-pwd:abcdefghij123456789012345",
  "a=fingerprint:sha-256 00:01", "a=setup:actpass", "a=candidate:1 1 UDP 500 192.0.2.1 23000 typ relay", ""].join("\r\n")
const lease = {socket: "/sip", aor: "sip:alice@example.test", token: "scoped.register-only", expires: 120,
  iceServers: [{urls: ["turns:turn.example.test:443?transport=tcp"], username: "temporary", credential: "temporary-secret"}],
  destinations: [
    {id: "echo", label: "Echo test", uri: "sip:echo@example.test"},
    {id: "friend", label: "Teammate", uri: "sip:bob@example.test"}
  ]}
const browser = await chromium.launch()
// Exercise the real offer generator separately, with no server, microphone or ICE gathering.
const codec = await browser.newPage({offline: true})
try {
  const media = await codec.evaluate(async () => {
    const peer = new RTCPeerConnection({iceServers: [], iceTransportPolicy: "relay"})
    try {
      const tr = peer.addTransceiver("audio", {direction: "sendrecv"})
      const codecs = RTCRtpSender.getCapabilities("audio").codecs
        .filter(c => c.mimeType.toLowerCase() === "audio/pcmu" && c.clockRate === 8000)
      tr.setCodecPreferences(codecs)
      const offer = await peer.createOffer()
      return offer.sdp.split("\r\n").filter(l => /^(m=|a=rtpmap:|a=rtcp-mux$)/.test(l))
    } finally { peer.close() }
  })
  assert.deepEqual(media.sort(), ["a=rtcp-mux", "a=rtpmap:0 PCMU/8000", "m=audio 9 UDP/TLS/RTP/SAVPF 0"])
  console.log("Chromium generated an audio-only PCMU offer without starting ICE")
} finally {
  await codec.close()
}
const errors = [], requests = []
const page = await browser.newPage({serviceWorkers: "block", offline: true})
page.setDefaultTimeout(2500)
page.on("pageerror", e => errors.push(e.message))
let grant
await page.route("**/*", route => {
  const request = route.request()
  if (request.url() === origin + "/") return route.fulfill({contentType: "text/html",
    body: '<!DOCTYPE html><html lang="en"><title>Phone</title><body style="color-scheme:light dark;background:Canvas"><main><h1>Desk</h1><entaxis-phone app="desk" lease="/phone/lease"></entaxis-phone></main><script type="module" src="/phone.mjs"></script></body></html>'})
  if (request.url() === origin + "/phone.mjs") return route.fulfill({contentType: "text/javascript", body: script})
  if (request.url() === origin + "/phone/lease") {
    requests.push({method: request.method(), body: request.postData()})
    return route.fulfill({contentType: "application/json", body: JSON.stringify(grant)})
  }
  errors.push(request.url())
  return route.abort()
})
await page.addInitScript(sdp => {
  const trace = window.trace = {wires: [], sockets: [], events: [], microphones: 0, closed: 0, stopped: 0, played: 0}
  const phone = () => document.querySelector("entaxis-phone")
  class Socket {
    static OPEN = 1
    constructor(url, protocol) {
      trace.sockets.push([url, protocol])
      this.protocol = trace.noProtocol ? "" : protocol
      this.readyState = 1
      window.flow = this
      queueMicrotask(() => this.onopen())
    }
    send(text) { trace.wires.push(text) }
    close() { this.readyState = 3 }
  }
  class Peer extends EventTarget {
    constructor(config) {
      super()
      trace.profile = [config.iceTransportPolicy, config.rtcpMuxPolicy, config.iceServers[0].urls[0]]
      this.iceGatheringState = "complete"
    }
    close() { if (!this.closed) trace.closed++; this.closed = true }
    addTrack(track) {
      this.sender = {track}
      return this.sender
    }
    getTransceivers() {
      return [{sender: this.sender, setCodecPreferences: codecs => trace.codecs = codecs}]
    }
    createOffer() { return {type: "offer", sdp} }
    createAnswer() { return {type: "answer", sdp} }
    setLocalDescription(description) { this.localDescription = description }
    setRemoteDescription(description) {
      trace.remote = description.type
      this.ontrack({track: {kind: "audio"}})
    }
  }
  Object.assign(window, {WebSocket: Socket, RTCPeerConnection: Peer,
    RTCRtpSender: {getCapabilities: () => ({codecs: [{mimeType:"audio/PCMU",clockRate:8000},{mimeType:"audio/opus",clockRate:48000}]})},
    MediaStream: class {}})
  Object.defineProperty(HTMLMediaElement.prototype, "srcObject", {writable: true})
  HTMLMediaElement.prototype.play = async () => {
    if (trace.autoplay) throw Error()
    trace.played++
  }
  Object.defineProperty(navigator, "mediaDevices", {value: {
    async getUserMedia(constraints) {
      trace.microphones++
      if (trace.deny || constraints.video || !constraints.audio) throw Error()
      if (trace.pending) await new Promise(resolve => { window.release = resolve })
      const track = window.track = {kind: "audio", enabled: true, stop() {
        if (!this.stopped) trace.stopped++
        this.stopped = true
      }}
      return {getTracks: () => [track], getAudioTracks: () => [track]}
    }
  }})
  const request = window.fetch
  window.fetch = (url, opts) => {
    trace.fetch = [opts.credentials, opts.cache, opts.redirect]
    return request(url, opts)
  }
  const timer = window.setTimeout
  window.setTimeout = (effect, ms, ...args) => {
    if (ms > 85000 && ms <= 90000) window.renew = effect
    if (ms > 115000 && ms <= 120000) window.expire = effect
    return timer(effect, ms, ...args)
  }
  addEventListener("DOMContentLoaded", () => phone().addEventListener("phone-state", e => trace.events.push(e.detail)))
}, sdp)
const click = name => page.getByRole("button", {name, exact: true}).click()
const status = text => page.getByRole("status").filter({hasText: text}).waitFor()
const trace = () => page.evaluate(() => window.trace)
const wires = async () => (await trace()).wires
const incoming = text => page.evaluate(data => window.flow.onmessage({data}), text)
// Optional interoperability check against a checkout with the reusable direct-dialog roles.
// Authentication and token stripping precede any handoff to a system that retains its inputs.
async function edge(values, selection) {
  const root = process.env.PHONE_CATALOG
  const input = JSON.stringify(values)
  assert.doesNotMatch(input, /Bearer |scoped\.register|temporary-secret/i)
  await writeFile("build/phone-test.json", input)
  const result = execFileSync(process.env.PHONE_COMPILER, ["--no-stdlib",
    "-w", join(root, "pillars"), "-w", join(root, "std"), "-w", join(root, "domains"),
    "--closure", "sip-edge", "query", "input | select " + selection, "--in", "build/phone-test.json",
    "--json", "--exit-status"], {encoding:"utf8", timeout: 10000})
  const [answer] = JSON.parse(result)
  return answer
}
async function open(changes = {}) {
  grant = {...lease, ...changes}
  await page.goto(origin)
  await status("Offline")
}
function field(packet, key) {
  return new RegExp("^" + key + ": (.*)$", "mi").exec(packet)[1]
}
function response(original, status, extra = [], body = "") {
  return ["SIP/2.0 " + status, "Via: " + field(original, "Via"),
    "To: " + field(original, "To") + ";tag=remote", "From: " + field(original, "From"),
    "Call-ID: " + field(original, "Call-ID"), "CSeq: " + field(original, "CSeq"), ...extra,
    "Content-Length: " + Buffer.byteLength(body), "", body].join("\r\n")
}
const answer = invite => response(invite, "200 OK", [
  "Contact: <sip:gateway@example.test>", "Content-Type: application/sdp"], sdp)
const accepted = register => response(register, "200 OK", ["Contact: " + field(register, "Contact") + ";expires=120"])
async function register() {
  const register = await page.evaluate(() => trace.wires.at(-1))
  assert.match(register, /^REGISTER sip:example\.test SIP\/2\.0\r\nVia: SIP\/2\.0\/WSS \w+\.invalid;branch=z9hG4bK\w+/)
  assert.equal(field(register, "Authorization"), "Bearer " + grant.token)
  assert.equal(field(register, "Expires"), "120")
  await incoming(accepted(register))
  await status("Ready")
  return register
}
async function ready() {
  await open()
  await click("Connect")
  await page.waitForFunction(() => window.trace.wires.length === 1)
  await register()
}
function inbound(method, number, tag = "", body = "", name = "bob@example.test") {
  return [method + " sip:alice@example.test SIP/2.0",
    "Via: SIP/2.0/WSS gateway.example.test;branch=z9hG4bK" + number,
    "From: <sip:" + name + ">;tag=bob", "To: <sip:alice@example.test>" + tag,
    "Call-ID: inbound", "CSeq: " + number + " " + method,
    "Contact: <sip:gateway@example.test>", "Content-Type: application/sdp",
    "Content-Length: " + Buffer.byteLength(body), "", body].join("\r\n")
}
const invite = inbound("INVITE", 42, "", sdp)
function latestTag(text) { return ";tag=" + field(text, "To").split(";tag=")[1] }
async function safe() {
  const output = await page.evaluate(() => [document.body.innerText, document.querySelector("entaxis-phone").shadowRoot.innerHTML,
    trace.events, {...localStorage}, {...sessionStorage}])
  assert.doesNotMatch(JSON.stringify(output), /scoped\.register|temporary-secret|Bearer |a=fingerprint|turns:/)
}
try {
  await ready()
  const t = await trace()
  assert.deepEqual(t.sockets, [["wss://desk.example.test/sip","sip"]])
  assert.deepEqual(t.fetch, ["same-origin","no-store","error"])
  assert.equal(t.microphones, 0)
  await page.addScriptTag({path: require.resolve("axe-core/axe.min.js")})
  const violations = await page.evaluate(async () => (await axe.run()).violations.map(v => v.id))
  assert.deepEqual(violations, [])
  assert.deepEqual(requests[0], {method: "POST", body: "{}"})
  for (const width of [375,1280]) {
    for (const colorScheme of ["light", "dark"]) {
      await page.setViewportSize({width,height:520})
      await page.emulateMedia({colorScheme})
      await page.locator("select").focus()
      await page.keyboard.press("Tab")
      assert.equal(await page.evaluate(() => document.querySelector("entaxis-phone").shadowRoot.activeElement.textContent), "Call")
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
      await page.locator("entaxis-phone").screenshot({path: "build/phone-" + colorScheme + "-" + width + ".png"})
    }
  }
  await page.locator("select").selectOption("friend")
  await click("Call")
  await status("Calling")
  const out = (await wires()).at(-1)
  assert.match(out, /^INVITE sip:bob@example.test SIP\/2.0/)
  assert.equal(field(out,"Content-Length"), String(Buffer.byteLength(sdp)))
  assert.deepEqual((await trace()).profile, ["relay","require","turns:turn.example.test:443?transport=tcp"])
  assert.deepEqual((await trace()).codecs,[{mimeType:"audio/PCMU",clockRate:8000}])
  await incoming(response(out, "180 Ringing"))
  await status("Ringing")
  await incoming(answer(out))
  await status("Connected")
  assert.ok((await trace()).events.some(e => e.phase === "connected" && e.playback))
  const ack = (await wires()).at(-1)
  assert.match(ack, /^ACK sip:gateway@example.test /)
  assert.equal(field(ack,"To"), field(out,"To") + ";tag=remote")
  await incoming(answer(out))
  assert.equal((await wires()).at(-1), ack)
  await click("Mute")
  assert.equal(await page.evaluate(() => track.enabled), false)
  await click("Mute")
  assert.equal(await page.evaluate(() => track.enabled), true)
  await safe()
  await click("Hang up")
  await status("Ready")
  const sent = await wires()
  assert.equal(field(sent.at(-1),"CSeq"),"2 BYE")
  assert.equal((await trace()).stopped, 1)
  assert.equal((await trace()).played, 1)
  assert.ok(sent.slice(1).every(w => !w.includes(lease.token)))
  await click("Disconnect")
  assert.equal(field((await wires()).at(-1), "Expires"), "0")
  console.log("Registration, directory, outbound, duplicate final, playback, mute, BYE and deregistration passed")

  await ready()
  await incoming(invite)
  await status("Incoming call")
  assert.equal((await trace()).microphones, 0)
  assert.match((await wires()).at(-1), /^SIP\/2.0 180 /)
  await click("Decline")
  assert.match((await wires()).at(-1), /^SIP\/2.0 603 /)
  await incoming(inbound("INVITE", 42, "", sdp, "outside@other.test"))
  assert.match((await wires()).at(-1), /^SIP\/2.0 488 /)
  await incoming(invite.replace("a=sendrecv", "a=inactive"))
  assert.match((await wires()).at(-1), /^SIP\/2.0 488 /)
  await incoming(invite)
  await page.evaluate(() => { trace.autoplay = true })
  await click("Answer")
  await status("Answering")
  const final = (await wires()).at(-1)
  assert.match(final, /^SIP\/2\.0 200 /)
  await incoming(invite)
  assert.equal((await wires()).at(-1), final)
  const tag = latestTag(final)
  await incoming(inbound("ACK", 42, tag))
  await status("Connected")
  await page.evaluate(() => { trace.autoplay = false })
  await click("Play audio")
  await incoming(inbound("BYE",43,";tag=wrong"))
  assert.match((await wires()).at(-1), /^SIP\/2.0 481 /)
  await status("Connected")
  await incoming(inbound("BYE",43,tag))
  await status("Ready")
  assert.equal((await trace()).closed,1)
  assert.equal((await trace()).stopped,1)
  assert.equal((await trace()).played,1)
  console.log("Incoming offer, rejection, scope, profile, answer, autoplay retry and in-dialog checks passed")

  await ready()
  await click("Call")
  await status("Calling")
  const setup = (await wires()).at(-1)
  await click("Hang up")
  assert.equal((await wires()).length,2)
  await incoming(response(setup, "100 Trying"))
  const cancel = (await wires()).at(-1)
  assert.match(cancel, /^CANCEL /)
  assert.equal(field(cancel, "Via"),field(setup, "Via"))
  await incoming(answer(setup))
  assert.deepEqual((await wires()).slice(-2).map(w => w.split(" ")[0]), ["ACK","BYE"])
  await status("Ready")
  await click("Call")
  const retry = (await wires()).at(-1)
  await incoming(response(retry, "486 Busy Here"))
  await status("Call declined")
  const failureAck = (await wires()).at(-1)
  assert.match(failureAck, /^ACK /)
  assert.equal(field(failureAck, "Via"), field(retry, "Via"))
  await page.evaluate(() => { trace.pending = true })
  await incoming(invite)
  await click("Answer")
  await incoming(inbound("CANCEL",42))
  assert.match((await wires()).at(-1), /^SIP\/2.0 487 /)
  await page.evaluate(() => release())
  assert.equal((await trace()).stopped, 3)
  await status("Ready")
  console.log("Both cancellation races, non-2xx transaction ACK and late microphone cleanup passed")

  await ready()
  await page.evaluate(() => { trace.deny = true })
  await click("Call")
  await status("Microphone unavailable")
  assert.equal((await wires()).length, 1)
  await incoming(invite)
  await click("Answer")
  await status("Microphone unavailable")
  assert.match((await wires()).at(-1), /^SIP\/2.0 603 /)
  grant = {...lease, token: "scoped.register-only-new"}
  await page.evaluate(() => renew())
  await page.waitForFunction(() => window.trace.wires.length === 4)
  const refreshed = await register()
  assert.equal(field(refreshed, "CSeq"), "2 REGISTER")
  assert.equal(field(refreshed, "Call-ID"), field((await wires())[0], "Call-ID"))
  await page.evaluate(() => { trace.deny = false })
  await click("Call")
  await status("Calling")
  await page.evaluate(() => expire())
  await status("Phone access unavailable")
  assert.equal((await trace()).stopped, 1)
  await safe()

  await ready()
  grant = {...lease, aor: "sip:other@example.test"}
  await page.evaluate(() => renew())
  await status("Phone access unavailable")
  await ready()
  await page.evaluate(() => window.dispatchEvent(new Event("entaxis-phone-logout")))
  await status("Offline")
  await ready()
  await page.evaluate(() => new BroadcastChannel("entaxis-ui:logout:desk").postMessage("logout"))
  await status("Offline")
  await ready()
  await click("Call")
  await status("Calling")
  await page.evaluate(() => document.querySelector("entaxis-phone").remove())
  assert.equal((await trace()).stopped, 1)
  assert.equal(await page.evaluate(() => flow.readyState), 3)
  console.log("Permission denial, refresh, session switch, expiry, logout and element removal passed")

  for (const changes of [{socket: "//other.test/sip"}, {token: "x\r\nextra: x"}, {iceServers: []},
      {destinations:[{id:"bad", label:"bad", uri:"sip:other@other.test"}]}]) {
    await open(changes)
    await click("Connect")
    await status("Phone access unavailable")
    assert.equal((await trace()).sockets.length, 0)
  }
  await open()
  await page.evaluate(() => { trace.noProtocol = true })
  await click("Connect")
  await status("Registration failed")
  assert.equal((await wires()).length,0)
  await ready()
  await incoming(invite + invite)
  await status("Connection lost")
  assert.equal((await trace()).microphones, 0)
  await ready()
  await click("Call")
  await status("Calling")
  const pending = (await wires()).at(-1)
  await incoming(answer(pending).replace("sip:gateway@example.test","sip:gateway@other.test"))
  await status("Connection lost")
  assert.equal((await trace()).stopped, 1)
  if (process.env.PHONE_CATALOG) {
    await open()
    await click("Connect")
    await page.waitForFunction(() => window.trace.wires.length === 1)
    const request = (await wires())[0].replace(/^Authorization: Bearer [^\r]+\r\n/m, "")
    const binding = await edge({request}, 'edge_registered(it.request,"gateway",120)')
    await incoming(binding)
    await status("Ready")
    await click("Call")
    await status("Calling")
    const call = (await wires()).at(-1)
    const result = await edge({call, sdp}, '{method:edge_request(it.call).method,reply:edge_reply(it.call,"200 OK","remote","Contact: <sip:gateway@example.test>\\r\\n",it.sdp)}')
    assert.equal(result.method, "INVITE")
    await incoming(result.reply)
    await status("Connected")
    await click("Hang up")
    const [ack, bye] = (await wires()).slice(-2)
    const switched = await edge({ack, bye, sdp, target: field(request, "Contact").slice(1,-1)},
      '{a:edge_request(it.ack).method,b:edge_request(it.bye).method,inbound:edge_invite("incoming","z9hG4bKg","new","sip:bob@example.test","sip:alice@example.test",it.target,"sip:gateway@example.test","server.example.test",it.sdp)}')
    assert.deepEqual([switched.a, switched.b], ["ACK", "BYE"])
    await incoming(switched.inbound)
    await status("Incoming call")
    await click("Answer")
    await status("Answering")
    const [ring, connected] = (await wires()).slice(-2)
    assert.deepEqual(await edge({ring, connected},
      '[edge_response(it.ring).code,edge_response(it.connected).code]'), [180,200])
    console.log("Generated browser requests and responses agreed with the SIP edge catalog")
  }
  assert.deepEqual(errors, [])
  assert.ok(requests.every(r => r.method === "POST" && r.body === "{}"))
  console.log("Invalid grants, missing SIP negotiation, malformed framing and credential isolation passed")
} finally {
  await browser.close()
}

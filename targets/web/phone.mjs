// task phone prepends the checked PhoneView. Only the element's text and action IDs are public.
// Restricted to one authoritative registrar and one dialog per browser flow. No proxy routes,
// forking, trickle ICE, arbitrary numbers, unauthenticated media or transport fallback.
const random = () => crypto.randomUUID().replaceAll("-", "")
const branch = () => "z9hG4bK" + random()
const size = text => new TextEncoder().encode(text).length
const valid = (value, pattern) => typeof value === "string" && !/[\r\n]/.test(value) && pattern.test(value)
function requireValue(value) {
  if (!value) throw new Error("Unsupported phone profile")
  return value
}
function path(value) {
  requireValue(valid(value, /^\/[a-zA-Z0-9_-]+(?:\/[a-zA-Z0-9_-]+)*$/))
  return value
}
function address(uri) {
  requireValue(valid(uri, /^sip:[a-zA-Z0-9_.-]{1,128}@[a-zA-Z0-9.-]{1,253}$/))
  return uri.split("@")[1]
}
function lease(value) {
  const {socket, aor, token, expires, destinations, iceServers} = value
  const domain = address(aor)
  path(socket)
  requireValue(valid(token, /^[a-zA-Z0-9_.~+\/-]{1,8192}=*$/))
  requireValue(Number.isInteger(expires) && expires >= 30 && expires <= 3600)
  const ids = new Set()
  requireValue(Array.isArray(destinations) && destinations.length <= 512)
  const directory = destinations.map(({id, label, uri}) => {
    requireValue(valid(id, /^[\w.-]{1,128}$/) && !ids.has(id))
    requireValue(valid(label, /^[^\x00-\x1f]{1,128}$/) && address(uri) === domain)
    ids.add(id)
    return {id, label, uri}
  })
  requireValue(Array.isArray(iceServers) && iceServers.length > 0 && iceServers.length <= 4)
  const servers = iceServers.map(({urls, username, credential}) => {
    requireValue(Array.isArray(urls) && urls.length && urls.length <= 4)
    requireValue(urls.every(u => valid(u, /^turns?:[a-zA-Z0-9.-]+:\d{1,5}(?:\?transport=(?:udp|tcp))?$/)))
    requireValue(valid(username, /^[!-~]{1,256}$/) && valid(credential, /^[!-~]{1,512}$/))
    return {urls, username, credential}
  })
  return {aor, domain, socket, token, expires, directory, servers, deadline: Date.now() + expires * 1000}
}

// RFC 7118 §4 and RFC 3261 §§8–10, 12–15. The single-hop gateway uses long field names.
// Disallow ambiguous dialog identifiers and mixed content before using any value in a reply.
function readMessage(text) {
  requireValue(typeof text === "string" && text.length <= 65536 && !text.includes("\0"))
  const split = text.indexOf("\r\n\r\n")
  requireValue(split > 0)
  const [start, ...fields] = text.slice(0, split).split("\r\n")
  const body = text.slice(split + 4)
  const h = Object.create(null)
  for (const field of fields) {
    const m = requireValue(/^([\w-]+):[ \t]*([^\r\n]*)$/.exec(field))
    const key = m[1].toLowerCase()
    requireValue(!Object.hasOwn(h, key) && !["record-route", "route"].includes(key))
    h[key] = m[2].trim()
  }
  if (h["content-length"] !== undefined) requireValue(String(size(body)) === h["content-length"])
  if (body) requireValue(h["content-type"]?.toLowerCase() === "application/sdp")
  const status = /^SIP\/2\.0 ([1-6]\d\d) [^\r\n]*$/.exec(start)
  const request = status ? null : requireValue(/^([A-Z]+) (sip:\S+) SIP\/2\.0$/.exec(start))
  const [, seq, method] = requireValue(/^(\d{1,10}) ([A-Z]+)$/.exec(h.cseq))
  requireValue(Number(seq) < 2147483648 && (!request || request[1] === method))
  const via = requireValue(/^SIP\/2\.0\/WSS [a-zA-Z0-9.:-]+(?:;[\w.-]+(?:=[\w.:-]+)?)*$/.exec(h.via))
  const [, transaction] = requireValue(/;branch=(z9hG4bK[\w.-]+)(?:;|$)/.exec(via[0]))
  requireValue(via[0].split(";branch=").length === 2)
  const party = field => {
    const [, uri, tag] = requireValue(/^(?:"[^"<>]*"\s*)?<([^>]+)>(?:;tag=([\w.-]+))?$/.exec(field))
    return {uri, tag}
  }
  const id = requireValue(h["call-id"])
  requireValue(valid(id, /^[\w.+@~-]{1,256}$/))
  return {h, body, id, transaction, status: status ? Number(status[1]) : 0, target: request?.[2],
    seq: Number(seq), method, from: party(h.from), to: party(h.to)}
}
function contactUri(message, domain) {
  const [, uri] = requireValue(/^<([^>;]+(?:;transport=ws)?)>$/.exec(message.h.contact))
  requireValue(address(uri.split(";")[0]) === domain)
  return uri
}
function packet(lines, body = "") {
  if (body) lines.push("Content-Type: application/sdp")
  return [...lines, "Content-Length: " + size(body), "", body].join("\r\n")
}
function request(session, call, method, seq, tx, uri, to, body = "", extra = []) {
  const fields = [method + " " + uri + " SIP/2.0",
    "Via: SIP/2.0/WSS " + session.host + ";branch=" + tx, "Max-Forwards: 70",
    "From: <" + session.config.aor + ">;tag=" + call.localTag,
    "To: " + to, "Call-ID: " + call.id, "CSeq: " + seq + " " + method]
  if (["REGISTER", "INVITE"].includes(method)) fields.push("Contact: <" + session.contact + ">")
  return packet(fields.concat(extra), body)
}
function reply(message, status, tag, body = "", contact) {
  const {via, from, to, cseq} = message.h
  const fields = ["SIP/2.0 " + status, "Via: " + via, "From: " + from,
    "To: " + to + (message.to.tag ? "" : ";tag=" + tag),
    "Call-ID: " + message.id, "CSeq: " + cseq]
  if (contact) fields.push("Contact: <" + contact + ">")
  return packet(fields, body)
}

// One sendrecv DTLS-SRTP audio stream. The browser validates the fingerprint and authenticates
// connectivity. A new TURN lease belongs only to a new peer connection.
function audioSdp(sdp) {
  requireValue(typeof sdp === "string" && sdp.startsWith("v=0\r\n"))
  const lines = sdp.split("\r\n")
  const media = lines.filter(l => l.startsWith("m="))
  requireValue(media.length === 1 && /^m=audio [1-9]\d* UDP\/TLS\/RTP\/SAVPF 0$/.test(media[0]))
  for (const field of ["a=ice-ufrag:", "a=ice-pwd:", "a=fingerprint:sha-256 ", "a=setup:", "a=candidate:"])
    requireValue(lines.some(l => l.startsWith(field)))
  requireValue(lines.includes("a=rtcp-mux") && lines.includes("a=sendrecv"))
  requireValue(lines.every(l => !/^a=(?:inactive|sendonly|recvonly|crypto:)/.test(l)))
  return sdp
}
async function gather(peer, signal) {
  if (peer.iceGatheringState !== "complete") {
    await new Promise((resolve, reject) => {
      const finish = ok => {
        signal.removeEventListener("abort", stop)
        peer.removeEventListener("icegatheringstatechange", check)
        clearTimeout(timeout)
        if (ok) resolve()
        else reject(new Error("ICE incomplete"))
      }
      const stop = () => finish(false)
      const check = () => { if (peer.iceGatheringState === "complete") finish(true) }
      const timeout = setTimeout(stop, 10000)
      signal.addEventListener("abort", stop, {once: true})
      peer.addEventListener("icegatheringstatechange", check)
      if (signal.aborted) stop()
      else check()
    })
  }
  const sdp = audioSdp(peer.localDescription.sdp)
  requireValue(sdp.split("\r\n").filter(l => l.startsWith("a=candidate:")).every(l => l.includes(" typ relay")))
  return sdp
}

function mount(host, root) {
  const element = (tag, text) => {
    const e = document.createElement(tag)
    if (text) e.textContent = text
    return e
  }
  const panel = element("section")
  panel.setAttribute("aria-label", view.title)
  const title = element("strong", view.title)
  const status = element("div")
  status.setAttribute("role", "status")
  const label = element("label", view.directory)
  const choices = element("select")
  label.append(choices)
  const actions = element("div")
  actions.className = "actions"
  const audio = element("audio")
  const controls = new Map()
  for (const item of view.controls) {
    const button = element("button", item.label)
    button.type = "button"
    button.dataset.action = item.id
    button.onclick = () => {
      if (!button.hidden && !button.disabled) act(item.id)
    }
    actions.append(button)
    controls.set(item.id, button)
  }
  controls.get("mute").setAttribute("aria-pressed", "false")
  panel.append(title, status, label, actions, audio)
  const css = element("style", [
    ":host{display:block;color-scheme:light dark;font:1rem/1.5 system-ui,sans-serif;",
    "--paper:#fff;--ink:#172a38;--accent:#075e67;--contrast:#fff;--border:#87949b;",
    "--step:.25rem;--gap:calc(3 * var(--step));--radius:calc(2 * var(--step));--hit:2.75rem}",
    "@media(prefers-color-scheme:dark){:host{--paper:#13232f;--ink:#ebf3f5;--accent:#83e0d2;--contrast:#0d2525;--border:#758993}}",
    "section{display:grid;grid-template-columns:minmax(0,1fr);gap:var(--gap);max-width:28rem;",
    "padding:calc(4 * var(--step));border:1px solid var(--border);border-radius:var(--radius);",
    "background:var(--paper);color:var(--ink);overflow-wrap:anywhere}",
    "strong{font-size:1.25rem;line-height:1.2}.actions{display:flex;flex-wrap:wrap;gap:var(--gap)}",
    "button,select{font:inherit;font-weight:600;max-width:100%;min-height:var(--hit);",
    "color:inherit;background:var(--paper);border:1px solid var(--border);border-radius:var(--radius);padding:var(--step) var(--gap)}",
    "select{display:block;margin-top:var(--step);width:100%}button{cursor:pointer}",
    "[data-action=connect],[data-action=answer],[data-action=dial],[aria-pressed=true]{",
    "background:var(--accent);border-color:var(--accent);color:var(--contrast)}",
    ":focus-visible{outline:2px solid var(--accent);outline-offset:var(--step)}"
  ].join(""))
  root.replaceChildren(css, panel)
  let session, call, phase, issue, channel
  const life = new AbortController()

  function render(next, reason = "") {
    phase = next
    issue = reason
    const name = call?.label ? " · " + call.label : ""
    status.textContent = view.states[phase] + name + (reason ? " · " + view.problems[reason] : "")
    label.hidden = phase !== "ready"
    const active = root.activeElement
    let move = false
    for (const item of view.controls) {
      const button = controls.get(item.id)
      button.hidden = !item.phases.includes(phase) || (item.id === "resume" && !call?.blocked)
      button.disabled = item.id === "dial" && !choices.value
      if (active === button && button.hidden) move = true
    }
    controls.get("mute").setAttribute("aria-pressed", String(Boolean(call?.muted)))
    if (move) (label.hidden ? actions.querySelector("button:not([hidden]):enabled") : choices)?.focus()
    host.dispatchEvent(new CustomEvent("phone-state", {detail: {
      phase, issue, muted: Boolean(call?.muted), playback: Boolean(call?.playing)
    }}))
  }
  function send(text) {
    const socket = session?.ws
    if (socket?.readyState === WebSocket.OPEN && socket.protocol === "sip") {
      try { socket.send(text) } catch { socket.close() }
    }
  }
  function reset(reason = "") {
    const previous = call
    call = null
    if (previous) {
      previous.abort.abort()
      clearTimeout(previous.timer)
      stopMedia(previous)
    }
    if (session?.registered) render("ready", reason)
  }
  function register(s, expires) {
    const reg = s.registration
    const config = expires ? s.pending || s.config : s.config
    reg.tx = branch()
    send(request(s, reg, "REGISTER", ++reg.seq, reg.tx, "sip:" + s.config.domain,
      "<" + s.config.aor + ">", "", ["Expires: " + expires, "Authorization: Bearer " + config.token]))
  }
  function close(reason = "") {
    const s = session
    if (s) {
      if (s.registered) {
        if (call) terminate()
        register(s, 0)
      }
      session = null
      s.abort.abort()
      for (const name of ["deadline", "refresh", "timeout"]) clearTimeout(s[name])
      s.ws?.close()
    }
    reset()
    choices.replaceChildren()
    render("offline", reason)
  }
  function arm(s, key, ms, run) {
    clearTimeout(s[key])
    s[key] = setTimeout(() => { if (s === session) run() }, ms)
  }
  async function connect(s) {
    try {
      arm(s, "timeout", 15000, () => close("registration"))
      const response = await fetch(new URL(path(host.getAttribute("lease")), location.origin), {
        method: "POST", mode: "same-origin", credentials: "same-origin", cache: "no-store",
        redirect: "error", referrerPolicy: "no-referrer", signal: s.abort.signal,
        headers: {"Content-Type": "application/json"}, body: "{}"
      })
      requireValue(response.ok && response.headers.get("content-type")?.split(";")[0] === "application/json")
      const config = lease(await response.json())
      if (s !== session) return
      if (s.ws) {
        requireValue(config.aor === s.config.aor && config.socket === s.config.socket)
        s.pending = config
        register(s, config.expires)
        return
      }
      s.config = config
      const ws = new WebSocket("wss://" + location.host + config.socket, "sip")
      s.ws = ws
      ws.onopen = () => {
        if (s !== session) return
        if (ws.protocol !== "sip") return close("registration")
        register(s, s.config.expires)
      }
      ws.onmessage = ({data}) => {
        if (s !== session) return
        try {
          const message = readMessage(data)
          if (message.status) receiveResponse(s, message)
          else receiveRequest(s, message)
        } catch { close("connection") }
      }
      ws.onerror = ws.onclose = () => { if (s === session) close("connection") }
    } catch { if (s === session) close("access") }
  }
  function registered(s, message) {
    const reg = s.registration
    if (message.id !== reg.id || message.seq !== reg.seq || message.transaction !== reg.tx ||
        message.from.tag !== reg.localTag || message.from.uri !== s.config.aor ||
        message.to.uri !== s.config.aor || message.status < 200) return
    if (message.status !== 200 || !message.to.tag) return close("registration")
    const contact = message.h.contact
    const [bound, seconds] = requireValue(/^<([^>]+)>(?:;expires=(\d+))?$/i.exec(contact)).slice(1)
    const ttl = Number(seconds || message.h.expires)
    if (bound !== s.contact || !Number.isInteger(ttl) || ttl < 1) return close("registration")
    if (s.pending) {
      s.config = s.pending
      s.pending = null
    }
    const left = Math.min(ttl * 1000, s.config.deadline - Date.now())
    if (left <= 0) return close("registration")
    s.config.deadline = Date.now() + left
    clearTimeout(s.timeout)
    // Consume this transaction. A repeated response must not extend a shorter binding.
    reg.tx = null
    s.registered = true
    arm(s, "deadline", left, () => close("access"))
    arm(s, "refresh", Math.max(1000, Math.floor(left * .75)), () => connect(s))
    const old = choices.value
    choices.replaceChildren(...s.config.directory.map(item => new Option(item.label, item.id)))
    if (!choices.length) choices.add(new Option(view.empty, ""))
    if (s.config.directory.some(item => item.id === old)) choices.value = old
    if (!call) render("ready")
  }

  function timer(c, millis, fn) {
    clearTimeout(c.timer)
    c.timer = setTimeout(() => { if (call === c) fn() }, millis)
  }
  async function play(c) {
    try {
      await audio.play()
      if (c === call && !c.ending) { c.blocked = false; c.playing = true }
    } catch { if (c === call) { c.blocked = true; c.playing = false } }
    if (c === call && phase === "connected") render(phase, c.blocked ? "playback" : "")
  }
  async function negotiate(c) {
    let failure = "microphone"
    const incoming = c.invite
    timer(c, 30000, () => terminate("media"))
    try {
      const stream = await navigator.mediaDevices.getUserMedia({audio: true, video: false})
      if (c !== call) return stream.getTracks().forEach(track => track.stop())
      c.stream = stream
      failure = "media"
      const peer = new RTCPeerConnection({iceServers: session.config.servers,
        iceTransportPolicy: "relay", rtcpMuxPolicy: "require", bundlePolicy: "max-bundle"})
      c.peer = peer
      peer.ontrack = ({track}) => {
        if (call !== c || c.ending || track.kind !== "audio") return
        audio.srcObject = new MediaStream([track])
        play(c)
      }
      peer.onconnectionstatechange = () => {
        if (call !== c) return
        if (peer.connectionState === "failed") terminate("media")
        else if (peer.connectionState === "disconnected") {
          clearTimeout(c.watchdog)
          c.watchdog = setTimeout(() => { if (call === c) terminate("media") }, 10000)
        } else if (peer.connectionState === "connected") clearTimeout(c.watchdog)
      }
      const [track] = stream.getAudioTracks()
      track.onended = () => { if (call === c) terminate("microphone") }
      const codecs = RTCRtpSender.getCapabilities("audio").codecs
        .filter(c => c.mimeType.toLowerCase() === "audio/pcmu" && c.clockRate === 8000)
      requireValue(codecs.length)
      if (incoming) await peer.setRemoteDescription({type: "offer", sdp: c.invite.body})
      if (call !== c) return
      const sender = peer.addTrack(track, stream)
      const transceiver = peer.getTransceivers().find(t => t.sender === sender)
      transceiver.direction = "sendrecv"
      transceiver.setCodecPreferences(codecs)
      const description = await (incoming ? peer.createAnswer() : peer.createOffer())
      if (call !== c) return
      await peer.setLocalDescription(description)
      const body = await gather(peer, c.abort.signal)
      if (call !== c) return
      if (incoming) {
        c.accepted = true
        c.lastReply = reply(c.invite, "200 OK", c.localTag, body, session.contact)
        send(c.lastReply)
        render("answering")
        awaitAck(c)
      } else {
        c.tx = branch()
        send(request(session, c, "INVITE", c.seq, c.tx, c.target, c.to, body))
        render("dialling")
        timer(c, 32000, () => terminate("refused"))
      }
    } catch { if (call === c) terminate(failure) }
  }
  function stopMedia(c) {
    clearTimeout(c.watchdog)
    c.playing = false
    c.stream?.getTracks().forEach(track => track.stop())
    c.peer?.close()
    audio.pause()
    audio.srcObject = null
  }
  // RFC 3261 §13.3.1.4 applies even when the last hop is reliable. Treat the ACK
  // timeout as a lost session and terminate the dialog before releasing its media.
  function awaitAck(c, delay = 500, remaining = 32000) {
    timer(c, Math.min(delay, remaining), () => {
      if (delay >= remaining) {
        bye(c)
        return reset("connection")
      }
      send(c.lastReply)
      awaitAck(c, Math.min(4000, delay * 2), remaining - delay)
    })
  }
  function bye(c) {
    send(request(session, c, "BYE", ++c.seq, branch(), c.remote, c.to))
  }
  function cancel(c) {
    if (!c.cancelSent && c.provisional) {
      c.cancelSent = true
      send(request(session, c, "CANCEL", c.seq, c.tx, c.target, c.to))
    }
  }
  function terminate(reason = "ended") {
    const c = call
    if (!c || c.ending) return
    if (c.established) {
      bye(c)
    } else if (c.invite && !c.accepted) {
      send(reply(c.invite, "603 Decline", c.localTag))
    } else if (c.tx || c.accepted) {
      // Only send CANCEL after a provisional response. If the answer wins, ACK then BYE.
      c.ending = reason
      if (c.tx) cancel(c)
      stopMedia(c)
      render("ending")
      if (!c.accepted) timer(c, 32000, () => close("connection"))
      return
    }
    reset(reason)
  }
  function receiveResponse(s, message) {
    if (message.method === "REGISTER") return registered(s, message)
    const c = call
    if (message.method !== "INVITE" || !c?.tx || message.id !== c.id ||
        message.seq !== c.seq || message.transaction !== c.tx ||
        message.from.tag !== c.localTag || message.from.uri !== s.config.aor ||
        message.to.uri !== c.target) return
    const code = message.status
    if (code < 200) {
      if (c.established) return
      c.provisional = true
      if (c.ending) cancel(c)
      else if (code >= 180) render("ringing")
      return
    }
    const to = message.h.to
    if (code >= 300) {
      send(request(s, c, "ACK", c.seq, c.tx, c.target, to))
      if (!c.established) reset(c.ending || "refused")
      return
    }
    requireValue(message.to.tag)
    if (c.established) {
      if (c.remoteTag === message.to.tag) send(c.ack)
      return
    }
    c.remote = contactUri(message, s.config.domain)
    c.established = true
    c.remoteTag = message.to.tag
    c.to = to
    c.ack = request(s, c, "ACK", c.seq, branch(), c.remote, to)
    send(c.ack)
    if (c.ending) {
      bye(c)
      return reset(c.ending)
    }
    clearTimeout(c.timer)
    Promise.resolve().then(() => c.peer.setRemoteDescription({type: "answer", sdp: audioSdp(message.body)}))
      .then(() => { if (call === c) render("connected", c.blocked ? "playback" : "") })
      .catch(() => { if (call === c) terminate("media") })
  }
  function receiveRequest(s, message) {
    const m = message
    const c = call
    const own = m.target === s.config.aor || m.target === s.contact
    const deny = status => { if (m.method !== "ACK") send(reply(m, status, random())) }
    if (!s.registered || s.config.deadline <= Date.now() ||
        !own || !m.from.tag || m.to.uri !== s.config.aor)
      return deny("481 Call/Transaction Does Not Exist")
    if (m.method === "INVITE") {
      if (c?.invite && m.id === c.id && m.transaction === c.invite.transaction &&
          m.seq === c.invite.seq && m.from.tag === c.remoteTag &&
          m.from.uri === c.invite.from.uri && m.target === c.invite.target &&
          m.body === c.invite.body && !m.to.tag) {
        return send(c.lastReply)
      }
      if (c || m.to.tag) return deny("486 Busy Here")
      let remote
      try {
        requireValue(address(m.from.uri) === s.config.domain)
        remote = contactUri(m, s.config.domain)
        audioSdp(m.body)
      } catch { return deny("488 Not Acceptable Here") }
      const label = s.config.directory.find(item => item.uri === m.from.uri)?.label
      const next = {id: m.id, invite: m, remote, to: m.h.from, localTag: random(), remoteTag: m.from.tag,
        seq: 1, abort: new AbortController(), label}
      call = next
      next.lastReply = reply(m, "180 Ringing", next.localTag)
      send(next.lastReply)
      render("incoming")
      timer(next, 32000, () => terminate("refused"))
      return
    }
    if (!c || m.id !== c.id || m.from.tag !== c.remoteTag ||
        m.from.uri !== (c.invite?.from.uri || c.target)) return deny("481 Call/Transaction Does Not Exist")
    if (m.method === "CANCEL" && c.invite && m.transaction === c.invite.transaction &&
        m.seq === c.invite.seq && m.target === c.invite.target && m.h.to === c.invite.h.to) {
      send(reply(m, "200 OK", c.localTag))
      if (!c.accepted) {
        send(reply(c.invite, "487 Request Terminated", c.localTag))
        reset("ended")
      }
      return
    }
    if (m.to.tag !== c.localTag) return deny("481 Call/Transaction Does Not Exist")
    if (m.method === "ACK" && c.accepted && !c.established && m.seq === c.invite.seq) {
      c.established = true
      clearTimeout(c.timer)
      if (c.ending) {
        bye(c)
        reset(c.ending)
      } else render("connected", c.blocked ? "playback" : "")
    } else if (m.method === "BYE" && (c.established || c.accepted) && m.seq > (c.invite?.seq ?? -1)) {
      send(reply(m, "200 OK", c.localTag))
      reset("ended")
    } else deny("481 Call/Transaction Does Not Exist")
  }

  function act(action) {
    const control = view.controls.find(item => item.id === action)
    if (life.signal.aborted || !control?.phases.includes(phase)) return
    if (action === "connect") {
      if (!isSecureContext || location.protocol !== "https:") return render("offline", "access")
      const host = random() + ".invalid"
      session = {host, abort: new AbortController(), contact: "sip:" + random() + "@" + host + ";transport=ws",
        registration: {id: random(), seq: 0, localTag: random()}}
      render("registering")
      if (session) connect(session)
    } else if (action === "disconnect") close()
    else if (!session?.registered || session.config.deadline <= Date.now()) close("access")
    else if (action === "dial") {
      const target = session.config.directory.find(item => item.id === choices.value)
      if (!target || call) return
      call = {id: random(), seq: 1, localTag: random(), target: target.uri, to: "<" + target.uri + ">",
        label: target.label, abort: new AbortController()}
      render("preparing")
      if (call) negotiate(call)
    } else if (action === "answer") {
      render("preparing")
      if (call) negotiate(call)
    } else if (action === "reject" || action === "hangup") terminate()
    else if (action === "mute") {
      call.muted = !call.muted
      for (const track of call.stream.getAudioTracks()) track.enabled = !call.muted
      render(phase, issue)
    } else if (action === "resume") play(call)
  }
  const leave = () => close()
  window.addEventListener("pagehide", leave, {signal: life.signal})
  window.addEventListener("entaxis-phone-logout", leave, {signal: life.signal})
  if (host.hasAttribute("app") && "BroadcastChannel" in window) {
    channel = new BroadcastChannel("entaxis-ui:logout:" + host.getAttribute("app"))
    channel.onmessage = leave
  }
  render("offline")
  return () => {
    life.abort()
    channel?.close()
    close()
    root.replaceChildren()
  }
}

class EntaxisPhone extends HTMLElement {
  #root = this.attachShadow({mode: "open"})
  #remove
  connectedCallback() {
    this.#remove = mount(this, this.#root)
  }
  disconnectedCallback() {
    this.#remove?.()
    this.#remove = null
  }
}
customElements.define("entaxis-phone", EntaxisPhone)

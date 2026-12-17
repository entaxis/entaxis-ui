// The runtime of the writer ui-web: the parts every page it renders from the entaxis-ui IR needs to
// talk to an Entaxis Spec service. A plain ES module without dependencies, no DOM and no geometry:
// layout stays in Entaxis Spec (org adr-0017), and the browser flows the page.
//
// Transport. The page is served at / behind a proxy and calls relative paths under api/ only
// (apiPath): GET api/C answers a collection's items, each with its values; GET api/C/{id} one
// item; POST api/C/{id}/{event} takes {"facts":{},"args":{..},"out":{}} (requestBody) and answers
// one trace line (readTraceLine). There are no server-sent events: a poller reloads every POLL_MS
// and after every POST (send).
//
// Values (spec docs/contracts.md §1) are tagged: bool{value}, nat{value}, duration{ms},
// text{value}, member{name}, ref{name}, list{items}; a Decimal is the member named by its
// canonical numeral, a Map the list of its [key, value] lists. decodeValue and encodeValue convert
// them by a spec-model/1 TypeRef ({kind: "named", name, args} or {kind: "enum", members}); `sets`
// maps the name of each closed set of the model to its members. Plain JavaScript forms: Text, Path
// and Digest a string; Bool a boolean; Natural a number, or a bigint above 2^53 - 1; Duration its
// milliseconds as a Natural; Decimal its canonical numeral as a string; a member and an instance
// their names; List and Set an array; Map a Map; Option<T> a T, or undefined when absent.
// Arguments (contracts §2) are plain JSON: a text, a natural, a Boolean or an array of them
// (argValue). Naturals reach 2^63 - 1, so parseJson and stringifyJson keep them exact.

export const POLL_MS = 2000

const MAX_NATURAL = 9223372036854775807n
const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER)
const DECIMAL_ONE = 1000000000n
const OUTCOMES = ["moved", "refused", "ambiguous", "unknown", "initial"]

/** A value that does not fit its type, or a message that breaks the transport contract. */
export class ValueError extends Error {
  constructor(message) {
    super(message)
    this.name = "ValueError"
  }
}

/** An answer of the service other than 2xx. */
export class HttpError extends Error {
  constructor(method, path, status, body) {
    super(`${method} ${path}: HTTP ${status}${body ? ": " + body : ""}`)
    this.name = "HttpError"
    this.method = method
    this.path = path
    this.status = status
    this.body = body
  }
}

/** JSON text read with every integer beyond 2^53 - 1 as an exact bigint. */
export function parseJson(text) {
  return JSON.parse(text, (key, value, context) =>
    typeof value === "number" && !Number.isSafeInteger(value) && context && /^[0-9]+$/.test(context.source)
      ? BigInt(context.source)
      : value)
}

/** JSON text of a value that may hold bigints, written as integers. */
export function stringifyJson(value) {
  if (typeof value === "bigint") return value.toString()
  if (Array.isArray(value)) return "[" + value.map(item => item === undefined ? "null" : stringifyJson(item)).join(",") + "]"
  if (value !== null && typeof value === "object") {
    const entries = Object.keys(value).filter(key => value[key] !== undefined)
    return "{" + entries.map(key => JSON.stringify(key) + ":" + stringifyJson(value[key])).join(",") + "}"
  }
  return JSON.stringify(value)
}

function show(value) {
  try {
    return stringifyJson(value) ?? String(value)
  } catch {
    return String(value)
  }
}

/** The canonical text of a tagged value, as a trace line's `set` gives it (contracts §4). */
export function canonical(value) {
  switch (value?.kind) {
    case "bool": return value.value ? "true" : "false"
    case "nat": return String(value.value)
    case "duration": return String(value.ms) + "ms"
    case "text": return '"' + value.value.replace(/["\\\n]/g, c => c === "\n" ? "\\n" : "\\" + c) + '"'
    case "member":
    case "ref": return value.name
    case "list": return "[" + value.items.map(canonical).join(", ") + "]"
  }
  throw new ValueError(`not a value of spec-model/1: ${show(value)}`)
}

/** How a TypeRef's values are held. */
function shape(type, sets) {
  if (type?.kind === "enum") return {kind: "member", members: type.members}
  if (type?.kind !== "named") throw new ValueError(`a value has no type ${show(type)}`)
  const args = type.args ?? []
  const arity = n => {
    if (args.length !== n) throw new ValueError(`${type.name} takes ${n} type argument${n === 1 ? "" : "s"}, not ${args.length}`)
  }
  switch (type.name) {
    case "Text":
    case "Path":
    case "Digest": arity(0); return {kind: "text"}
    case "Bool": arity(0); return {kind: "bool"}
    case "Natural": arity(0); return {kind: "nat"}
    case "Duration": arity(0); return {kind: "duration"}
    case "Decimal": arity(0); return {kind: "decimal"}
    case "List": arity(1); return {kind: "list", item: args[0]}
    case "Set": arity(1); return {kind: "set", item: args[0]}
    case "Map": arity(2); return {kind: "map", key: args[0], value: args[1]}
    case "Option": arity(1); return {kind: "option", item: args[0]}
  }
  if (Object.hasOwn(sets, type.name)) return {kind: "member", members: sets[type.name]}
  return {kind: "ref"}
}

function typeText(type) {
  if (type?.kind === "enum") return type.members.join(" | ")
  if (type?.kind === "named") return type.args?.length ? `${type.name}<${type.args.map(typeText).join(", ")}>` : type.name
  return show(type)
}

function natural(js, what) {
  let n
  if (typeof js === "bigint") n = js
  else if (typeof js === "number" && Number.isSafeInteger(js)) n = BigInt(js)
  else if (typeof js === "string" && /^[0-9]+$/.test(js)) n = BigInt(js)
  else throw new ValueError(`${what}: ${show(js)} is no natural number (a safe integer, a bigint or digits)`)
  if (n < 0n || n > MAX_NATURAL) throw new ValueError(`${what}: ${n} is outside 0 to 9223372036854775807`)
  return n <= MAX_SAFE ? Number(n) : n
}

/** A natural as JSON holds it: a number, or a bigint parseJson read. */
function wireNatural(v, what) {
  if (typeof v !== "number" && typeof v !== "bigint") throw new ValueError(`${what}: ${show(v)} is no JSON integer`)
  return natural(v, what)
}

/** The canonical numeral of a decimal numeral (docs/contracts.md §1): digits, `.`, digits. */
function decimal(text, what) {
  const match = typeof text === "string" ? /^([0-9]+)\.([0-9]+)$/.exec(text) : null
  if (!match) throw new ValueError(`${what}: ${show(text)} is no decimal numeral (digits, a point, digits)`)
  const fraction = match[2].replace(/0+$/, "")
  if (fraction.length > 9) throw new ValueError(`${what}: ${text} has more than 9 digits after the point`)
  const whole = BigInt(match[1])
  if (whole * DECIMAL_ONE + BigInt(fraction.padEnd(9, "0")) > MAX_NATURAL) {
    throw new ValueError(`${what}: ${text} is above 9223372036.854775807`)
  }
  return `${whole}.${fraction || "0"}`
}

function member(name, members, what) {
  if (typeof name !== "string" || !members.includes(name)) {
    throw new ValueError(`${what}: ${show(name)} is none of ${members.join(", ")}`)
  }
  return name
}

function kindOf(value, kind, what) {
  if (value?.kind !== kind) throw new ValueError(`${what}: expected a ${kind} value, got ${show(value)}`)
  return value
}

function distinct(items, what) {
  const seen = new Set()
  for (const item of items) {
    const text = canonical(item)
    if (seen.has(text)) throw new ValueError(`${what}: ${text} occurs twice`)
    seen.add(text)
  }
  return items
}

/** The plain JavaScript form of the tagged value `value` of type `type`. */
export function decodeValue(value, type, sets = {}, what = typeText(type)) {
  const s = shape(type, sets)
  switch (s.kind) {
    case "text": {
      const v = kindOf(value, "text", what).value
      if (typeof v !== "string") throw new ValueError(`${what}: ${show(value)} holds no text`)
      return v
    }
    case "bool": {
      const v = kindOf(value, "bool", what).value
      if (typeof v !== "boolean") throw new ValueError(`${what}: ${show(value)} holds no Boolean`)
      return v
    }
    case "nat": return wireNatural(kindOf(value, "nat", what).value, what)
    case "duration": return wireNatural(kindOf(value, "duration", what).ms, what)
    case "decimal": {
      const name = kindOf(value, "member", what).name
      if (decimal(name, what) !== name) throw new ValueError(`${what}: ${name} is no canonical numeral`)
      return name
    }
    case "member": return member(kindOf(value, "member", what).name, s.members, what)
    case "ref": {
      const name = kindOf(value, "ref", what).name
      if (typeof name !== "string" || name === "") throw new ValueError(`${what}: ${show(value)} names no instance`)
      return name
    }
    case "list":
    case "set": {
      const items = kindOf(value, "list", what).items
      if (!Array.isArray(items)) throw new ValueError(`${what}: ${show(value)} holds no items`)
      if (s.kind === "set") distinct(items, what)
      return items.map((item, i) => decodeValue(item, s.item, sets, `${what} item ${i + 1}`))
    }
    case "map": {
      const entries = kindOf(value, "list", what).items
      if (!Array.isArray(entries)) throw new ValueError(`${what}: ${show(value)} holds no entries`)
      const map = new Map()
      const keys = []
      entries.forEach((entry, i) => {
        const pair = kindOf(entry, "list", `${what} entry ${i + 1}`).items
        if (!Array.isArray(pair) || pair.length !== 2) throw new ValueError(`${what} entry ${i + 1}: ${show(entry)} is no [key, value] list`)
        keys.push(pair[0])
        map.set(decodeValue(pair[0], s.key, sets, `${what} key ${i + 1}`), decodeValue(pair[1], s.value, sets, `${what} value ${i + 1}`))
      })
      distinct(keys, `${what} keys`)
      return map
    }
    case "option": return value === undefined ? undefined : decodeValue(value, s.item, sets, what)
  }
}

/** The tagged value of the plain JavaScript form `js` of type `type`; undefined for an absent option. */
export function encodeValue(js, type, sets = {}, what = typeText(type)) {
  const s = shape(type, sets)
  switch (s.kind) {
    case "text":
      if (typeof js !== "string") throw new ValueError(`${what}: ${show(js)} is no text`)
      return {kind: "text", value: js}
    case "bool":
      if (typeof js !== "boolean") throw new ValueError(`${what}: ${show(js)} is no Boolean`)
      return {kind: "bool", value: js}
    case "nat": return {kind: "nat", value: natural(js, what)}
    case "duration": return {kind: "duration", ms: natural(js, what)}
    case "decimal": return {kind: "member", name: decimal(js, what)}
    case "member": return {kind: "member", name: member(js, s.members, what)}
    case "ref":
      if (typeof js !== "string" || js === "") throw new ValueError(`${what}: ${show(js)} names no instance`)
      return {kind: "ref", name: js}
    case "list":
    case "set": {
      if (!Array.isArray(js)) throw new ValueError(`${what}: ${show(js)} is no array`)
      const items = js.map((item, i) => encodeValue(item, s.item, sets, `${what} item ${i + 1}`))
      if (s.kind === "set") distinct(items, what)
      return {kind: "list", items}
    }
    case "map": {
      const entries = js instanceof Map ? [...js] : js
      if (!Array.isArray(entries)) throw new ValueError(`${what}: ${show(js)} is no Map and no array of entries`)
      const keys = []
      const items = entries.map((entry, i) => {
        if (!Array.isArray(entry) || entry.length !== 2) throw new ValueError(`${what} entry ${i + 1}: ${show(entry)} is no [key, value] pair`)
        const key = encodeValue(entry[0], s.key, sets, `${what} key ${i + 1}`)
        keys.push(key)
        return {kind: "list", items: [key, encodeValue(entry[1], s.value, sets, `${what} value ${i + 1}`)]}
      })
      distinct(keys, `${what} keys`)
      return {kind: "list", items}
    }
    case "option": return js === undefined || js === null ? undefined : encodeValue(js, s.item, sets, what)
  }
}

function scalarArg(value, what) {
  switch (value.kind) {
    case "text":
    case "bool":
    case "nat": return value.value
  }
  throw new ValueError(`${what}: a ${value.kind} value has no argument form (a text, a natural, a Boolean or an array of them)`)
}

/** The argument (contracts §2) of the plain JavaScript form `js` of type `type`. */
export function argValue(js, type, sets = {}, what = typeText(type)) {
  const value = encodeValue(js, type, sets, what)
  if (value === undefined) throw new ValueError(`${what}: an absent option has no argument form`)
  if (value.kind === "list") return value.items.map((item, i) => scalarArg(item, `${what} item ${i + 1}`))
  return scalarArg(value, what)
}

/**
 * The JSON text of the POST of an event: every input of its signature (`inputs`: the model's
 * params, each {name, type}) from `args` (input name to plain JavaScript form), no facts, no
 * results.
 */
export function requestBody(inputs, args, sets = {}) {
  const given = new Set(Object.keys(args))
  const out = {}
  for (const input of inputs) {
    if (!given.delete(input.name)) throw new ValueError(`no value for the input ${input.name}`)
    out[input.name] = argValue(args[input.name], input.type, sets, input.name)
  }
  if (given.size) throw new ValueError(`no input ${[...given].join(", ")} in the signature`)
  return stringifyJson({facts: {}, args: out, out: {}})
}

/** One trace line (contracts §4), its fields checked. */
export function readTraceLine(json) {
  const fail = problem => { throw new ValueError(`not a trace line: ${problem}: ${show(json)}`) }
  if (json === null || typeof json !== "object" || Array.isArray(json)) fail("no object")
  if (!Number.isSafeInteger(json.step) || json.step < 0) fail("step")
  for (const key of ["instance", "event", "from", "to"]) if (typeof json[key] !== "string") fail(key)
  if (!OUTCOMES.includes(json.outcome)) fail("outcome")
  const line = {step: json.step, instance: json.instance, event: json.event, from: json.from, to: json.to, outcome: json.outcome}
  if (json.refusal !== undefined) {
    if (typeof json.refusal !== "string" || json.refusal === "" || json.outcome !== "moved") fail("refusal")
    line.refusal = json.refusal
  }
  if (json.set !== undefined) {
    if (json.set === null || typeof json.set !== "object" || Object.values(json.set).some(v => typeof v !== "string")) fail("set")
    line.set = {...json.set}
  }
  if (json.violations !== undefined) {
    if (!Array.isArray(json.violations) || json.violations.some(v => typeof v !== "string")) fail("violations")
    line.violations = [...json.violations]
  }
  return line
}

/**
 * What a trace line says happened: `refusal` with the member's name when a refusal transition was
 * taken (the outcome stays "moved"); `refused` when no transition matched; else the outcome.
 */
export function traceOutcome(line) {
  if (line.refusal !== undefined) return {kind: "refusal", refusal: line.refusal}
  return {kind: line.outcome}
}

/** A trace line in one sentence. */
export function traceText(line) {
  const outcome = traceOutcome(line)
  let text = `step ${line.step} ${line.instance}.${line.event}: ${line.from} -> ${line.to}, `
  if (outcome.kind === "refusal") text += `refused ${outcome.refusal}`
  else if (outcome.kind === "refused") text += "refused: no transition"
  else text += outcome.kind
  const set = Object.keys(line.set ?? {}).sort()
  if (set.length) text += "; set " + set.map(key => `${key} = ${line.set[key]}`).join(", ")
  if (line.violations?.length) text += "; violates " + line.violations.join(", ")
  return text
}

/** The relative path api/<segment>/... with every segment escaped; `.` and `..` are no segments. */
export function apiPath(...segments) {
  if (!segments.length) throw new ValueError("an API path has at least one segment")
  return "api/" + segments.map(segment => {
    if (typeof segment !== "string" || segment === "" || segment === "." || segment === "..") {
      throw new ValueError(`${show(segment)} is no path segment`)
    }
    return encodeURIComponent(segment)
  }).join("/")
}

/** GET and POST on relative api/ paths; each answers the parsed JSON of a 2xx answer. */
export function client(fetch) {
  async function call(method, path, body) {
    if (typeof path !== "string" || !path.startsWith("api/")) throw new ValueError(`${show(path)} is no relative api/ path`)
    const init = method === "GET"
      ? {method, headers: {accept: "application/json"}, cache: "no-store"}
      : {method, headers: {accept: "application/json", "content-type": "application/json"}, body}
    const response = await fetch(path, init)
    const text = await response.text()
    if (!response.ok) throw new HttpError(method, path, response.status, text)
    return parseJson(text)
  }
  return {
    get: path => call("GET", path),
    post: (path, body) => call("POST", path, body),
  }
}

/**
 * Calls `load` now and `every` ms after each load ends, giving its result to `onData` and a
 * failure to `onError`. Loads never overlap: a reload asked for during one runs once after it.
 * `timers` holds setTimeout and clearTimeout.
 */
export function poller({load, onData, onError, every = POLL_MS, timers = globalThis}) {
  let started = false
  let timer = null
  let running = null
  let again = false
  const cancel = () => {
    if (timer !== null) timers.clearTimeout(timer)
    timer = null
  }
  async function run() {
    do {
      again = false
      try {
        onData(await load())
      } catch (e) {
        onError(e)
      }
    } while (again)
  }
  function reload() {
    cancel()
    if (running) {
      again = true
      return running
    }
    running = run().finally(() => {
      running = null
      if (again) return reload()
      if (started) timer = timers.setTimeout(() => { timer = null; reload() }, every)
    })
    return running
  }
  return {
    start() {
      if (started) return running ?? Promise.resolve()
      started = true
      return reload()
    },
    stop() {
      started = false
      cancel()
    },
    reload,
  }
}

/** POSTs `body` to `path`, then reloads through `poll` whether or not the POST succeeded. */
export async function send(api, poll, path, body) {
  try {
    return readTraceLine(await api.post(path, body))
  } finally {
    await poll.reload()
  }
}

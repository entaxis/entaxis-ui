// The runtime of the writer ui-web, written as app.js for every page, the same bytes each time: it
// fills the page the writer wrote in index.html with the data of an Entaxis Spec service, and holds
// the transport and values of that service. A plain ES module without dependencies and without
// geometry: layout computation belongs to the layout library (org adr-0040), and the browser flows
// the page. It holds no word of a page (records/console-design.md D83): every text it shows is a
// message of the IR, which the live program holds, its placeholders filled with machine values.
//
// The page (mount). The writer writes everything production as HTML, so the page shows it without
// script, and each live node as a <template> in its place; the one mapping of elements to HTML is
// the writer's (records/console-design.md §4.1, D33), and this runtime creates no element. The live
// program (schema ui-web/5) holds the HTTP uses, the declared types of their answers, by which
// decodeAnswer decodes every answer, and the bindings that data-ui attributes and ui:<n> comments
// name: a template shows its content while its test is true (`if`), once per item of a list
// (`each`) or once in a Query scope (`query`); an element takes live attributes, the tone the IR's
// mapping gives a live value (D101), a form scope and the action it submits or presses; a comment
// is followed by a live text. Expressions are
// evaluated three-valued as contracts §3 evaluates them: an absent value makes a comparison
// unknown, values of different kinds are unequal, and a test holds only on true. A Query scope is a
// Loaded<T> and a form scope a FormScope<A> (.model/live.spec), driven by loadedStep and formStep.
// A repetition keys its items by a declared identity or by their position (the index it binds to
// `pos`) and keeps the nodes of an item whose key survives, so drafts and focus survive a poll; an
// item without a key or with the key of another fails the answer by name (itemKeys).
// Text goes through text nodes and attributes through setAttribute from a closed list; no
// innerHTML, no eval, no storage. A bar list the writer marks (`bars`) gets each bar's length, its
// value's share of the largest value, once the list is filled (barWidths, records/console-design.md
// D107).
//
// Transport. The page calls the relative paths its program's uses name, on the origin that serves
// it, a page below the site's root going up first (client; spec docs/routes.md §8.4): any path the
// writer let through, which assumes no api/ (records/console-design.md D67). The console's uses
// name the service's routes: GET api/C answers a collection's items, each with its values; GET
// api/C/{id} one item; POST api/C/{id}/{event} takes {"facts":{},"args":{..},"out":{}}
// (requestBody) and answers one trace line of spec-model/2 (readTraceLine; G20). There are no
// server-sent events: a
// poller reloads every POLL_MS and after every POST (send). The program names each route in its HTTP
// uses (buildRequest), each placeholder of a path one escaped segment (pathSegment), a GET's
// query parameters each as the percent-encoded JSON text of one tagged value (queryString); a POST
// carries an Idempotency-Key of a new nonce (run.md rev 5), its time corrected by the instance's
// time a key-expired answer gave (keySkew), and is never retried (sender). An answer is read by its
// status and body: no header is required of it, neither the key echoed nor Spec-Service, which
// spec's Go service does not send (A-9). An error answer is
// {"code", "error"}. A failure is shown as the message of its case that the form or the Query
// names (failureOf, errorText): `http` with the status, the code and the error of such an answer,
// `httpText` with another answer's text, `httpEmpty` with the status alone, `network` with the
// browser's reason, `answer` with the diagnostic of an answer that breaks its declared type,
// `input` with what the page cannot send, `timeout` when no answer arrives. A step the service
// stops with a named run error answers 500 {"code": "run-error", "error", "runError"} (run.md rev
// 5, adr-0044), whose code a form scope keeps as its runError (runErrorOf); a read stays 200 and
// names a derived field in error in the instance's runErrors.
//
// Values (spec docs/contracts.md §1) are tagged: bool{value}, nat{value}, duration{ms},
// text{value}, member{name}, ref{name}, list{items}; a Decimal is the member named by its
// canonical numeral, a Map the list of its [key, value] lists. decodeValue and encodeValue convert
// them by a spec-model/1 TypeRef ({kind: "named", name, args} or {kind: "enum", members}); `sets`
// maps the name of each closed set of the model to its members. Plain JavaScript forms: Text, Path
// and Digest a string; Bool a boolean; Natural a number, or a bigint above 2^53 - 1; Duration its
// milliseconds as a Natural; Decimal its canonical numeral as a string; a member and an instance
// their names; List and Set an array; Map a Map; Option<T> a T, or undefined when absent.
// The service API takes the tagged values in both directions (args, out and values; a plain JSON
// argument is refused with 400), so an argument is the tagged value of its input (argValue) and an
// absent option is left out. Naturals reach 2^63 - 1, so parseJson and stringifyJson keep them
// exact.
//
// Entries (records/console-design.md D76). A form's draft reads a decimal field's text as a decimal
// (decimalEntry: digits, optionally a point and at most 9 digits after it, the member named by its
// canonical numeral) and a duration field's text as a duration (durationEntry: a natural number and
// its unit ms, s, m or h, in milliseconds), both exact, never through a JavaScript number. Before a
// form submits, each such entry is checked (entryProblem): an entry the field does not take, the
// empty and a negative one included, is named in the element the field's aria-errormessage names,
// and the form does not submit; nothing is coerced.
//
// Messages (records/console-design.md D83). An entry a control does not take is an EntryProblem,
// the code of its case and its machine values; the control's binding holds the IR's message of
// each case (`messages`, each a list of texts and placeholders {"ph": name}) and the text of its
// label, which fill (message) puts together: the label, the entry as a JSON text, a position, a
// limit. A draft that holds such an entry fails with an EntryError, its text the filled message.
//
// Entry controls (records/console-design.md D77 to D79). An OptionalField holds the control of its
// value in an entry, an element marked data-entry that the writer's template shows while the
// checkbox of its legend is checked; a ListField holds one entry per item and a MapField one per key
// and value, cloned from its template once per key of its `items`. The writer's `local` binding holds that state (`present`, `items`),
// the checkbox's `present` binding sets it, a list's Add button (`add`) appends a new key and an
// entry's Remove button (`remove`) takes its key out; a key is never used again, so an entry keeps
// its controls and instance path. A form's draft reads its controls structurally (controlsOf): each
// element with data-value outside the entries of another control (a Choice is its fieldset, the
// value of its checked radio), an entry control with the controls of each of its entries, whose
// parts it reads by name: an option's value is the part `value` of its one entry, and an option
// without an entry gives no value, so the draft leaves its key out of `args`; a list's value is
// the part `item` of each entry in their order, `[]` without one; a map's the list of each entry's
// parts `key` and `value`, a key held by two entries refused by name (contracts §1: a Map's keys
// are unique) and shown in the map's error message before a submit. A part is named in a message
// by the message of its holder, `item`, `key` or `value`, filled with the holder's label and, in a
// list or a map, the entry's position (with the kit's defaults `budget value`, `steps item 2`,
// `levels key 3`).

export const POLL_MS = 2000

const MAX_NATURAL = 9223372036854775807n
const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER)
const DECIMAL_ONE = 1000000000n
const OUTCOMES = ["moved", "refused", "unknown", "answered", "initial"]

/** The keys of a trace line of spec-model/2 (trace-line.schema.json, StepLine and InitialLine). */
const TRACE_KEYS = ["case", "step", "instance", "event", "transition", "from", "to", "outcome", "refusal", "set",
  "answer", "violations", "unknown", "open"]

/** The node a step took: an outcome, a require or the operation (trace-line.schema.json). */
const TRANSITION = /^system:[^/]+\/operation:[^/]+(\/(require|outcome):[0-9]+)?$/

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

/** JSON text read with every integer beyond 2^53 - 1, or below its negative, as an exact bigint. */
export function parseJson(text) {
  return JSON.parse(text, (key, value, context) =>
    typeof value === "number" && !Number.isSafeInteger(value) && context && /^-?[0-9]+$/.test(context.source)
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

/**
 * The canonical text of a tagged value of the model `model`, as a trace line's `set` gives it
 * (contracts §4): spec-model/1's, or spec-model/2's (canonical2).
 */
export function canonical(value, model = MODEL1) {
  if (model === MODEL2) return canonical2(value)
  const integer = n => typeof n === "bigint" || Number.isSafeInteger(n)
  switch (value?.kind) {
    case "bool": if (typeof value.value === "boolean") return value.value ? "true" : "false"; break
    case "nat": if (integer(value.value)) return String(value.value); break
    case "duration": if (integer(value.ms)) return String(value.ms) + "ms"; break
    case "text":
      if (typeof value.value === "string") return '"' + value.value.replace(/["\\\n]/g, c => c === "\n" ? "\\n" : "\\" + c) + '"'
      break
    case "member":
    case "ref": if (typeof value.name === "string" && value.name !== "") return value.name; break
    case "list": if (Array.isArray(value.items)) return "[" + value.items.map(canonical).join(", ") + "]"; break
  }
  throw new ValueError(`not a value of spec-model/1: ${show(value)}`)
}

// ---- Values of spec-model/2 -------------------------------------------------------------------
//
// A use names the model of the tagged values it exchanges (its `values`, ui::HttpUse.values;
// records/spec-0.3.md): spec-model/1 unless it says spec-model/2, so a page may read a service of
// one model and a simulation of the other. A value of spec-model/2 is one of contracts §1
// (spec-model/2, Values): bool, int (natural for a Natural, G17), number, decimal, string,
// duration (its seconds as a decimal numeral, G9), time, a member with its enum's type and its payload, record, list, map, null (the
// known absent value) and ref; JSON null in its place is a value nobody knows, which the page shows
// as the text its IR gives (`unknown` of the program, ui::Page.unknownText). Its canonical text is
// contracts §1's (spec-model/2, Canonical text). A value of the other model is refused by name.

export const MODEL1 = "spec-model/1"
export const MODEL2 = "spec-model/2"
const MIN_INT = -9223372036854775808n
const MAX_INT = 9223372036854775807n
const NUMERAL2 = /^-?[0-9]+(\.[0-9]+)?$/
const BARE_KEY = /^[A-Za-z_][A-Za-z0-9_]*$/
const KEYS2 = {
  bool: ["value"], int: ["value", "natural"], number: ["value"], decimal: ["value"], string: ["value"],
  duration: ["seconds"], time: ["ms"], member: ["type", "name", "payload"], record: ["type", "fields"],
  list: ["items"], map: ["entries"], null: [], ref: ["name"],
}
const ESCAPES2 = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t", "\0": "\\0", "\f": "\\f"}

/** A value of spec-model/2 nobody knows (JSON null in its place), shown as the page's unknown text. */
export class Unknown {
  constructor(text = "") {
    this.text = text
  }
}

/** A whole number from `min` to `max` as JSON holds it: a safe integer, or a bigint parseJson read. */
function whole(v, what, min, max) {
  let n
  if (typeof v === "bigint") n = v
  else if (typeof v === "number" && Number.isSafeInteger(v)) n = BigInt(v)
  else throw new ValueError(`${what}: ${show(v)} is no whole number`)
  if (n < min || n > max) throw new ValueError(`${what}: ${n} is outside ${min} to ${max}`)
  return n
}

const small = n => n >= -MAX_SAFE && n <= MAX_SAFE ? Number(n) : n

/** `value` checked as a value of spec-model/2 (contracts §1): its kind, its keys and their forms. */
function value2(value, what) {
  if (!isRecord(value) || !Object.hasOwn(KEYS2, value.kind)) throw new ValueError(`${what}: ${show(value)} is no value of ${MODEL2}`)
  for (const key of Object.keys(value)) {
    if (key !== "kind" && !KEYS2[value.kind].includes(key)) throw new ValueError(`${what}: ${show(value)} has the key ${show(key)}, which a ${value.kind} has not`)
  }
  const name = v => typeof v === "string" && v !== ""
  const pair = (o, a, b) => isRecord(o) && Object.keys(o).every(k => k === a || k === b)
  switch (value.kind) {
    case "bool": if (typeof value.value !== "boolean") throw new ValueError(`${what}: ${show(value)} holds no Boolean`); break
    case "int":
      if (value.natural !== undefined && typeof value.natural !== "boolean") throw new ValueError(`${what}: ${show(value)} is natural or not`)
      whole(value.value, what, value.natural ? 0n : MIN_INT, MAX_INT)
      break
    case "number":
      if (!(typeof value.value === "number" && Number.isFinite(value.value)) && typeof value.value !== "bigint") {
        throw new ValueError(`${what}: ${show(value)} holds no finite number`)
      }
      break
    case "decimal":
      if (typeof value.value !== "string" || !NUMERAL2.test(value.value)) throw new ValueError(`${what}: ${show(value)} holds no decimal numeral`)
      break
    case "string": if (typeof value.value !== "string") throw new ValueError(`${what}: ${show(value)} holds no text`); break
    case "duration":
      if (typeof value.seconds !== "string" || !NUMERAL2.test(value.seconds)) throw new ValueError(`${what}: ${show(value)} holds no numeral of seconds`)
      break
    case "time": whole(value.ms, what, 0n, MAX_INT); break
    case "member":
      if (!name(value.type) || !name(value.name)) throw new ValueError(`${what}: ${show(value)} names no enum and member`)
      if (value.payload !== undefined) value2(value.payload, `${what} payload`)
      break
    case "record":
      if (!name(value.type) || !Array.isArray(value.fields)) throw new ValueError(`${what}: ${show(value)} names no struct and its fields`)
      for (const f of value.fields) {
        if (!pair(f, "field", "value") || !name(f.field)) throw new ValueError(`${what}: ${show(value)} holds a field that is no {field, value}`)
        value2(f.value, `${what} field ${f.field}`)
      }
      break
    case "list":
      if (!Array.isArray(value.items)) throw new ValueError(`${what}: ${show(value)} holds no items`)
      value.items.forEach((item, i) => value2(item, `${what} item ${i + 1}`))
      break
    case "map": {
      if (!Array.isArray(value.entries)) throw new ValueError(`${what}: ${show(value)} holds no entries`)
      const keys = new Set()
      value.entries.forEach((e, i) => {
        if (!pair(e, "key", "value")) throw new ValueError(`${what}: ${show(value)} holds an entry ${i + 1} that is no {key, value}`)
        value2(e.key, `${what} key ${i + 1}`)
        value2(e.value, `${what} value ${i + 1}`)
        const key = text2(e.key)
        if (keys.has(key)) throw new ValueError(`${what}: ${show(value)} holds the key ${key} twice`)
        keys.add(key)
      })
      break
    }
    case "ref": if (!name(value.name)) throw new ValueError(`${what}: ${show(value)} names no instance`); break
  }
  return value
}

/** A number as systems/1 writes it (contracts §1): the shortest digits that read back. */
function number2(n) {
  if (Object.is(n, -0)) return "-0.0"
  if (n === 0) return "0.0"
  const [mantissa, exponent] = Math.abs(n).toExponential().split("e")
  const e = Number(exponent)
  const digits = mantissa.replace(".", "")
  let out
  if (e >= -5 && e <= 15) {
    if (e >= digits.length - 1) out = digits + "0".repeat(e - digits.length + 1) + ".0"
    else if (e >= 0) out = digits.slice(0, e + 1) + "." + digits.slice(e + 1)
    else out = "0." + "0".repeat(-e - 1) + digits
  } else {
    out = (digits.length > 1 ? digits[0] + "." + digits.slice(1) : digits) + "e" + (e < 0 ? "-" : "+") + Math.abs(e)
  }
  return (n < 0 ? "-" : "") + out
}

/** The key of a map's entry: bare for a text that is a name, an integer from 0 as its digits. */
function key2(k) {
  if (k.kind === "string" && BARE_KEY.test(k.value) && !["true", "false", "null"].includes(k.value)) return k.value
  if (k.kind === "string") return text2(k)
  if (k.kind === "int" && BigInt(k.value) >= 0n) return String(k.value)
  return `[${text2(k)}]`
}

/** The canonical text of a checked value of spec-model/2. */
function text2(v) {
  switch (v.kind) {
    case "bool": return v.value ? "true" : "false"
    case "int": return String(v.value)
    case "number": return number2(Number(v.value))
    case "decimal": return v.value
    case "string": return '"' + v.value.replace(/[\\"\n\r\t\0\f]/g, c => ESCAPES2[c]) + '"'
    case "duration": return v.seconds + "s"
    case "time": return String(v.ms) + "ms"
    case "member": return `${v.type}.${v.name}` + (v.payload === undefined ? "" : `(${text2(v.payload)})`)
    case "record": return `${v.type} {${v.fields.map(f => `${f.field}: ${text2(f.value)}`).join(", ")}}`
    case "list": return "[" + v.items.map(text2).join(", ") + "]"
    case "map": return "{" + v.entries.map(e => `${key2(e.key)}: ${text2(e.value)}`).join(", ") + "}"
    case "null": return "null"
    case "ref": return v.name
  }
}

/** The canonical text of a tagged value of spec-model/2 (contracts §1, spec-model/2). */
export function canonical2(value) {
  return text2(value2(value, "a value"))
}

/** How a TypeRef of spec-model/2 holds its values; a lifted enum is a named one (G6). */
function shape2(type, sets) {
  if (type?.kind !== "named") throw new ValueError(`a value of ${MODEL2} has no type ${show(type)}`)
  const args = type.args ?? []
  const arity = n => {
    if (args.length !== n) throw new ValueError(`${type.name} takes ${n} type argument${n === 1 ? "" : "s"}, not ${args.length}`)
  }
  switch (type.name) {
    case "String":
    case "Path":
    case "Url":
    case "Digest":
    case "Secret": arity(0); return {kind: "string"}
    case "Bool": arity(0); return {kind: "bool"}
    case "Int": arity(0); return {kind: "int"}
    case "Natural": arity(0); return {kind: "natural"}
    case "Number": arity(0); return {kind: "number"}
    case "decimal": arity(0); return {kind: "decimal"}
    case "Duration": arity(0); return {kind: "duration"}
    case "Time": arity(0); return {kind: "time"}
    case "Any": arity(0); return {kind: "any"}
    case "List":
    case "Stream": arity(1); return {kind: "list", item: args[0]}
    case "Set": arity(1); return {kind: "set", item: args[0]}
    case "Map": arity(2); return {kind: "map", key: args[0], value: args[1]}
    case "Option": arity(1); return {kind: "option", item: args[0]}
  }
  if (Object.hasOwn(sets, type.name)) return {kind: "member", type: type.name, members: sets[type.name]}
  return {kind: "ref"}
}

function distinct2(items, what) {
  const seen = new Set()
  for (const item of items) {
    const text = canonical2(item)
    if (seen.has(text)) throw new ValueError(`${what}: ${text} occurs twice`)
    seen.add(text)
  }
  return items
}

/** The plain JavaScript form of a tagged value of spec-model/2 of type `type`; JSON null is Unknown. */
function decodeValue2(value, type, sets, what, opts) {
  const s = shape2(type, sets)
  if (value === null) return new Unknown(opts.unknown)
  if (s.kind === "option") return value === undefined || value?.kind === "null" ? undefined : decodeValue2(value, s.item, sets, what, opts)
  value2(value, what)
  switch (s.kind) {
    case "string": return kindOf(value, "string", what).value
    case "bool": return kindOf(value, "bool", what).value
    case "int": return small(whole(kindOf(value, "int", what).value, what, MIN_INT, MAX_INT))
    case "natural": return small(whole(kindOf(value, "int", what).value, what, 0n, MAX_INT))
    case "number": return Number(kindOf(value, "number", what).value)
    case "decimal": return kindOf(value, "decimal", what).value
    case "duration": return kindOf(value, "duration", what).seconds
    case "time": return small(whole(kindOf(value, "time", what).ms, what, 0n, MAX_INT))
    case "member": {
      const v = kindOf(value, "member", what)
      if (v.type !== s.type) throw new ValueError(`${what}: ${show(value)} is no member of ${s.type}`)
      if (v.payload !== undefined) throw new ValueError(`${what}: ${show(value)} carries a payload, which a member of ${s.type} has not`)
      return member(v.name, s.members, what)
    }
    case "any": return new Tagged(value, MODEL2)
    case "ref": return kindOf(value, "ref", what).name
    case "list":
    case "set": {
      const items = kindOf(value, "list", what).items
      if (s.kind === "set") distinct2(items, what)
      return items.map((item, i) => decodeValue2(item, s.item, sets, `${what} item ${i + 1}`, opts))
    }
    case "map": return new Map(kindOf(value, "map", what).entries.map((e, i) =>
      [decodeValue2(e.key, s.key, sets, `${what} key ${i + 1}`, opts), decodeValue2(e.value, s.value, sets, `${what} value ${i + 1}`, opts)]))
  }
}

/** A signed whole number from JavaScript: a safe integer, a bigint or digits after an optional `-`. */
function signed(js, what) {
  if (typeof js === "string" && /^-?[0-9]+$/.test(js)) return small(whole(BigInt(js), what, MIN_INT, MAX_INT))
  return small(whole(js, what, MIN_INT, MAX_INT))
}

/** The tagged value of spec-model/2 of the plain JavaScript form `js` of type `type`. */
function encodeValue2(js, type, sets, what, opts) {
  const s = shape2(type, sets)
  switch (s.kind) {
    case "string":
      if (typeof js !== "string") throw new ValueError(`${what}: ${show(js)} is no text`)
      return {kind: "string", value: js}
    case "bool":
      if (typeof js !== "boolean") throw new ValueError(`${what}: ${show(js)} is no Boolean`)
      return {kind: "bool", value: js}
    case "int": return {kind: "int", value: signed(js, what)}
    case "natural": return {kind: "int", value: natural(js, what), natural: true}
    case "number":
      if (typeof js !== "number" || !Number.isFinite(js)) throw new ValueError(`${what}: ${show(js)} is no finite number`)
      return {kind: "number", value: js}
    case "decimal":
      if (typeof js !== "string" || !NUMERAL2.test(js)) throw new ValueError(`${what}: ${show(js)} is no decimal numeral`)
      return {kind: "decimal", value: js}
    case "duration":
      if (typeof js !== "string" || !NUMERAL2.test(js)) throw new ValueError(`${what}: ${show(js)} is no numeral of seconds`)
      return {kind: "duration", seconds: js}
    case "time": return {kind: "time", ms: natural(js, what)}
    case "member": return {kind: "member", type: s.type, name: member(js instanceof Member ? js.name : js, s.members, what)}
    case "any": return js instanceof Tagged && js.model === MODEL2 ? js.value : value2(js, what)
    case "ref":
      if (typeof js !== "string" || js === "") throw new ValueError(`${what}: ${show(js)} names no instance`)
      return {kind: "ref", name: js}
    case "list":
    case "set": {
      if (!Array.isArray(js)) throw new ValueError(`${what}: ${show(js)} is no array`)
      const items = js.map((item, i) => encodeValue2(item, s.item, sets, `${what} item ${i + 1}`, opts) ?? {kind: "null"})
      if (s.kind === "set") distinct2(items, what)
      return {kind: "list", items}
    }
    case "map": {
      const entries = js instanceof Map ? [...js] : js
      if (!Array.isArray(entries)) throw new ValueError(`${what}: ${show(js)} is no Map and no array of entries`)
      const out = entries.map((entry, i) => {
        if (!Array.isArray(entry) || entry.length !== 2) throw new ValueError(`${what} entry ${i + 1}: ${show(entry)} is no [key, value] pair`)
        return {key: encodeValue2(entry[0], s.key, sets, `${what} key ${i + 1}`, opts),
          value: encodeValue2(entry[1], s.value, sets, `${what} value ${i + 1}`, opts) ?? {kind: "null"}}
      })
      distinct2(out.map(e => e.key), `${what} keys`)
      return {kind: "map", entries: out}
    }
    case "option": return js === undefined || js === null ? undefined : encodeValue2(js, s.item, sets, what, opts)
  }
}

/** The tagged value of spec-model/2 of a runtime value a draft holds. */
function tagged2(value, what) {
  if (value instanceof Tagged) return value.model === MODEL2 ? value.value : model2Of(value.value, what)
  if (value instanceof Map) {
    return {kind: "map", entries: [...value].map(([k, v], i) =>
      ({key: tagged2(k, `${what} key ${i + 1}`), value: tagged2(v, `${what} value ${i + 1}`)}))}
  }
  switch (kindOfValue(value)) {
    case "text": return {kind: "string", value}
    case "bool": return {kind: "bool", value}
    case "nat": return {kind: "int", value: natural(value, what)}
    case "member":
      if (value.type === undefined) throw new ValueError(`${what}: the member ${value.name} names no enum, which a member of ${MODEL2} carries`)
      return {kind: "member", type: value.type, name: value.name}
    case "list": return {kind: "list", items: value.map((item, i) => tagged2(item, `${what} item ${i + 1}`))}
  }
  throw new ValueError(`${what}: ${show(value)} has no tagged value of ${MODEL2}`)
}

/**
 * The seconds of `ms` milliseconds as the shortest exact decimal numeral, as spec-model/2 holds a
 * duration (contracts, G9's model part: `500` is `0.5`, `0` is `0`, `7200000` is `7200`).
 */
export function seconds(ms) {
  const n = BigInt(ms)
  const fraction = String(n % 1000n).padStart(3, "0").replace(/0+$/, "")
  return String(n / 1000n) + (fraction ? "." + fraction : "")
}

/** The spec-model/2 form of a spec-model/1 value a draft holds: a Decimal and a duration. */
function model2Of(v, what) {
  if (v.kind === "member" && /^[0-9]+\.[0-9]+$/.test(v.name)) return {kind: "decimal", value: v.name}
  if (v.kind === "duration") return {kind: "duration", seconds: seconds(v.ms)}
  throw new ValueError(`${what}: ${show(v)} is a value of ${MODEL1}, which a use of ${MODEL2} does not take`)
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

/**
 * The plain JavaScript form of the tagged value `value` of type `type`, of the model `opts.model`
 * (spec-model/1 unless it says spec-model/2, whose JSON null is Unknown with `opts.unknown`).
 */
export function decodeValue(value, type, sets = {}, what = typeText(type), opts = {}) {
  if (opts.model === MODEL2) return decodeValue2(value, type, sets, what, opts)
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

/**
 * The tagged value of the plain JavaScript form `js` of type `type`, of the model `opts.model`;
 * undefined for an absent option.
 */
export function encodeValue(js, type, sets = {}, what = typeText(type), opts = {}) {
  if (opts.model === MODEL2) return encodeValue2(js, type, sets, what, opts)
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

/**
 * The argument of the plain JavaScript form `js` of type `type`: its tagged value (contracts §1),
 * as the service API takes it; undefined for an absent option.
 */
export function argValue(js, type, sets = {}, what = typeText(type), opts = {}) {
  return encodeValue(js, type, sets, what, opts)
}

/**
 * The JSON text of the POST of an event: every input of its signature (`inputs`: the model's
 * params, each {name, type}) from `args` (input name to plain JavaScript form) as a tagged value,
 * an absent option left out; no facts, no results.
 */
export function requestBody(inputs, args, sets = {}, opts = {}) {
  const given = new Set(Object.keys(args))
  const out = {}
  for (const input of inputs) {
    if (!given.delete(input.name)) throw new ValueError(`no value for the input ${input.name}`)
    const value = argValue(args[input.name], input.type, sets, input.name, opts)
    if (value !== undefined) out[input.name] = value
  }
  if (given.size) throw new ValueError(`no input ${[...given].join(", ")} in the signature`)
  return stringifyJson({facts: {}, args: out, out: {}})
}

/**
 * One line of a trace on spec-model/2 (contracts §4, On spec-model/2; trace-line.schema.json, G20):
 * an initial line or the line of a step, its keys those of the schema and its rules checked. A step
 * names the node it took (`transition`); `refusal` stands on every refused line, may stand on an
 * unknown one, and never on a moved or answered one; `set` holds no unknown value; `unknown` and
 * `open` list the invariants beside `violations`; a run of cases tags its lines by `case`. The end
 * line of such a run is no answer to a step.
 */
export function readTraceLine(json) {
  const fail = problem => { throw new ValueError(`not a trace line: ${problem}: ${show(json)}`) }
  if (json === null || typeof json !== "object" || Array.isArray(json)) fail("no object")
  for (const key of Object.keys(json)) if (!TRACE_KEYS.includes(key)) fail(key)
  if (!Number.isSafeInteger(json.step) || json.step < 0) fail("step")
  for (const key of ["instance", "event", "from", "to"]) if (typeof json[key] !== "string") fail(key)
  if (!OUTCOMES.includes(json.outcome)) fail("outcome")
  const initial = json.outcome === "initial"
  if (initial !== (json.step === 0)) fail("step")
  if (initial !== (json.event === "")) fail("event")
  if (json.outcome !== "moved" && json.to !== json.from) fail("to")
  const line = {step: json.step, instance: json.instance, event: json.event, from: json.from, to: json.to, outcome: json.outcome}
  if (json.case !== undefined) {
    if (typeof json.case !== "string" && !(Number.isSafeInteger(json.case) && json.case >= 0)) fail("case")
    line.case = json.case
  }
  if (initial) {
    for (const key of ["transition", "refusal", "set", "answer"]) if (json[key] !== undefined) fail(key)
  } else {
    if (typeof json.transition !== "string" || !TRANSITION.test(json.transition)) fail("transition")
    line.transition = json.transition
  }
  if (json.refusal !== undefined) {
    if (typeof json.refusal !== "string" || json.refusal === "" || !["refused", "unknown"].includes(json.outcome)) fail("refusal")
    line.refusal = json.refusal
  } else if (json.outcome === "refused") fail("refusal")
  for (const key of ["set", "answer"]) {
    if (json[key] === undefined) continue
    const map = json[key]
    if (map === null || typeof map !== "object" || Array.isArray(map) || Object.values(map).some(v => typeof v !== "string")) fail(key)
    if (key === "set" && Object.values(map).includes("unknown")) fail(key)
    line[key] = {...map}
  }
  for (const key of ["violations", "unknown", "open"]) {
    if (json[key] === undefined) continue
    if (!Array.isArray(json[key]) || json[key].some(v => typeof v !== "string")) fail(key)
    line[key] = [...json[key]]
  }
  return line
}

/**
 * What a trace line says happened: its outcome, with the reason when a require refused the call or
 * gave unknown (`no-outcome` when no outcome took it).
 */
export function traceOutcome(line) {
  return line.refusal === undefined ? {kind: line.outcome} : {kind: line.outcome, refusal: line.refusal}
}

/** A way up to the site's root directory: "" or "../" once per directory. */
const ROOT = /^(\.\.\/)*$/

/** The scheme of an absolute URL (RFC 3986 §3.1), which a relative path never begins with. */
const SCHEME = /^[A-Za-z][A-Za-z0-9+.-]*:/

/**
 * GET and POST on relative paths, `root` (a way up, "../" per directory) before each; each answers
 * the parsed JSON of a 2xx answer. `options` may add `headers` and an abort `signal`. A path that
 * is no relative reference, a rooted one, another host's or one with a scheme, is refused: the page
 * calls only its own origin.
 */
export function client(fetch, root = "") {
  if (typeof root !== "string" || !ROOT.test(root)) throw new ValueError(`${show(root)} is no way up to the site's root directory`)
  async function call(method, relative, body, options = {}) {
    if (typeof relative !== "string" || relative === "" || relative.startsWith("/") || SCHEME.test(relative)) {
      throw new ValueError(`${show(relative)} is no relative path`)
    }
    const path = root + relative
    const headers = {accept: "application/json", ...options.headers}
    const init = method === "GET"
      ? {method, headers, cache: "no-store"}
      : {method, headers: {...headers, "content-type": "application/json"}, body}
    if (options.signal) init.signal = options.signal
    const response = await fetch(path, init)
    const text = await response.text()
    if (!response.ok) throw new HttpError(method, path, response.status, text)
    return parseJson(text)
  }
  return {
    get: (path, options) => call("GET", path, undefined, options),
    post: (path, body, options) => call("POST", path, body, options),
  }
}

/**
 * Calls `load` now and `every` ms after each load ends (never again when `every` is null), giving
 * its result to `onData` and a failure to `onError`. Loads never overlap: a reload asked for during
 * one runs once after it. `timers` holds setTimeout and clearTimeout.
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
      if (started && every !== null) timer = timers.setTimeout(() => { timer = null; reload() }, every)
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

// ---- The live program (schema ui-web/5) ----------------------------------------------------------

/** The schema of the live program this runtime fills the page from. */
export const SCHEMA = "ui-web/5"

/**
 * A member of a closed set or an inline enum, such as `Failed` or `Moved`; `type`, the enum, which a
 * member of spec-model/2 carries.
 */
export class Member {
  constructor(name, type) {
    if (typeof name !== "string" || name === "") throw new ValueError(`${show(name)} names no member`)
    this.name = name
    if (type !== undefined) this.type = type
  }
}

/**
 * A value of the built-in type Value (contracts §1, The type Value: ui::ValueEntry.value): the tagged
 * value of contracts §1 as the service gives it, of any kind, of the model `model`, shown as its
 * canonical text.
 */
export class Tagged {
  constructor(value, model = MODEL1) {
    canonical(value, model)
    this.value = value
    this.model = model
  }
}

/** No answer arrived within the use's timeout: the outcome is unknown (the case `timeout`). */
export class NoAnswer extends Error {
  constructor() {
    super("timeout")
    this.name = "NoAnswer"
  }
}

/**
 * An entry a control does not take, or an entry without its part (records/console-design.md
 * D83): `code` names the case, `values` its machine values; the IR's message of the case names it.
 */
export class EntryProblem extends Error {
  constructor(code, values = {}) {
    super(code)
    this.name = "EntryProblem"
    this.code = code
    this.values = values
  }
}

/** A draft that holds an entry the page does not send; its message is the IR's, filled (D83). */
export class EntryError extends Error {
  constructor(message) {
    super(message)
    this.name = "EntryError"
  }
}

/**
 * The text of a message of the IR (records/console-design.md D83), `parts` its texts and its
 * placeholders {"ph": name}, each filled from `values` by its name; a placeholder without a value
 * is a ValueError.
 */
export function fill(parts, values) {
  if (!Array.isArray(parts)) throw new ValueError(`not a message of ${SCHEMA}: ${show(parts)}`)
  let out = ""
  for (const part of parts) {
    if (typeof part === "string") out += part
    else if (part !== null && typeof part === "object" && typeof part.ph === "string" && Object.hasOwn(values, part.ph)) {
      out += String(values[part.ph])
    } else throw new ValueError(`the placeholder ${show(part)} has no value`)
  }
  return out
}

/** The message of the case `code` among the IR's `messages`, filled from `values`. */
export function message(messages, code, values) {
  if (messages === null || typeof messages !== "object" || !Object.hasOwn(messages, code)) {
    throw new ValueError(`no message ${show(code)} among ${show(messages)}`)
  }
  return fill(messages[code], values)
}

const isRecord = v => v !== null && typeof v === "object" && !Array.isArray(v) && !(v instanceof Member) &&
  !(v instanceof Tagged) && !(v instanceof Map) && !(v instanceof Unknown)

function kindOfValue(v) {
  if (v === undefined || v === null || v instanceof Unknown) return undefined
  if (typeof v === "string") return "text"
  if (typeof v === "boolean") return "bool"
  if (typeof v === "number" || typeof v === "bigint") return "nat"
  if (v instanceof Member) return "member"
  if (v instanceof Tagged) return "value"
  if (Array.isArray(v)) return "list"
  return "record"
}

/** Equality of contracts §3: unknown (undefined) when either side is absent, false across kinds. */
export function same(a, b) {
  const ka = kindOfValue(a)
  const kb = kindOfValue(b)
  if (ka === undefined || kb === undefined) return undefined
  if (ka !== kb) return false
  switch (ka) {
    case "nat": return BigInt(a) === BigInt(b)
    case "member": return a.name === b.name
    case "value": return a.model === b.model && canonical(a.value, a.model) === canonical(b.value, b.model)
    case "list": {
      if (a.length !== b.length) return false
      let all = true
      for (let i = 0; i < a.length; i++) {
        const s = same(a[i], b[i])
        if (s === false) return false
        if (s === undefined) all = undefined
      }
      return all
    }
    default: return a === b
  }
}

/**
 * Whether two decoded values are equal, as `unique` compares the items of a list: of one kind and,
 * for a list, a record or a map, equal part by part; an absent value equals only an absent one.
 */
export function equal(a, b) {
  const ka = kindOfValue(a)
  if (ka !== kindOfValue(b)) return false
  if (a instanceof Map || b instanceof Map) {
    if (!(a instanceof Map && b instanceof Map) || a.size !== b.size) return false
    for (const [k, v] of a) if (!b.has(k) || !equal(v, b.get(k))) return false
    return true
  }
  switch (ka) {
    case undefined: return true
    case "list": return a.length === b.length && a.every((item, i) => equal(item, b[i]))
    case "record": {
      const keys = Object.keys(a)
      return keys.length === Object.keys(b).length && keys.every(k => Object.hasOwn(b, k) && equal(a[k], b[k]))
    }
    default: return same(a, b) === true
  }
}

const truth = v => typeof v === "boolean" ? v : undefined

function fieldOf(value, field) {
  if (value instanceof Map) return value.get(field)
  if (isRecord(value) && Object.hasOwn(value, field)) return value[field]
  return undefined
}

/** The value of an expression of the program in `env`, three-valued: undefined is unknown. */
export function evaluate(expr, env) {
  if (expr === null || typeof expr !== "object") throw new ValueError(`not an expression: ${show(expr)}`)
  if (Object.hasOwn(expr, "p")) {
    let value = env[expr.p[0]]
    for (const field of expr.p.slice(1)) value = fieldOf(value, field)
    return value
  }
  if (Object.hasOwn(expr, "v")) return expr.v
  if (Object.hasOwn(expr, "n")) return natural(expr.n, "a literal")
  if (Object.hasOwn(expr, "m")) return new Member(expr.m)
  if (Object.hasOwn(expr, "none")) return undefined
  if (Object.hasOwn(expr, "eq")) return same(evaluate(expr.eq[0], env), evaluate(expr.eq[1], env))
  if (Object.hasOwn(expr, "ne")) {
    const s = same(evaluate(expr.ne[0], env), evaluate(expr.ne[1], env))
    return s === undefined ? undefined : !s
  }
  if (Object.hasOwn(expr, "and")) {
    const a = truth(evaluate(expr.and[0], env))
    const b = truth(evaluate(expr.and[1], env))
    if (a === false || b === false) return false
    return a === undefined || b === undefined ? undefined : true
  }
  if (Object.hasOwn(expr, "or")) {
    const a = truth(evaluate(expr.or[0], env))
    const b = truth(evaluate(expr.or[1], env))
    if (a === true || b === true) return true
    return a === undefined || b === undefined ? undefined : false
  }
  if (Object.hasOwn(expr, "present")) return evaluate(expr.present, env) !== undefined
  if (Object.hasOwn(expr, "absent")) return evaluate(expr.absent, env) === undefined
  if (Object.hasOwn(expr, "unique")) {
    const items = evaluate(expr.unique, env)
    if (!Array.isArray(items)) return undefined
    return items.every((item, i) => items.slice(i + 1).every(other => !equal(item, other)))
  }
  if (Object.hasOwn(expr, "implies")) {
    const a = truth(evaluate(expr.implies[0], env))
    const b = truth(evaluate(expr.implies[1], env))
    if (a === false || b === true) return true
    return a === undefined || b === undefined ? undefined : false
  }
  if (Object.hasOwn(expr, "not")) {
    const a = truth(evaluate(expr.not, env))
    return a === undefined ? undefined : !a
  }
  if (Object.hasOwn(expr, "istrue")) return truth(evaluate(expr.istrue, env)) === true
  throw new ValueError(`not an expression of ${SCHEMA}: ${show(expr)}`)
}

/**
 * The text a run shows for a value: a tagged value as its canonical text, an unknown one of
 * spec-model/2 as the page's unknown text, an absent one empty.
 */
export function textOf(value) {
  if (value instanceof Unknown) return value.text
  switch (kindOfValue(value)) {
    case undefined: return ""
    case "text": return value
    case "bool": return value ? "true" : "false"
    case "nat": return String(value)
    case "member": return value.name
    case "value": return canonical(value.value, value.model)
    case "list": return "[" + value.map(textOf).join(", ") + "]"
    default: return ""
  }
}

/** The text of parts: texts, expressions ({x}) and segments of an instance path ({sx: parts}). */
export function partsText(parts, env) {
  if (typeof parts === "string") return parts
  let out = ""
  for (const part of parts) {
    if (typeof part === "string") out += part
    else if (Object.hasOwn(part, "x")) out += textOf(evaluate(part.x, env))
    else if (Object.hasOwn(part, "sx")) out += segment(partsText(part.sx, env))
    else throw new ValueError(`not a part of ${SCHEMA}: ${show(part)}`)
  }
  return out
}

/** A segment of an instance path: letters, digits and `-` kept, every other byte as _XX. */
export function segment(text) {
  let out = ""
  for (const byte of new TextEncoder().encode(text)) {
    const c = String.fromCharCode(byte)
    out += /[A-Za-z0-9-]/.test(c) ? c : "_" + byte.toString(16).toUpperCase().padStart(2, "0")
  }
  return out || "_"
}

/** The identity of a repetition's key: its kind and its text. */
export function keyOf(value) {
  const kind = kindOfValue(value)
  return kind === undefined ? undefined : kind + ":" + textOf(value)
}

// Answers (records/console-design.md D42). The program's `types` hold each answer type of its uses
// and every record type and closed set their fields reach, as the model declares them: a record
// type {fields: [{name, type, required, default?}]} in declaration order, a closed set {members}.
// decodeJson decodes an answer by them alone, so the runtime has no decoder of its own per type.
// A record is a JSON object: each declared field is decoded by its TypeRef; an absent one takes its
// default, an absent Option stays absent, and any other absent field fails by its name; a key the
// type does not name fails by its name and its place, unless the use names it unread (D109: an
// instance's `type`, which no field can name). Text is a JSON string, Natural a JSON integer kept exact, Bool a
// JSON Boolean, a member of a closed set or an enum the JSON text of its name or of its name with
// the first letter lowered (contracts §4: "moved" is Moved), Map<Text, V> a JSON object, List<T> a
// JSON array. A List of a record type of a Text key and at most one more field may also be a JSON
// object keyed by that key, entries in the object's order (run.md: an instance's `values` and
// `runErrors`): the entry `k: v` is the record with k as its key and v as its other field, which
// a record type of exactly two fields has. A Value (contracts §1, The type Value: ui::ValueEntry's
// value) is a tagged value of any kind, kept as a Tagged. A decoded record, also an entry of such an object, is
// held to its type's `checks`, the check clauses the writer compiled into expressions of the program
// (field paths of the record, literals, members, ==, !=, and, or, not, implies, present, absent,
// unique, identity), each evaluated three-valued with the record as its scope: a clause that is
// false fails the answer by the type's name and the clause, one that is unknown (a comparison with
// an absent option) holds, as the checker holds it. A decoded field is decoded or absent, never
// unknown, so present(x) and absent(x) are decided; unique(l) holds when no two items of l are
// equal; identity(f) holds on a record where f is present and across each list of such records
// where no two share f (holdIdentities). The clauses outside those expressions are listed in the
// type's `unchecked`, which the decoder does not hold (records/console-design.md D42).

/** The type `name` of the program's `types`, or undefined. */
function declared(types, name) {
  return types !== null && typeof types === "object" && Object.hasOwn(types, name) ? types[name] : undefined
}

function arity(type, n, what) {
  const args = type.args ?? []
  if (args.length !== n) throw new ValueError(`${what}: ${type.name} takes ${n} type argument${n === 1 ? "" : "s"}, not ${args.length}`)
  return args
}

/** A member from the JSON text of its name, or of its name with the first letter lowered. */
function wireMember(json, members, what) {
  if (typeof json === "string") {
    const name = members.includes(json) ? json : members.find(m => m.charAt(0).toLowerCase() + m.slice(1) === json)
    if (name !== undefined) return new Member(name)
  }
  throw new ValueError(`${what}: ${show(json)} is none of ${members.join(", ")}`)
}

/**
 * The decoded record `record` of the type `name` held to the type's compiled check clauses: one that
 * is false fails by the type's name and the clause; unknown holds.
 */
export function holdChecks(record, name, decl, what = name) {
  const scope = Object.assign(Object.create(null), record)
  for (const check of decl.checks ?? []) {
    // On one record, identity(f) holds where f is present; holdIdentities holds it across a list.
    const test = Object.hasOwn(check.test, "identity") ? {present: check.test.identity} : check.test
    if (evaluate(test, scope) === false) throw new ValueError(`${what}: the check \`${check.clause}\` of ${name} fails`)
  }
  return record
}

/**
 * The decoded items of a list of the record type `name` held to the type's `identity(f)` checks: no
 * two items share the value of f.
 */
export function holdIdentities(items, name, decl, what = name) {
  for (const check of decl?.checks ?? []) {
    if (!Object.hasOwn(check.test, "identity")) continue
    const seen = []
    items.forEach((item, i) => {
      const value = evaluate(check.test.identity, Object.assign(Object.create(null), item))
      const first = seen.findIndex(v => equal(v, value))
      if (first >= 0) {
        throw new ValueError(`${what}: the check \`${check.clause}\` of ${name} fails: items ${first + 1} and ${i + 1} share ${show(textOf(value))}`)
      }
      seen.push(value)
    })
  }
  return items
}

function decodeRecord(json, name, decl, types, what, unread, opts = {}) {
  if (!isRecord(json)) throw new ValueError(`${what}: ${show(json)} is no object of ${name}`)
  // A key the type does not name, nor the use as unread, is refused by name at its place, before
  // the fields: a misspelled key is named as it is written (records/console-design.md D109).
  const names = decl.fields.map(f => f.name)
  for (const key of Object.keys(json)) {
    if (!names.includes(key) && !unread.includes(key)) {
      throw new ValueError(`${what}: the key ${show(key)} is no field of ${name}, which has ${names.join(", ")}`)
    }
  }
  const record = {}
  for (const field of decl.fields) {
    const given = Object.hasOwn(json, field.name) ? json[field.name] : field.default
    if (given === undefined) {
      if (field.required) throw new ValueError(`${what}: no field ${field.name} (${typeText(field.type)}) of ${name}`)
      continue
    }
    record[field.name] = decodeJson(given, field.type, types, `${what} field ${field.name}`, unread, opts)
  }
  return holdChecks(record, name, decl, what)
}

/**
 * The entry `key: value` of a List of the record type `decl` of two fields given as an object keyed
 * by its first field: the second field is `value`.
 */
function keyedEntry(key, value, name, decl, types, what, unread, opts = {}) {
  const [first, second] = decl.fields
  const entry = {[first.name]: key, [second.name]: decodeJson(value, second.type, types, what, unread, opts)}
  return holdChecks(entry, name, decl, what)
}

function decodeList(json, item, types, what, unread, opts = {}) {
  const decl = item?.kind === "named" ? declared(types, item.name) : undefined
  if (Array.isArray(json)) {
    const items = json.map((v, i) => decodeJson(v, item, types, `${what} item ${i + 1}`, unread, opts))
    return Array.isArray(decl?.fields) ? holdIdentities(items, item.name, decl, what) : items
  }
  const key = decl?.fields?.[0]?.type
  if (isRecord(json) && key?.kind === "named" && key.name === "Text" && !key.args?.length && decl.fields.length === 2) {
    const items = Object.entries(json).map(([k, v]) => keyedEntry(k, v, item.name, decl, types, `${what} entry ${show(k)}`, unread, opts))
    return holdIdentities(items, item.name, decl, what)
  }
  throw new ValueError(`${what}: ${show(json)} is no list of ${typeText(item)}`)
}

/**
 * The runtime value of the JSON `json` of an answer, decoded by the TypeRef `type` and the program's
 * declared `types` (see above); `what` names the place in a failure, and `unread` the keys the
 * records of the answer may carry beside their fields (the use's `unread`); `opts.model` the model
 * of its tagged values (the use's `values`) and `opts.unknown` the page's unknown text.
 */
export function decodeJson(json, type, types, what = typeText(type), unread = [], opts = {}) {
  if (type?.kind === "enum") return wireMember(json, type.members, what)
  if (type?.kind !== "named") throw new ValueError(`${what}: ${show(type)} is no type of an answer`)
  switch (type.name) {
    case "Text":
      arity(type, 0, what)
      if (typeof json !== "string") throw new ValueError(`${what}: ${show(json)} is no text`)
      return json
    case "Natural":
      arity(type, 0, what)
      return wireNatural(json, what)
    case "Bool":
      arity(type, 0, what)
      if (typeof json !== "boolean") throw new ValueError(`${what}: ${show(json)} is no Boolean`)
      return json
    case "Value":
      arity(type, 0, what)
      if (opts.model === MODEL2 && json === null) return new Unknown(opts.unknown)
      try {
        return new Tagged(json, opts.model ?? MODEL1)
      } catch (e) {
        throw new ValueError(`${what}: ${e.message}`)
      }
    case "Option": return decodeJson(json, arity(type, 1, what)[0], types, what, unread, opts)
    case "List": return decodeList(json, arity(type, 1, what)[0], types, what, unread, opts)
    case "Map": {
      const [key, value] = arity(type, 2, what)
      if (key?.kind !== "named" || key.name !== "Text" || key.args?.length) {
        throw new ValueError(`${what}: a map keyed by ${typeText(key)}; an answer's map is a JSON object keyed by text`)
      }
      if (!isRecord(json)) throw new ValueError(`${what}: ${show(json)} is no object`)
      return new Map(Object.entries(json).map(([k, v]) => [k, decodeJson(v, value, types, `${what} entry ${show(k)}`, unread, opts)]))
    }
  }
  arity(type, 0, what)
  const decl = declared(types, type.name)
  if (Array.isArray(decl?.members)) return wireMember(json, decl.members, what)
  if (Array.isArray(decl?.fields)) return decodeRecord(json, type.name, decl, types, what, unread, opts)
  throw new ValueError(`${what}: the program declares no type ${type.name}`)
}

/**
 * The answer `json` of a use by its answer type `type`: `T` or `List<T>`, T a record type of the
 * program's `types`; a record of it may carry the keys `unread` beside its fields, the use's.
 */
export function decodeAnswer(types, type, json, unread = [], opts = {}) {
  const list = /^List<(.+)>$/.exec(type)
  const name = list ? list[1] : type
  if (!Array.isArray(declared(types, name)?.fields)) throw new ValueError(`the program declares no record type ${name}`)
  const record = {kind: "named", name}
  return decodeJson(json, list ? {kind: "named", name: "List", args: [record]} : record, types, type, unread, opts)
}

const DECIMAL_ENTRY = /^([0-9]+)(?:\.([0-9]+))?$/
const DURATION_ENTRY = /^([0-9]+)(ms|s|m|h)$/
const DURATION_UNITS = {ms: 1n, s: 1000n, m: 60000n, h: 3600000n}
const negative = (text, entry) => text.startsWith("-") && entry.test(text.slice(1))

/**
 * The canonical numeral (contracts §1) of the decimal a person typed: digits, optionally a point and
 * digits, at most 9 of them after the point once its trailing zeros are dropped, from 0 to
 * 9223372036.854775807 (`12.50` is 12.5, `7` is 7.0, `000` is 0.0). Any other entry is an
 * EntryProblem of its case (records/console-design.md D83): `empty`, `negative`, `malformed`,
 * `fraction` (with the most `digits` after the point) or `above` (with the `limit`), each with the
 * `entry` as a JSON text. The digits are never read as a JavaScript number.
 */
export function decimalEntry(text) {
  if (typeof text !== "string" || text === "") throw new EntryProblem("empty")
  const match = DECIMAL_ENTRY.exec(text)
  if (!match) throw new EntryProblem(negative(text, DECIMAL_ENTRY) ? "negative" : "malformed", {entry: show(text)})
  const fraction = (match[2] ?? "").replace(/0+$/, "")
  if (fraction.length > 9) throw new EntryProblem("fraction", {entry: show(text), digits: 9})
  const whole = BigInt(match[1])
  if (whole * DECIMAL_ONE + BigInt(fraction.padEnd(9, "0")) > MAX_NATURAL) {
    throw new EntryProblem("above", {entry: show(text), limit: `${MAX_NATURAL / DECIMAL_ONE}.${MAX_NATURAL % DECIMAL_ONE}`})
  }
  return `${whole}.${fraction || "0"}`
}

/**
 * The milliseconds (contracts §1) of the duration a person typed: a natural number directly followed
 * by its unit ms, s, m or h, as a duration literal is written (`90m` is 5400000), at most
 * 9223372036854775807 ms; a number, or a bigint above 2^53 - 1. Any other entry is an EntryProblem
 * of its case (records/console-design.md D83): `empty`, `negative`, `malformed` or `above` (with
 * the `limit` in ms), each with the `entry` as a JSON text. The digits are never read as a
 * JavaScript number.
 */
export function durationEntry(text) {
  if (typeof text !== "string" || text === "") throw new EntryProblem("empty")
  const match = DURATION_ENTRY.exec(text)
  if (!match) throw new EntryProblem(negative(text, DURATION_ENTRY) ? "negative" : "malformed", {entry: show(text)})
  const ms = BigInt(match[1]) * DURATION_UNITS[match[2]]
  if (ms > MAX_NATURAL) throw new EntryProblem("above", {entry: show(text), limit: `${MAX_NATURAL}ms`})
  return ms <= MAX_SAFE ? Number(ms) : ms
}

/**
 * The natural a person typed as digits, which the browser checks (pattern [0-9]+): above
 * 9223372036854775807 it is the EntryProblem `above` (records/console-design.md D83); any other
 * text is a ValueError named by `what`.
 */
function naturalEntry(text, what) {
  if (/^[0-9]+$/.test(text) && BigInt(text) > MAX_NATURAL) {
    throw new EntryProblem("above", {entry: show(text), limit: `${MAX_NATURAL}`})
  }
  return natural(text, what)
}

const ENTRIES = {decimal: decimalEntry, duration: durationEntry}

/** The kinds of the entry controls (records/console-design.md D77), whose values are their entries'. */
const CONTAINERS = new Set(["option", "list", "map"])

/**
 * The message of a control {label, kind, value, messages} whose entry its kind does not take, as
 * draftOf would refuse it: the IR's message of the case (`messages`, records/console-design.md D83)
 * filled with the label and the case's values; "" when it holds. The runtime checks a decimal's
 * and a duration's entry; the browser checks a natural's digits and a member's selection.
 */
export function entryProblem(c) {
  if (!Object.hasOwn(ENTRIES, c.kind)) return ""
  try {
    ENTRIES[c.kind](c.value)
    return ""
  } catch (e) {
    if (e instanceof EntryProblem) return message(c.messages, e.code, {label: c.label, ...e.values})
    throw e
  }
}

/**
 * How the controls in the entries of the entry control `c`, labelled `label`, are named: by the
 * IR's message of their part (`item`, `key`, `value`) filled with the label and the entry's
 * position `i + 1` (records/console-design.md D83).
 */
function partLabels(c, label, i) {
  return part => message(c.messages, part.name, {label, position: i + 1})
}

/**
 * A form's draft from its controls, each {name, kind, value, checked, label, messages}: kind "text"
 * the text, "nat" its digits as a natural (absent when empty), "decimal" its entry as the tagged
 * decimal, "duration" its entry as the tagged duration, "bool" whether it is checked, "member" the
 * value of the checked option; an entry control {name, kind, entries, label, messages}, each entry
 * the controls in it, kind "option" the part `value` of its one entry, or nothing without one, kind
 * "list" the part `item` of each entry, in their order, kind "map" the parts `key` and `value` of
 * each entry, in their order, two entries of one key refused. A control without a name gives
 * nothing. An entry it does not take, an entry without its part and a key two entries hold is an
 * EntryError, the IR's message of its case filled with the label `labelOf` gives the control
 * (records/console-design.md D83); a control of another kind a ValueError.
 */
export function draftOf(controls, labelOf = c => c.label) {
  const draft = Object.create(null)
  for (const c of controls) {
    if (!c.name) continue
    const what = () => labelOf(c)
    const entry = read => {
      try {
        return read()
      } catch (e) {
        if (e instanceof EntryProblem) throw new EntryError(message(c.messages, e.code, {label: what(), ...e.values}))
        throw e
      }
    }
    switch (c.kind) {
      case "text": draft[c.name] = c.value; break
      case "nat": if (c.value !== "") draft[c.name] = entry(() => naturalEntry(c.value, c.name)); break
      case "decimal": draft[c.name] = new Tagged({kind: "member", name: entry(() => decimalEntry(c.value))}); break
      case "duration": draft[c.name] = new Tagged({kind: "duration", ms: entry(() => durationEntry(c.value))}); break
      case "bool": draft[c.name] = Boolean(c.checked); break
      case "member": if (c.checked) draft[c.name] = new Member(c.value, c.closedSet); break
      case "option": {
        const value = optionValue(c, what())
        if (value !== undefined) draft[c.name] = value
        break
      }
      case "list": draft[c.name] = c.entries.map((e, i) => partsOf(e, ["item"], partLabels(c, what(), i), c)[0]); break
      case "map": draft[c.name] = mapValue(c, what()); break
      default: throw new ValueError(`the control ${c.name} holds a value of no kind the draft reads: ${show(c.kind)}`)
    }
  }
  return draft
}

/**
 * The values of the parts `parts` of an entry of the entry control `holder`, read from its
 * controls, each named by `labelOf`; a part the entry lacks is an EntryError, the holder's message
 * `missing`.
 */
function partsOf(entry, parts, labelOf, holder) {
  const record = draftOf(entry, labelOf)
  return parts.map(part => {
    if (!Object.hasOwn(record, part)) throw new EntryError(message(holder.messages, "missing", {label: labelOf({name: part})}))
    return record[part]
  })
}

/** An option's value: the part `value` of its one entry, or nothing without one. */
function optionValue(c, label) {
  if (c.entries.length > 1) throw new ValueError(`the option ${c.name} holds one value, not ${c.entries.length}`)
  return c.entries.length ? partsOf(c.entries[0], ["value"], partLabels(c, label, 0), c)[0] : undefined
}

/**
 * A map's value: a Map of each entry's key to its value, in their order, which spec-model/1 sends as
 * the list of its entries and spec-model/2 as a map (tagged); a key held twice is an EntryError.
 */
function mapValue(c, label) {
  const entries = c.entries.map((entry, i) => partsOf(entry, ["key", "value"], partLabels(c, label, i), c))
  const twice = duplicateKey(entries.map(([key]) => canonical(tagged(key, c.name))), c, label)
  if (twice) throw new EntryError(twice.message)
  return new Map(entries)
}

/**
 * The first key of the map `c`, labelled `label`, held by two entries, `keys` the canonical texts
 * of the entries' keys (undefined for a key that is not taken): {message, at}, the map's message
 * `duplicate` with the key, the earlier entry's position and the later one's, and `at` the later
 * entry's index; null when the keys are distinct.
 */
function duplicateKey(keys, c, label) {
  const seen = new Map()
  for (const [i, key] of keys.entries()) {
    if (key === undefined) continue
    if (seen.has(key)) {
      return {message: message(c.messages, "duplicate", {label, key, earlier: seen.get(key) + 1, later: i + 1}), at: i}
    }
    seen.set(key, i)
  }
  return null
}

/** The canonical text of the key of an entry of the map `c`, or undefined when its key is not taken. */
function entryKey(entry, labelOf, c) {
  try {
    return canonical(tagged(partsOf(entry.filter(k => k.name === "key"), ["key"], labelOf, c)[0]))
  } catch (e) {
    if (e instanceof EntryError || e instanceof ValueError) return undefined
    throw e
  }
}

/**
 * The checks of the controls of a form before it submits, each {control, message}, in document
 * order: each decimal and duration field, also in the entries of an entry control, with the message
 * of an entry its kind does not take (entryProblem), "" when it holds; named by the label `labelOf`
 * gives it, a part by the message of its holder (records/console-design.md D83; with the kit's
 * defaults `budget value`, `steps item 2`, `levels key 3`); then each map with the message of a key
 * two of its entries hold, "" when its keys are distinct, and the control of the later entry's key
 * as its `focus`.
 */
export function entryChecks(controls, labelOf = c => c.label) {
  const out = []
  for (const c of controls) {
    if (!c.name) continue
    const what = () => labelOf(c)
    if (c.kind === "option") {
      for (const entry of c.entries) out.push(...entryChecks(entry, partLabels(c, what(), 0)))
    } else if (c.kind === "list") {
      c.entries.forEach((entry, i) => out.push(...entryChecks(entry, partLabels(c, what(), i))))
    } else if (c.kind === "map") {
      const labels = c.entries.map((entry, i) => partLabels(c, what(), i))
      c.entries.forEach((entry, i) => out.push(...entryChecks(entry, labels[i])))
      const twice = duplicateKey(c.entries.map((entry, i) => entryKey(entry, labels[i], c)), c, what())
      const check = {control: c, message: twice?.message ?? ""}
      if (twice) check.focus = c.entries[twice.at].find(k => k.name === "key")
      out.push(check)
    } else if (Object.hasOwn(ENTRIES, c.kind)) {
      out.push({control: c, message: entryProblem({label: what(), kind: c.kind, value: c.value, messages: c.messages})})
    }
  }
  return out
}

/**
 * The tagged value (contracts §1) of a runtime value of the model `model`: a text, natural, Boolean,
 * member, list or map (a draft's Map), and of spec-model/2 the decimal and duration a draft holds.
 */
export function tagged(value, what = "a value", model = MODEL1) {
  if (model === MODEL2) return tagged2(value, what)
  // A map is the list of its entries, each the list of its key and value (contracts §1).
  if (value instanceof Map) {
    return {kind: "list", items: [...value].map(([k, v], i) =>
      ({kind: "list", items: [tagged(k, `${what} key ${i + 1}`), tagged(v, `${what} value ${i + 1}`)]}))}
  }
  switch (kindOfValue(value)) {
    case "text": return {kind: "text", value}
    case "bool": return {kind: "bool", value}
    case "nat": return {kind: "nat", value: natural(value, what)}
    case "member": return {kind: "member", name: value.name}
    case "value": return value.value
    case "list": return {kind: "list", items: value.map((item, i) => tagged(item, `${what} item ${i + 1}`))}
  }
  throw new ValueError(`${what}: ${show(value)} has no tagged value`)
}

/** A record of runtime values as named tagged values; an absent value is left out. */
export function taggedRecord(record, what = "a record", model = MODEL1) {
  if (!isRecord(record)) throw new ValueError(`${what}: ${show(record)} is no record`)
  const out = {}
  for (const key of Object.keys(record)) {
    if (record[key] !== undefined) out[key] = tagged(record[key], `${what}.${key}`, model)
  }
  return out
}

function pathSegment(value, field) {
  let text
  if (typeof value === "string") text = value
  else if (typeof value === "number" || typeof value === "bigint") text = String(natural(value, field))
  else if (value instanceof Member) text = value.name
  if (text === undefined || text === "" || text === "." || text === "..") {
    throw new ValueError(`the path segment ${field} is ${show(value)}`)
  }
  return encodeURIComponent(text)
}

const QUERY_KINDS = {text: "Text", nat: "Natural", bool: "Bool"}

/** The tagged value (contracts §1) of the value `v` of a query parameter of the kind `kind`. */
function queryValue(v, kind, name, model = MODEL1) {
  const what = `the query parameter ${name}`
  if (!Object.hasOwn(QUERY_KINDS, kind)) throw new ValueError(`${what} has no kind ${show(kind)}`)
  if (v === undefined) throw new ValueError(`${what} has no value`)
  if (kind === "text" && typeof v === "string") return {kind: model === MODEL2 ? "string" : "text", value: v}
  if (kind === "nat" && (typeof v === "number" || typeof v === "bigint")) {
    return model === MODEL2 ? {kind: "int", value: natural(v, what)} : {kind: "nat", value: natural(v, what)}
  }
  if (kind === "bool" && typeof v === "boolean") return {kind: "bool", value: v}
  throw new ValueError(`${what}: ${show(v)} is no ${QUERY_KINDS[kind]}`)
}

/**
 * The query of a GET (spec batch 2b, A-8): each parameter of the use's `query` once, in its order,
 * as `name=` and the percent-encoded JSON text of one tagged value (contracts §1) of its kind, the
 * value a constant of the program or the argument of a field; "" for a use without parameters. The
 * service answers a parameter given twice with bad-input.
 */
export function queryString(use, args) {
  const params = []
  for (const [name, kind, value] of use.query ?? []) {
    const v = Object.hasOwn(value, "f") ? args[value.f] : evaluate(value, Object.create(null))
    params.push(`${encodeURIComponent(name)}=${encodeURIComponent(stringifyJson(queryValue(v, kind, name, use.values)))}`)
  }
  return params.length ? "?" + params.join("&") : ""
}

/**
 * The request of a use (program `uses`) with its arguments by field: GET with the path and its query
 * (queryString); POST with the JSON body of the route's members, an empty record `{}`, a record of
 * tagged values (a form's draft) or one tagged value.
 */
export function buildRequest(use, args) {
  const parts = typeof use.path === "string" ? [use.path] : use.path
  let path = ""
  for (const part of parts) path += typeof part === "string" ? part : pathSegment(args[part.f], part.f)
  if (use.method === "GET") return {method: "GET", path: path + queryString(use, args)}
  const body = {}
  for (const [member, kind] of use.body) {
    if (kind === "empty") body[member] = {}
    else if (kind === "record") body[member] = taggedRecord(args[member] ?? {}, member, use.values)
    else if (args[member] !== undefined) body[member] = tagged(args[member], member, use.values)
  }
  return {method: "POST", path, body: stringifyJson(body)}
}

const NONCE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"

/**
 * An Idempotency-Key `<ms>:<nonce>` (run.md rev 5, `^[0-9]{1,15}:[A-Za-z0-9_-]{8,48}$`), the nonce one
 * character per random byte.
 */
export function idempotencyKey(ms, bytes) {
  let nonce = ""
  for (const byte of bytes) nonce += NONCE[byte & 63]
  return `${ms}:${nonce}`
}

/**
 * The difference between the instance's time and the client's clock `now` that an answer 422
 * {"code": "key-expired", "error", "time"} gives (run.md rev 5, Retries: a key whose time lies
 * outside the window of the instance's time): `time` less `now`, which the client adds to the
 * `<ms>` of every later key, so a client whose clock is off by more than the window is refused once,
 * not on every POST; undefined for any other failure. Nothing is retried: the reload after the POST
 * reads the instance again before the user acts anew.
 */
export function keySkew(e, now) {
  if (!(e instanceof HttpError) || e.status !== 422) return undefined
  let json
  try {
    json = parseJson(e.body ?? "")
  } catch {
    return undefined
  }
  if (!isRecord(json) || json.code !== "key-expired") return undefined
  const time = json.time
  if (!(typeof time === "number" && Number.isSafeInteger(time) && time >= 0)) return undefined
  return time - now
}

/**
 * The case of a failed request and its machine values (console design §4.3, step 8;
 * records/console-design.md D83): `http` {status, code, error} for an answer of a status other
 * than 2xx with the API's error body {code, error}, `httpText` {status, text} for one with another
 * body, `httpEmpty` {status} for one without, `timeout` {} when no answer arrived within the use's
 * timeout, `answer` {detail} for an answer that breaks its declared type, the diagnostic its
 * decoder gives, and `network` {reason}, the browser's, for anything else. A text of the answer is
 * cut at 200 characters.
 */
export function failureOf(e) {
  if (e instanceof HttpError) {
    const body = e.body ?? ""
    try {
      const json = JSON.parse(body)
      if (isRecord(json) && typeof json.code === "string" && typeof json.error === "string") {
        return {code: "http", values: {status: e.status, code: json.code, error: json.error.slice(0, 200)}}
      }
    } catch {
      // the answer's text as it is
    }
    return body ? {code: "httpText", values: {status: e.status, text: body.slice(0, 200)}} : {code: "httpEmpty", values: {status: e.status}}
  }
  if (e instanceof NoAnswer) return {code: "timeout", values: {}}
  if (e instanceof ValueError) return {code: "answer", values: {detail: e.message}}
  return {code: "network", values: {reason: e?.message || String(e)}}
}

/**
 * The reason a failed request shows: the IR's message of its case among `messages`, the form's or
 * the Query's (records/console-design.md D83), filled with the case's values; the case's code when
 * they name none, the error of a scope the page does not show.
 */
export function errorText(e, messages = {}) {
  const {code, values} = failureOf(e)
  return Object.hasOwn(messages ?? {}, code) ? fill(messages[code], values) : code
}

/**
 * The reason a request the page cannot build shows: the IR's message `input` among `messages`,
 * filled with what it cannot send, the message of an entry (EntryError) or the diagnostic of
 * another problem; `input` when they name none (records/console-design.md D83).
 */
export function inputText(e, messages = {}) {
  const values = {detail: e?.message || String(e)}
  return Object.hasOwn(messages ?? {}, "input") ? fill(messages.input, values) : "input"
}

/**
 * The next state of a Loaded scope (.model/live.spec) on {event: "answered", data},
 * {event: "failed", error} or {event: "dispose"}; null when the machine takes no such step.
 */
export function loadedStep(state, step) {
  if (state.phase.name === "Disposed") return null
  switch (step.event) {
    case "answered": return {...state, phase: new Member("Ready"), data: step.data, error: ""}
    case "failed": return step.error ? {...state, phase: new Member("Failed"), error: step.error} : null
    case "dispose": return {...state, phase: new Member("Disposed")}
  }
  return null
}

/**
 * The run error of a failed request (adr-0044, run.md rev 5): the `runError` of an answer
 * {code: "run-error", error, runError}, the service's 500 for a step it stopped with a named run
 * error, its code; on spec-service/4 `runError` is {code, message, node} (spec docs/build.md
 * §5.1, Run errors) and gives its code too; "" for any other failure.
 */
export function runErrorOf(e) {
  if (!(e instanceof HttpError)) return ""
  let json
  try {
    json = JSON.parse(e.body ?? "")
  } catch {
    return ""
  }
  if (!isRecord(json) || json.code !== "run-error") return ""
  const run = isRecord(json.runError) ? json.runError.code : json.runError
  return typeof run === "string" ? run : ""
}

/**
 * The next state of a FormScope (.model/live.spec) on {event: "submit"}, {event: "answered",
 * answer}, {event: "failed", error, runError?} or {event: "dispose"}: {refused: "Busy"} for a
 * submission while one is pending, null when the machine takes no such step (an answer after
 * disposal). `runError` is the run error's code of a failure that is one, else "".
 */
export function formStep(state, step) {
  const phase = state.phase.name
  switch (step.event) {
    case "submit":
      if (phase === "Pending") return {refused: "Busy"}
      return phase === "Disposed" ? null : {...state, phase: new Member("Pending"), error: "", runError: ""}
    case "answered":
      return phase === "Pending" ? {...state, phase: new Member("Answered"), answer: step.answer} : null
    case "failed":
      return phase === "Pending" && step.error
        ? {...state, phase: new Member("Failed"), error: step.error, runError: step.runError ?? ""}
        : null
    case "dispose":
      return phase === "Disposed" ? null : {...state, phase: new Member("Disposed")}
  }
  return null
}

const ATTRIBUTES = new Set(["id", "class", "role", "type", "name", "value", "for", "href", "pattern", "inputmode", "aria-label", "aria-describedby", "aria-errormessage", "data-value", "data-closed-set", "min", "max", "low", "high", "optimum", "data-bar"])
// A meter's range, parts and best value (records/console-design.md D105): an absent one is left out,
// as the writer leaves it out of a meter it knows.
const METER = new Set(["min", "max", "low", "high", "optimum"])
const BOOLEANS = new Set(["required", "checked", "disabled"])
const LOCAL_LINK = /^(([A-Za-z0-9_-]+\/)*[A-Za-z0-9_-]+\.html)?(#[A-Za-z0-9_.-]*)?$/
// A local server's URL (http://127.0.0.1:7431/, http://localhost:7431/, http://[::1]:7431/) is one
// (records/console-design.md D108): the host [::1] is the one IPv6 address it names.
const EXTERNAL_LINK = /^https?:\/\/([A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*|\[::1\])(:[0-9]{1,5})?([/?#][A-Za-z0-9._~:/?#[\]@!$&'()*+,;=%-]*)?$/

const MARK = /^ui:([0-9]+)$/

/**
 * The text of a live attribute. An href goes to a document of the site, named from the site's root
 * directory, or an anchor of the page (ui::Destination rule localPageLink), written from the page's
 * directory, `root` up from it; or, when `external` is set, to an external address, an absolute
 * http or https URL (rule externalLink). Any other is refused by name, never left out silently.
 */
export function liveAttribute(name, value, {external = false, root = ""} = {}) {
  if (name !== "href") return value
  if (external) {
    if (!EXTERNAL_LINK.test(value)) throw new ValueError(`the external address ${show(value)} is no absolute http or https URL`)
    return value
  }
  if (!LOCAL_LINK.test(value)) throw new ValueError(`the href ${show(value)} is no document of the site and no anchor of the page`)
  return value === "" || value.startsWith("#") ? value : root + value
}

const BAR_VALUE = /^([0-9]+)(?:\.([0-9]{1,9}))?$/

/** A bar's value in billionths: digits, optionally a point and one to nine digits after it. */
function barUnits(text) {
  const match = typeof text === "string" ? BAR_VALUE.exec(text) : null
  if (!match || BigInt(match[1]) > MAX_NATURAL) throw new ValueError(`the bar's value ${show(text)} is no number`)
  return BigInt(match[1]) * DECIMAL_ONE + BigInt((match[2] ?? "").padEnd(9, "0"))
}

/**
 * The length of each bar of a list (records/console-design.md D107): its value's share of the
 * largest value, in percent with two digits after the point, rounded down; every bar is 0 when the
 * largest value is 0. This is the one rule, plain proportion to the largest value, which the writer
 * computes for a list it knows (bar_widths) and the runtime for a list it fills.
 */
export function barWidths(values) {
  const units = values.map(barUnits)
  const max = units.reduce((m, u) => u > m ? u : m, 0n)
  return units.map(u => {
    const hundredths = max === 0n ? 0n : u * 10000n / max
    return `${hundredths / 100n}.${String(hundredths % 100n).padStart(2, "0")}%`
  })
}

/** Writes the length of each bar of the bar list `list` from the values its bars hold. */
function measureBars(list) {
  const bars = [...list.children].filter(li => li.hasAttribute("data-bar"))
  const widths = barWidths(bars.map(li => li.getAttribute("data-bar")))
  bars.forEach((li, i) => {
    const fill = li.querySelector(".ui-bar-fill")
    if (fill) fill.style.width = widths[i]
  })
}

function extend(env, name, value) {
  const inner = Object.create(env)
  inner[name] = value
  return inner
}

/** A scope record whose fields read the holder's current state; `draft` is read when asked for. */
function scopeRecord(holder, fields, draft) {
  const record = Object.create(null)
  for (const field of fields) Object.defineProperty(record, field, {get: () => holder.state[field], enumerable: true})
  if (draft) Object.defineProperty(record, "draft", {get: draft, enumerable: true})
  return record
}

// The IR's messages of a control (records/console-design.md D83), by its element: the messages of
// its binding and the text of its label in the element's scope.
const MESSAGES = new WeakMap()

/**
 * The controls of `scope`, a form or an entry, in document order (records/console-design.md D77):
 * each element with data-value that no other such element holds, {name, kind, value, checked, el},
 * and of an entry control {name, kind, entries, el}, each entry the controls of an element marked
 * data-entry that the control holds outside the entries of another control; each with the `label`
 * and the `messages` its binding gives (D83).
 */
function controlsOf(scope) {
  const out = []
  for (const el of scope.children) {
    const kind = el.getAttribute("data-value")
    const name = el.getAttribute("name") ?? ""
    const known = MESSAGES.get(el)
    const named = known ? {label: known.label(), messages: known.messages} : {}
    if (kind === null) out.push(...controlsOf(el))
    else if (CONTAINERS.has(kind)) out.push({name, kind, entries: entriesOf(el).map(controlsOf), el, ...named})
    else if (kind === "member") out.push(memberControl(el, name))
    else out.push({name, kind, value: el.value, checked: el.checked, el, ...named})
  }
  return out
}

/**
 * A Choice, its fieldset: the value of its checked radio, checked when one is, and the closed set
 * its members belong to when the writer names it (data-closed-set), which a member of spec-model/2
 * names.
 */
function memberControl(el, name) {
  const radio = [...el.querySelectorAll('input[type="radio"]')].find(r => r.checked)
  const closedSet = el.getAttribute("data-closed-set") || undefined
  return {name, kind: "member", value: radio?.value ?? "", checked: radio !== undefined, closedSet, el}
}

/** The entries an entry control holds: the elements marked data-entry outside another control. */
function entriesOf(control) {
  const out = []
  for (const el of control.children) {
    if (el.hasAttribute("data-entry")) out.push(el)
    else if (!el.hasAttribute("data-value")) out.push(...entriesOf(el))
  }
  return out
}

/**
 * Checks the entries of the controls of `form` (entryChecks), all of them or the elements of the set
 * `only`: each shows its message in the element its aria-errormessage names, empty when it holds,
 * and is aria-invalid while it shows one. Answers the element of the first control in error that
 * takes the focus, or null. A checked control
 * whose message has no element is a ValueError by its name, so nothing is sent unchecked.
 */
function checkEntries(form, only = null) {
  let first = null
  for (const {control, message, focus} of entryChecks(controlsOf(form))) {
    const el = control.el
    if (only && !only.has(el)) continue
    const id = el.getAttribute("aria-errormessage")
    const shown = id === null ? null : form.ownerDocument.getElementById(id)
    if (!shown) throw new ValueError(`the control ${control.name} names no element of its error message`)
    if (shown.textContent !== message) shown.textContent = message
    if (message) el.setAttribute("aria-invalid", "true")
    else el.removeAttribute("aria-invalid")
    if (message && !first) first = focus ? focusable(focus.el) : el
  }
  return first
}

/** The element of a control that takes the focus: an input, or the first input of a Choice. */
function focusable(el) {
  return el.matches("input") ? el : el.querySelector("input") ?? el
}

// The local state of the entry controls (records/console-design.md D77), by the record a `local`
// binding puts in scope: the state and the refresh of the control's element.
const LOCALS = new WeakMap()

/**
 * The local state record of an entry control: `present` tells whether an option's value is given,
 * `items` lists the keys of a list's entries; the state's `next` is the key the next entry takes.
 */
function localRecord(state, refresh) {
  const record = Object.create(null)
  for (const field of ["present", "items"]) Object.defineProperty(record, field, {get: () => state[field], enumerable: true})
  LOCALS.set(record, {state, refresh})
  return record
}

/** The local state that the binding of `name` in `env` holds, or a ValueError by name. */
function localOf(env, name) {
  const local = LOCALS.get(env[name])
  if (!local) throw new ValueError(`the program binds no local state ${show(name)}`)
  return local
}

const isLive = b => Object.hasOwn(b, "if") || Object.hasOwn(b, "each") || Object.hasOwn(b, "query")

/**
 * The bindings of `nodes` and their descendants, template contents left out: an element whose
 * data-ui names a binding, a template whose binding is a live node, a comment ui:<n> before a live
 * text. `placed` receives, for each of `nodes` that a binding adds nodes to, the nodes it stands for
 * in their order.
 */
function bind(nodes, env, rt, placed) {
  const views = []
  const walk = (node, top) => {
    if (node.nodeType === node.COMMENT_NODE) {
      const mark = MARK.exec(node.data)
      if (!mark) return
      const text = textView(node, rt.binding(mark[1]), env)
      if (top && placed) placed.set(node, () => [node, text.node])
      views.push(text)
      return
    }
    if (node.nodeType !== node.ELEMENT_NODE) return
    const n = node.getAttribute("data-ui")
    if (n === null) {
      for (const child of [...node.childNodes]) walk(child, false)
      return
    }
    const b = rt.binding(n)
    if (isLive(b)) {
      const live = liveView(node, b, env, rt)
      if (top && placed) placed.set(node, () => [...live.nodes(), node])
      views.push(live)
    } else {
      views.push(elementView(node, b, env, rt))
    }
  }
  for (const node of nodes) walk(node, true)
  return {
    update() { for (const v of views) v.update() },
    dispose() { for (const v of views) v.dispose() },
  }
}

/** The content of the template `template`, cloned and bound in `env`, not yet in the page. */
function instance(template, env, rt) {
  const fragment = template.ownerDocument.importNode(template.content, true)
  const top = [...fragment.childNodes]
  const placed = new Map()
  const bound = bind(top, env, rt, placed)
  const nodes = () => top.flatMap(n => placed.has(n) ? placed.get(n)() : [n])
  return {
    fragment,
    nodes,
    update() { bound.update() },
    dispose() {
      bound.dispose()
      for (const n of nodes()) n.remove()
    },
  }
}

function textView(mark, b, env) {
  const node = mark.ownerDocument.createTextNode(partsText(b.t, env))
  mark.after(node)
  return {
    node,
    update() {
      const t = partsText(b.t, env)
      if (node.data !== t) node.data = t
    },
    dispose() {},
  }
}

/**
 * The tone the mapping `tone` of the live program gives the text of a value (records/console-design.md
 * D101): the tone of its case, else the mapping's default. The runtime holds no tone of its own.
 */
export function mappedTone(tone, text) {
  return Object.hasOwn(tone.cases, text) ? tone.cases[text] : tone.default
}

function elementView(el, b, env, rt) {
  const attributes = Object.entries(b.a ?? {})
  const booleans = Object.entries(b.b ?? {})
  for (const [name] of attributes) if (!ATTRIBUTES.has(name)) throw new ValueError(`the attribute ${show(name)} is outside the runtime's attributes`)
  for (const [name] of booleans) if (!BOOLEANS.has(name)) throw new ValueError(`the attribute ${show(name)} is outside the runtime's attributes`)
  let holder
  let inner = env
  let disposed = false
  let pending = false
  if (b.scope) {
    holder = {state: {phase: new Member("Idle"), answer: undefined, error: "", runError: ""}}
    inner = extend(env, b.scope, scopeRecord(holder, ["phase", "answer", "error", "runError"], () => draftOf(controlsOf(el))))
  }
  if (b.local) inner = extend(inner, b.local, localRecord({present: false, items: [], next: 0}, () => refresh()))
  if (b.messages) MESSAGES.set(el, {messages: b.messages, label: () => partsText(b.label ?? "", inner)})
  function apply() {
    for (const [name, parts] of attributes) {
      let value
      try {
        value = liveAttribute(name, partsText(parts, inner), {external: b.ext === true, root: rt.root})
      } catch (e) {
        el.removeAttribute(name)
        throw e
      }
      if (value === "" && METER.has(name)) {
        el.removeAttribute(name)
        continue
      }
      if (el.getAttribute(name) !== value) el.setAttribute(name, value)
    }
    for (const [name, expr] of booleans) {
      const on = typeof expr === "boolean" ? expr : truth(evaluate(expr, inner)) === true
      if (el.hasAttribute(name) !== on) el.toggleAttribute(name, on)
    }
    if (b.tone) {
      const tone = mappedTone(b.tone, partsText(b.tone.of, inner))
      if (el.getAttribute("data-tone") !== tone) el.setAttribute("data-tone", tone)
    }
  }
  apply()
  const kids = bind([...el.childNodes], inner, rt)
  if (b.bars) measureBars(el)
  const self = {
    update() {
      apply()
      kids.update()
      if (b.bars) measureBars(el)
    },
    dispose() {
      disposed = true
      if (holder) holder.state = formStep(holder.state, {event: "dispose"}) ?? holder.state
      kids.dispose()
    },
  }
  function refresh() {
    if (!disposed) self.update()
  }
  function busy(on) {
    if (!b.submit) return
    if (on) el.setAttribute("aria-busy", "true")
    else el.removeAttribute("aria-busy")
    for (const button of el.querySelectorAll('button[type="submit"]')) button.disabled = on
  }
  async function act(action) {
    const use = rt.program.uses[action.use]
    if (holder) {
      const next = formStep(holder.state, {event: "submit"})
      if (!next || next.refused) return
      holder.state = next
    } else if (action.exclusive && pending) {
      return
    }
    pending = true
    busy(true)
    refresh()
    // An answer the page cannot show (a list that breaks its key) fails the submission by name.
    const finish = step => {
      pending = false
      const before = holder?.state
      if (holder) {
        const next = formStep(holder.state, step)
        if (next && !next.refused) holder.state = next
      }
      busy(false)
      try {
        refresh()
      } catch (e) {
        if (!holder || step.event !== "answered" || !(e instanceof ValueError)) throw e
        holder.state = formStep(before, {event: "failed", error: errorText(e, b.messages)}) ?? before
        refresh()
      }
    }
    let request
    try {
      const args = {}
      for (const [name, expr] of Object.entries(action.args)) args[name] = evaluate(expr, inner)
      request = buildRequest(use, args)
    } catch (e) {
      finish({event: "failed", error: inputText(e, b.messages)})
      return
    }
    try {
      finish({event: "answered", answer: decodeAnswer(rt.program.types, use.answer, await rt.send(request, use), use.unread, valueOptions(rt, use))})
    } catch (e) {
      finish({event: "failed", error: errorText(e, b.messages), runError: runErrorOf(e)})
    } finally {
      rt.reloadAfter(action.use)
    }
  }
  // A form submits only when every entry it checks holds; a field shown in error is checked again as
  // it changes, so its message goes once the entry holds.
  if (b.submit) {
    el.addEventListener("submit", event => {
      event.preventDefault()
      const invalid = checkEntries(el)
      if (invalid) invalid.focus()
      else act(b.submit)
    })
    // A map shown in error is checked again as an entry in it changes.
    el.addEventListener("input", event => {
      const only = new Set()
      if (event.target.getAttribute?.("aria-invalid") === "true") only.add(event.target)
      for (let at = event.target.parentElement; at && at !== el; at = at.parentElement) {
        if (at.getAttribute("data-value") === "map" && at.getAttribute("aria-invalid") === "true") only.add(at)
      }
      if (only.size) checkEntries(el, only)
    })
  }
  if (b.press) el.addEventListener("click", () => act(b.press))
  // A list's Add button appends an entry under a new key; an entry's Remove button takes its key out.
  if (b.add) {
    const local = localOf(env, b.add)
    el.addEventListener("click", () => {
      local.state.items = [...local.state.items, local.state.next++]
      local.refresh()
    })
  }
  if (b.remove) {
    const local = localOf(env, b.remove.of)
    el.addEventListener("click", () => {
      const key = evaluate(b.remove.key, env)
      local.state.items = local.state.items.filter(k => k !== key)
      local.refresh()
    })
  }
  // The checkbox of an OptionalField: checked, its entry shows the control of the value.
  if (b.present) {
    const local = localOf(env, b.present)
    el.checked = local.state.present
    el.addEventListener("change", () => {
      local.state.present = el.checked
      local.refresh()
    })
  }
  return self
}

function liveView(anchor, b, env, rt) {
  if (Object.hasOwn(b, "if")) return chooseView(anchor, b, env, rt)
  if (Object.hasOwn(b, "each")) return repeatView(anchor, b, env, rt)
  return queryView(anchor, b, env, rt)
}

/** A template whose content shows while its test is true, in the template's place. */
function chooseView(anchor, b, env, rt) {
  let shown = null
  function place() {
    const on = truth(evaluate(b.if, env)) === true
    if (on && shown) return shown.update()
    if (on) {
      shown = instance(anchor, env, rt)
      anchor.parentNode.insertBefore(shown.fragment, anchor)
    } else if (shown) {
      shown.dispose()
      shown = null
    }
  }
  place()
  return {
    update: place,
    dispose() {
      if (shown) shown.dispose()
      shown = null
    },
    nodes: () => shown ? shown.nodes() : [],
  }
}

/**
 * The key of each item of a list, by the key of a repetition (`each`): a declared identity of the
 * item, or its index from 0, bound to `pos`, for a list keyed by position. A screen never keys on a
 * value that can repeat, so an item without a key or with the key of another one fails by name.
 */
export function itemKeys(b, list, env) {
  const keys = []
  const seen = new Set()
  const name = Array.isArray(b.key?.p) && b.key.p.length > 1 ? `key ${b.key.p.slice(1).join(".")}` : "key"
  list.forEach((item, i) => {
    const itemEnv = extend(env, b.as, item)
    if (b.pos) itemEnv[b.pos] = i
    const value = evaluate(b.key, itemEnv)
    const key = keyOf(value)
    if (key === undefined) throw new ValueError(`item ${i + 1} of the list has no ${name}`)
    if (seen.has(key)) throw new ValueError(`the ${name} ${show(textOf(value))} occurs twice in the list`)
    seen.add(key)
    keys.push({key, item, env: itemEnv})
  })
  return keys
}

/**
 * A template whose content shows once per item of a list, keyed, in the template's place; `at` holds
 * the item's instance path, from which the paths inside it start. The keys are checked before any
 * node changes, so a list that breaks its key leaves the page as it was.
 */
function repeatView(anchor, b, env, rt) {
  let items = new Map()
  function place() {
    const list = evaluate(b.each, env)
    const keyed = itemKeys(b, Array.isArray(list) ? list : [], env)
    const next = new Map()
    for (const {key, item, env: itemEnv} of keyed) {
      let entry = items.get(key)
      if (entry) {
        entry.env[b.as] = item
        entry.view.update()
      } else {
        itemEnv[b.at] = partsText(b.path, itemEnv)
        entry = {env: itemEnv, view: instance(anchor, itemEnv, rt)}
      }
      next.set(key, entry)
    }
    for (const [key, entry] of items) if (!next.has(key)) entry.view.dispose()
    items = next
    let ref = anchor
    const entries = [...items.values()]
    for (let i = entries.length - 1; i >= 0; i--) {
      const nodes = entries[i].view.nodes()
      if (!nodes.length) continue
      if (nodes[nodes.length - 1].nextSibling !== ref) for (const n of nodes) anchor.parentNode.insertBefore(n, ref)
      ref = nodes[0]
    }
  }
  place()
  return {
    update: place,
    dispose() {
      for (const entry of items.values()) entry.view.dispose()
      items = new Map()
    },
    nodes: () => [...items.values()].flatMap(entry => entry.view.nodes()),
  }
}

/** A template whose content shows once in a Query scope, which its use loads and reloads. */
function queryView(anchor, b, env, rt) {
  const use = rt.program.uses[b.query]
  if (!use) throw new ValueError(`the program has no use ${show(b.query)}`)
  const holder = {state: {phase: new Member("Loading"), data: undefined, error: ""}}
  const body = instance(anchor, extend(env, b.as, scopeRecord(holder, ["phase", "data", "error"])), rt)
  anchor.parentNode.insertBefore(body.fragment, anchor)
  let path
  let disposed = false
  // An answer the page cannot show (a list that breaks its key) fails the read by name and keeps the
  // previous valid view, as a failed read does.
  function step(s) {
    const before = holder.state
    const next = loadedStep(before, s)
    if (next) holder.state = next
    if (disposed) return
    try {
      body.update()
    } catch (e) {
      if (s.event !== "answered" || !(e instanceof ValueError)) throw e
      holder.state = loadedStep(before, {event: "failed", error: errorText(e, b.messages)}) ?? before
      body.update()
    }
  }
  function currentPath() {
    const args = {}
    for (const [field, expr] of Object.entries(b.args ?? {})) args[field] = evaluate(expr, env)
    return buildRequest(use, args).path
  }
  const poll = poller({
    load: () => rt.api.get(path ?? currentPath()),
    onData: json => step({event: "answered", data: decodeAnswer(rt.program.types, use.answer, json, use.unread, valueOptions(rt, use))}),
    onError: e => step({event: "failed", error: errorText(e, b.messages)}),
    every: use.refresh ?? null,
    timers: rt.timers,
  })
  const entry = {use, reload: () => poll.reload()}
  rt.queries.add(entry)
  const view = {
    update() {
      body.update()
      let next
      try {
        next = currentPath()
      } catch {
        return
      }
      if (next !== path) {
        path = next
        poll.reload()
      }
    },
    dispose() {
      disposed = true
      poll.stop()
      rt.queries.delete(entry)
      step({event: "dispose"})
      body.dispose()
    },
    nodes: () => body.nodes(),
  }
  try {
    path = currentPath()
  } catch (e) {
    step({event: "failed", error: inputText(e, b.messages)})
    return view
  }
  poll.start()
  return view
}

/**
 * Binds the page the writer wrote in `root` to the live program `program`. `io` holds `fetch`,
 * `timers` (setTimeout and clearTimeout), `now` (milliseconds since 1970) and `random` (n random
 * bytes).
 */
export function mount(program, root, io) {
  if (program?.schema !== SCHEMA) throw new ValueError(`the program is no ${SCHEMA}: ${show(program?.schema)}`)
  const up = program.root ?? ""
  if (typeof up !== "string" || !ROOT.test(up)) throw new ValueError(`the program's root ${show(up)} is no way up to the site's root directory`)
  const api = client(io.fetch, up)
  const rt = {
    program,
    root: up,
    api,
    timers: io.timers,
    queries: new Set(),
    binding(n) {
      const b = program.bindings?.[Number(n)]
      if (b === null || typeof b !== "object") throw new ValueError(`the program has no binding ${show(n)}`)
      return b
    },
    reloadAfter(command) {
      for (const q of rt.queries) if (q.use.after?.includes(command)) q.reload()
    },
    send: sender(api, io),
  }
  return bind([...root.childNodes], Object.create(null), rt)
}

/** How the answers of `use` decode their tagged values: its model and the page's unknown text. */
function valueOptions(rt, use) {
  return {model: use.values ?? MODEL1, unknown: rt.program.unknown}
}

/**
 * The POST of a command's request {path, body} by `api` (client): it carries an Idempotency-Key of
 * a new nonce, its time the clock's corrected by the last key-expired answer (keySkew), and is
 * never retried; after the use's timeout it fails with NoAnswer. The answer is read by its status
 * and body alone: no response header is required, neither the key echoed nor `Spec-Service`, which
 * the runner's service sends and spec's Go service does not (A-9); that service ignores the key.
 * `io` holds `timers`, `now` and `random`.
 */
export function sender(api, io) {
  // The difference between the service's time and this clock, from the last key-expired answer
  // (keySkew); added to the time of every key.
  let skew = 0
  return async function send(request, use) {
    const controller = new AbortController()
    let timedOut = false
    const timer = use.timeout ? io.timers.setTimeout(() => { timedOut = true; controller.abort() }, use.timeout) : null
    try {
      return await api.post(request.path, request.body, {
        headers: {"idempotency-key": idempotencyKey(Math.max(0, io.now() + skew), io.random(16))},
        signal: controller.signal,
      })
    } catch (e) {
      const difference = keySkew(e, io.now())
      if (difference !== undefined) skew = difference
      throw timedOut ? new NoAnswer() : e
    } finally {
      if (timer !== null) io.timers.clearTimeout(timer)
    }
  }
}

if (typeof document !== "undefined") {
  const source = document.getElementById("ui-live")
  const root = document.getElementById("ui-root")
  if (source && root) {
    mount(parseJson(source.textContent), root, {
      fetch: (path, init) => globalThis.fetch(path, init),
      timers: {setTimeout: (f, ms) => globalThis.setTimeout(f, ms), clearTimeout: id => globalThis.clearTimeout(id)},
      now: () => Date.now(),
      random: n => globalThis.crypto.getRandomValues(new Uint8Array(n)),
    })
  }
}

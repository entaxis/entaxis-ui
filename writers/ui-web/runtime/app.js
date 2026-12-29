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
// program (schema ui-web/12) holds the HTTP uses, the declared types of their answers, by which
// decodeAnswer decodes every answer, and the bindings that data-ui attributes and ui:<n> comments
// name: a template shows its content while its test is true (`if`), once per item of a list
// (`each`), once in a Query scope (`query`) or once in the scope of a run (`program`); an element
// takes live attributes, the tone the IR's mapping gives a live value (D101), a form scope and the
// action it submits or presses; a comment is followed by a live text. Expressions are evaluated three-valued as contracts §3 evaluates them: an absent value makes a comparison
// unknown, values of different kinds are unequal, and a test holds only on true. A Query scope is a
// Loaded<T> and a form scope a FormScope<A> (.model/live.spec), driven by loadedStep and formStep.
// A repetition keys its items by a declared identity or by their position (the index it binds to
// `pos`) and keeps the nodes of an item whose key survives, so drafts and focus survive a poll; an
// item without a key or with the key of another fails the answer by name (itemKeys).
// Text goes through text nodes and attributes through setAttribute from a closed list; no
// innerHTML, no eval, no storage. A bar list the writer marks (`bars`) gets each bar's length, its
// value's share of the largest value, once the list is filled (barWidths, records/console-design.md
// D107), and a ring it marks (`ring`) its arcs and their sum (ringArcs, ringTotal, D181).
//
// Transport. The page calls the relative paths its program's uses name, on the origin that serves
// it, a page below the site's root going up first (client; spec docs/routes.md §8.4): any path the
// writer let through, which assumes no api/ (records/console-design.md D67). The console's uses
// take the paths of the service's route table, which the writer puts in each call (D160): the
// first `list` route of a type answers its items, each with its values; the first route that fires
// an event takes {"facts":{},"args":{..},"out":{}} and answers one trace line, spec-model/1's or, on
// spec-service/4, spec-model/2's (G20), which the declared type of the answer reads. There are no server-sent
// events: a poller reloads every POLL_MS, and a source reads again after each action its use names,
// the rows of a list after the list (readAfter, D207). The program names each route in its HTTP uses,
// or a call its own path when its use names none (buildRequest), each placeholder of a path one
// escaped segment (pathSegment), a GET's query parameters each as the percent-encoded JSON text of
// one tagged value (queryString); a POST carries an Idempotency-Key of a new nonce (run.md rev 5), its
// time corrected by the instance's time a key-expired answer gave (keySkew), and is sent once
// (sender). A form keeps the request whose outcome it does not know: a press then reads the state
// first, and the same request goes out under its first key (outcomeUnknown, D208). An answer is read by its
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
// Runs in the page (records/run-host-design.md §4). The live program's `runs` are the programs
// the page runs on entaxis-host's page host, which the runtime loads once from the site's root
// directory after holding each of its files and the program to the digest the page names
// (hostModule, verifiedFile): a Program scope (`program`) binds a ui::RunState, driven by
// runStep, whose output lines arrive once per microtask (runHandle); a button's Start and Stop
// press the run's; a use whose `base` names a run's listener sends its requests to the run's
// fetch (runFetch) instead of the origin, and a run that is not running fails them as `network`.
// The program's bytes are data handed to the host, which compiles them in its worker.
//
// Recorded answers (records/console-design.md D211). A program with `recorded` sends no request to the
// page's origin: each gets the answer recorded for its method and path (recordedFetch), and one without
// fails as `network`.
//
// The page's own times (records/console-design.md D212). A Query of the use marked `page` reads the times
// this page measured of itself (pageTimes), again after each render of another answer.
//
// Values (spec docs/contracts.md §1) are tagged: bool{value}, nat{value}, duration{ms},
// text{value}, member{name}, ref{name}, list{items}; a Decimal is the member named by its
// canonical numeral, a Map the list of its [key, value] lists. An answer is decoded by the types the
// program declares for it (decodeAnswer), a field of the type Value as the tagged value it is, and a
// draft gives each field its tagged value (draftOf, tagged). The service API takes the tagged values in
// both directions (args, out and values; a plain JSON argument is refused with 400), and an absent
// option is left out. Naturals reach 2^63 - 1, so parseJson and stringifyJson keep them exact.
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
//
// Graphs (records/console-design.md D121 to D125). The writer draws a state machine's graph known when
// the page is built, placed by the layout library; an SVG element whose binding holds `marks` takes
// the live marks (markGraph): the current node by its id (data-node), the enabled transitions, those
// whose guard is undecided or failed (D168) and the one the last step took by the indices each edge
// holds (data-transitions), as classes, ARIA states and an edge's name, moving nothing; an index in
// two of enabled, maybe and failing is refused by name. The legend beside the drawing lists the marks
// a node or an edge carries. An SVG whose binding holds `graph` draws a graph known at run time alone
// (placeGraph): whenever its value changes, the runtime clones a node, an edge, a label's line and
// an arrowhead from the template of parts beside it, measures each label in the face the browser
// sets, has ui-layout's wasm module place the graph (its glue graph.mjs and graph.wasm in the site's
// root directory beside this file, cir's wasm writer in library mode, loaded when a page first needs
// it) and sets the geometry from the positions; it holds no layout rule. A label the browser sets no
// wider than nothing is no label, zero by zero. A graph whose SVG is not rendered, in the panel of a
// tab not chosen or outside the page, is placed when it is, as a ResizeObserver sees its box appear
// (D167). When it cannot place the graph, the paragraph beside it shows the IR's message `layout`
// with the reason.
//
// Code editor and code view (records/console-design.md D129 to D136). A CodeEditor's draft is the
// text of its textarea, read as a text field's. Its binding names the live list of its markers,
// studio's diagnostics of spec's: each a severity, a message and a place whose range runs from a line
// and column to an end line and end column, both from 1, columns in code points as spec counts the
// place of a diagnostic, the end excluded (editorMarkers); a marker of another file than the one the
// editor names is not drawn. The editor draws them over the text in an overlay hidden from assistive
// technology, in its gutter and as the list of their messages (editorLines, markerText), cloning the
// writer's templates; each item of the list selects its range (markerSelection, by UTF-16 offsets).
// Given lines of runs with spec's highlight classes (codeLines), the overlay draws the text in the
// theme's color of each class, a class without one plain, on each line whose runs hold its text. A
// CodeView shows such lines read only, with the same gutter, marks and list. New markers, lines and
// text redraw only what changed, never the textarea's text, caret or scroll position. Where the
// author opts in, Tab inserts spaces to the next multiple of four columns (indentation), and Escape,
// then Tab, moves on. A TextField or a CodeEditor given a first text from the data takes it while
// the person has not edited the draft, and after never (draftStep); while the data's text differs
// from the one the draft started from, its note says so in the IR's words (draftChanged).

export const POLL_MS = 2000

const MAX_NATURAL = 9223372036854775807n
const MAX_SAFE = BigInt(Number.MAX_SAFE_INTEGER)
const DECIMAL_ONE = 1000000000n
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

// A trace can hold a mask, even inside a composite. Never print data attached
// to an invalid mask when reporting a malformed response.
function hasSecretMarker(value) {
  return value !== null && typeof value === "object" &&
    (value.kind === "secret" || Object.values(value).some(hasSecretMarker))
}

function show(value) {
  try {
    if (hasSecretMarker(value)) return "<secret>"
    return stringifyJson(value) ?? String(value)
  } catch {
    return "?"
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
// records/console-design.md D144): spec-model/1 unless it says spec-model/2, so a page may read a
// service of one model and a simulation of the other. A value of spec-model/2 is one of contracts
// §1 (spec-model/2, Values): bool, int (natural for a Natural, G17), number, decimal, string,
// octets (canonical base64url), a secret mask, duration (seconds as a decimal numeral, G9),
// time, a member with its enum's type and its
// payload, record, list, map, null (the known absent value) and ref; JSON null in its place is a
// value nobody knows, which the page shows as the text its IR gives (`unknown` of the program,
// ui::Page.unknownText). Its canonical text is contracts §1's (spec-model/2, Canonical text). A
// value of the other model is refused by name.

export const MODEL1 = "spec-model/1"
export const MODEL2 = "spec-model/2"
const MIN_INT = -9223372036854775808n
const MAX_INT = 9223372036854775807n
const NUMERAL2 = /^-?[0-9]+(\.[0-9]+)?$/
// The last character must carry zeroes in all its unused bits (spec-model/2).
const OCTETS2 = /^(?:[A-Za-z0-9_-]{4})*(?:[A-Za-z0-9_-][AQgw]|[A-Za-z0-9_-]{2}[AEIMQUYcgkosw048])?$/
const BARE_KEY = /^[A-Za-z_][A-Za-z0-9_]*$/
const KEYS2 = {
  bool: ["value"], int: ["value", "natural"], number: ["value"], decimal: ["value"], string: ["value"],
  octets: ["value"], secret: [], duration: ["seconds"], time: ["ms"], member: ["type", "name", "payload"], record: ["type", "fields"],
  list: ["items"], map: ["entries"], null: [], ref: ["name"],
}
const ESCAPES2 = {"\\": "\\\\", '"': '\\"', "\n": "\\n", "\r": "\\r", "\t": "\\t", "\0": "\\0", "\f": "\\f"}

/**
 * A value of spec-model/2 nobody knows (JSON null in its place, or none where an instance of a system
 * lacks what the page reads of it), shown as the page's unknown text. What a path reads of it is as
 * unknown as it is.
 */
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
  if (!isRecord(value) || typeof value.kind !== "string" || !Object.hasOwn(KEYS2, value.kind)) throw new ValueError(`${what}: ${show(value)} is no value of ${MODEL2}`)
  if (value.kind === "secret" && Object.keys(value).length !== 1) throw new ValueError(`${what}: a secret mask carries no data`)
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
    case "octets":
      if (typeof value.value !== "string" || !OCTETS2.test(value.value)) throw new ValueError(`${what}: octets require canonical base64url`)
      break
    case "duration":
      if (typeof value.seconds !== "string" || !NUMERAL2.test(value.seconds)) throw new ValueError(`${what}: ${show(value)} holds no numeral of seconds`)
      break
    case "time": whole(value.ms, what, -MAX_INT, MAX_INT); break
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
    case "octets": return '"' + v.value + '"'
    case "secret": return "<secret>"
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

/** The tagged value of spec-model/2 of a runtime value a draft holds. */
function tagged2(value, what) {
  if (value instanceof Tagged) {
    if (hasSecretMarker(value.value)) throw new ValueError(`${what}: a secret mask is display only`)
    return value.model === MODEL2 ? value.value : model2Of(value.value, what)
  }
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

/** A way up to the site's root directory: "" or "../" once per directory. */
const ROOT = /^(\.\.\/)*$/

/** An address on the page's server, "/" or whole segments between slashes: no other host, no way up. */
const ADDRESS = /^\/((?!\.{1,2}\/)[A-Za-z0-9._~-]+\/)*$/

/** The scheme of an absolute URL (RFC 3986 §3.1), which a relative path never begins with. */
const SCHEME = /^[A-Za-z][A-Za-z0-9+.-]*:/

/**
 * GET and POST on relative paths, `root` before each: a way up, "../" per directory, or an address
 * on the page's server (records/console-design.md D216). Each answers the parsed JSON of a 2xx answer.
 * `options` may add `headers` and an abort `signal`. A path that is no relative reference, a rooted
 * one, another host's or one with a scheme, is refused: the page calls only its own origin.
 */
export function client(fetch, root = "") {
  if (typeof root !== "string" || !(ROOT.test(root) || ADDRESS.test(root))) {
    throw new ValueError(`${show(root)} is no way up to the site's root directory and no address on its server`)
  }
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
 * The fetch of a page that shows recorded answers (records/console-design.md D211): each request gets
 * the answer `answers` holds for its method and path, [status, body]; one without an answer fails as a
 * request no service took.
 */
export function recordedFetch(answers) {
  return async (path, {method}) => {
    const request = `${method} ${path}`
    if (!Object.hasOwn(answers, request)) throw Object.assign(new TypeError(`no answer is recorded for ${request}`), {unsent: true})
    const [status, body] = answers[request]
    return {ok: status < 300, status, text: async () => body}
  }
}

/**
 * The times a page measures of itself (records/console-design.md D212) on `clock`, the browser's
 * performance API: `rendered` counts a render of an answer that began at `began` and calls `changed`;
 * `read` gives them as a ui::PageTimes, a time that is not known yet absent.
 */
export function pageTimes(clock, changed) {
  let first, last
  let renders = 0
  const ms = time => time?.toFixed(1)
  return {
    now: () => clock.now(),
    rendered(began) {
      const end = clock.now()
      first ??= end
      last = end - began
      renders += 1
      changed()
    },
    read() {
      const load = clock.getEntriesByType("navigation")[0]?.loadEventEnd || undefined
      return {load: ms(load), firstRender: ms(first), lastRender: ms(last), renders}
    },
  }
}

/**
 * Calls `load` now and `every` ms after each load ends (never again when `every` is null), giving
 * its result to `onData` and a failure to `onError`. Loads never overlap: a reload asked for during
 * one runs once after it, unless `stop` came first. `ended` waits for the load at hand and the one
 * asked for after it. `timers` holds setTimeout and clearTimeout.
 *
 * Live updates: a served API that exposes GET /_events (text/event-stream, `id: <n>` and
 * `data: <step-json>`) is followed with the browser's EventSource, which resumes with Last-Event-ID
 * itself. Each committed event refreshes the query at once and the polling timer is not set while
 * the source is open; the timer is only the fallback when SSE is unavailable or was not configured.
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
      schedule()
    })
    return running
  }
  function schedule() {
    if (started && every !== null && !liveUpdates.active) {
      timer = timers.setTimeout(() => { timer = null; reload() }, every)
    }
  }
  const release = liveUpdates.follow({
    connected(value) {
      if (value) cancel()
      else if (started && running === null) schedule()
    },
    refresh() {
      if (started) reload()
    },
  })
  return {
    start() {
      if (started) return running ?? Promise.resolve()
      started = true
      return reload()
    },
    stop() {
      started = false
      again = false
      release()
      cancel()
    },
    reload,
    ended: () => running ?? Promise.resolve(),
  }
}

/**
 * The page's live-update source: when the browser offers EventSource and the page is served by an
 * API that exposes GET /_events (text/event-stream), its committed events refresh each query right
 * away. The browser sends Last-Event-ID from the last `id:` it heard on reconnect, so the stream
 * resumes after the event the page last saw. Without SSE, or while it is down, `active` is false
 * and the queries fall back to their polling timers.
 */
const liveUpdates = (() => {
  let active = false
  const watchers = new Set()
  const connected = value => {
    if (active === value) return
    active = value
    for (const watch of [...watchers]) watch.connected(value)
  }
  if (typeof EventSource === "function") {
    const source = new EventSource('/_events')
    source.addEventListener("open", () => connected(true))
    source.addEventListener("message", () => {
      connected(true)
      for (const watch of [...watchers]) watch.refresh()
    })
    source.addEventListener("error", () => connected(false))
  }
  return {
    get active() { return active },
    follow(watch) {
      watchers.add(watch)
      if (active) watch.connected(true)
      return () => watchers.delete(watch)
    },
  }
})()

// ---- The live program (schema ui-web/12) ---------------------------------------------------------

/** The schema of the live program this runtime fills the page from. */
export const SCHEMA = "ui-web/12"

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
 * value of contracts §1 as the service gives it, of any kind, of the model `model`, shown as a value
 * of its kind shows (a text of spec-model/1 or a string of spec-model/2 as it is, every other kind as
 * its canonical text in its model). A path reads two parts of its model JSON (records/console-design.md
 * D117): `kind`, the text naming its kind, and `items`, the items of a list as values again, absent
 * for every other kind (taggedPart). It equals a value of another type by its kind, as contracts §3
 * evaluates it (plainOf).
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

/**
 * The plain form of the tagged value of `t` by its kind, as a value of another type compares with it
 * (contracts §1, The type Value; §3): a Boolean, a natural, a duration's milliseconds, a text, a
 * member, a list of values; a reference stays tagged, equal only to a reference. Of spec-model/2 a
 * Boolean, an int as its whole number, a string as its text, a member and a list of values; every
 * other kind stays tagged, equal only to a value of its model and kind.
 */
function plainOf(t) {
  const v = t.value
  if (t.model === MODEL2) {
    switch (v.kind) {
      case "bool":
      case "string": return v.value
      case "int": return small(BigInt(v.value))
      case "member": return new Member(v.name, v.type)
      case "list": return v.items.map(item => new Tagged(item, MODEL2))
      default: return t
    }
  }
  switch (v.kind) {
    case "bool":
    case "nat":
    case "text": return v.value
    case "duration": return v.ms
    case "member": return new Member(v.name)
    case "list": return v.items.map(item => new Tagged(item))
    default: return t
  }
}

/** Whether a tagged value shows as its text, as a text does: a text of spec-model/1, a string of spec-model/2. */
function textual(t) {
  return t.value.kind === (t.model === MODEL2 ? "string" : "text")
}

/** The part `field` of the tagged value of `t` a path reads: its `kind`, and the `items` of a list. */
function taggedPart(t, field) {
  if (field === "kind") return t.value.kind
  if (field === "items" && t.value.kind === "list") return t.value.items.map(item => new Tagged(item, t.model))
  return undefined
}

/** Equality of contracts §3: unknown (undefined) when either side is absent, false across kinds. */
export function same(a, b) {
  // A trace mask contains no value on which to decide equality.
  if ((a instanceof Tagged && hasSecretMarker(a.value)) || (b instanceof Tagged && hasSecretMarker(b.value))) return undefined
  const ka = kindOfValue(a)
  const kb = kindOfValue(b)
  if (ka === undefined || kb === undefined) return undefined
  if ((ka === "value") !== (kb === "value")) {
    const [t, other] = ka === "value" ? [a, b] : [b, a]
    const plain = plainOf(t)
    return plain instanceof Tagged ? false : same(plain, other)
  }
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
  if (value instanceof Unknown) return value
  if (value instanceof Map) return value.get(field)
  if (value instanceof Tagged) return taggedPart(value, field)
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
  // A decimal literal is its canonical numeral and a duration literal its milliseconds, as a field
  // of Decimal and of Duration of spec-model/1 holds them (records/console-design.md D148).
  if (Object.hasOwn(expr, "dec")) {
    if (typeof expr.dec !== "string" || decimal(expr.dec, "a literal") !== expr.dec) throw new ValueError(`not an expression of ${SCHEMA}: ${show(expr)}`)
    return expr.dec
  }
  if (Object.hasOwn(expr, "dur")) return natural(expr.dur, "a literal")
  if (Object.hasOwn(expr, "m")) return new Member(expr.m)
  if (Object.hasOwn(expr, "none")) return undefined
  if (Object.hasOwn(expr, "eq")) return equalAs(evaluate(expr.eq[0], env), evaluate(expr.eq[1], env), kindOfExpr(expr))
  if (Object.hasOwn(expr, "ne")) {
    const s = equalAs(evaluate(expr.ne[0], env), evaluate(expr.ne[1], env), kindOfExpr(expr))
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
  if (Object.hasOwn(expr, "count")) {
    return Array.isArray(expr.count)
      ? countOf(itemsOf(expr.count[0], env), evaluate(expr.count[1], env), kindOfExpr(expr))
      : count(evaluate(expr.count, env))
  }
  for (const op of ORDERS) {
    if (Object.hasOwn(expr, op)) {
      const c = order(evaluate(expr[op][0], env), evaluate(expr[op][1], env), kindOfExpr(expr))
      return c === undefined ? undefined : HOLDS[op](c)
    }
  }
  throw new ValueError(`not an expression of ${SCHEMA}: ${show(expr)}`)
}

const ORDERS = ["lt", "le", "gt", "ge"]
const HOLDS = {lt: c => c < 0, le: c => c <= 0, gt: c => c > 0, ge: c => c >= 0}
const KINDS = ["decimal", "duration"]

/** The kind a comparison compares, its `of` (D148): a decimal, a duration, or none, by the values' own. */
function kindOfExpr(expr) {
  if (expr.of === undefined) return undefined
  if (!KINDS.includes(expr.of)) throw new ValueError(`not an expression of ${SCHEMA}: ${show(expr)}`)
  return expr.of
}

const NUMERAL = /^(-?)([0-9]+)(?:\.([0-9]+))?$/
const DECIMAL_NAME = /^[0-9]+\.[0-9]+$/

/** The order of two decimal numerals, signed and of any length, compared exactly: -1, 0 or 1. */
function numeralOrder(a, b) {
  const [, sa, wa, fa = ""] = NUMERAL.exec(a)
  const [, sb, wb, fb = ""] = NUMERAL.exec(b)
  const width = Math.max(fa.length, fb.length)
  const x = BigInt(wa + fa.padEnd(width, "0")) * (sa ? -1n : 1n)
  const y = BigInt(wb + fb.padEnd(width, "0")) * (sb ? -1n : 1n)
  return x < y ? -1 : x > y ? 1 : 0
}

/**
 * A value read as the kind `of` (D148), as a decimal numeral: a decimal of either model, the
 * canonical numeral of a field of Decimal or of a literal, the member of spec-model/1 its numeral
 * names, the decimal of spec-model/2, tagged or not; a duration as its seconds, from the
 * milliseconds of a field of Duration of spec-model/1 or of a literal, the numeral of seconds of
 * spec-model/2 or a tagged duration of either model. Undefined for a value of another kind.
 */
function numeralOf(v, of) {
  if (v instanceof Tagged) {
    const t = v.value
    if (of === "decimal") {
      if (v.model === MODEL1) return t.kind === "member" && DECIMAL_NAME.test(t.name) ? t.name : undefined
      return t.kind === "decimal" ? t.value : undefined
    }
    if (t.kind !== "duration") return undefined
    return v.model === MODEL2 ? t.seconds : seconds(t.ms)
  }
  if (of === "duration" && (typeof v === "number" || typeof v === "bigint")) return seconds(v)
  return typeof v === "string" && NUMERAL.test(v) ? v : undefined
}

/**
 * The order of two values read as the kind `of`, exactly (D148): unknown (undefined) for an absent
 * value, one nobody knows or one of another kind.
 */
function orderAs(a, b, of) {
  const x = numeralOf(a, of)
  const y = numeralOf(b, of)
  return x === undefined || y === undefined ? undefined : numeralOrder(x, y)
}

/**
 * Equality of two values read as the kind `of` (D148): by their values, so `1.50` of spec-model/2
 * equals the decimal `1.5` and `1.5s` the duration of 1500 ms; unknown when either is absent or
 * nobody knows it, false for a value of another kind. Without `of`, contracts §3's `same`.
 */
function equalAs(a, b, of) {
  if (of === undefined) return same(a, b)
  if (kindOfValue(a) === undefined || kindOfValue(b) === undefined) return undefined
  const c = orderAs(a, b, of)
  return c === undefined ? false : c === 0
}

/**
 * The orderable kind and the exact value of a value: a natural, also a tagged one, and of
 * spec-model/2 an int, a whole number as a natural is; a tagged decimal of either model as its
 * numeral, and a tagged duration of either model as its seconds (D148).
 */
function orderable(v) {
  if (kindOfValue(v) === "nat") return ["nat", BigInt(v)]
  if (!(v instanceof Tagged)) return undefined
  if (v.model === MODEL2 && v.value.kind === "int") return ["nat", BigInt(v.value.value)]
  if (v.model === MODEL1 && v.value.kind === "nat") return ["nat", BigInt(v.value.value)]
  for (const kind of KINDS) {
    const numeral = numeralOf(v, kind)
    if (numeral !== undefined) return [kind, numeral]
  }
  return undefined
}

/**
 * The order of two values as contracts §3 orders them (records/console-design.md D141, D148): -1, 0
 * or 1 for two naturals, two decimals or two durations, compared exactly; unknown (undefined) for
 * any other pair, an absent value among them. `of`, a comparison's kind, reads both as a decimal or
 * a duration whatever their own form.
 */
export function order(a, b, of) {
  if (of !== undefined) return orderAs(a, b, of)
  const x = orderable(a)
  const y = orderable(b)
  if (x === undefined || y === undefined || x[0] !== y[0]) return undefined
  if (x[0] !== "nat") return numeralOrder(x[1], y[1])
  return x[1] < y[1] ? -1 : x[1] > y[1] ? 1 : 0
}

/**
 * `count` of contracts §3 (records/console-design.md D140): the number of items of a list, also of
 * a tagged one, or of entries of a map; unknown (undefined) for an absent value and any other kind,
 * and a list nobody knows gives a number nobody knows.
 */
export function count(value) {
  if (value instanceof Unknown) return value
  if (Array.isArray(value)) return value.length
  if (value instanceof Map) return value.size
  if (value instanceof Tagged && value.value.kind === "list") return value.value.items.length
  return undefined
}

/**
 * What a count of a value counts (records/console-design.md D178): the list a path reads, or where a
 * name before its end reads a list, what the fields after it read of each of its items.
 */
function itemsOf(expr, env) {
  if (!Object.hasOwn(expr, "p")) throw new ValueError(`not an expression of ${SCHEMA}: ${show(expr)}`)
  let value = env[expr.p[0]]
  let through = false
  for (const field of expr.p.slice(1)) {
    const list = through ? undefined : listOf(value)
    if (list !== undefined) {
      value = list.map(item => fieldOf(item, field))
      through = true
    } else value = through ? value.map(item => fieldOf(item, field)) : fieldOf(value, field)
  }
  return through || value instanceof Unknown ? value : listOf(value)
}

/** The items of a list, also of a tagged one; undefined for any other value. */
function listOf(value) {
  if (Array.isArray(value)) return value
  return value instanceof Tagged ? taggedPart(value, "items") : undefined
}

/** The number of `items` equal to `value`, as `count(list, value)` of contracts: unknown where an equality is. */
function countOf(items, value, of) {
  if (items === undefined || items instanceof Unknown) return items
  let n = 0
  for (const item of items) {
    const s = equalAs(item, value, of)
    if (s === undefined) return undefined
    if (s) n += 1
  }
  return n
}

/**
 * The text a run shows for a value: a tagged text of spec-model/1 or string of spec-model/2 as it is,
 * as a text shows, any other tagged value as its canonical text in its model, an unknown one of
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
    case "value": return textual(value) ? value.value.value : canonical(value.value, value.model)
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
    if (given === undefined || (given === null && field.type?.kind === "named" && field.type.name === "Option")) {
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
    // A decimal is a text in JSON (docs/numbers.md of spec): a reader of a JSON number may not keep its digits.
    case "Decimal":
      arity(type, 0, what)
      if (typeof json !== "string") throw new ValueError(`${what}: ${show(json)} is no decimal: an answer gives a Decimal as a text, such as "0.42"`)
      return decimal(json, what)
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

const named = (type, name) => type?.kind === "named" && type.name === name

/**
 * The runtime value of the tagged value `json` of spec-model/2 at a place declared as `type`
 * (records/console-design.md D227): a page reads it as it reads a field of any answer. JSON null is a
 * value nobody knows, and so is a field that the record lacks: the program that answers can be older
 * or newer than the page. A field that the type does not name stays unread. An int is exact and may
 * be below 0. A map with a text for each key is also a record, as a file of data gives one: there a
 * missing field takes its default.
 */
function decodeTagged(json, type, types, what, opts) {
  if (json === null || json === undefined) return new Unknown(opts.unknown)
  value2(json, what)
  return untagged(json, type, types, what, opts)
}

function untagged(v, type, types, what, opts) {
  const refused = () => new ValueError(`${what}: a ${v.kind} is no ${typeText(type)}`)
  if (type?.kind === "enum") {
    if (v.kind !== "member") throw refused()
    return new Member(member(v.name, type.members, what), v.type)
  }
  if (named(type, "Option")) return v.kind === "null" ? undefined : untagged(v, arity(type, 1, what)[0], types, what, opts)
  const kind = {Text: "string", Natural: "int", Bool: "bool", Decimal: "decimal"}[type?.name]
  if (kind !== undefined) {
    if (v.kind !== kind) throw refused()
    return kind === "int" ? small(BigInt(v.value)) : v.value
  }
  if (named(type, "Value")) return new Tagged(v, MODEL2)
  if (named(type, "List")) {
    if (v.kind !== "list") throw refused()
    const [item] = arity(type, 1, what)
    const items = v.items.map((x, i) => untagged(x, item, types, `${what} item ${i + 1}`, opts))
    return holdIdentities(items, item.name, declared(types, item.name), what)
  }
  const text = key => {
    if (key.kind !== "string") throw new ValueError(`${what}: the key ${text2(key)} is no text`)
    return key.value
  }
  if (named(type, "Map")) {
    if (v.kind !== "map") throw refused()
    const [, of] = arity(type, 2, what)
    return new Map(v.entries.map(e => [text(e.key), untagged(e.value, of, types, `${what} entry ${text2(e.key)}`, opts)]))
  }
  const decl = declared(types, type?.name)
  if (Array.isArray(decl?.members)) {
    if (v.kind !== "member") throw refused()
    return new Member(member(v.name, decl.members, what), v.type)
  }
  if (!Array.isArray(decl?.fields)) throw new ValueError(`${what}: the program declares no type ${typeText(type)}`)
  if (v.kind !== "record" && v.kind !== "map") throw refused()
  const given = new Map(v.kind === "record" ? v.fields.map(f => [f.field, f.value]) : v.entries.map(e => [text(e.key), e.value]))
  const record = {}
  for (const field of decl.fields) {
    const place = `${what} field ${field.name}`
    let value
    if (given.has(field.name)) value = untagged(given.get(field.name), field.type, types, place, opts)
    else if (v.kind === "record" || field.required) value = new Unknown(opts.unknown)
    else if (field.default !== undefined) value = decodeJson(field.default, field.type, types, place)
    if (value !== undefined) record[field.name] = value
  }
  return holdChecks(record, type.name, decl, what)
}

/**
 * What a page reads of the instance `json` of the system `name`, as its service answers it (spec
 * docs/build.md §5.1, spec-service/4): each name of `decl.fields` from its part, `params`, `state` or
 * `lets`, by its declared type (records/console-design.md D227). A name without a value, and a let
 * whose evaluation stopped, is unknown; the rest of the answer stays unread.
 */
function decodeSystem(json, name, decl, types, opts) {
  if (!isRecord(json) || typeof json.name !== "string") throw new ValueError(`${name}: ${show(json)} is no instance of a system`)
  if (json.type !== name) throw new ValueError(`${name}: the instance ${show(json.name)} is one of ${show(json.type)}`)
  const record = {}
  for (const {name: field, type, of} of decl.fields) {
    const part = json[of]
    if (part !== undefined && !isRecord(part)) throw new ValueError(`${name}: the ${of} ${show(part)} are no values by name`)
    const given = part !== undefined && Object.hasOwn(part, field) ? part[field] : null
    const value = decodeTagged(given, type, types, `${name} ${field}`, opts)
    if (value !== undefined) record[field] = value
  }
  return record
}

/**
 * The answer `json` of a use by its answer type `type`: `T` or `List<T>`, T a record type of the
 * program's `types`; a record of it may carry the keys `unread` beside its fields, the use's. T can be
 * a system, of which a service answers one instance.
 */
export function decodeAnswer(types, type, json, unread = [], opts = {}) {
  const list = /^List<(.+)>$/.exec(type)
  const name = list ? list[1] : type
  const decl = declared(types, name)
  if (!Array.isArray(decl?.fields)) throw new ValueError(`the program declares no record type ${name}`)
  if (decl.system) return decodeSystem(json, name, decl, types, opts)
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

const INTEGER_ENTRY = /^-?[0-9]+$/

/**
 * The whole number (contracts §1, spec-model/2: an `int`) a person typed as digits, optionally after
 * a minus (`-12`, `007` is 7, `-0` is 0), from -9223372036854775808 to 9223372036854775807, as a
 * bigint, exact at every size (records/console-design.md D145). Any other entry is an EntryProblem of
 * its case: `empty`, `malformed` (a sign other than one leading minus, a point, an exponent, a
 * space), `below` or `above` (with the `limit`), each with the `entry` as a JSON text. The digits are
 * never read as a JavaScript number.
 */
export function integerEntry(text) {
  if (typeof text !== "string" || text === "") throw new EntryProblem("empty")
  if (!INTEGER_ENTRY.test(text)) throw new EntryProblem("malformed", {entry: show(text)})
  const n = BigInt(text)
  if (n < MIN_INT) throw new EntryProblem("below", {entry: show(text), limit: `${MIN_INT}`})
  if (n > MAX_INT) throw new EntryProblem("above", {entry: show(text), limit: `${MAX_INT}`})
  return n
}

const ENTRIES = {int: integerEntry, decimal: decimalEntry, duration: durationEntry}

/** The kinds of the entry controls (records/console-design.md D77), whose values are their entries'. */
const CONTAINERS = new Set(["option", "list", "map"])

/**
 * The message of a control {label, kind, value, messages} whose entry its kind does not take, as
 * draftOf would refuse it: the IR's message of the case (`messages`, records/console-design.md D83)
 * filled with the label and the case's values; "" when it holds. The runtime checks a whole
 * number's, a decimal's and a duration's entry; the browser checks a natural's digits and a
 * member's selection.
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
 * the text, "nat" its digits as a natural (absent when empty), "int" its entry as the tagged int of
 * spec-model/2, its bigint exact (D145), "decimal" its entry as the tagged decimal, "duration" its
 * entry as the tagged duration, "bool" whether it is checked, "member" the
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
      case "int": draft[c.name] = new Tagged({kind: "int", value: entry(() => integerEntry(c.value))}, MODEL2); break
      case "decimal": draft[c.name] = new Tagged({kind: "member", name: entry(() => decimalEntry(c.value))}); break
      case "duration": draft[c.name] = new Tagged({kind: "duration", ms: entry(() => durationEntry(c.value))}); break
      case "bool": draft[c.name] = Boolean(c.checked); break
      case "member": if (c.checked) draft[c.name] = new Member(c.value, c.closedSet || undefined); break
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
    case "value":
      // A value of spec-model/2, such as an IntegerField's int, which spec-model/1 has not (D145).
      if (value.model !== MODEL1) throw new ValueError(`${what}: ${show(value.value)} is a value of ${value.model}, which a use of ${MODEL1} does not take`)
      return value.value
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
 * tagged values (a form's draft) or one tagged value. The path is `own`, the call's own path, when
 * the call gives one (a use whose plan takes a whole path, records/console-design.md D160), else the
 * use's.
 */
export function buildRequest(use, args, own) {
  const given = own ?? use.path
  if (given === undefined) throw new ValueError("the use names no path and its call gives none")
  const parts = typeof given === "string" ? [given] : given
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
  const time = keyExpired(e) ? apiError(e).time : undefined
  return typeof time === "number" && Number.isSafeInteger(time) && time >= 0 ? time - now : undefined
}

/** The API's error body {code, error, ...} of a failed request; undefined for any other failure. */
function apiError(e) {
  if (!(e instanceof HttpError)) return undefined
  try {
    const json = parseJson(e.body ?? "")
    return isRecord(json) && typeof json.code === "string" && typeof json.error === "string" ? json : undefined
  } catch {
    return undefined
  }
}

const keyExpired = e => e.status === 422 && apiError(e)?.code === "key-expired"

/**
 * Whether the page does not know what became of a failed request (records/console-design.md D208): no
 * answer arrived, the answer says so (`effect` "unknown"), or a 502, 503 or 504 came without the
 * API's error body, as a gateway sends it. A request to a run that is not running was never sent
 * (notRunning), so nothing became of it.
 */
export function outcomeUnknown(e) {
  if (e.unsent) return false
  if (!(e instanceof HttpError)) return ![ValueError, EntryError, SyntaxError].some(known => e instanceof known)
  const body = apiError(e)
  return body ? body.effect === "unknown" : e.status >= 502 && e.status <= 504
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
    const json = apiError(e)
    if (json) return {code: "http", values: {status: e.status, code: json.code, error: json.error.slice(0, 200)}}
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
  const json = apiError(e)
  if (json?.code !== "run-error") return ""
  const run = isRecord(json.runError) ? json.runError.code : json.runError
  return typeof run === "string" ? run : ""
}

/**
 * The next state of a FormScope (.model/live.spec) on {event: "submit"}, {event: "answered",
 * data, note?}, {event: "failed", error, runError?, note?} or {event: "dispose"}: {refused: "Busy"}
 * for a submission while one is pending, null when the machine takes no such step (an answer after
 * disposal). `runError` is the run error's code of a failure that is one, else ""; `note` the form's
 * message of a kept request (D208), else "".
 */
export function formStep(state, step) {
  const phase = state.phase.name
  switch (step.event) {
    case "submit":
      if (phase === "Pending") return {refused: "Busy"}
      return phase === "Disposed" ? null : {...state, phase: new Member("Pending"), error: "", runError: "", note: ""}
    case "answered":
      return phase === "Pending" ? {...state, phase: new Member("Answered"), answer: step.data, note: step.note ?? ""} : null
    case "failed":
      return phase === "Pending" && step.error
        ? {...state, phase: new Member("Failed"), error: step.error, runError: step.runError ?? "", note: step.note ?? ""}
        : null
    case "dispose":
      return phase === "Disposed" ? null : {...state, phase: new Member("Disposed")}
  }
  return null
}

// ---- Code editor and code view (records/console-design.md D129 to D136) ----

/** How grave each severity of a marker is, by its name as spec writes it (contracts §8). */
const GRAVITY = {note: 1, warning: 2, error: 3}
const BY_GRAVITY = [null, "note", "warning", "error"]

/** The columns of the indentation the Tab key inserts where it indents (D131): to the next multiple. */
const INDENT = 4

/** The characters as a person sees them, grapheme clusters (UAX #29), whose parts a mark never splits. */
const GRAPHEMES = new Intl.Segmenter(undefined, {granularity: "grapheme"})

/**
 * A highlight class a run's element takes (D135): a lowercase name, spec's (keyword, type, ...), whose
 * color the theme's token `syntax-<class>` gives; a class the theme has no token of shows as plain
 * code, and any other text is no class.
 */
const CLASS = /^[a-z][a-z0-9-]*$/

/** A line or a column of a marker: a natural from 1, as a number; one above 2^53 - 1 lies past any text. */
function placeNumber(value, what) {
  const n = typeof value === "bigint" ? (value > MAX_SAFE ? Number.MAX_SAFE_INTEGER : Number(value)) : value
  if (!Number.isSafeInteger(n) || n < 1) throw new ValueError(`${what}: ${show(value)} is no natural from 1`)
  return n
}

/**
 * The markers a code editor or a code view draws, from the value of its binding: a list of ui::Marker,
 * or of records of its fields, as decodeAnswer decodes studio's diagnostics (D134): {severity,
 * message, span: {file, at: {line, column, endLine, endColumn}}}. Each drawn marker is {from: {line,
 * column}, to: {line, column}, severity, message}, `severity` "error", "warning" or "note". A marker
 * without a span or without a range (its file could not be read), and one whose span names another
 * file than `file`, when the editor names one, is not drawn. An absent list holds none. A marker of
 * another shape, another severity, a place before line or column 1 and a range that ends before it
 * starts fail by name, before the editor changes.
 */
export function editorMarkers(value, file) {
  if (value === undefined) return []
  if (!Array.isArray(value)) throw new ValueError(`the markers ${show(value)} are no list`)
  const out = []
  value.forEach((m, i) => {
    const what = `marker ${i + 1}`
    if (!isRecord(m)) throw new ValueError(`${what}: ${show(m)} is no marker`)
    if (!Object.hasOwn(GRAVITY, m.severity)) throw new ValueError(`${what}: the severity ${show(m.severity)} is none of error, warning, note`)
    if (typeof m.message !== "string") throw new ValueError(`${what}: ${show(m.message)} is no message`)
    if (m.span === undefined) return
    if (!isRecord(m.span)) throw new ValueError(`${what}: ${show(m.span)} is no place`)
    if (typeof m.span.file !== "string") throw new ValueError(`${what}: ${show(m.span.file)} names no file`)
    if ((file !== undefined && m.span.file !== file) || m.span.at === undefined) return
    const at = m.span.at
    if (!isRecord(at)) throw new ValueError(`${what}: ${show(at)} is no range`)
    const from = {line: placeNumber(at.line, `${what} line`), column: placeNumber(at.column, `${what} column`)}
    const to = {line: placeNumber(at.endLine, `${what} endLine`), column: placeNumber(at.endColumn, `${what} endColumn`)}
    if (to.line < from.line || (to.line === from.line && to.column < from.column)) {
      throw new ValueError(`${what}: its range ends before it starts`)
    }
    out.push({from, to, severity: m.severity, message: m.message})
  })
  return out
}

/**
 * The lines of code a code view shows and a code editor highlights, from the value of their binding:
 * a list of ui::CodeLine, or of records of its fields, as decodeAnswer decodes studio's lines (D135):
 * each line the list of its runs {text, class}, `class` a text or null; absent, there are none. A
 * line or a run of another shape, and a run that holds a line break, fail by name.
 */
export function codeLines(value) {
  if (value === undefined) return undefined
  if (!Array.isArray(value)) throw new ValueError(`the lines ${show(value)} are no list`)
  return value.map((line, i) => {
    const what = `line ${i + 1}`
    if (!isRecord(line) || !Array.isArray(line.runs)) throw new ValueError(`${what}: ${show(line)} is no line of runs`)
    return line.runs.map((run, k) => {
      if (!isRecord(run) || typeof run.text !== "string") throw new ValueError(`${what} run ${k + 1}: ${show(run)} is no run`)
      if (run.text.includes("\n")) throw new ValueError(`${what} run ${k + 1}: a run holds no line break`)
      return {text: run.text, class: typeof run.class === "string" && CLASS.test(run.class) ? run.class : null}
    })
  })
}

/** The text of lines of runs (codeLines): each line its runs' texts, the lines joined by line feeds. */
export function codeText(lines) {
  return lines.map(runs => runs.map(r => r.text).join("")).join("\n")
}

/**
 * The lines of a code editor's or a code view's text as its overlay and its gutter draw them (D130,
 * D135), `text` split at each line feed, `markers` as editorMarkers gives them and `classes`, when
 * given, the lines of runs codeLines gives: each line {segments, severity}, its segments in order,
 * each {text, severity, class?} a run of its characters under the gravest marker over them, or
 * under none (severity null), in one highlight class (`class`, left out for none), and last, where
 * a marker reaches past the line's last character, {text: "", severity, end: true}; `severity` the
 * gravest marker on the line, or null. Lines and columns count from 1, columns in code points, as
 * spec counts the place of a diagnostic. A range covers its characters from `from` up to `to`,
 * excluded, and the end of each line it goes past; an empty range the character at `from`; a range
 * past a line's last character the line's end; a range below the text's last line the end of that
 * line. A mark covers whole characters as a person sees them: the code points of a grapheme cluster
 * (an emoji with its modifier, a letter with its combining accent) take the gravest marker over any
 * of them, so the overlay never draws a cluster in two pieces, which would draw it otherwise than
 * the textarea does. A line takes the classes of its runs only while the runs hold its text, so a
 * line the person changed since the data shows plain until the data has it.
 */
export function editorLines(text, markers, classes) {
  const lines = text.split("\n").map((line, i) => {
    const chars = Array.from(line)
    const runs = classes?.[i]
    const kinds = new Array(chars.length).fill(null)
    if (runs && runs.map(r => r.text).join("") === line) {
      let at = 0
      for (const run of runs) {
        const n = Array.from(run.text).length
        kinds.fill(run.class, at, at + n)
        at += n
      }
    }
    return {line, chars, kinds, ranks: new Array(chars.length).fill(0), end: 0}
  })
  const mark = (index, start, end, rank) => {
    const line = lines[index]
    const n = line.chars.length
    for (let i = Math.min(start, n); i < Math.min(end, n); i++) line.ranks[i] = Math.max(line.ranks[i], rank)
    if (end > n) line.end = Math.max(line.end, rank)
  }
  for (const {from, to, severity} of markers) {
    const rank = GRAVITY[severity]
    if (from.line > lines.length) {
      mark(lines.length - 1, Infinity, Infinity, rank)
    } else if (from.line === to.line && from.column === to.column) {
      mark(from.line - 1, from.column - 1, from.column, rank)
    } else {
      for (let l = from.line; l <= Math.min(to.line, lines.length); l++) {
        mark(l - 1, l === from.line ? from.column - 1 : 0, l === to.line ? to.column - 1 : Infinity, rank)
      }
    }
  }
  return lines.map(({line, chars, kinds, ranks, end}) => {
    let at = 0
    for (const {segment} of GRAPHEMES.segment(line)) {
      const n = Array.from(segment).length
      if (n > 1) ranks.fill(Math.max(...ranks.slice(at, at + n)), at, at + n)
      at += n
    }
    const segments = []
    let gravest = end
    for (let i = 0; i < chars.length;) {
      let j = i
      while (j < chars.length && ranks[j] === ranks[i] && kinds[j] === kinds[i]) j++
      const s = {text: chars.slice(i, j).join(""), severity: BY_GRAVITY[ranks[i]]}
      if (kinds[i] !== null) s.class = kinds[i]
      segments.push(s)
      gravest = Math.max(gravest, ranks[i])
      i = j
    }
    if (end) segments.push({text: "", severity: BY_GRAVITY[end], end: true})
    return {segments, severity: BY_GRAVITY[gravest]}
  })
}

/**
 * A step of the draft of a field that takes its first text from the data (D136): `state` {data, base,
 * edited}, the data's last text, the text the draft last took from it and whether the person has
 * edited it since; `step` {event: "data", text, draft}, the data's text (undefined while absent) as a
 * poll brings it and the field's text, or {event: "input", draft}, the field's text after the person
 * edits it. Answers {state, take}, `take` the text the field takes, where it takes one. The draft
 * takes the data's text while the person has not edited it; once edited, a poll never overwrites it,
 * and when the data comes to hold the draft's text, or the person's edits come to hold the data's,
 * the draft follows the data again.
 */
export function draftStep(state, step) {
  if (step.event === "data") {
    if (step.text === undefined) return {state}
    if (typeof step.text !== "string") throw new ValueError(`the first text ${show(step.text)} of a draft is no text`)
    if (!state.edited || step.draft === step.text) {
      const next = {state: {data: step.text, base: step.text, edited: false}}
      if (step.draft !== step.text) next.take = step.text
      return next
    }
    return {state: {...state, data: step.text}}
  }
  if (step.event === "input") {
    if (state.data !== undefined && step.draft === state.data) return {state: {data: state.data, base: state.data, edited: false}}
    return {state: {...state, edited: true}}
  }
  throw new ValueError(`a draft takes no step ${show(step.event)}`)
}

/** Whether the data's text changed under the person's draft (D136): edited, and the data no more the text it started from. */
export function draftChanged(state) {
  return state.edited && state.data !== undefined && state.data !== state.base
}

/**
 * The offset of the place {line, column} in `text` in UTF-16 code units, as a textarea's selection
 * counts it, the place counted as editorLines counts it: a column past its line's end is that end,
 * a line past the text's last line the text's end.
 */
export function textOffset(text, {line, column}) {
  let start = 0
  for (let l = 1; l < line; l++) {
    const next = text.indexOf("\n", start)
    if (next < 0) return text.length
    start = next + 1
  }
  const stop = text.indexOf("\n", start)
  let offset = start
  let at = 1
  for (const char of text.slice(start, stop < 0 ? text.length : stop)) {
    if (at >= column) break
    offset += char.length
    at++
  }
  return offset
}

/** The selection {start, end} of a marker's range in `text`, its `from` and its `to` by textOffset. */
export function markerSelection(text, marker) {
  const start = textOffset(text, marker.from)
  return {start, end: Math.max(start, textOffset(text, marker.to))}
}

/**
 * The text of a marker in the list of a code editor (D129): the IR's message `marker`, filled with
 * the IR's name of its severity, the line and column of its start and its message.
 */
export function markerText(messages, marker) {
  return message(messages, "marker", {
    severity: message(messages, marker.severity, {}),
    line: marker.from.line,
    column: marker.from.column,
    message: marker.message,
  })
}

/**
 * The indentation the Tab key inserts at the offset `start` of `text` where it indents (D131):
 * spaces up to the next column that is a multiple of INDENT, columns counted in code points from the
 * start of the line.
 */
export function indentation(text, start) {
  const column = Array.from(text.slice(text.lastIndexOf("\n", start - 1) + 1, start)).length
  return " ".repeat(INDENT - (column % INDENT))
}

const ATTRIBUTES = new Set(["id", "class", "role", "type", "name", "value", "for", "href", "pattern", "inputmode", "aria-label", "aria-labelledby", "aria-describedby", "aria-errormessage", "aria-pressed", "data-value", "data-closed-set", "min", "max", "low", "high", "optimum", "data-bar", "data-part"])
// A meter's range, parts and best value (records/console-design.md D105): an absent one is left out,
// as the writer leaves it out of a meter it knows.
const METER = new Set(["min", "max", "low", "high", "optimum"])
// The Boolean attributes of a control, and the state of an available disclosure, which the style
// sheet reads (data-available, records/console-design.md D173).
const BOOLEANS = new Set(["required", "checked", "disabled", "data-available"])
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

/**
 * The value of a bar or a part, `what`, in billionths: digits, optionally a point and one to nine
 * digits after it.
 */
function chartUnits(text, what) {
  const match = typeof text === "string" ? BAR_VALUE.exec(text) : null
  if (!match || BigInt(match[1]) > MAX_NATURAL) throw new ValueError(`the ${what}'s value ${show(text)} is no number`)
  return BigInt(match[1]) * DECIMAL_ONE + BigInt((match[2] ?? "").padEnd(9, "0"))
}

/**
 * The length of each bar of a list (records/console-design.md D107): its value's share of the
 * largest value, in percent with two digits after the point, rounded down; every bar is 0 when the
 * largest value is 0. This is the one rule, plain proportion to the largest value, which the writer
 * computes for a list it knows (bar_widths) and the runtime for a list it fills.
 */
export function barWidths(values) {
  const units = values.map(v => chartUnits(v, "bar"))
  const max = units.reduce((m, u) => u > m ? u : m, 0n)
  return units.map(u => {
    const hundredths = max === 0n ? 0n : u * 10000n / max
    return `${hundredths / 100n}.${String(hundredths % 100n).padStart(2, "0")}%`
  })
}

// What a drawing takes its measure from. One of a value nobody knows is left out.
const MEASURED = new Set(["data-bar", "data-part", "value", ...METER])

/** The Unknown that the parts of a text hold alone; undefined for any other parts. */
function unknownOf(parts, env) {
  if (!Array.isArray(parts) || parts.length !== 1 || !Object.hasOwn(parts[0], "x")) return undefined
  const value = evaluate(parts[0].x, env)
  return value instanceof Unknown ? value : undefined
}

// What stands for a drawing whose value nobody knows, by its element.
const UNKNOWN = new WeakMap()

/** Hides the drawing `el` and says after it that its value is `unknown`; without one it shows again. */
function sayUnknown(el, unknown) {
  let said = UNKNOWN.get(el)
  if (unknown === undefined) {
    if (!said) return
    said.remove()
    UNKNOWN.delete(el)
    el.hidden = false
    return
  }
  if (!said) {
    said = el.ownerDocument.createElement("span")
    said.className = "ui-unknown"
    UNKNOWN.set(el, said)
    el.after(said)
  }
  el.hidden = true
  if (said.textContent !== unknown.text) said.textContent = unknown.text
}

/**
 * Writes the length of each bar of the bar list `list` from the values its bars hold. One of a value
 * nobody knows has no length, and its text says so.
 */
function measureBars(list) {
  for (const fill of list.querySelectorAll(":scope > :not([data-bar]) .ui-bar-fill")) fill.style.width = "0"
  const bars = [...list.children].filter(li => li.hasAttribute("data-bar"))
  const widths = barWidths(bars.map(li => li.getAttribute("data-bar")))
  bars.forEach((li, i) => {
    const fill = li.querySelector(".ui-bar-fill")
    if (fill) fill.style.width = widths[i]
  })
}

const ZEROS = /\.?0+$/

/**
 * The arc of each part of a ring of length 100 (records/console-design.md D181), where it starts and
 * how long it is, each with two digits after the point: an arc ends where the values up to its own
 * end, their share of the sum rounded down, and starts where the one before it ends, so the arcs fill
 * the ring; each is empty when the sum is 0. This is the one rule, which the writer computes for a
 * ring it knows (ring::arcs) and the runtime for a ring it fills.
 */
export function ringArcs(values) {
  const units = values.map(v => chartUnits(v, "part"))
  const total = units.reduce((sum, u) => sum + u, 0n)
  const text = n => `${n / 100n}.${String(n % 100n).padStart(2, "0")}`
  let sum = 0n
  let from = 0n
  return units.map(u => {
    sum += u
    const to = total === 0n ? 0n : sum * 10000n / total
    const arc = {start: text(from), length: text(to - from)}
    from = to
    return arc
  })
}

/** The sum of a ring's values as a number is written, without trailing zeros after its point. */
export function ringTotal(values) {
  const sum = values.reduce((n, v) => n + chartUnits(v, "part"), 0n)
  const fraction = sum % DECIMAL_ONE
  const whole = String(sum / DECIMAL_ONE)
  return fraction === 0n ? whole : `${whole}.${String(fraction).padStart(9, "0")}`.replace(ZEROS, "")
}

/**
 * Draws the arcs of the ring `ring` and writes their sum from the parts its list holds. While nobody
 * knows the list, or the value of one part, the sum is unknown, and so is the share of each part.
 */
function drawRing(ring, unknown) {
  const parts = [...ring.querySelectorAll(":scope > .ui-ring-parts > :not(template)")]
  const track = ring.querySelector(".ui-ring-track")
  if (!parts.every(li => li.hasAttribute("data-part"))) {
    track.parentNode.replaceChildren(track)
    ring.querySelector(".ui-ring-sum").textContent = unknown
    return
  }
  const values = parts.map(li => li.getAttribute("data-part"))
  const arcs = ringArcs(values).map((arc, i) => {
    const circle = track.cloneNode()
    circle.setAttribute("class", "ui-ring-arc")
    circle.setAttribute("pathLength", "100")
    circle.setAttribute("stroke-dasharray", `${arc.length} 100`)
    circle.setAttribute("stroke-dashoffset", `-${arc.start}`)
    const tone = parts[i].getAttribute("data-tone")
    if (tone) circle.setAttribute("data-tone", tone)
    return circle
  })
  track.parentNode.replaceChildren(track, ...arcs)
  ring.querySelector(".ui-ring-sum").textContent = ringTotal(values)
}

const MEASURE = /^(-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)(ms|s)?$/
const DAY = /^([0-9]{4})-([0-9]{2})-([0-9]{2})(?:T([0-9]{2}):([0-9]{2}):([0-9]{2}(?:\.[0-9]+)?)(?:Z|([+-])([0-9]{2}):([0-9]{2})))?$/
// The box a line is drawn in, and the largest number it is drawn of: the difference of two is finite.
const COLUMNS = 200
const ROWS = 1000
const DASH = 6
const LARGEST = 1e300

/** The seconds of a date or of a time with its zone (RFC 3339) from the start of the calendar. */
function secondsOf(text) {
  const match = DAY.exec(text)
  if (!match) return undefined
  const [year, month, day, hours, minutes, seconds] = match.slice(1, 7).map(t => Number(t ?? 0))
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0)
  const long = month === 2 ? (leap ? 29 : 28) : [4, 6, 9, 11].includes(month) ? 30 : 31
  const [away, over] = [Number(match[8] ?? 0), Number(match[9] ?? 0)]
  if (month < 1 || month > 12 || day < 1 || day > long || hours > 23 || minutes > 59 || seconds >= 60 || away > 23 || over > 59) return undefined
  const east = (match[7] === "-" ? -1 : 1) * (away * 60 + over)
  // The year starts in March, so a leap day is its last one.
  const [y, m] = month > 2 ? [year, month - 3] : [year - 1, month + 9]
  const days = y * 365 + Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400) + Math.floor((153 * m + 2) / 5) + day
  return days * 86400 + (hours * 60 + minutes - east) * 60 + seconds
}

/** What a text measures, {kind, n}: a number, a duration in milliseconds or a time in seconds. */
function measured(text) {
  const seconds = secondsOf(text)
  if (seconds !== undefined) return {kind: "time", n: seconds}
  const match = MEASURE.exec(text)
  if (!match) return undefined
  const n = Number(match[1]) * (match[2] === "s" ? 1000 : 1)
  return Math.abs(n) <= LARGEST ? {kind: match[2] ? "duration" : "number", n} : undefined
}

/** The path of places [x, y] one after the other without a gap. */
function placesPath(places) {
  const kept = []
  let from = 0
  while (from < places.length) {
    let to = from
    let low = from
    let high = from
    while (to < places.length && places[to][0] === places[from][0]) {
      if (places[to][1] < places[low][1]) low = to
      if (places[to][1] > places[high][1]) high = to
      to++
    }
    for (const i of [from, low, high, to - 1].sort((a, b) => a - b)) {
      const last = kept.at(-1)
      if (!last || last[0] !== places[i][0] || last[1] !== places[i][1]) kept.push(places[i])
    }
    from = to
  }
  // A dash inside the box: a place alone has no length to see.
  if (kept.length === 1) return `M${Math.min(Math.max(kept[0][0] - DASH / 2, 0), COLUMNS - DASH)} ${kept[0][1]}h${DASH}`
  return kept.map((place, i) => `${i ? "L" : "M"}${place.join(" ")}`).join("")
}

/**
 * The line of a figure's past (records/console-design.md D219), of points {at, value}, each a text,
 * the value undefined where none was measured: its path, and of its values the first, the last, the
 * lowest and the highest as they are written, undefined when no point has a value. The points lie by
 * their time from the left edge to the right one and by their value from the bottom to the top;
 * equal values lie in the middle and points of one time at the right edge. A point without a value
 * ends the line, and the next one with a value starts it again; one alone is a dash. Of the points of
 * one column the line keeps the first, the lowest, the highest and the last. This is the one rule,
 * which the writer computes for points it knows (line::line) and the runtime for points it reads.
 */
export function linePath(points) {
  const kinds = {}
  const oneKind = (what, m, text) => {
    kinds[what] ??= {kind: m.kind, text}
    if (kinds[what].kind !== m.kind) throw new ValueError(`the points' ${what} ${show(kinds[what].text)} and ${show(text)} are of two kinds`)
  }
  const found = points.map(({at, value: text}) => {
    const time = measured(at)
    if (!time) throw new ValueError(`the point's time ${show(at)} is no number, no duration, no date and no time with its zone`)
    oneKind("times", time, at)
    if (text === undefined) return {at: time.n}
    const m = measured(text)
    if (!m || m.kind === "time") throw new ValueError(`the point's value ${show(text)} is no number and no duration`)
    oneKind("values", m, text)
    return {at: time.n, n: m.n, text}
  }).sort((a, b) => a.at - b.at)
  const known = found.filter(p => p.text !== undefined)
  if (known.length === 0) return {path: "", past: undefined}
  const lowest = known.reduce((l, p) => p.n < l.n ? p : l)
  const highest = known.reduce((h, p) => p.n > h.n ? p : h)
  const [start, end] = [found[0].at, found.at(-1).at]
  const column = at => end > start ? Math.round((at - start) / (end - start) * COLUMNS) : COLUMNS
  const row = n => highest.n > lowest.n ? ROWS - Math.round((n - lowest.n) / (highest.n - lowest.n) * ROWS) : ROWS / 2
  let path = ""
  let run = []
  for (const p of [...found, {}]) {
    if (p.text !== undefined) run.push([column(p.at), row(p.n)])
    else if (run.length > 0) {
      path += placesPath(run)
      run = []
    }
  }
  return {path, past: {first: known[0].text, last: known.at(-1).text, lowest: lowest.text, highest: highest.text}}
}

/**
 * The text of a span of `ms` milliseconds, a natural (records/console-design.md D221): its two largest
 * units, the smaller one whole. One that `runs` shows its whole seconds, which count on one by one;
 * one that ended also its milliseconds below a second and its tenths below ten. This is the one
 * rule, which the writer says for times it knows (time::span) and the runtime for those it reads.
 */
export function spanText(ms, runs) {
  const n = BigInt(ms)
  const seconds = n / 1000n
  const tenths = n / 100n % 10n
  if (!runs && n < 1000n) return `${n} ms`
  if (!runs && n < 10000n && tenths > 0n) return `${seconds}.${tenths} s`
  if (seconds < 60n) return `${seconds} s`
  if (seconds < 3600n) return `${seconds / 60n} min ${seconds % 60n} s`
  if (seconds < 86400n) return `${seconds / 3600n} h ${seconds / 60n % 60n} min`
  return `${seconds / 86400n} d ${seconds / 3600n % 24n} h`
}

const FIGURE = /^(-?)([0-9]+)(?:\.([0-9]{1,9}))?$/

/**
 * The figure `text` in billionths (records/console-design.md D222): digits, optionally a sign before
 * them and a point with at most 9 digits after them; undefined for another text and for a figure
 * beyond a Natural.
 */
export function figureUnits(text) {
  const match = typeof text === "string" ? FIGURE.exec(text) : null
  if (!match || BigInt(match[2]) > MAX_NATURAL) return undefined
  const units = BigInt(match[2]) * DECIMAL_ONE + BigInt((match[3] ?? "").padEnd(9, "0"))
  return match[1] ? -units : units
}

const size = units => units < 0n ? -units : units

/** A figure in billionths as a numeral: no zeros at the end of its fraction, and no point without one. */
export function figureNumeral(units) {
  const fraction = String(size(units) % DECIMAL_ONE).padStart(9, "0").replace(/0+$/, "")
  return `${units < 0n ? "-" : ""}${size(units) / DECIMAL_ONE}${fraction && `.${fraction}`}`
}

/**
 * The text of a figure in billionths: its thousands apart by a narrow no-break space, and with
 * `digits` that many after its point, a half rounded away from 0. This is the one rule, which the
 * writer says for figures it knows (figure::text) and the runtime for those it reads.
 */
export function figureText(units, digits) {
  const step = digits === undefined ? 1n : 10n ** BigInt(9 - digits)
  const rounded = (size(units) + step / 2n) / step * step
  const whole = String(rounded / DECIMAL_ONE).replace(/\B(?=(?:[0-9]{3})+$)/g, "\u202f")
  const all = String(rounded % DECIMAL_ONE).padStart(9, "0")
  const fraction = digits === undefined ? all.replace(/0+$/, "") : all.slice(0, digits)
  return `${units < 0n && rounded > 0n ? "-" : ""}${whole}${fraction && `.${fraction}`}`
}

/** What the figures `values` come to, `of` their `sum` or the `largest`; undefined without one. */
export function columnTotal(of, values) {
  if (values.length === 0) return undefined
  return values.reduce((held, v) => of === "sum" ? held + v : v > held ? v : held)
}

/**
 * The order of rows by what they hold in a column: the indices of `keys`, the largest first when
 * `down`. A figure comes before a text, a row without a key last in either direction, and rows of
 * equal keys keep the order they are given in.
 */
export function rowOrder(keys, down) {
  const texts = new Intl.Collator(undefined, {numeric: true})
  const compare = (a, b) => {
    if (typeof a !== typeof b) return typeof a === "bigint" ? -1 : 1
    const by = typeof a === "bigint" ? (a < b ? -1 : a > b ? 1 : 0) : texts.compare(a, b)
    return down ? -by : by
  }
  return keys.map((_, i) => i).sort((a, b) => {
    if (keys[a] === undefined || keys[b] === undefined) return (keys[a] === undefined) - (keys[b] === undefined) || a - b
    return compare(keys[a], keys[b]) || a - b
  })
}

// What a time shows in milliseconds, by its element: a column of times is sorted by it.
const TIMES = new WeakMap()
// Of a Cell with a total, what says it of the cells of its column; of a table, what counts its rows
// again; and of a table's body, what orders rows as its reader chose.
const TOTALS = new WeakMap()
const COUNTS = new WeakMap()
const SORTED = new WeakMap()

/** The text of a figure of `units` as `say` forms it, a duration in its own units. */
function sayUnits(units, say, duration, env) {
  if (duration) return spanText(units / DECIMAL_ONE, false)
  const unit = say.unit === undefined ? "" : partsText(say.unit, env)
  return `${figureText(units, say.digits)}${unit && `\u00a0${unit}`}`
}

/** Says the figure of the cell `el`, and the text for an unknown one when the data does not have it. */
function sayFigure(el, say, env) {
  const duration = say.duration !== undefined
  const value = evaluate(duration ? say.duration : say.number, env)
  const text = measuredText(value)
  const units = text === undefined ? undefined : figureUnits(text)
  if (text !== undefined && (units === undefined || duration && (units < 0n || units % DECIMAL_ONE !== 0n))) {
    throw new ValueError(`the ${duration ? "duration" : "number"} ${show(value)} of a cell is no ${duration ? "natural, its milliseconds" : "number"}`)
  }
  const numeral = units === undefined ? "" : figureNumeral(units)
  if (el.getAttribute("data-figure") !== numeral) el.setAttribute("data-figure", numeral)
  const said = units === undefined ? fill(say.unknown, {}) : sayUnits(units, say, duration, env)
  if (el.textContent !== said) el.textContent = said
}

/**
 * Says the total of the cell `el` of the figures in `cells`, the cells of its column in the rows
 * that show, and below it that it is the largest one and how many of them are unknown.
 */
function sayTotal(el, say, cells, env) {
  const figures = cells.map(cell => cell?.getAttribute("data-figure") ?? null).filter(figure => figure !== null)
  const values = figures.filter(figure => figure !== "").map(figureUnits)
  const total = columnTotal(el.getAttribute("data-total"), values)
  const missing = total === undefined ? 0 : figures.length - values.length
  const said = [total === undefined ? fill(say.unknown, {}) : sayUnits(total, say, say.duration === true, env)]
  if (total !== undefined && say.largest) said.push(fill(say.largest, {}))
  if (missing > 0) said.push(fill(say.missing, {missing}))
  if ([...el.childNodes].map(n => n.textContent).join("\n") === said.join("\n")) return
  el.replaceChildren(...said.map((text, i) => {
    if (i === 0) return text
    const note = el.ownerDocument.createElement("span")
    note.className = "ui-figure-note"
    note.textContent = text
    return note
  }))
}

/** By what a cell orders its row: its figure, its time, or its text; undefined for an empty one. */
function sortKey(cell) {
  const figure = cell?.getAttribute("data-figure") ?? null
  if (figure !== null) return figureUnits(figure)
  const time = cell?.querySelector(".ui-time")
  if (time) {
    const ms = TIMES.get(time) ?? time.getAttribute("data-ms")
    return ms === null ? undefined : BigInt(ms)
  }
  return cell?.textContent.trim() || undefined
}

/**
 * The totals of the table `el` and the columns its reader sorts by (records/console-design.md D222).
 * A press on the head of a column orders the rows by it, figures and times the largest first and
 * texts from A to Z, a second one the other way round, and a third one as the data gives them.
 * `refresh` puts the rows of a repetition in that order (repeatView); rows known when the page is
 * built are put in it here.
 */
function tableView(el, refresh) {
  const body = el.tBodies[0]
  const heads = [...el.querySelectorAll(":scope > thead > tr > th[data-sorts]")]
  const known = body && ![...body.children].some(n => n.localName === "template") ? [...body.rows] : undefined
  let chosen
  const keys = rows => rows.map(row => sortKey(row?.cells[chosen.head.cellIndex]))
  if (body) SORTED.set(body, (items, rowOf) => chosen ? rowOrder(keys(items.map(rowOf)), chosen.down).map(i => items[i]) : items)
  function press(head) {
    if (chosen?.head === head) chosen = chosen.second ? undefined : {head, down: !chosen.down, second: true}
    else {
      chosen = {head}
      chosen.down = body !== undefined && typeof keys([...body.rows]).find(key => key !== undefined) === "bigint"
    }
    for (const h of heads) {
      if (chosen?.head === h) h.setAttribute("aria-sort", chosen.down ? "descending" : "ascending")
      else h.removeAttribute("aria-sort")
    }
    refresh()
  }
  for (const head of heads) {
    const button = el.ownerDocument.createElement("button")
    button.type = "button"
    button.className = "ui-sort"
    button.append(...head.childNodes)
    head.append(button)
    button.addEventListener("click", () => press(head))
  }
  function count() {
    const foot = el.tFoot
    if (!foot) return
    const rows = body ? [...body.rows].filter(row => !row.hidden && !row.classList.contains("ui-unknown")) : []
    if (foot.hidden !== (rows.length === 0)) foot.hidden = rows.length === 0
    for (const cell of foot.querySelectorAll("[data-total]")) TOTALS.get(cell)?.(rows.map(row => row.cells[cell.cellIndex]))
  }
  COUNTS.set(el, count)
  return {
    update() {
      if (known) {
        const rows = SORTED.get(body)(known, row => row)
        const now = [...body.rows]
        if (rows.some((row, i) => row !== now[i])) body.append(...rows)
      }
      count()
    },
  }
}

/** The time `ms` by the clock of its reader, with its date unless that is the day of `now`. */
export function clockText(ms, now) {
  const two = n => String(n).padStart(2, "0")
  const day = t => `${String(t.getFullYear()).padStart(4, "0")}-${two(t.getMonth() + 1)}-${two(t.getDate())}`
  const t = new Date(Number(ms))
  if (Number.isNaN(t.getTime())) throw new ValueError(`the time ${ms} is outside the calendar`)
  const time = [t.getHours(), t.getMinutes(), t.getSeconds()].map(two).join(":")
  return day(t) === day(new Date(now)) ? time : `${day(t)} ${time}`
}

// By how much the same age may fall between two answers and be said unchanged: an answer that came
// faster than the one before puts it back by the difference.
const JITTER_MS = 5000

/**
 * The ages of a page (records/console-design.md D221): each one that runs is said again every second,
 * by one timer for all of them, which stops when none runs. `moment` gives when the page first held
 * an answer of the time `at`, so each age that counts from it counts alike. `clock` is the page's
 * clock and `timers` holds setTimeout and clearTimeout.
 */
export function ages({clock, timers}) {
  const running = new Set()
  const moments = new Map()
  let timer = null
  let began = 0
  function wait() {
    if (timer !== null || running.size === 0) return
    timer = timers.setTimeout(() => {
      timer = null
      for (const say of [...running]) say()
      wait()
    }, 1000 - (clock.now() - began) % 1000)
  }
  return {
    now: () => clock.now(),
    moment(at) {
      const key = String(at)
      if (!moments.has(key)) {
        moments.set(key, clock.now())
        if (moments.size > 16) moments.delete(moments.keys().next().value)
      }
      return moments.get(key)
    },
    run(say) {
      if (running.size === 0) began = clock.now()
      running.add(say)
      wait()
    },
    stop(say) {
      running.delete(say)
      if (running.size > 0 || timer === null) return
      timers.clearTimeout(timer)
      timer = null
    },
  }
}

/**
 * What the element `el` of the times `time` says: when it was, or how long it took or has run.
 * Without its first time it says nothing. Only a text that differs is written, so an answer of a new
 * `asOf` alone changes nothing. With a time nobody knows the text is the page's for that.
 */
function timeView(el, time, env, rt) {
  const text = el.ownerDocument.createTextNode("")
  el.replaceChildren(text)
  let answer
  let last
  const given = name => time[name] === undefined ? undefined : evaluate(time[name], env)
  const read = name => {
    const value = given(name)
    if (value !== undefined && typeof value !== "number" && typeof value !== "bigint") {
      throw new ValueError(`the time ${name} ${show(value)} is no natural, milliseconds since 1970`)
    }
    return value === undefined ? undefined : natural(value, `the time ${name}`)
  }
  function spoken() {
    const unknown = ["at", "since", "until", "asOf"].map(given).find(value => value instanceof Unknown)
    if (unknown) return {text: unknown.text}
    const at = read("at")
    if (at !== undefined) return {ms: at, text: clockText(at, rt.wall())}
    const since = read("since")
    if (since === undefined) return {text: ""}
    const until = read("until")
    if (until !== undefined) {
      const took = until > since ? BigInt(until) - BigInt(since) : 0
      return {ms: took, text: spanText(took, false)}
    }
    const asOf = read("asOf")
    if (asOf !== undefined && answer?.at !== asOf) answer = {at: asOf, held: rt.ages.moment(asOf)}
    const now = asOf === undefined ? rt.wall() : Number(asOf) + rt.ages.now() - answer.held
    let ms = Math.max(0, Math.floor(now - Number(since)))
    if (last?.since === since && ms < last.ms && last.ms - ms < JITTER_MS) ms = last.ms
    last = {since, ms}
    return {ms, text: spanText(ms, true), runs: true}
  }
  function say() {
    const {ms, text: said, runs} = spoken()
    TIMES.set(el, ms ?? null)
    if (text.data !== said) text.data = said
    return runs === true
  }
  return {
    update() {
      if (say()) rt.ages.run(say)
      else rt.ages.stop(say)
    },
    dispose() { rt.ages.stop(say) },
  }
}

/** The text of a field of a point; undefined for an absent one, an unknown one and spec's null. */
function measuredText(value) {
  if (value instanceof Tagged && value.value.kind === "null") return undefined
  return textOf(value) === "" || value instanceof Unknown ? undefined : textOf(value)
}

/** The first value of the points `value` whose lack leaves no line: the points, a time, every value. */
function pointsUnknown(value) {
  if (value instanceof Unknown) return value
  const points = listOf(value) ?? []
  const time = points.map(p => fieldOf(p, "at")).find(at => at instanceof Unknown)
  const values = points.map(p => fieldOf(p, "value"))
  return time ?? (values.every(v => v instanceof Unknown) ? values[0] : undefined)
}

/**
 * Draws the line of the points that `line` binds, and says them by its message; without a value
 * there is no line, and the figure's number stands alone. Points that nobody knows are said to be so.
 */
function drawLine(el, line, env) {
  const value = evaluate(line.points, env)
  const unknown = pointsUnknown(value)
  sayUnknown(el, unknown)
  if (unknown) return
  const points = value === undefined ? [] : listOf(value)
  if (points === undefined) throw new ValueError(`the points ${show(value)} are no list`)
  el.hidden = true
  const {path, past} = linePath(points.map(p => ({at: textOf(fieldOf(p, "at")), value: measuredText(fieldOf(p, "value"))})))
  if (past === undefined) return
  el.querySelector("path").setAttribute("d", path)
  el.setAttribute("aria-label", fill(line.past, past))
  el.hidden = false
}

/**
 * Which rows show (records/console-design.md D187): `rows` holds of each row its texts by facet,
 * `chosen` the value each filter chose by its facet. A row shows when it holds every chosen value;
 * the empty value chooses every row.
 */
export function shownRows(rows, chosen) {
  const wanted = Object.entries(chosen).filter(([, value]) => value !== "")
  return rows.map(texts => wanted.every(([facet, value]) => Object.hasOwn(texts, facet) && texts[facet].includes(value)))
}

/**
 * Shows the rows of `el` its filters choose and says how many. A row is an item of a list or a row
 * of a table's body that no other one holds; its texts are those of the elements marked with a facet.
 */
function filterRows(el) {
  const chosen = {}
  for (const f of el.querySelectorAll("[data-filter]")) chosen[f.getAttribute("data-filter")] = f.querySelector("input:checked")?.value ?? ""
  const rows = [...el.querySelectorAll("li:not(.ui-empty, .ui-unknown), tbody:not(.ui-empty) > tr:not(.ui-unknown)")].filter(row => {
    const outer = row.parentElement.closest("li, tr")
    return !outer || !el.contains(outer)
  })
  const texts = rows.map(row => {
    const out = {}
    for (const part of row.querySelectorAll("[data-facet]")) (out[part.getAttribute("data-facet")] ??= []).push(part.textContent.trim())
    return out
  })
  const shown = shownRows(texts, chosen)
  rows.forEach((row, i) => row.toggleAttribute("hidden", !shown[i]))
  for (const count of el.querySelectorAll(".ui-filter-count")) {
    const text = message(MESSAGES.get(count)?.messages, "shown", {shown: shown.filter(Boolean).length, total: rows.length})
    if (count.textContent !== text) count.textContent = text
  }
  for (const table of el.querySelectorAll("table")) COUNTS.get(table)?.()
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
 * A Choice: the value of the option it has chosen, checked when it has one, and the closed set
 * its members belong to when the page names it (data-closed-set, records/console-design.md D150),
 * which a member of spec-model/2 names: written by the writer, or by the live program from the data
 * (D151), and read here when the form drafts; an empty one names none.
 */
function memberControl(el, name) {
  const chosen = chosenOption(el)
  const closedSet = el.getAttribute("data-closed-set") || undefined
  return {name, kind: "member", value: chosen?.value ?? "", checked: chosen !== undefined, closedSet, el}
}

/**
 * The options of a Choice: the radios of its fieldset, or the entries of a list that opens
 * (records/page-decisions.md D247), whose hidden first one stands for no answer.
 */
function optionsOf(el) {
  return el.localName === "select" ? [...el.options].filter(o => !o.hidden) : [...el.querySelectorAll('input[type="radio"]')]
}

/** The option of a Choice the person or the data chose, or undefined. */
function chosenOption(el) {
  return optionsOf(el).find(o => el.localName === "select" ? o.selected : o.checked)
}

/** Chooses the option of a Choice with the value `value`, or none when no option has it. */
function chooseOption(el, value) {
  if (el.localName === "select") el.selectedIndex = optionsOf(el).find(o => o.value === value)?.index ?? 0
  else for (const r of optionsOf(el)) r.checked = r.value === value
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

/** Marks a field without a message of its own as invalid while the browser refuses its entry, as it does an empty one. */
function markEntry(field) {
  if (field.validity && !field.hasAttribute("aria-errormessage")) toggleState(field, "aria-invalid", field.validity.valid ? null : "true")
}

/** The element of a control that takes the focus: an input or a list, or the first input of a Choice. */
function focusable(el) {
  return el.matches("input, select") ? el : el.querySelector("input, select") ?? el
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

/** The marks of an edge's state, in the order one wins over the next (records/console-design.md D168). */
const EDGE_STATES = ["failing", "enabled", "maybe"]

/**
 * The marks of a state graph (records/console-design.md D121, D168) in `env`, by the live bindings
 * `marks` holds: the id of the current node; the indices of the enabled transitions, of those whose
 * guard cannot be decided now (`maybe`) and of those whose guard stopped with an error (`failing`),
 * each as a set of their decimal texts; and the index of the transition the last step took as its
 * decimal text. A mark without a binding or whose value is absent is undefined. An index lies in at
 * most one of enabled, maybe and failing: one that lies in two is a ValueError naming it and the two.
 */
export function graphMarks(marks, env) {
  const value = name => marks[name] ? evaluate(marks[name], env) : undefined
  const indices = name => {
    const v = value(name)
    return Array.isArray(v) ? new Set(v.map(String)) : undefined
  }
  const current = value("current")
  const taken = value("taken")
  const m = {
    current: typeof current === "string" ? current : undefined,
    enabled: indices("enabled"),
    taken: typeof taken === "number" || typeof taken === "bigint" ? String(taken) : undefined,
    maybe: indices("maybe"),
    failing: indices("failing"),
  }
  const order = ["enabled", "maybe", "failing"]
  for (const [i, a] of order.entries()) {
    for (const b of order.slice(i + 1)) {
      if (m[a] === undefined || m[b] === undefined) continue
      for (const t of m[a]) {
        if (m[b].has(t)) throw new ValueError(`the transition ${t} is in both the marks ${a} and ${b} of a graph: an index lies in at most one of enabled, maybe and failing`)
      }
    }
  }
  return m
}

function toggleState(el, name, value) {
  if (value === null) el.removeAttribute(name)
  else if (el.getAttribute(name) !== value) el.setAttribute(name, value)
}

/** The name an edge had before the runtime named it by its state, by edge (markGraph). */
const EDGE_NAMES = new WeakMap()

/**
 * Marks the nodes and edges the writer drew in `svg` by their ids, moving nothing: a node by its id
 * (data-node), an edge by the indices of its transitions (data-transitions). Only the marks `marks`
 * binds change: the current node takes ui-current and aria-current="step"; an edge takes one state,
 * the first its transitions hold of failing, enabled and maybe (records/console-design.md D168),
 * its class ui-failing, ui-enabled or ui-maybe and, failing or maybe, the name of that state the
 * writer gave it (data-name-failing, data-name-maybe), else the name it had; an edge none of whose
 * transitions is enabled or undecided takes aria-disabled="true" while the enabled transitions are
 * known; the edge of the transition the last step took takes ui-taken and aria-current="true".
 * Then the legend beside the drawing lists the marks a node or an edge carries (markLegend).
 */
function markGraph(svg, marks, env) {
  const m = graphMarks(marks, env)
  if (marks.current) {
    for (const node of svg.querySelectorAll("[data-node]")) {
      const on = m.current !== undefined && node.getAttribute("data-node") === m.current
      node.classList.toggle("ui-current", on)
      toggleState(node, "aria-current", on ? "step" : null)
    }
  }
  const states = EDGE_STATES.some(s => marks[s])
  for (const edge of svg.querySelectorAll("[data-transitions]")) {
    const transitions = edge.getAttribute("data-transitions").split(" ")
    const holds = set => set !== undefined && transitions.some(t => set.has(t))
    if (states) {
      const state = EDGE_STATES.find(s => holds(m[s]))
      for (const s of EDGE_STATES) if (marks[s]) edge.classList.toggle(`ui-${s}`, state === s)
      if (marks.enabled) toggleState(edge, "aria-disabled", m.enabled !== undefined && !holds(m.enabled) && !holds(m.maybe) ? "true" : null)
      if (marks.maybe || marks.failing) {
        if (!EDGE_NAMES.has(edge)) EDGE_NAMES.set(edge, edge.getAttribute("aria-label"))
        const named = state === "maybe" || state === "failing" ? edge.getAttribute(`data-name-${state}`) : null
        toggleState(edge, "aria-label", named ?? EDGE_NAMES.get(edge))
      }
    }
    if (marks.taken) {
      const on = m.taken !== undefined && transitions.includes(m.taken)
      edge.classList.toggle("ui-taken", on)
      toggleState(edge, "aria-current", on ? "true" : null)
    }
  }
  markLegend(svg, marks)
}

/**
 * Shows the entry of the legend beside `svg` (records/console-design.md D168) of each mark `marks`
 * binds while a node or an edge of the drawing carries it, hides it otherwise, and hides the legend
 * while every entry is hidden. The entries of the marks the writer knew stay as it wrote them.
 */
function markLegend(svg, marks) {
  const legend = svg.parentElement?.querySelector(":scope > .ui-graph-legend")
  if (!legend) return
  for (const entry of legend.querySelectorAll(":scope > [data-mark]")) {
    const mark = entry.getAttribute("data-mark")
    if (marks[mark]) entry.hidden = svg.querySelector(`.ui-${mark}`) === null
  }
  legend.hidden = legend.querySelector(":scope > [data-mark]:not([hidden])") === null
}

/** ui-layout's wasm module and its glue, beside this file (records/console-design.md D125). */
const LAYOUT_GLUE = "graph.mjs"
const LAYOUT_WASM = "graph.wasm"
let layoutGlue

/**
 * The glue of ui-layout's wasm module (cir's wasm writer, library mode), loaded once from the site's
 * root directory, beside this file, the way up `root` from the page (the live program's), when a
 * page first draws a graph known at run time alone (records/console-design.md D125). A load that
 * fails is a ValueError naming the module, and the next graph tries again.
 */
export function layoutModule(root = "") {
  layoutGlue ??= (async () => {
    const at = name => new URL(root + name, globalThis.document?.baseURI)
    try {
      const glue = await import(at(LAYOUT_GLUE))
      const answer = await globalThis.fetch(at(LAYOUT_WASM))
      if (!answer.ok) throw new HttpError("GET", LAYOUT_WASM, answer.status, "")
      await glue.init(answer)
      if (typeof glue.graph_place !== "function") throw new ValueError(`${LAYOUT_GLUE} exports no graph_place`)
      return glue
    } catch (e) {
      layoutGlue = undefined
      throw new ValueError(`the layout module ${LAYOUT_WASM} does not load: ${e?.message ?? String(e)}`)
    }
  })()
  return layoutGlue
}

const naturalOf = t => (typeof t === "bigint" && t >= 0n) || (Number.isSafeInteger(t) && t >= 0)

/**
 * The graph a live value holds (ui::StateGraph, records/console-design.md D121), as the drawing
 * needs it: each node's id, given once, and whether it is the initial node; each edge's nodes by
 * their positions and ids, its labels and its transitions as decimal texts. Undefined for an
 * absent value; a ValueError by name for a value that is no such graph.
 */
export function stateGraph(value) {
  if (value === undefined || value === null) return undefined
  if (!isRecord(value) || !Array.isArray(value.nodes) || !Array.isArray(value.edges)) {
    throw new ValueError(`the graph ${show(value)} is no ui::StateGraph`)
  }
  const index = new Map()
  const nodes = value.nodes.map((n, i) => {
    if (!isRecord(n) || typeof n.id !== "string" || n.id === "") throw new ValueError(`node ${i + 1} of the graph has no id`)
    if (index.has(n.id)) throw new ValueError(`the id ${show(n.id)} of node ${i + 1} is the id of an earlier node`)
    index.set(n.id, i)
    return {id: n.id, initial: n.initial === true}
  })
  const edges = value.edges.map((e, i) => {
    if (!isRecord(e)) throw new ValueError(`edge ${i + 1} of the graph is no ui::GraphEdge`)
    for (const end of [e.from, e.to]) {
      if (!index.has(end)) throw new ValueError(`edge ${i + 1} names ${show(end)}, which is no node of the graph`)
    }
    const labels = e.labels ?? []
    const transitions = e.transitions ?? []
    if (!Array.isArray(labels) || !labels.every(l => typeof l === "string")) throw new ValueError(`the labels of edge ${i + 1} are no texts`)
    if (!Array.isArray(transitions) || !transitions.every(naturalOf)) throw new ValueError(`the transitions of edge ${i + 1} are no naturals`)
    return {from: index.get(e.from), to: index.get(e.to), fromId: e.from, toId: e.to, labels, transitions: transitions.map(String)}
  })
  return {nodes, edges}
}

/**
 * The request of `graph` (stateGraph) to ui-layout's graph_place (records/console-design.md D125): no
 * width offered, as the writer's page offers none; the box of the largest node id; each edge's
 * nodes and the box of its labels. `measure(lines, kind)` gives a box {width, height} for the lines
 * of a node ("node", its id) or an edge ("edge", its labels): the runtime measures them in the face
 * the browser sets, the writer estimates them.
 */
export function graphRequest(graph, measure) {
  const node = {width: 0, height: 0}
  for (const n of graph.nodes) {
    const box = measure([n.id], "node")
    node.width = Math.max(node.width, box.width)
    node.height = Math.max(node.height, box.height)
  }
  return {
    width: 0,
    nodes: graph.nodes.length,
    node: {present: true, value: node},
    links: graph.edges.map(e => ({from: e.from, to: e.to, label: measure(e.labels, "edge")})),
  }
}

const plainNumbers = v => typeof v === "bigint" ? Number(v)
  : Array.isArray(v) ? v.map(plainNumbers)
  : v !== null && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plainNumbers(x)]))
  : v

/**
 * The positions in graph_place's answer (ui_layout::diagram::CheckedGraphPositions) as the JSON the
 * writer serialises (runtime/positions.schema.json), every Int a Number; a ValueError naming why
 * the answer holds none: its error, an unsupported grid by its reason, a label without a clear place.
 */
export function graphPositions(answer) {
  const checked = plainNumbers(answer)
  if (checked?.error) throw new ValueError(checked.error)
  const p = checked?.value
  if (!p?.fit?.layout?.present) throw new ValueError(`the layout library refuses the graph as unsupported (${p?.fit?.reason})`)
  if (p.unplaced >= 0) throw new ValueError(`the label of edge ${p.unplaced + 1} finds no clear place within the widenings (label-limit)`)
  return p
}

/** The part `selector` of a live graph's template of parts, cloned into the page. */
function graphPart(svg, selector) {
  const parts = svg.parentElement?.querySelector(":scope > template.ui-graph-parts")?.content.firstElementChild
  const part = parts?.querySelector(`:scope > ${selector}`)
  if (!part) throw new ValueError(`the graph's template of parts holds no ${selector}`)
  return svg.ownerDocument.importNode(part, true)
}

function graphGroup(svg, selector) {
  const group = svg.querySelector(`:scope > ${selector}`)
  if (!group) throw new ValueError(`the graph's SVG holds no ${selector}`)
  return group
}

/**
 * Draws `graph` (stateGraph) into the empty groups of `svg` with the IR's messages `messages` and
 * the labels' line height `line`, placed by `glue` (layoutModule): the nodes and edges cloned from
 * the parts and named, each label measured as the browser sets it, then the positions' geometry, as
 * the writer draws a graph known when the page is built (src/diagram.rs).
 */
function drawGraph(svg, graph, messages, line, glue) {
  const nodes = graph.nodes.map(n => {
    const g = graphPart(svg, "g.ui-node")
    if (n.initial) g.classList.add("ui-initial")
    g.setAttribute("data-node", n.id)
    g.setAttribute("aria-label", message(messages, n.initial ? "initial" : "node", {id: n.id}))
    g.querySelector("text").textContent = n.id
    return g
  })
  const edges = graph.edges.map(e => {
    const g = graphPart(svg, "g.ui-edge")
    const values = {from: e.fromId, to: e.toId, labels: e.labels.join(", ")}
    g.setAttribute("data-transitions", e.transitions.join(" "))
    g.setAttribute("aria-label", message(messages, "edge", values))
    // The names of the edge in the states the graph binds (records/console-design.md D168).
    for (const state of ["maybe", "failing"]) {
      if (Object.hasOwn(messages, state)) g.setAttribute(`data-name-${state}`, message(messages, state, values))
    }
    const text = g.querySelector("text")
    if (e.labels.length === 0) text.remove()
    for (const label of e.labels) {
      const span = graphPart(svg, "tspan")
      span.textContent = label
      text.append(span)
    }
    return g
  })
  graphGroup(svg, "defs").replaceChildren()
  graphGroup(svg, "g.ui-nodes").replaceChildren(...nodes)
  graphGroup(svg, "g.ui-edges").replaceChildren(...edges)
  // Each label as the browser sets it: the widest line, rounded up, by the lines' height; zero by
  // zero for no line or lines the browser sets no wider than nothing, an empty label among them, the
  // box ui-layout takes for no label and the writer gives a label without a character (D167).
  const widths = (texts, n) => {
    const width = n === 0 ? 0 : Math.max(...texts.map(t => Math.ceil(t.getComputedTextLength())))
    return width === 0 ? {width: 0, height: 0} : {width, height: n * line}
  }
  const boxes = {
    node: nodes.map(g => widths([g.querySelector("text")], 1)),
    edge: edges.map((g, i) => widths([...g.querySelectorAll("tspan")], graph.edges[i].labels.length)),
  }
  const seen = {node: 0, edge: 0}
  const p = graphPositions(glue.graph_place(graphRequest(graph, (lines, kind) => boxes[kind][seen[kind]++])))
  if (p.nodes.length !== nodes.length || p.edges.length !== edges.length) {
    throw new ValueError(`the positions place ${p.nodes.length} nodes and ${p.edges.length} edges of a graph of ${nodes.length} and ${edges.length}`)
  }
  const b = p.bounds
  svg.setAttribute("viewBox", `${b.x} ${b.y} ${b.width} ${b.height}`)
  svg.setAttribute("width", String(b.width))
  svg.setAttribute("height", String(b.height))
  const r = String(p.layout.radius)
  nodes.forEach((g, i) => {
    const c = p.nodes[i].center
    const circle = g.querySelector("circle")
    circle.setAttribute("cx", String(c.x))
    circle.setAttribute("cy", String(c.y))
    circle.setAttribute("r", r)
    const text = g.querySelector("text")
    text.setAttribute("x", String(c.x))
    text.setAttribute("y", String(c.y))
  })
  const base = svg.parentElement.id
  const markers = new Set()
  edges.forEach((g, i) => {
    const {arrow: a, label: l} = p.edges[i]
    markers.add(a.marker)
    const path = g.querySelector("path")
    path.setAttribute("d", `M ${a.start.x} ${a.start.y} Q ${a.control.x} ${a.control.y} ${a.end.x} ${a.end.y}`)
    path.setAttribute("stroke-width", String(a.stroke))
    path.setAttribute("marker-end", `url(#${base}-m${a.marker})`)
    const text = g.querySelector("text")
    if (!text) return
    text.setAttribute("x", String(l.x))
    text.setAttribute("y", String(l.y))
    const top = l.y - graph.edges[i].labels.length * line / 2
    g.querySelectorAll("tspan").forEach((span, k) => {
      span.setAttribute("x", String(l.x))
      span.setAttribute("y", String(top + k * line + line / 2))
    })
  })
  for (const m of [...markers].sort((x, y) => x - y)) {
    const marker = graphPart(svg, "marker")
    marker.setAttribute("id", `${base}-m${m}`)
    marker.setAttribute("markerWidth", String(m))
    marker.setAttribute("markerHeight", String(m))
    graphGroup(svg, "defs").append(marker)
  }
}

/** Shows `text` in the paragraph beside a live graph that says why it is not drawn, or hides it. */
function graphFault(svg, text) {
  const fault = svg.parentElement?.querySelector(":scope > .ui-graph-fault")
  if (!fault) return
  fault.textContent = text ?? ""
  fault.hidden = text === undefined
}

/**
 * Whether `el` is rendered: it has a layout box, which an element outside the page or under
 * display:none (the panel of a tab not chosen among them) has not, and so no face to measure a text
 * in (records/console-design.md D167).
 */
const rendered = el => el.getClientRects().length > 0

/** Stops the observer of a live graph that waits to be rendered (whenRendered), if one waits. */
function stopWaiting(state) {
  state.waiting?.disconnect()
  state.waiting = undefined
}

/**
 * Calls `then` once `svg` is rendered (records/console-design.md D167): a ResizeObserver, held in
 * `state.waiting` until then, sees the box appear, as the SVG's size changes from none to its own,
 * whatever hid it, a tab's panel, a closed disclosure or any container; it watches nothing after.
 */
function whenRendered(svg, state, then) {
  stopWaiting(state)
  const observer = new ResizeObserver(() => {
    if (!rendered(svg)) return
    stopWaiting(state)
    then()
  })
  state.waiting = observer
  observer.observe(svg)
}

/**
 * Places and draws the graph a live Graph's SVG binds (`b.graph`, records/console-design.md D125)
 * when its value changes, `state` holding the value drawn, the number of the last change and the
 * observer of a graph that waits to be rendered, the layout module loaded from the site's root
 * directory, the way up `root` (layoutModule): an absent value draws nothing; the module is loaded,
 * the graph drawn (drawGraph) and its marks set again (markGraph); a change that arrives first draws
 * instead. An SVG that is not rendered has no face to measure the labels in: the graph waits,
 * neither placed nor refused, and is drawn when the SVG is rendered (whenRendered, D167); a change
 * of its size alone draws nothing again, as the request offers no width. When the graph cannot be
 * placed, nothing is drawn and the paragraph beside it shows the IR's message `layout` with the
 * reason until the value changes.
 */
function placeGraph(svg, b, env, state, root) {
  const clear = () => {
    graphGroup(svg, "defs").replaceChildren()
    graphGroup(svg, "g.ui-nodes").replaceChildren()
    graphGroup(svg, "g.ui-edges").replaceChildren()
    svg.removeAttribute("viewBox")
  }
  const failed = e => {
    clear()
    graphFault(svg, message(b.graph.messages, "layout", {detail: e?.message ?? String(e)}))
  }
  let graph
  let key
  try {
    graph = stateGraph(evaluate(b.graph.value, env))
    key = graph === undefined ? "" : JSON.stringify(graph)
  } catch (e) {
    state.key = undefined
    state.seq++
    stopWaiting(state)
    failed(e)
    return
  }
  if (key === state.key) return
  state.key = key
  const seq = ++state.seq
  stopWaiting(state)
  if (graph === undefined) {
    clear()
    graphFault(svg, undefined)
    return
  }
  const draw = glue => {
    drawGraph(svg, graph, b.graph.messages, b.graph.line, glue)
    graphFault(svg, undefined)
    if (b.marks) markGraph(svg, b.marks, env)
  }
  layoutModule(root).then(glue => {
    if (seq !== state.seq) return
    if (rendered(svg)) {
      draw(glue)
      return
    }
    whenRendered(svg, state, () => {
      if (seq !== state.seq) return
      try {
        draw(glue)
      } catch (e) {
        failed(e)
      }
    })
  }).catch(e => {
    if (seq === state.seq) failed(e)
  })
}

// ---- Programs run in the page (records/run-host-design.md §4) -------------------------------------

/**
 * The version of entaxis-host's page module this runtime starts runs with (entaxis-host
 * docs/web-host.md §4, `VERSION`): what the page asks of the module's `start` and of the run it
 * answers. A module of another version is the start message `host-mismatch`.
 */
export const HOST_VERSION = "entaxis-host-web/1"
const RUN_MODULE = "entaxis-host-web.js"
const RUN_INTERPRETER = "cir_run_web.js"
// The streams of the host's onOutput, as the members of ui::OutputStream.
const RUN_STREAMS = {stdout: "Stdout", stderr: "Stderr", channel: "Channel"}

/**
 * A failure of a run in the page: its case among the messages of a Program scope (isolation,
 * start, load, refused, trap; ui::ProgramScope) and the values of its placeholders.
 */
export class RunFailure extends Error {
  constructor(code, values) {
    super(`${code}: ${Object.values(values).join(": ")}`)
    this.code = code
    this.values = values
  }
}

/** The text of the failure `failure` among a scope's `messages`, its code when they name none. */
export function runErrorText(failure, messages = {}) {
  if (!failure) return ""
  return Object.hasOwn(messages ?? {}, failure.code) ? fill(messages[failure.code], failure.values) : failure.code
}

/** The failure a start answers: the host's `not-isolated` is the isolation message, any other start. */
export function startFailure(e) {
  if (e instanceof RunFailure) return e
  const detail = e?.message || String(e)
  if (e?.code === "not-isolated") return new RunFailure("isolation", {detail})
  return new RunFailure("start", {code: typeof e?.code === "string" ? e.code : "start", detail})
}

/**
 * What the end `end` of a run (the host's `ended`) gives its scope: a refused start (78 with a code:
 * not-granted, over-granted, requirement-mismatch, host-mismatch, unknown-provider, bad-options) is
 * a failure of the start; a refusal ends the run with its primitive and the refused message; a trap,
 * an ABI defect or the page's terminate with the trap message; an exit with its status alone.
 */
export function runEnd(end) {
  const status = Number.isInteger(end?.status) ? end.status : 70
  if (end?.status === 78 && typeof end.code === "string") {
    return {failed: new RunFailure("start", {code: end.code, detail: end.error ?? end.code})}
  }
  if (end?.refused) {
    const {primitive = "", refused = "", detail = ""} = end.refused
    return {status, refusal: primitive, failure: new RunFailure("refused", {primitive, refused, detail})}
  }
  if (typeof end?.error === "string") return {status, refusal: "", failure: new RunFailure("trap", {detail: end.error})}
  return {status, refusal: "", failure: null}
}

/** The failure of a request to the run `name`, which is not running: `unsent`, no program took it. */
function notRunning(name) {
  return Object.assign(new TypeError(`the run ${name} is not running`), {unsent: true})
}

/** The state of a run before its first start (.model/live.spec RunState). */
export function runIdle() {
  return {phase: new Member("Idle"), status: 0, refusal: "", failure: null, output: [], dropped: 0, listening: [], open: []}
}

/**
 * The next state of a run (.model/live.spec RunState) on {event: "start"}, {event: "started"},
 * {event: "listened", names}, {event: "admitted", open}, {event: "wrote", output, dropped},
 * {event: "stop"}, {event: "ended", status, refusal, failure} or {event: "failed", failure}; null
 * when the machine takes no such step. The state holds the failure, not its text, which each
 * Program scope fills from its own messages.
 */
export function runStep(state, step) {
  const phase = state.phase.name
  const clear = {output: [], dropped: 0, listening: [], open: []}
  switch (step.event) {
    case "start":
      if (phase === "Idle") return {...state, phase: new Member("Starting")}
      if (phase === "Ended") return {...state, ...clear, phase: new Member("Starting"), status: 0, refusal: "", failure: null}
      if (phase === "Failed") return {...state, ...clear, phase: new Member("Starting"), failure: null}
      return null
    case "started":
      return phase === "Starting" ? {...state, phase: new Member("Running")} : null
    case "failed":
      return (phase === "Starting" || phase === "Running") && step.failure
        ? {...state, phase: new Member("Failed"), failure: step.failure}
        : null
    case "listened":
      return phase === "Running" ? {...state, listening: step.names} : null
    case "admitted":
      return phase === "Running" ? {...state, open: step.open} : null
    case "wrote":
      return phase === "Running" || phase === "Stopping" ? {...state, output: step.output, dropped: step.dropped} : null
    case "stop":
      return phase === "Running" ? {...state, phase: new Member("Stopping")} : null
    case "ended":
      return phase === "Running" || phase === "Stopping"
        ? {...state, phase: new Member("Ended"), status: step.status, refusal: step.refusal, failure: step.failure}
        : null
  }
  return null
}

/** `sha256:<hex>` of `bytes`, by Web Crypto `subtle`. */
export async function sha256(bytes, subtle = globalThis.crypto?.subtle) {
  const digest = new Uint8Array(await subtle.digest("SHA-256", bytes))
  return "sha256:" + [...digest].map(b => b.toString(16).padStart(2, "0")).join("")
}

/**
 * The bytes of the site's file `name`, `root` the way up to the site's root directory, fetched by
 * `fetch` and held to the digest `digest` the live program names (org's ORG-2): a file that is not
 * there, or not the one the page was written with, is the RunFailure `load` naming it.
 */
export async function verifiedFile(fetch, root, name, digest, subtle) {
  let answer
  try {
    answer = await fetch(root + name, {cache: "no-store"})
  } catch (e) {
    throw new RunFailure("load", {detail: `${name}: ${e?.message || String(e)}`})
  }
  if (!answer.ok) throw new RunFailure("load", {detail: `${name}: HTTP ${answer.status}`})
  const bytes = new Uint8Array(await answer.arrayBuffer())
  const got = await sha256(bytes, subtle)
  if (got !== digest) throw new RunFailure("load", {detail: `${name} has the digest ${got}, not ${digest} of the page`})
  return bytes
}

/**
 * entaxis-host's page module, loaded once per page from the site's root directory after each file
 * of the run host the live program names (`host`: name to digest) is held to its digest; its
 * VERSION is HOST_VERSION or the start fails `host-mismatch` by name. A load that fails is a
 * RunFailure, and the next start tries again. `io` holds `fetch`, `import` and `subtle`.
 */
export function hostModule(root, digests, io) {
  io.loaded ??= (async () => {
    try {
      for (const [name, digest] of Object.entries(digests ?? {})) await verifiedFile(io.fetch, root, name, digest, io.subtle)
      let module
      try {
        module = await io.import(root + RUN_MODULE)
      } catch (e) {
        throw new RunFailure("load", {detail: `${RUN_MODULE}: ${e?.message || String(e)}`})
      }
      if (module.VERSION !== HOST_VERSION) {
        throw new RunFailure("start", {
          code: "host-mismatch",
          detail: `the page host's module is ${show(module.VERSION)}, and this page starts runs on ${HOST_VERSION}`,
        })
      }
      if (typeof module.start !== "function") throw new RunFailure("load", {detail: `${RUN_MODULE} exports no start`})
      return module
    } catch (e) {
      io.loaded = undefined
      throw e
    }
  })()
  return io.loaded
}

/**
 * The page's run of the program `spec` (an entry of the live program's `runs`): its state, which
 * `watch` callbacks hear of, `start` and `stop` (the Start and Stop of a button), and `listening`,
 * which a use with a base waits on. `io` holds `host()` (the page module, hostModule), `program()`
 * (the program's bytes, held to its digest), `interpreter` (the address of cir's interpreter glue),
 * `timers` and `microtask`.
 *
 * Output: the text of each stream is split at "\n"; each complete line becomes an OutputLine with
 * the next `seq`, and a partial line waits for its end or for the run's. One `wrote` per microtask
 * gives the last `keep` lines and the count dropped before them. Stop asks the host to stop and,
 * if the run has not ended after `stopGrace` ms, terminates it (HOST-6), which ends it as a trap.
 */
export function runHandle(spec, io) {
  const watchers = new Set()
  const waiters = new Set()
  let state = runIdle()
  let current = null
  let generation = 0
  let seq = 0
  let pending = {}
  let window = []
  let dropped = 0
  let queued = false
  let grace = null
  const keep = Number(spec.keep ?? 1000)

  function settleWaiters() {
    const phase = state.phase.name
    for (const w of [...waiters]) {
      if (phase === "Running" && current && state.listening.includes(w.listener)) {
        waiters.delete(w)
        w.resolve(current)
      } else if (phase !== "Starting" && phase !== "Running") {
        waiters.delete(w)
        w.reject(notRunning(spec.name))
      }
    }
  }
  function step(s) {
    const next = runStep(state, s)
    if (!next) return false
    state = next
    settleWaiters()
    for (const w of [...watchers]) w(s)
    return true
  }
  function flush() {
    queued = false
    step({event: "wrote", output: [...window], dropped})
  }
  function line(stream, text) {
    window.push({seq: seq++, stream: new Member(RUN_STREAMS[stream] ?? "Channel"), text})
    if (window.length > keep) {
      dropped += window.length - keep
      window = window.slice(-keep)
    }
  }
  function output(stream, text) {
    const parts = ((pending[stream] ?? "") + String(text)).split("\n")
    pending[stream] = parts.pop()
    for (const t of parts) line(stream, t)
    if (parts.length && !queued) {
      queued = true
      io.microtask(() => { if (queued) flush() })
    }
  }
  // The partial lines a run held at its end, written out before the end.
  function drain() {
    for (const [stream, text] of Object.entries(pending)) if (text !== "") line(stream, text)
    pending = {}
    flush()
  }
  function ended(gen, end) {
    if (gen !== generation) return
    if (grace !== null) io.timers.clearTimeout(grace)
    grace = null
    drain()
    const e = runEnd(end)
    if (e.failed) step({event: "failed", failure: e.failed})
    else step({event: "ended", status: e.status, refusal: e.refusal, failure: e.failure})
    current = null
  }
  async function start() {
    if (!step({event: "start"})) return
    const gen = ++generation
    seq = 0
    pending = {}
    window = []
    dropped = 0
    queued = false
    const fail = e => { if (gen === generation) step({event: "failed", failure: startFailure(e)}) }
    let module, bytes
    try {
      [module, bytes] = await Promise.all([io.host(), io.program()])
    } catch (e) {
      fail(e)
      return
    }
    if (gen !== generation) return
    let run
    try {
      run = await module.start({
        program: spec.form === "interpreted" ? {interpreter: io.interpreter, module: bytes} : {wasm: bytes},
        grant: spec.grant,
        args: spec.args ?? [],
        env: spec.env ?? {},
        stdin: spec.stdin ?? "",
        routes: spec.routes ?? {},
        requirement: spec.grant,
        onOutput: (stream, text) => { if (gen === generation) output(stream, text) },
      })
    } catch (e) {
      fail(e)
      return
    }
    if (gen !== generation) return
    current = run
    step({event: "started"})
    run.ended.then(end => ended(gen, end), e => ended(gen, {status: 70, error: e?.message || String(e)}))
    Promise.resolve(run.admitted).then(a => {
      if (gen === generation && a && Array.isArray(a.open)) step({event: "admitted", open: a.open.map(o => String(o.key))})
    }, () => {})
    for (const name of spec.listeners ?? []) {
      run.listening(name).then(() => {
        if (gen === generation && !state.listening.includes(name)) step({event: "listened", names: [...state.listening, name]})
      }, () => {})
    }
  }
  function stop() {
    if (!step({event: "stop"})) return
    const run = current
    run.stop()
    grace = io.timers.setTimeout(() => {
      grace = null
      if (current === run && state.phase.name === "Stopping") run.terminate()
    }, Number(spec.stopGrace ?? 10000))
  }
  return {
    name: spec.name,
    get state() { return state },
    start,
    stop,
    watch(f) {
      watchers.add(f)
      return () => watchers.delete(f)
    },
    /** The host's run once it listens on `listener`; a TypeError once it is not starting or running. */
    listening(listener) {
      const phase = state.phase.name
      if (phase === "Running" && current && state.listening.includes(listener)) return Promise.resolve(current)
      if (phase !== "Starting" && phase !== "Running") return Promise.reject(notRunning(spec.name))
      return new Promise((resolve, reject) => waiters.add({listener, resolve, reject}))
    },
  }
}

/** A promise that rejects with the abort's reason once `signal` aborts. */
function aborted(signal) {
  return new Promise((_, reject) => {
    const why = () => reject(signal.reason ?? new DOMException("aborted", "AbortError"))
    if (signal.aborted) why()
    else signal.addEventListener("abort", why, {once: true})
  })
}

/**
 * The fetch of a use whose base is the listener `listener` of the run `handle`
 * (records/run-host-design.md §4.5): the request goes to the run's `fetch` once it listens, its
 * target the use's path from the site's root with its leading "/", every header and the body as
 * they are; the answer is Response-like, its status and its body. A run that is not running, has
 * ended or refuses the request throws, which a Query and a form show as their `network` message,
 * as for a service that is down. An abort drops a late answer; the run cannot cancel a request it
 * took (HOST-5).
 */
export function runFetch(handle, listener) {
  return async (path, init = {}) => {
    const answer = handle.listening(listener).then(run => run.fetch(listener, {
      method: init.method ?? "GET",
      target: "/" + path,
      headers: init.headers ?? {},
      body: init.body ?? "",
    }))
    answer.catch(() => {})
    const res = await (init.signal ? Promise.race([answer, aborted(init.signal)]) : answer)
    const body = typeof res.body === "string" ? res.body : new TextDecoder().decode(res.body ?? new Uint8Array())
    return {ok: res.status >= 200 && res.status < 300, status: res.status, text: async () => body}
  }
}

/**
 * A Program scope (records/run-host-design.md §4.1): its template's content, once, in the scope of
 * the page's run `b.program`, a ui::RunState under `b.as` whose error is the failure filled from
 * the scope's own messages; it updates whenever the run's state changes.
 */
function programView(anchor, b, env, rt) {
  const run = rt.runs[b.program]
  if (!run) throw new ValueError(`the program has no run ${show(b.program)}`)
  const record = Object.create(null)
  for (const field of ["phase", "status", "refusal", "output", "dropped", "listening", "open"]) {
    Object.defineProperty(record, field, {get: () => run.state[field], enumerable: true})
  }
  Object.defineProperty(record, "error", {get: () => runErrorText(run.state.failure, b.messages), enumerable: true})
  const body = instance(anchor, extend(env, b.as, record), rt)
  anchor.parentNode.insertBefore(body.fragment, anchor)
  const off = run.watch(() => body.update())
  return {
    update() { body.update() },
    dispose() {
      off()
      body.dispose()
    },
    nodes: () => body.nodes(),
  }
}

const isLive = b => Object.hasOwn(b, "if") || Object.hasOwn(b, "each") || Object.hasOwn(b, "query") ||
  Object.hasOwn(b, "program")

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

/** The pieces of a text with names in it, each with whether it is one: what stands between two backquotes (D237). */
export function namesOf(text) {
  return text.split(/`([^`]+)`/).map((piece, i) => [piece, i % 2 === 1]).filter(([piece]) => piece !== "")
}

/** Fills `el` with the pieces of `text`, each name as code. */
function sayNames(el, text) {
  el.replaceChildren(...namesOf(text).map(([piece, name]) => {
    if (!name) return piece
    const code = el.ownerDocument.createElement("code")
    code.textContent = piece
    return code
  }))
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

/**
 * Sets each Boolean attribute of `booleans`, a list of [name, binding], on `el` while its binding
 * holds in `env`, and removes it otherwise: a binding is a Boolean, or an expression that holds only
 * when true, so an absent or unknown value removes it. Such as a disclosure's data-available
 * (records/console-design.md D173), which follows the data on each change; the runtime holds no rule
 * of its own (D116).
 */
export function liveBooleans(el, booleans, env) {
  for (const [name, expr] of booleans) {
    const on = typeof expr === "boolean" ? expr : truth(evaluate(expr, env)) === true
    if (el.hasAttribute(name) !== on) el.toggleAttribute(name, on)
  }
}

/**
 * A button that copies a text (records/console-design.md D239) and the note beside it: that the text
 * is copied, or, when the browser refuses, the text for the reader to take by hand. The note goes
 * when the text changes.
 */
function copyView(el, b, env) {
  const [button, note] = el.children
  let text
  button.addEventListener("click", async () => {
    const asked = text
    note.textContent = ""
    let code = "copied"
    try {
      await navigator.clipboard.writeText(asked)
    } catch {
      code = "refused"
    }
    if (asked === text) note.textContent = message(b.messages, code, {text})
  })
  return {
    update() {
      const now = partsText(b.copy, env)
      if (now === text) return
      text = now
      note.textContent = ""
    },
  }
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
    holder = {state: {phase: new Member("Idle"), answer: undefined, error: "", runError: "", note: ""}}
    inner = extend(env, b.scope, scopeRecord(holder, ["phase", "answer", "error", "runError", "note"], () => draftOf(controlsOf(el))))
  }
  if (b.local) inner = extend(inner, b.local, localRecord({present: false, items: [], next: 0}, () => refresh()))
  if (b.messages) MESSAGES.set(el, {messages: b.messages, label: () => partsText(b.label ?? "", inner)})
  const graph = b.graph ? {key: undefined, seq: 0, waiting: undefined} : undefined
  let names
  function apply() {
    for (const [name, parts] of attributes) {
      const unknown = MEASURED.has(name) ? unknownOf(parts, inner) : undefined
      if (name === "value" && el.localName === "meter") sayUnknown(el, unknown)
      if (unknown && (name !== "value" || el.localName === "meter")) {
        el.removeAttribute(name)
        continue
      }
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
    liveBooleans(el, booleans, inner)
    if (b.tone) {
      const tone = mappedTone(b.tone, partsText(b.tone.of, inner))
      if (el.getAttribute("data-tone") !== tone) el.setAttribute("data-tone", tone)
    }
    if (b.names && names !== (names = partsText(b.names, inner))) sayNames(el, names)
    if (graph) placeGraph(el, b, inner, graph, rt.root)
    if (b.marks) markGraph(el, b.marks, inner)
  }
  apply()
  const kids = bind([...el.childNodes], inner, b.changes ? {...rt, changed} : rt)
  // After its children: the first option of a Choice is one of them.
  const draft = b.initial ? draftView(el, b, inner) : null
  if (draft) draft.update()
  if (b.bars) measureBars(el)
  if (b.ring) drawRing(el, rt.program.unknown)
  if (b.line) drawLine(el, b.line, inner)
  if (b.figure) sayFigure(el, b.figure, inner)
  if (b.total) TOTALS.set(el, cells => sayTotal(el, b.total, cells, inner))
  const table = b.table ? tableView(el, () => refresh()) : null
  if (table) table.update()
  if (b.filtered) {
    filterRows(el)
    el.addEventListener("change", event => {
      if (event.target.closest?.("[data-filter]")) filterRows(el)
    })
  }
  const time = b.time ? timeView(el, b.time, inner, rt) : null
  if (time) time.update()
  const editor = b.editor ? editorView(el, b, inner) : null
  if (editor) editor.update()
  const stage = b.stage ? stageView(el, b.stage.entries) : null
  const copy = b.copy ? copyView(el, b, inner) : null
  if (copy) copy.update()
  const self = {
    update() {
      apply()
      kids.update()
      if (draft) draft.update()
      if (b.bars) measureBars(el)
      if (b.ring) drawRing(el, rt.program.unknown)
      if (b.line) drawLine(el, b.line, inner)
      if (b.figure) sayFigure(el, b.figure, inner)
      if (table) table.update()
      if (time) time.update()
      if (b.filtered) filterRows(el)
      if (editor) editor.update()
      if (copy) copy.update()
    },
    dispose() {
      disposed = true
      rt.reads.heard.delete(answered)
      if (holder) holder.state = formStep(holder.state, {event: "dispose"}) ?? holder.state
      // A graph's load or wait that ends after this draws nothing and watches nothing.
      if (graph) {
        graph.seq++
        stopWaiting(graph)
      }
      if (time) time.dispose()
      if (stage) stage.dispose()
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
  // The last request while its outcome is not known (D208): `request`, which holds the key it was sent
  // with, absent once the service calls that key expired, and `at`, the reads begun before the loss.
  let lost
  const note = code => Object.hasOwn(b.messages ?? {}, code) ? fill(b.messages[code], {}) : code
  // A form that binds Change sends itself as the person changes an entry (records/page-decisions.md
  // D246), one request at a time. `owed` tells that a change came while one was pending, or while the
  // page did not know the outcome of the last one: it is sent once that is over, with the entries of
  // then, so the last change is always sent.
  let owed = false
  const unread = () => lost !== undefined && !rt.readSince(b.submit.use, lost.at)
  function changed() {
    if (disposed) return
    owed = pending || unread()
    if (owed && !pending) {
      rt.reads.heard.add(answered)
      rt.reloadAfter(b.submit.use)
    } else if (!owed && el.checkValidity() && entryChecks(controlsOf(el)).every(c => !c.message)) act(b.submit)
  }
  /** Sends the change that is owed, once the reads after a request of unknown outcome are there. */
  function answered() {
    if (unread()) return
    rt.reads.heard.delete(answered)
    if (owed) changed()
  }
  async function act(action) {
    // Start and Stop of a run in the page (records/run-host-design.md §4.3, §4.6).
    if (Object.hasOwn(action, "run")) {
      const run = rt.runs[action.run]
      if (!run) throw new ValueError(`the program has no run ${show(action.run)}`)
      if (action.command === "start") run.start()
      else if (action.command === "stop") run.stop()
      else throw new ValueError(`the command ${show(action.command)} is no Start or Stop`)
      return
    }
    const use = rt.program.uses[action.use]
    const next = holder && formStep(holder.state, {event: "submit"})
    if (holder ? !next || next.refused : action.exclusive && pending) return
    if (lost && !rt.readSince(action.use, lost.at)) {
      rt.reloadAfter(action.use)
      return
    }
    if (holder) holder.state = next
    pending = true
    busy(true)
    refresh()
    // An answer the page cannot show (a list that breaks its key) fails the submission by name.
    const finish = step => {
      const began = rt.times.now()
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
      rt.times.rendered(began)
    }
    let request
    try {
      const args = {}
      for (const [name, expr] of Object.entries(action.args)) args[name] = evaluate(expr, inner)
      request = buildRequest(use, args, action.path)
    } catch (e) {
      finish({event: "failed", error: inputText(e, b.messages)})
      return
    }
    const kept = lost?.request
    const again = kept?.path === request.path && kept.body === request.body
    if (again) request = kept
    try {
      const answer = decodeAnswer(rt.program.types, use.answer, await rt.transport(action.use).send(request, use), use.unread, valueOptions(rt, use))
      lost = undefined
      finish({event: "answered", data: answer, note: again ? note("repeated") : ""})
    } catch (e) {
      const expired = keyExpired(e)
      // A request that was never sent leaves what the page knows of the one before as it is.
      if (!e.unsent) lost = expired || outcomeUnknown(e) ? {request: expired ? undefined : request, at: rt.reads.begun} : undefined
      finish({event: "failed", error: errorText(e, b.messages), runError: runErrorOf(e), note: lost ? note("unknown") : ""})
    } finally {
      rt.reloadAfter(action.use)
      if (owed && !disposed) {
        rt.reads.heard.add(answered)
        answered()
      }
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
    const checked = target => {
      const out = [target]
      for (let at = target.parentElement; at && at !== el; at = at.parentElement) {
        if (at.getAttribute("data-value") === "map") out.push(at)
      }
      return out
    }
    el.addEventListener("input", event => {
      const only = new Set(checked(event.target).filter(c => c.getAttribute("aria-invalid") === "true"))
      if (only.size) checkEntries(el, only)
      if (!b.changes) return
      if (event.target.getAttribute("aria-invalid") === "true") markEntry(event.target)
      changed()
    })
    // An entry that does not hold is not sent. A form that sends itself marks it once the person has
    // finished it, so an older answer never stands beside it as if it were the answer to it.
    if (b.changes) {
      el.addEventListener("change", event => {
        checkEntries(el, new Set(checked(event.target)))
        markEntry(event.target)
      })
    }
  }
  if (b.press) el.addEventListener("click", () => act(b.press))
  // A list's Add button appends an entry under a new key; an entry's Remove button takes its key out.
  if (b.add) {
    const local = localOf(env, b.add)
    el.addEventListener("click", () => {
      local.state.items = [...local.state.items, local.state.next++]
      local.refresh()
      rt.changed?.()
    })
  }
  if (b.remove) {
    const local = localOf(env, b.remove.of)
    el.addEventListener("click", () => {
      const key = evaluate(b.remove.key, env)
      local.state.items = local.state.items.filter(k => k !== key)
      local.refresh()
      rt.changed?.()
    })
  }
  // The checkbox of an OptionalField: checked, its entry shows the control of the value.
  if (b.present) {
    const local = localOf(env, b.present)
    el.checked = local.state.present
    // Before its form hears of it, so a form that sends itself reads the entry of now.
    el.addEventListener("input", () => {
      local.state.present = el.checked
      local.refresh()
    })
  }
  return self
}

/**
 * What the page takes of a message of a Stage's frame (records/console-design.md D236): `ready`,
 * `failed`, or the ID of the element that `entries` has for the entry a `select` names. Any other
 * message says nothing.
 */
export function stageMessage(said, entries) {
  if (said === null || typeof said !== "object") return undefined
  if (said.type === "ready" || said.type === "failed") return {[said.type]: true}
  if (said.type !== "select" || typeof said.id !== "string" || !Object.hasOwn(entries, said.id)) return undefined
  return {go: entries[said.id]}
}

/**
 * The Stage `el` (records/console-design.md D236). Its frame shows once its loader says that it runs,
 * and hides when its script fails; the text above it stands in both cases. An entry the reader chooses
 * in the drawing is followed as a link to its element is, and the drawing hears of an entry the
 * page goes to. The frame has an origin of its own, so it is known by its window alone.
 */
function stageView(el, entries = {}) {
  const view = el.querySelector(":scope > .ui-stage-view")
  const frame = view.querySelector("iframe")
  const stop = view.querySelector("button")
  let state = "waiting"
  const tell = message => frame.contentWindow?.postMessage(message, "*")
  const show = () => {
    const at = globalThis.location.hash.slice(1)
    const entry = Object.keys(entries).find(key => entries[key] === at)
    if (entry !== undefined) tell({type: "show", id: entry})
  }
  const heard = event => {
    if (state === "ended" || event.source === null || event.source !== frame.contentWindow) return
    const said = stageMessage(event.data, entries)
    if (said?.ready && state === "waiting") {
      state = "shown"
      view.hidden = false
      show()
    } else if (said?.failed) {
      state = "ended"
      view.hidden = true
    } else if (said?.go !== undefined && state === "shown") {
      const link = document.createElement("a")
      link.href = `#${said.go}`
      link.click()
    }
  }
  const ended = () => {
    tell({type: "stop"})
    state = "ended"
    stop.disabled = true
  }
  globalThis.addEventListener("message", heard)
  globalThis.addEventListener("hashchange", show)
  stop.addEventListener("click", ended)
  // The frame may have been there before the page listened.
  tell({type: "hello"})
  return {
    dispose() {
      globalThis.removeEventListener("message", heard)
      globalThis.removeEventListener("hashchange", show)
    },
  }
}

/**
 * The draft of a field `el`, a text field's input or a code editor's textarea, that takes its first
 * text from the data (records/console-design.md D136): its binding's `initial` gives the data's
 * text, which the field takes while the person has not edited it (draftStep). Once edited, a poll
 * never overwrites it; while the data's text differs from the text the draft started from, the note
 * of the field's wrapper (data-draft, its data-changed) shows the IR's message `changed`, filled
 * with the label, and is empty otherwise. A Choice does the same with the option it has chosen, by
 * its value (D244). It has no answer of the person once the option they chose is gone, and chooses
 * none while no option has the data's value.
 */
function draftView(el, b, env) {
  const field = el.getAttribute("data-value") !== "member"
    ? {read: () => el.value, take: text => { el.value = text }, gone: () => false}
    : {
      read: () => chosenOption(el)?.value ?? "",
      take: text => chooseOption(el, text),
      gone: () => chosenOption(el) === undefined,
    }
  let state = {data: undefined, base: undefined, edited: false}
  const note = el.closest("[data-draft]")?.querySelector("[data-changed]") ?? null
  function noted() {
    if (!note) return
    const text = draftChanged(state) ? message(b.messages, "changed", {label: partsText(b.label ?? "", env)}) : ""
    if (note.textContent !== text) note.textContent = text
  }
  el.addEventListener("input", () => {
    state = draftStep(state, {event: "input", draft: field.read()}).state
    noted()
  })
  return {
    update() {
      if (state.edited && field.gone()) state = {...state, edited: false}
      const next = draftStep(state, {event: "data", text: evaluate(b.initial, env), draft: field.read()})
      state = next.state
      if (next.take !== undefined) field.take(next.take)
      noted()
    },
  }
}

/**
 * A code editor or a code view (records/console-design.md D129 to D135) on its element `el`, whose
 * binding names its markers (`editor.markers`), its lines of classed runs (`editor.lines`), the file
 * whose markers it draws (`editor.file`), whether the Tab key indents (`editor.tab`), whether it is
 * a view (`editor.view`) and the IR's messages of its list. An editor's textarea holds the draft,
 * which the form reads as any text field's; the editor draws the markers over that text in the
 * overlay, given lines the text in its classes' colors, the markers as its gutter's icons and as the
 * list of their messages, each a button that selects its range in the textarea. A view shows the
 * text of its lines in their classes' colors with the markers' marks, its gutter and its list, each
 * button scrolling to its range. Both clone the writer's templates of a line, a run, a mark, a
 * gutter line and an item of the list, never creating an element. As the person types, the overlay
 * and the gutter follow the text; as the data changes, the markers and the lines; the textarea's
 * text, caret and scroll position are never touched, and the overlay and the gutter take its scroll
 * position, a view's gutter the lines'.
 */
function editorView(el, b, env) {
  const doc = el.ownerDocument
  const view = b.editor.view === true
  const part = name => {
    const found = el.querySelector(`[data-editor="${name}"]`)
    if (!found) throw new ValueError(`the code editor has no part ${show(name)}`)
    return found
  }
  const input = view ? null : part("input")
  const overlay = part("overlay")
  const scroller = input ?? overlay
  const numbers = part("numbers")
  const sizer = part("sizer")
  const list = part("list")
  const templates = {line: part("line"), run: part("run"), mark: part("mark"), gutter: part("gutter"), marker: part("marker")}
  const clone = name => doc.importNode(templates[name].content.firstElementChild, true)
  const inner = (node, name) => node.querySelector(`[data-editor="${name}"]`)
  const severe = (node, severity) => {
    if (severity) node.setAttribute("data-severity", severity)
    else node.removeAttribute("data-severity")
  }
  let markers = []
  let classes
  let shown = ""
  const text = () => (input ? input.value : shown)
  // The lines of the overlay and of the gutter and the items of the list as drawn, each with what it
  // shows, so a redraw changes only what changed and a focused item stays.
  const lines = []
  const rows = []
  const items = []
  const widest = clone("gutter")
  sizer.append(widest)

  // A segment of a line (editorLines): its text alone, or a mark of its severity, or a run of its
  // highlight class, the class's color the theme's.
  function segment(s) {
    if (s.severity === null && s.class === undefined) return doc.createTextNode(s.text)
    const node = clone(s.severity === null ? "run" : "mark")
    severe(node, s.severity)
    if (s.class !== undefined) node.setAttribute("data-class", s.class)
    if (s.end) node.setAttribute("data-end", "")
    node.textContent = s.text
    return node
  }

  function draw() {
    const drawn = editorLines(text(), markers, classes)
    drawn.forEach((line, i) => {
      const shows = JSON.stringify(line.segments)
      if (!lines[i]) {
        lines.push({el: clone("line"), shows: null})
        overlay.append(lines[i].el)
      }
      if (lines[i].shows !== shows) {
        lines[i].el.replaceChildren(...line.segments.map(segment))
        lines[i].shows = shows
      }
      if (!rows[i]) {
        const row = clone("gutter")
        inner(row, "number").textContent = String(i + 1)
        rows.push({el: row, icon: inner(row, "icon"), shows: null})
        numbers.append(row)
      }
      if (rows[i].shows !== line.severity) {
        severe(rows[i].icon, line.severity)
        rows[i].shows = line.severity
      }
    })
    for (const gone of [...lines.splice(drawn.length), ...rows.splice(drawn.length)]) gone.el.remove()
    inner(widest, "number").textContent = String(drawn.length)
  }

  function drawList() {
    markers.forEach((m, i) => {
      if (!items[i]) {
        const item = clone("marker")
        const entry = {el: item, button: inner(item, "button"), icon: inner(item, "icon"), marker: m, shows: null}
        entry.button.addEventListener("click", () => reveal(entry.marker))
        items.push(entry)
        list.append(item)
      }
      const shows = JSON.stringify(m)
      items[i].marker = m
      if (items[i].shows !== shows) {
        items[i].button.textContent = markerText(b.messages, m)
        severe(items[i].icon, m.severity)
        items[i].shows = shows
      }
    })
    for (const gone of items.splice(markers.length)) gone.el.remove()
  }

  function follow() {
    if (input) {
      if (overlay.scrollTop !== input.scrollTop) overlay.scrollTop = input.scrollTop
      if (overlay.scrollLeft !== input.scrollLeft) overlay.scrollLeft = input.scrollLeft
    }
    if (numbers.scrollTop !== scroller.scrollTop) numbers.scrollTop = scroller.scrollTop
  }

  // The node of the overlay's line `line` that draws the column `column`: the mark over it, the mark
  // of the line's end past its last character, or the line.
  function markAt(line, column) {
    let at = 0
    for (const node of line.childNodes) {
      const n = Array.from(node.textContent).length
      const end = n === 0 && node.nodeType === node.ELEMENT_NODE
      if (column - 1 < at + n || end) return node.nodeType === node.ELEMENT_NODE ? node : line
      at += n
    }
    return line
  }

  // A marker's button scrolls its range into view: the browser scrolls the overlay, or a view's
  // lines, to the mark of the range's start, so the runtime measures nothing. In an editor it selects
  // the range in the textarea, the caret at its end, and the textarea takes the overlay's scroll
  // position; a view takes the focus, its lines' scroll position kept.
  function reveal(m) {
    if (input) {
      const {start, end} = markerSelection(input.value, m)
      input.focus()
      input.setSelectionRange(start, end)
    } else {
      overlay.focus({preventScroll: true})
    }
    const line = lines[Math.min(m.from.line, lines.length) - 1]?.el
    if (line) {
      markAt(line, m.from.line > lines.length ? Infinity : m.from.column).scrollIntoView({block: "nearest", inline: "nearest"})
      if (input) {
        input.scrollTop = overlay.scrollTop
        input.scrollLeft = overlay.scrollLeft
      }
    }
    follow()
  }

  scroller.addEventListener("scroll", follow)
  if (input) {
    input.addEventListener("input", () => {
      draw()
      follow()
    })
  }
  // Where the author opts in, Tab inserts indentation; Escape, then Tab, and Shift and Tab move the
  // focus as without it, so the field never holds the focus (D131).
  if (input && b.editor.tab === true) {
    let released = false
    input.addEventListener("keydown", event => {
      const indents = event.key === "Tab" && !released && !event.shiftKey && !event.altKey && !event.ctrlKey && !event.metaKey
      released = event.key === "Escape"
      if (!indents) return
      event.preventDefault()
      const spaces = indentation(input.value, input.selectionStart)
      if (!doc.execCommand?.("insertText", false, spaces)) {
        input.setRangeText(spaces, input.selectionStart, input.selectionEnd, "end")
        input.dispatchEvent(new Event("input", {bubbles: true}))
      }
    })
  }

  return {
    update() {
      const file = b.editor.file ? evaluate(b.editor.file, env) : undefined
      if (file !== undefined && typeof file !== "string") throw new ValueError(`the file ${show(file)} is no text`)
      const next = b.editor.markers ? editorMarkers(evaluate(b.editor.markers, env), file) : []
      const runs = b.editor.lines ? codeLines(evaluate(b.editor.lines, env)) : undefined
      markers = next
      classes = runs
      if (view) shown = runs ? codeText(runs) : ""
      draw()
      drawList()
      follow()
    },
  }
}

function liveView(anchor, b, env, rt) {
  if (Object.hasOwn(b, "if")) return chooseView(anchor, b, env, rt)
  if (Object.hasOwn(b, "each")) return repeatView(anchor, b, env, rt)
  if (Object.hasOwn(b, "program")) return programView(anchor, b, env, rt)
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
 * value that can repeat, so an item without a key or with the key of another one fails by name. With a
 * key that nobody knows the items cannot be told apart: the answer is that Unknown.
 */
export function itemKeys(b, list, env) {
  const keys = []
  const seen = new Set()
  const name = Array.isArray(b.key?.p) && b.key.p.length > 1 ? `key ${b.key.p.slice(1).join(".")}` : "key"
  for (const [i, item] of list.entries()) {
    const itemEnv = extend(env, b.as, item)
    if (b.pos) itemEnv[b.pos] = i
    const value = evaluate(b.key, itemEnv)
    if (value instanceof Unknown) return value
    const key = keyOf(value)
    if (key === undefined) throw new ValueError(`item ${i + 1} of the list has no ${name}`)
    if (seen.has(key)) throw new ValueError(`the ${name} ${show(textOf(value))} occurs twice in the list`)
    seen.add(key)
    keys.push({key, item, env: itemEnv})
  }
  return keys
}

/**
 * The line that says of the list of the template `anchor` that nobody knows it (records/console-design.md
 * D227): a row over all columns in a table, an entry in a list, else a paragraph. It stands in the place
 * of the items, so the line of an empty list does not show.
 */
function unknownLine(anchor) {
  const create = name => anchor.ownerDocument.createElement(name)
  const row = anchor.content.firstElementChild
  const line = create(["tr", "li", "td"].includes(row?.localName) ? row.localName : "p")
  line.className = "ui-unknown"
  if (line.localName !== "tr") return {line, text: line}
  const text = create("td")
  text.colSpan = Math.max(1, row.cells.length, anchor.parentNode.closest?.("table")?.rows[0]?.cells.length ?? 0)
  line.append(text)
  return {line, text}
}

/**
 * A template whose content shows once per item of a list, keyed, in the template's place; `at` holds
 * the item's instance path, from which the paths inside it start. The keys are checked before any
 * node changes, so a list that breaks its key leaves the page as it was. A list that nobody knows is
 * no empty one: a line says so in its place.
 */
function repeatView(anchor, b, env, rt) {
  let items = new Map()
  let said
  function say(unknown) {
    if (!unknown) {
      said?.line.remove()
      said = undefined
      return
    }
    if (!said) {
      said = unknownLine(anchor)
      anchor.parentNode.insertBefore(said.line, anchor)
    }
    if (said.text.textContent !== unknown.text) said.text.textContent = unknown.text
  }
  function place() {
    const list = evaluate(b.each, env)
    const found = list instanceof Unknown ? list : itemKeys(b, Array.isArray(list) ? list : [], env)
    const unknown = found instanceof Unknown ? found : undefined
    say(unknown)
    const next = new Map()
    for (const {key, item, env: itemEnv} of unknown ? [] : found) {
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
    const given = [...items.values()]
    // The reader of a table orders its rows (D222).
    const order = SORTED.get(anchor.parentNode)
    const entries = order ? order(given, entry => entry.view.nodes().find(n => n.localName === "tr")) : given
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
      say(undefined)
      for (const entry of items.values()) entry.view.dispose()
      items = new Map()
    },
    nodes: () => said ? [said.line] : [...items.values()].flatMap(entry => entry.view.nodes()),
  }
}

/**
 * Reads again each of `queries` whose use names `command` in `after` (records/console-design.md
 * D207). A query inside another of them waits until the read around it has ended: one that this read
 * drops is not read, and one that has read since the command ended is not read twice. A query is
 * {use, outer, stale, read}: `outer` the query around it, `stale` that no read of it has begun since
 * the command ended, `read` ends with the read it begins or finds open.
 */
export function readAfter(queries, command) {
  const asked = new Set([...queries].filter(q => q.use.after?.includes(command)))
  for (const q of asked) q.stale = true
  const around = q => {
    let at = q.outer
    while (at && !asked.has(at)) at = at.outer
    return at
  }
  const inside = outer => {
    for (const q of asked) if (queries.has(q) && around(q) === outer) q.read().finally(() => inside(q))
  }
  inside(undefined)
}

/**
 * Whether each of `queries` whose use names `command` in `after` has read since the first `at` reads
 * of the page (records/console-design.md D208): its `answered` is the number of the last read the
 * service answered.
 */
export function readSince(queries, command, at) {
  return [...queries].every(q => !q.use.after?.includes(command) || q.answered > at)
}

/** A template whose content shows once in a Query scope, which its use loads and reloads. */
function queryView(anchor, b, env, rt) {
  const use = rt.program.uses[b.query]
  if (!use) throw new ValueError(`the program has no use ${show(b.query)}`)
  const holder = {state: {phase: new Member("Loading"), data: undefined, error: ""}}
  const entry = {use, outer: rt.within, stale: false, answered: 0}
  const body = instance(anchor, extend(env, b.as, scopeRecord(holder, ["phase", "data", "error"])), {...rt, within: entry})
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
    const began = rt.times.now()
    try {
      body.update()
    } catch (e) {
      if (s.event !== "answered" || !(e instanceof ValueError)) throw e
      holder.state = loadedStep(before, {event: "failed", error: errorText(e, b.messages)}) ?? before
      body.update()
    }
    if (!use.page) rt.times.rendered(began)
  }
  function currentPath() {
    const args = {}
    for (const [field, expr] of Object.entries(b.args ?? {})) args[field] = evaluate(expr, env)
    return buildRequest(use, args, b.path).path
  }
  let begun = 0
  const poll = poller({
    load() {
      entry.stale = false
      begun = ++rt.reads.begun
      return use.page ? rt.times.read() : rt.transport(b.query).api.get(path ?? currentPath())
    },
    onData(json) {
      entry.answered = begun
      step({event: "answered", data: decodeAnswer(rt.program.types, use.answer, json, use.unread, valueOptions(rt, use))})
      for (const hear of [...rt.reads.heard]) hear()
    },
    onError(e) {
      if (!outcomeUnknown(e) && !e.unsent) entry.answered = begun
      step({event: "failed", error: errorText(e, b.messages)})
      for (const hear of [...rt.reads.heard]) hear()
    },
    // A recorded answer is the same each time.
    every: rt.program.recorded && !use.base ? null : use.refresh ?? null,
    timers: rt.timers,
  })
  entry.reload = () => poll.reload()
  entry.failed = () => holder.state.phase.name === "Failed"
  entry.read = () => entry.stale ? poll.reload() : poll.ended()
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
 * bytes), `performance` (the browser's, a page's clock) and `loaded`, which calls its argument after the
 * load event; a page that runs a program also `import` (an ES module by its address), `subtle` (Web
 * Crypto's) and `microtask`. Each run whose `autostart` holds starts before the page is bound, so
 * a use with a base waits for its listener rather than failing; a Query of such a use that failed,
 * as one does while its run is not running, reloads once the run listens again.
 */
export function mount(program, root, io) {
  if (program?.schema !== SCHEMA) throw new ValueError(`the program is no ${SCHEMA}: ${show(program?.schema)}`)
  const up = program.root ?? ""
  if (typeof up !== "string" || !ROOT.test(up)) throw new ValueError(`the program's root ${show(up)} is no way up to the site's root directory`)
  // Its requests start at the address the page names for its data (records/console-design.md D216), else
  // where its files lie.
  const data = program.data ?? up
  if (program.data !== undefined && (typeof data !== "string" || !ADDRESS.test(data))) {
    throw new ValueError(`the address of the program's data ${show(data)} is no address on the page's server`)
  }
  const api = program.recorded ? client(recordedFetch(program.recorded)) : client(io.fetch, data)
  const send = sender(api, io)
  const loader = {fetch: io.fetch, import: io.import, subtle: io.subtle}
  const runs = (program.runs ?? []).map(spec => runHandle(spec, {
    host: () => hostModule(up, program.host, loader),
    program: () => verifiedFile(io.fetch, up, spec.program?.path, spec.program?.digest, io.subtle),
    interpreter: up + RUN_INTERPRETER,
    timers: io.timers,
    microtask: io.microtask ?? (f => Promise.resolve().then(f)),
  }))
  const queries = new Set()
  const reread = () => { for (const q of queries) if (q.use.page) q.reload() }
  io.loaded?.(reread)
  // A use with a base talks to its run's listener; any other to the page's origin.
  const transports = new Map()
  const rt = {
    program,
    root: up,
    runs,
    transport(key) {
      const base = program.uses?.[key]?.base
      if (!base) return {api, send}
      if (!transports.has(key)) {
        const run = runs[base.run]
        if (!run) throw new ValueError(`the use ${show(key)} has its base on no run of the program: ${show(base.run)}`)
        const own = client(runFetch(run, base.listener), "")
        transports.set(key, {api: own, send: sender(own, io)})
      }
      return transports.get(key)
    },
    timers: io.timers,
    queries,
    // How many reads began, and what waits for one the service answered (D246).
    reads: {begun: 0, heard: new Set()},
    times: pageTimes(io.performance, reread),
    ages: ages({clock: io.performance, timers: io.timers}),
    wall: () => io.now(),
    binding(n) {
      const b = program.bindings?.[Number(n)]
      if (b === null || typeof b !== "object") throw new ValueError(`the program has no binding ${show(n)}`)
      return b
    },
    reloadAfter: command => readAfter(rt.queries, command),
    readSince: (command, at) => readSince(rt.queries, command, at),
  }
  runs.forEach((run, i) => run.watch(s => {
    if (s.event !== "listened") return
    const name = s.names[s.names.length - 1]
    for (const q of rt.queries) if (q.use.base?.run === i && q.use.base.listener === name && q.failed()) q.reload()
  }))
  for (const [i, run] of runs.entries()) if (program.runs[i].autostart !== false) run.start()
  return bind([...root.childNodes], Object.create(null), rt)
}

/** How the answers of `use` decode their tagged values: its model and the page's unknown text. */
function valueOptions(rt, use) {
  return {model: use.values ?? MODEL1, unknown: rt.program.unknown}
}

/**
 * The POST of a command's request {path, body, key} by `api` (client): it carries the
 * Idempotency-Key `key`; a request without one gets one of a new nonce and holds it from then on, its
 * time the clock's corrected by the last key-expired answer (keySkew). It is sent once; after the
 * use's timeout it fails with NoAnswer. The answer is read by its status
 * and body alone: no response header is required, neither the key echoed nor `Spec-Service`, which
 * the runner's service sends and spec's Go service does not (A-9); that service ignores the key.
 * `io` holds `timers`, `now` and `random`.
 */
export function sender(api, io) {
  // The difference between the service's time and this clock, from the last key-expired answer
  // (keySkew); added to the time of every key.
  let skew = 0
  return async function send(request, use) {
    request.key ??= idempotencyKey(Math.max(0, io.now() + skew), io.random(16))
    const controller = new AbortController()
    let timedOut = false
    const timer = use.timeout ? io.timers.setTimeout(() => { timedOut = true; controller.abort() }, use.timeout) : null
    try {
      return await api.post(request.path, request.body, {
        headers: {"idempotency-key": request.key},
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

/**
 * Closes each open menu (records/console-design.md D183) of `menus` that a click on `target` leaves: a
 * click outside it, or on a link in it, which chooses. Without the runtime a menu stays open until
 * the person closes it by its label.
 */
export function leaveMenus(menus, target) {
  for (const menu of menus) if (!menu.contains(target) || target.closest("a[href]")) menu.open = false
}

if (typeof document !== "undefined") {
  document.addEventListener("click", event => {
    if (event.target instanceof Element) leaveMenus(document.querySelectorAll(".ui-menu[open]"), event.target)
  })
  const source = document.getElementById("ui-live")
  const root = document.getElementById("ui-root")
  if (source && root) {
    mount(parseJson(source.textContent), root, {
      fetch: (path, init) => globalThis.fetch(path, init),
      timers: {setTimeout: (f, ms) => globalThis.setTimeout(f, ms), clearTimeout: id => globalThis.clearTimeout(id)},
      now: () => Date.now(),
      random: n => globalThis.crypto.getRandomValues(new Uint8Array(n)),
      performance: globalThis.performance,
      loaded: f => globalThis.addEventListener("load", () => globalThis.setTimeout(f)),
      import: path => import(new URL(path, document.baseURI).href),
      subtle: globalThis.crypto?.subtle,
      microtask: f => queueMicrotask(f),
    })
  }
}

;(() => {
  if (typeof document === "undefined") return
  const KEY = "entaxis-theme"
  const root = document.documentElement
  const saved = (() => {
    try {
      const value = localStorage.getItem(KEY)
      return value === "light" || value === "dark" ? value : null
    } catch {
      return null
    }
  })()
  if (saved) root.dataset.theme = saved
  const toggle = () => {
    const shown = root.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
    const next = shown === "dark" ? "light" : "dark"
    root.dataset.theme = next
    try {
      localStorage.setItem(KEY, next)
    } catch {}
  }
  const mount = () => {
    const header = document.querySelector("header.kit-header")
    if (!header) return
    const button = document.createElement("button")
    button.type = "button"
    button.className = "kit-theme-toggle"
    button.setAttribute("aria-label", "Toggle color theme")
    button.textContent = "◐"
    button.addEventListener("click", toggle)
    header.append(button)
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount)
  else mount()
})()

// The strictness check of IR-11 for the runtime (records/console-design.md D83): app.js holds no
// word of a page. Every text it shows is a message of the IR, which the live program holds. The
// test reads app.js as JavaScript tokens and takes each string literal and the literal parts of each
// template literal, outside comments and regular expressions, and requires every word in them, a
// run of two or more letters, to be one of the machine tokens below: names of attributes, kinds,
// members, cases, placeholders, protocol keys, methods, media types and expression forms, each
// where the runtime uses it.
//
// The one exception is a diagnostic: the message of a ValueError or an HttpError, the values of a
// RunFailure (the case of a run's failure and the `detail` it fills), the reason of a TypeError or
// a DOMException (a run that does not answer, the `reason` of the message `network`), and the name a
// diagnostic gives the value it names (the parameter `what` of the runtime's functions, and a local
// `what`). It names a breach of the protocol or of the program in the runtime's terms (a type, a
// field, a clause), reaches the page only as the machine value of the placeholder `detail` of the
// IR's messages `answer` and `input`, and is never the message of a person's entry, which is an
// EntryProblem filled from the IR's message of its case.
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {test} from "node:test"

const SOURCE = readFileSync(new URL("./app.js", import.meta.url), "utf8")

// What the runtime does with a node is a statement of the tree, which the writer marks (D183): a name
// of the kit is a look, and a component outside the kit may have another.
test("the runtime names no class of the kit", () => {
  assert.deepEqual(SOURCE.match(/\bkit-[a-z-]+/g) ?? [], [])
})

// The machine tokens of the runtime's literals outside its diagnostics.
const MACHINE = new Set([
  // The codes of the cases of the IR's messages and the placeholders the runtime fills by a computed
  // name (D83); the others are names of properties, no literals.
  "above", "answer", "below", "duplicate", "empty", "entry", "error", "fraction",
  "http", "httpEmpty", "httpText", "input", "item", "key", "label", "malformed", "missing",
  "negative", "network", "repeated", "text", "timeout", "value",
  // The kinds of the controls (data-value) and of the tagged values (contracts §1) and the part `kind`
  // a path reads of one (D117), the members of the body of a request, the fields of the scopes and of
  // their steps (.model/live.spec), the local state.
  "bool", "decimal", "duration", "list", "map", "member", "ms", "name", "nat", "option", "record", "ref",
  "kind",
  "items", "data", "draft", "phase", "runError", "answered", "failed", "dispose", "present",
  // The members of the scopes' phases and the outcomes and fields of a trace line (service.spec).
  "Answered", "Disposed", "Failed", "Idle", "Loading", "Pending", "Ready", "Busy",
  "unknown", "initial", "refusal", "open",
  "step", "set",
  // The names of the error classes.
  "ValueError", "HttpError", "NoAnswer", "EntryProblem", "EntryError",
  // The transport: methods, headers, media type, cache mode, the API's codes (key-expired,
  // run-error).
  "GET", "POST", "HTTP", "application", "json", "content", "type", "idempotency", "no", "store",
  "expired", "run",
  // The live program: its schema, binding forms, expression forms and types (schema ui-web/12,
  // spec-model/1).
  "ui", "web", "if", "each", "query", "sx", "tone", "none", "eq", "ne", "and", "or", "not", "implies", "istrue",
  // A count of a list or a map (D140) and the orderings (D141); a decimal and a duration literal and
  // the kinds a comparison compares, decimal and duration, listed above (D148).
  "count", "lt", "le", "gt", "ge", "dec", "dur",
  "absent", "unique", "identity", "named", "enum", "null", "false",
  "Option", "List", "Map", "Text", "Natural", "Decimal", "Bool", "Value",
  // The values of spec-model/2 (contracts §1, spec-model/2; D144): the models a use names, the kinds
  // and keys of its tagged values.
  "spec", "model", "kind", "int", "natural", "seconds", "time", "payload", "fields", "field", "entries",
  "octets", "secret",
  // HTML: the attributes the runtime reads or sets and their values.
  "id", "class", "role", "for", "href", "pattern", "inputmode", "aria", "describedby", "errormessage", "invalid",
  // The closed set of a Choice's members (data-closed-set, D150), which a member of spec-model/2 names.
  "closed",
  // The state of an available disclosure, which the style sheet reads (data-available, D173).
  "available",
  "busy", "true", "required", "checked", "disabled", "radio", "submit", "button", "click", "change", "live",
  "root",
  // A meter's numbers and a bar's value and fill (D105, D107).
  "min", "max", "low", "high", "optimum", "bar", "fill",
  // A ring's value, its track, its arcs and their sum (D181), and a menu to close (D183).
  "part", "ring", "track", "arc", "pathLength", "dasharray", "dashoffset", "sum", "menu",
  // What the points of a figure's past are held to one kind of, their times and their values (D219).
  "times", "values", "at",
  // The element of a name in a text (D237).
  "code",
  // The times a Time says (D221).
  "since", "until", "asOf",
  // A figure of a cell, a total under its column and the order a column sorts its rows by (D222).
  "figure", "total", "span", "table", "thead", "th", "sort", "sorts", "ascending", "descending",
  // A state graph's marks (D121): the bindings, the attributes that name a node and an edge, the
  // classes and the value of aria-current of the current node.
  "current", "enabled", "taken", "node", "transitions",
  // A state graph known at run time alone (D125): the files of the layout module, the selectors of
  // the template of parts, the groups and the paragraph of its fault, the SVG elements and the
  // attributes the runtime sets, the message of its fault.
  "graph", "mjs", "wasm", "scope", "template", "parts", "fault", "defs", "nodes", "edge", "edges",
  "tspan", "circle", "path", "marker", "markerWidth", "markerHeight", "viewBox", "width", "height",
  "cx", "cy", "stroke", "end", "url", "layout",
  // The marks of an edge's state (D168): the bindings and classes of a guard undecided or failed,
  // the legend's list, its entries by mark and the hidden ones.
  "maybe", "failing", "legend", "hidden",
  // A code editor and a code view (D129 to D136): the codes of its messages and the severities of its markers
  // (data-severity), its parts (data-editor), the end of a line a mark covers (data-end), the events
  // and keys it handles, the editing command that inserts indentation where Tab indents, and the
  // granularity of the characters a mark never splits, how a marker's mark is scrolled into view, and
  // the message and the note of a change of the data under a draft (D136).
  "warning", "note", "marker", "severity", "editor", "overlay", "numbers", "sizer", "line", "mark", "gutter",
  "icon", "end", "labelledby", "scroll", "keydown", "Tab", "Escape", "insertText", "grapheme", "nearest", "changed",
  // A run in the page (records/run-host-design.md §4): the files and the version of entaxis-host's
  // page module and cir's interpreter, the program's form, the members, events and fields of its
  // machine (.model/live.spec RunState), the members of its streams, the host's code not-isolated,
  // the digest's algorithm and prefix, the binding form `program` and the event of an abort.
  "entaxis", "host", "js", "cir", "interpreted", "program",
  "Starting", "Running", "Stopping", "Ended", "start", "started", "listened", "admitted", "wrote", "stop", "ended",
  "status", "output", "dropped", "listening", "open",
  "Stdout", "Stderr", "Channel", "isolated", "SHA", "sha", "abort",
  // The results of typeof.
  "bigint", "boolean", "function", "number", "object", "string", "undefined",
  // The 64 characters of a nonce of an Idempotency-Key.
  "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz",
  // The entry of the browser's clock that holds the end of the load, and the event after it (D212).
  "navigation", "load",
  // The rows a filter chooses from, the texts it reads and the count it writes (D187).
  "li", "tr", "tbody", "filter", "facet", "shown",
  // A CopyButton (D239): the two cases of its messages.
  "copied", "refused",
  // What says that nobody knows a list or a value, and the drawing it stands for (D227).
  "td", "meter", "fieldset",
  // The state of a button that stays pressed (D245), of its attribute.
  "pressed",
  // A Stage (D236): its view and its frame, the state before its script runs, the types of the messages
  // between the page and the frame, and the events that bring one.
  "stage", "view", "iframe", "waiting", "hello", "ready", "select", "show", "message", "hashchange",
])

/** The index of the parameter `what` of each function `src` declares, by its name. */
function whatParameters(src) {
  const out = new Map()
  for (const [, name, params] of src.matchAll(/function\s+([A-Za-z_$][\w$]*)\s*\(([^)]*)\)/g)) {
    const at = params.split(",").map(p => p.trim().split(/\s|=/)[0]).indexOf("what")
    if (at >= 0) out.set(name, at)
  }
  return out
}

/**
 * The string literals and the literal parts of the template literals of `src`, comments and
 * regular expressions left out: each {text, at, diagnostic}.
 */
function literals(src) {
  const whats = whatParameters(src)
  const out = []
  // The open parentheses: whether they hold the arguments of a diagnostic, the index of the argument
  // `what` of the function they call, the argument at hand, and the brackets open in it.
  const frames = []
  let i = 0
  let last = ""
  let localWhat = false
  const diagnostic = () => localWhat || frames.some(f => f.diag || f.arg === f.what)
  const regexAfter = () =>
    last === "" || /[(,=:[!&|?{};+\-*%<>~^]$/.test(last) || /^(return|typeof|case|of|in|else)$/.test(last)
  function quoted(quote) {
    let text = ""
    i++
    while (i < src.length && src[i] !== quote) {
      if (src[i] === "\\") {
        text += src[i + 1]
        i += 2
        continue
      }
      text += src[i++]
    }
    i++
    return text
  }
  function template() {
    i++
    let text = ""
    let start = i
    while (i < src.length && src[i] !== "`") {
      if (src[i] === "\\") {
        text += src[i + 1]
        i += 2
        continue
      }
      if (src[i] === "$" && src[i + 1] === "{") {
        out.push({text, at: start, diagnostic: diagnostic()})
        text = ""
        i += 2
        code("}")
        i++
        start = i
        continue
      }
      text += src[i++]
    }
    out.push({text, at: start, diagnostic: diagnostic()})
    i++
  }
  function code(until) {
    let depth = 0
    while (i < src.length) {
      const c = src[i]
      if (c === until && depth === 0) return
      if (c === "/" && src[i + 1] === "/") {
        i = src.indexOf("\n", i)
        if (i < 0) i = src.length
        continue
      }
      if (c === "/" && src[i + 1] === "*") {
        i = src.indexOf("*/", i) + 2
        continue
      }
      if (c === '"' || c === "'") {
        const at = i
        out.push({text: quoted(c), at, diagnostic: diagnostic()})
        last = "x"
        continue
      }
      if (c === "`") {
        template()
        last = "x"
        continue
      }
      if (c === "/" && regexAfter()) {
        i++
        let inClass = false
        while (i < src.length && (inClass || src[i] !== "/")) {
          if (src[i] === "\\") i++
          else if (src[i] === "[") inClass = true
          else if (src[i] === "]") inClass = false
          i++
        }
        i++
        while (/[a-z]/.test(src[i] ?? "")) i++
        last = "x"
        continue
      }
      const frame = frames.at(-1)
      if (c === "\n") localWhat = false
      if (c === "(") {
        const before = src.slice(Math.max(0, i - 40), i)
        const callee = /([A-Za-z_$][\w$]*)\s*$/.exec(before)?.[1]
        frames.push({
          diag: /new\s+(ValueError|HttpError|RunFailure|TypeError|DOMException)\s*$/.test(before),
          what: whats.get(callee) ?? -1,
          arg: 0,
          open: 0,
        })
      } else if (c === ")") {
        frames.pop()
      } else if (c === "{") {
        depth++
        if (frame) frame.open++
      } else if (c === "}") {
        depth--
        if (frame) frame.open--
      } else if (c === "[") {
        if (frame) frame.open++
      } else if (c === "]") {
        if (frame) frame.open--
      } else if (c === "," && frame && frame.open === 0) {
        frame.arg++
      }
      if (/\s/.test(c)) {
        i++
        continue
      }
      const word = /^[A-Za-z_$][\w$]*/.exec(src.slice(i, i + 40))
      if (word) {
        // A local `what` is the name a diagnostic gives the value it names.
        if (word[0] === "what" && /^(const|let)$/.test(last) && /^\s*=/.test(src.slice(i + 4))) localWhat = true
        last = word[0]
        i += word[0].length
        continue
      }
      last = c
      i++
    }
  }
  code(null)
  return out
}

const words = text => text.match(/\p{L}{2,}/gu) ?? []

/** The words of `src`'s literals outside its diagnostics that are no machine token. */
const foreignWords = src =>
  literals(src).filter(l => !l.diagnostic).flatMap(l => words(l.text)).filter(w => !MACHINE.has(w))

test("the runtime's literals hold machine tokens only, outside its diagnostics", () => {
  const found = literals(SOURCE)
  assert.ok(found.length > 400, `${found.length} literals`)
  assert.ok(found.filter(l => l.diagnostic).length > 100, "the diagnostics")
  const foreign = []
  const used = new Set()
  for (const {text, at, diagnostic} of found) {
    if (diagnostic) continue
    for (const w of words(text)) {
      if (MACHINE.has(w)) used.add(w)
      else foreign.push(`${SOURCE.slice(0, at).split("\n").length}: ${w} in ${JSON.stringify(text)}`)
    }
  }
  assert.deepEqual(foreign, [])
  // Each machine token is used: the list holds no word the runtime no longer has.
  assert.deepEqual([...MACHINE].filter(w => !used.has(w)), [])
})

test("the scan finds a word of a page outside a diagnostic, and passes over a diagnostic, a comment and a pattern", () => {
  assert.deepEqual(foreignWords('el.textContent = "Request failed"'), ["Request"])
  assert.deepEqual(foreignWords("const t = `${label}: is too fine`"), ["is", "too", "fine"])
  assert.deepEqual(foreignWords('const t = x ? "Add" : "Remove"'), ["Add", "Remove"])
  assert.deepEqual(foreignWords('f({a: "Remove", b: [1, 2]}, "Add")'), ["Remove", "Add"])
  assert.deepEqual(foreignWords("throw new ValueError(`${what}: is no decimal`)"), [])
  assert.deepEqual(foreignWords('throw new ValueError(`${what}: ${show(x)} is ${"not a list"}`)'), [])
  assert.deepEqual(foreignWords('function g(x, what) {}\ng(1, "the field")\ng("Remove", "the field")'), ["Remove"])
  assert.deepEqual(foreignWords('const what = `the query parameter ${name}`\nconst t = "Add"'), ["Add"])
  assert.deepEqual(foreignWords("// a comment with words\nconst x = 1 / 2 / 3"), [])
  assert.deepEqual(foreignWords("const re = /^no answer$/"), [])
})

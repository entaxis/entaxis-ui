// Test harness, never part of a page: a local HTTP server that serves the writer's output for the
// console over writers/fixtures/console-kinds at / (index.html and app.css as tests/golden holds
// them, which the cargo test holds the writer's output to byte for byte, and app.js, the runtime
// itself) and answers api/... from a fixture (api.json) as the service API of run.md rev 5 does, on
// the default route table the console was built with (writers/fixtures/console-kinds/routes,
// records/console-design.md D160): GET api/<collection> the instances, POST
// api/<collection>/<id>/<event> with tagged arguments and an Idempotency-Key one trace line. The fixture's rules stand in for the service's machine, and its
// signatures for the events' parameters: a POST must give each parameter of its event once, as the
// tagged value of its type (contracts §1: a text, a nat, a bool, a decimal as the member named by its
// canonical numeral, a duration in ms, a member of the closed set), and nothing else, or it is
// answered with bad-input naming the argument (argumentProblem), as the service refuses an
// argument of another type. A parameter of type {"option": T} may be left out, the absent value of
// an Option, and else is a value of T; one of type {"list": T} is a tagged list of values of T, one
// of type {"map": [K, V]} a tagged list of entries, each the tagged list of a key of K and a value
// of V, no two of one key (contracts §1, a Map; §2, argument-type). The body is read with its naturals exact (parseJson).
// `failing` turns on the answers of a service in trouble: a GET or POST that fails with 503, a POST
// whose step stops with the named run error `failing.runError` (500 run-error, run.md rev 5), per
// instance the fields `failing.runErrors[name]` names in error, which a GET leaves out of the
// instance's values and lists in its runErrors, the instance `failing.twice`, which a GET lists
// twice, and `failing.panic`, with which a GET or a POST ends as the Go service of spec 0078078 ends
// a run error: in a panic that closes the connection without an answer (run.md rev 5, The Go
// service; only the runner's service answers run-error and runErrors). Beside the console it serves the synthetic trace page of writers/fixtures/jsx/trace at
// /trace.html (tests/golden/trace-page) and answers its GET api/_trace?limit=…&initial=… with the
// last `limit` lines of `trace`, the initial ones only when `initial` is true, after checking each
// query parameter as the service does (traceQuery). The log keeps each request's query. It also
// serves the static guide page of writers/fixtures/jsx/document at /docs/guide.html, below the site's
// root directory (tests/golden/document-page), which calls no API, and the synthetic studio page of
// writers/fixtures/jsx/studio at /studio.html (tests/golden/studio-page), whose routes lie under
// /_/studio, outside api/ (records/console-design.md D67): GET _/studio/types answers `studio.types`
// and GET _/studio/sim/<type> the simulation `studio.sims[type]`, 404 for a type it has none of;
// POST _/studio/forget drops the first type and answers it.
// The synthetic machine page of writers/fixtures/jsx/machine at /machines.html
// (tests/golden/machine-page) draws each type's graph, and its GET _/machine/<type> answers the
// simulation `machine.sims[type]`, the marks of the graph, 404 for a type it has none of. The
// synthetic live graph pages of writers/fixtures/jsx/livegraph at /live.html, /current.html and
// /hidden.html (tests/golden/livegraph-page) draw a graph known at run time alone, the second with
// its current node alone marked (records/console-design.md D166), the third in the second panel of
// segmented tabs and in a closed disclosure (D167): their GET _/machine/<type>/live answers
// `machine.live[type]`, the graph with its marks, and the server serves ui-layout's wasm module
// and its glue beside app.js, /graph.wasm and /graph.mjs, as spec-ui builds them in from
// writers/spec-ui/layout/ (records/console-design.md D125, D190). The
// synthetic marks page of writers/fixtures/jsx/marks (D168, tests/golden/marks-page) lies at
// /marks/marks.html with its own app.css, which holds both modes, and calls no API. Beside it lies
// /marks/past.html and names.html, whose api/visits their test answers itself, and /marks/depot.html, whose
// api/parcels its test answers itself.
// The lowered documents (records/console-design.md D70) lie below the root too: the contract's
// scenario at /guides/getting-started.html (tests/golden/document-lowered) and the handbook of
// writers/fixtures/documents at /handbook/index.html and /handbook/shop/returns.html, and its
// catalog, whose tables and lists spec-document expands (D82), at /shop/catalog.html, and its
// report, whose tables and lists hold data (D97), at /report/data.html (tests/golden/documents);
// none calls an API. The console with the synthetic branding overlay
// Example Co (records/console-design.md D99, tests/golden/brand-console) lies at /brand/index.html
// with its app.css and logo.svg, for a context without JavaScript. The page of key figures with the
// synthetic overlay of writers/fixtures/brand/shipped.spec, which ships an icon and a font (D194,
// tests/golden/shipped-page), lies at /shipped/figures.html. The synthetic page of key figures
// and toned badges of writers/fixtures/jsx/figures (D100, tests/golden/figures-page) lies at
// /figures.html and calls no API. The synthetic page of tones a mapping gives (D101,
// tests/golden/tones-page) lies at /tones.html and reads GET api/tickets; a test changes an
// instance's state through `collections`, the fixture's live data, to see its badge's tone follow.
// The synthetic page of runs of writers/fixtures/jsx/runs (D188, tests/golden/runs-page) lies at
// /runs.html, reads GET api/workbench/scenarios and posts the runs its buttons press.
// The page of key figures written as a single file (records/console-design.md D104,
// tests/golden/single-file), a static report with no live binding, lies at /single-file.html,
// which holds its style sheet and its runtime and calls no API.
// The synthetic report page of writers/fixtures/jsx/report lies at /report.html
// (tests/golden/report-page); its GET api/report/jobs answers `report.jobs`, the slowest jobs of
// the run (records/console-design.md D107).
// The synthetic workbench page of writers/fixtures/jsx/workbench lies at /workbench.html
// (tests/golden/workbench-page); its GET api/workbench/diagnostics answers `workbench.diagnostics`,
// the model's errors, warnings and open obligations and since D148 the share decided, a tagged
// decimal, and its GET api/workbench/scenarios `workbench.scenarios`, each since D148 with the time
// its last run took, a tagged duration (records/console-design.md D140). POST api/workbench/undo and
// api/workbench/redo move the diagnostics back to the last of `workbench.past` or forward to the
// last of `workbench.future` and answer the steps left of each (D142). POST
// api/workbench/scenarios/{scenario}/run sets the scenario's status to `workbench.outcome`, else
// passed, and answers the scenario (D143). POST api/workbench/seed takes `args` of one `seed`, an
// int of spec-model/2 (contracts §1), keeps it as `workbench.seed` and answers it (D145). POST
// api/workbench/plan takes `args` of a priority, a list of levels and a map of rates keyed by
// priority, each member of spec-model/2 named with its enum WorkbenchPriority, keeps them as
// `workbench.plan` and answers the priority; a member without its type is refused (D150). GET
// api/workbench/params answers `workbench.params`, the parameters of a generic fire form, each with
// the name of its enum and its members, and POST api/workbench/fire takes `args` of one member per
// parameter, each named with that enum, keeps them as `workbench.fired` and answers the number of
// inputs, an int of spec-model/2; a member without its type is refused (D151).
// The synthetic page of pictures of writers/fixtures/images lies at /images.html
// (tests/golden/images-page) beside its raster image /photo.png, the resource's bytes as the writer
// writes them; its SVG stands in the page (D161).
// The synthetic board of writers/fixtures/jsx/records, which shows the stored values of a model's
// records, lies at /board.html (tests/golden/records-page) and calls no API (D170).
// The synthetic pages of writers/fixtures/jsx/links, whose links go to an anchor, to a page of the
// site, to a file the build ships and to external addresses, lie at /links/links.html and, one
// directory below that site's root, at /links/guide/about.html (tests/golden/links-page), with the
// app.css of the marks page, which holds both modes; the file their unit declares as a resource, the
// fixture's files/issues.csv, lies at /links/files/issues.csv, where a build ships it (D172).
// The console over console-kinds built from spec-model/2 lies at /v2/ (tests/golden/console-kinds-v2),
// in front of a stand-in of spec-service/4 (spec docs/build.md §5.1) under /v2/api/ with the fixture
// api4.json: GET /v2/api/<collection> its instances, each with its lifecycle, params, state and the
// commands that can move, as the Go service of console-kinds lists them at spec w16-sysn 09fe8e8
// (unknown until the inputs are given; close alone known), and POST
// /v2/api/<collection>/<id>/<event> one trace line of spec-model/2, each argument a tagged value of
// spec-model/2 of its parameter's type (argumentProblem4): a member with its enum's name (`type`),
// a map as {kind: map, entries}. The fixture's copies stand in for the
// outcomes' effects. No Idempotency-Key is required (/4 ignores it).
// The synthetic pages of programs run in the page (records/run-host-design.md §9.2,
// tests/golden/run-page) lie at /echo.html, /mirror.html, /actors.html, /pair.html and
// /narrow.html, beside the files of the run host as `task run-host` writes them to build/run-host/
// and the programs /echo-api.wasm and /mirror.json, the fixtures' bytes. The golden pages name the
// digests of a stand-in of the host (tests/run.rs), so a page is served with those of the files here
// in their place. They and their files come cross-origin isolated (Cross-Origin-Opener-Policy:
// same-origin, Cross-Origin-Embedder-Policy: require-corp, Cross-Origin-Resource-Policy:
// same-origin, as serve.mjs sends them) while `run.isolated` holds; `run.csp` adds a
// Content-Security-Policy to the pages and to the module, the worker's script; `run.program`
// replaces the bytes of /echo-api.wasm, a file changed after the build. The runs' requests never
// reach this server: the page sends them to the program in its worker.
// Each golden page lies at /golden/<its path below tests/golden> too, without an entry here: the address leads to the
// page's own address when it has one above, and else gives the file, with the style sheet of its directory or, where
// that holds none, the one with both looks, and the runtime.
import {createHash} from "node:crypto"
import http from "node:http"
import {existsSync, readFileSync} from "node:fs"
import {MODEL2, canonical, parseJson, stringifyJson} from "../../runtime/app.js"

const golden = new URL("../golden/console-kinds/", import.meta.url)
const FILES = {
  "/": ["text/html; charset=utf-8", new URL("index.html", golden)],
  "/index.html": ["text/html; charset=utf-8", new URL("index.html", golden)],
  "/trace.html": ["text/html; charset=utf-8", new URL("../golden/trace-page/trace.html", import.meta.url)],
  "/docs/guide.html": ["text/html; charset=utf-8", new URL("../golden/document-page/docs/guide.html", import.meta.url)],
  "/studio.html": ["text/html; charset=utf-8", new URL("../golden/studio-page/studio.html", import.meta.url)],
  "/machines.html": ["text/html; charset=utf-8", new URL("../golden/machine-page/machines.html", import.meta.url)],
  "/live.html": ["text/html; charset=utf-8", new URL("../golden/livegraph-page/live.html", import.meta.url)],
  "/current.html": ["text/html; charset=utf-8", new URL("../golden/livegraph-page/current.html", import.meta.url)],
  "/hidden.html": ["text/html; charset=utf-8", new URL("../golden/livegraph-page/hidden.html", import.meta.url)],
  "/graph.mjs": ["text/javascript; charset=utf-8", new URL("../../../spec-ui/layout/graph.mjs", import.meta.url)],
  "/graph.wasm": ["application/wasm", new URL("../../../spec-ui/layout/graph.wasm", import.meta.url)],
  "/guides/getting-started.html": ["text/html; charset=utf-8", new URL("../golden/document-lowered/guides/getting-started.html", import.meta.url)],
  "/handbook/index.html": ["text/html; charset=utf-8", new URL("../golden/documents/handbook/index.html", import.meta.url)],
  "/handbook/shop/returns.html": ["text/html; charset=utf-8", new URL("../golden/documents/handbook/shop/returns.html", import.meta.url)],
  "/shop/catalog.html": ["text/html; charset=utf-8", new URL("../golden/documents/shop/catalog.html", import.meta.url)],
  "/report/data.html": ["text/html; charset=utf-8", new URL("../golden/documents/report/data.html", import.meta.url)],
  "/tones.html": ["text/html; charset=utf-8", new URL("../golden/tones-page/tones.html", import.meta.url)],
  "/runs.html": ["text/html; charset=utf-8", new URL("../golden/runs-page/runs.html", import.meta.url)],
  "/harbour.html": ["text/html; charset=utf-8", new URL("../golden/harbour-page/harbour.html", import.meta.url)],
  "/command.html": ["text/html; charset=utf-8", new URL("../golden/harbour-page/command.html", import.meta.url)],
  "/ships.html": ["text/html; charset=utf-8", new URL("../golden/harbour-page/ships.html", import.meta.url)],
  "/hub.html": ["text/html; charset=utf-8", new URL("../golden/hub-page/hub.html", import.meta.url)],
  "/figures.html": ["text/html; charset=utf-8", new URL("../golden/figures-page/figures.html", import.meta.url)],
  "/brand/index.html": ["text/html; charset=utf-8", new URL("../golden/brand-console/index.html", import.meta.url)],
  "/brand/app.css": ["text/css; charset=utf-8", new URL("../golden/brand-console/app.css", import.meta.url)],
  "/brand/logo.svg": ["image/svg+xml", new URL("../golden/brand-console/logo.svg", import.meta.url)],
  "/brand/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
  "/shipped/figures.html": ["text/html; charset=utf-8", new URL("../golden/shipped-page/figures.html", import.meta.url)],
  "/shipped/app.css": ["text/css; charset=utf-8", new URL("../golden/shipped-page/app.css", import.meta.url)],
  "/shipped/icon.svg": ["image/svg+xml", new URL("../golden/shipped-page/icon.svg", import.meta.url)],
  "/shipped/example-blocks.ttf": ["font/ttf", new URL("../golden/shipped-page/example-blocks.ttf", import.meta.url)],
  "/shipped/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
  "/single-file.html": ["text/html; charset=utf-8", new URL("../golden/single-file/figures.html", import.meta.url)],
  "/report.html": ["text/html; charset=utf-8", new URL("../golden/report-page/report.html", import.meta.url)],
  "/workbench.html": ["text/html; charset=utf-8", new URL("../golden/workbench-page/workbench.html", import.meta.url)],
  "/images.html": ["text/html; charset=utf-8", new URL("../golden/images-page/images.html", import.meta.url)],
  "/board.html": ["text/html; charset=utf-8", new URL("../golden/records-page/board.html", import.meta.url)],
  "/links/links.html": ["text/html; charset=utf-8", new URL("../golden/links-page/links.html", import.meta.url)],
  "/links/guide/about.html": ["text/html; charset=utf-8", new URL("../golden/links-page/guide/about.html", import.meta.url)],
  "/links/files/issues.csv": ["text/csv; charset=utf-8", new URL("../../../fixtures/jsx/links/files/issues.csv", import.meta.url)],
  "/links/app.css": ["text/css; charset=utf-8", new URL("../golden/marks-page/app.css", import.meta.url)],
  "/links/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
  "/photo.png": ["image/png", new URL("../../../fixtures/images/photo.png", import.meta.url)],
  "/marks/depot.html": ["text/html; charset=utf-8", new URL("../golden/depot-page/depot.html", import.meta.url)],
  "/marks/past.html": ["text/html; charset=utf-8", new URL("../golden/past-page/past.html", import.meta.url)],
  "/marks/names.html": ["text/html; charset=utf-8", new URL("../golden/past-page/names.html", import.meta.url)],
  "/marks/marks.html": ["text/html; charset=utf-8", new URL("../golden/marks-page/marks.html", import.meta.url)],
  "/marks/app.css": ["text/css; charset=utf-8", new URL("../golden/marks-page/app.css", import.meta.url)],
  "/marks/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
  "/v2/": ["text/html; charset=utf-8", new URL("../golden/console-kinds-v2/index.html", import.meta.url)],
  "/v2/index.html": ["text/html; charset=utf-8", new URL("../golden/console-kinds-v2/index.html", import.meta.url)],
  "/v2/app.css": ["text/css; charset=utf-8", new URL("app.css", golden)],
  "/v2/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
  "/app.css": ["text/css; charset=utf-8", new URL("app.css", golden)],
  "/app.js": ["text/javascript; charset=utf-8", new URL("../../runtime/app.js", import.meta.url)],
}
const RUN_PAGES = new URL("../golden/run-page/", import.meta.url)
const RUN_HOST = new URL("../../../../build/run-host/", import.meta.url)
const RUN_FILES = {
  "/echo.html": ["text/html; charset=utf-8", new URL("echo.html", RUN_PAGES)],
  "/actors.html": ["text/html; charset=utf-8", new URL("actors.html", RUN_PAGES)],
  "/pair.html": ["text/html; charset=utf-8", new URL("pair.html", RUN_PAGES)],
  "/narrow.html": ["text/html; charset=utf-8", new URL("narrow.html", RUN_PAGES)],
  "/mirror.html": ["text/html; charset=utf-8", new URL("mirror.html", RUN_PAGES)],
  "/entaxis-host-web.js": ["text/javascript; charset=utf-8", new URL("entaxis-host-web.js", RUN_HOST)],
  "/entaxis_host_web.js": ["text/javascript; charset=utf-8", new URL("entaxis_host_web.js", RUN_HOST)],
  "/entaxis_host_web_bg.wasm": ["application/wasm", new URL("entaxis_host_web_bg.wasm", RUN_HOST)],
  "/cir_run_web.js": ["text/javascript; charset=utf-8", new URL("cir_run_web.js", RUN_HOST)],
  "/cir_run_web_bg.wasm": ["application/wasm", new URL("cir_run_web_bg.wasm", RUN_HOST)],
  "/mirror.json": ["application/json", new URL("../../../fixtures/jsx/run/mirror.json", import.meta.url)],
  "/echo-api.wasm": ["application/wasm", new URL("../../../fixtures/jsx/run/echo-api.wasm", import.meta.url)],
}
/** The run page `html` with the digest of each file of the run host as it is served here. */
const withServedDigests = html =>
  html.replace(/"([a-z_-]+\.(?:js|wasm))":"sha256:[0-9a-f]{64}"/g, (_, file) =>
    `"${file}":"sha256:${createHash("sha256").update(readFileSync(new URL(file, RUN_HOST))).digest("hex")}"`)
const ISOLATION = {
  "cross-origin-opener-policy": "same-origin",
  "cross-origin-embedder-policy": "require-corp",
  "cross-origin-resource-policy": "same-origin",
}
const FIXTURE = JSON.parse(readFileSync(new URL("api.json", import.meta.url), "utf8"))
const FIXTURE4 = JSON.parse(readFileSync(new URL("api4.json", import.meta.url), "utf8"))

/**
 * Why the tagged value `v` of spec-model/2 is no value of the parameter type `type` of api4.json:
 * a built-in's name, {member: enum}, {list: T}, {map: [K, V]} or {option: T}; undefined when it is
 * one.
 */
function argumentProblem4(v, type, enums) {
  if (!isTagged2(v)) return `${stringifyJson(v)} is no tagged value of spec-model/2`
  const no = () => `${stringifyJson(v)} is no ${stringifyJson(type)}`
  if (Object.hasOwn(type, "option")) return v.kind === "null" ? undefined : argumentProblem4(v, type.option, enums)
  if (Object.hasOwn(type, "member")) {
    return v.kind === "member" && v.type === type.member && enums[type.member].includes(v.name) ? undefined : no()
  }
  if (Object.hasOwn(type, "list")) {
    if (v.kind !== "list") return no()
    for (const item of v.items) {
      const problem = argumentProblem4(item, type.list, enums)
      if (problem) return problem
    }
    return undefined
  }
  if (Object.hasOwn(type, "map")) {
    if (v.kind !== "map") return no()
    for (const e of v.entries) {
      const problem = argumentProblem4(e.key, type.map[0], enums) ?? argumentProblem4(e.value, type.map[1], enums)
      if (problem) return problem
    }
    return undefined
  }
  const kinds = {String: "string", Natural: "int", Bool: "bool", decimal: "decimal", Duration: "duration"}
  if (v.kind !== kinds[type]) return no()
  if (type === "Natural" && BigInt(v.value) < 0n) return no()
  return undefined
}
const KEY = /^[0-9]{1,15}:[A-Za-z0-9_-]{8,48}$/

function isTagged(v) {
  try {
    canonical(v)
    return true
  } catch {
    return false
  }
}

/** Whether `v` is a tagged value of spec-model/2 (contracts §1). */
function isTagged2(v) {
  try {
    canonical(v, MODEL2)
    return true
  } catch {
    return false
  }
}

const MAX_NATURAL = 9223372036854775807n
const natural = n => (typeof n === "bigint" || Number.isSafeInteger(n)) && BigInt(n) >= 0n && BigInt(n) <= MAX_NATURAL
const CANONICAL_DECIMAL = /^(0|[1-9][0-9]*)\.(0|[0-9]{0,8}[1-9])$/

/** A decimal's canonical numeral (contracts §1): no leading or trailing zero, at most 9 digits after the point, at most 2^63 - 1 units. */
function decimalNumeral(name) {
  const match = typeof name === "string" ? CANONICAL_DECIMAL.exec(name) : null
  return match !== null && BigInt(match[1]) * 1000000000n + BigInt(match[2].padEnd(9, "0")) <= MAX_NATURAL
}

/** Why the tagged value `v` is no value of the parameter type `type` of the fixture's signature; "" when it is one. */
function argumentProblem(v, type) {
  return fits(v, type) ? "" : `${stringifyJson(v)} is no ${typeName(type)}`
}

/** Whether the tagged value `v` is a value of the parameter type `type`; a given Option is one of its value's type. */
function fits(v, type) {
  if (Array.isArray(type)) return v?.kind === "member" && type.includes(v.name)
  if (Object.hasOwn(type, "option")) return fits(v, type.option)
  if (Object.hasOwn(type, "list")) return v?.kind === "list" && Array.isArray(v.items) && v.items.every(item => fits(item, type.list))
  if (Object.hasOwn(type, "map")) {
    const [key, value] = type.map
    const entry = e => e?.kind === "list" && Array.isArray(e.items) && e.items.length === 2 && fits(e.items[0], key) && fits(e.items[1], value)
    if (v?.kind !== "list" || !Array.isArray(v.items) || !v.items.every(entry)) return false
    const keys = v.items.map(e => canonical(e.items[0]))
    return new Set(keys).size === keys.length
  }
  return {
    Text: () => v?.kind === "text" && typeof v.value === "string",
    Natural: () => v?.kind === "nat" && natural(v.value),
    Bool: () => v?.kind === "bool" && typeof v.value === "boolean",
    Decimal: () => v?.kind === "member" && decimalNumeral(v.name),
    Duration: () => v?.kind === "duration" && natural(v.ms),
  }[type]?.() === true
}

/** The canonical text of a parameter type of the fixture's signatures. */
function typeName(type) {
  if (Array.isArray(type)) return type.join(" | ")
  if (Object.hasOwn(type, "option")) return `Option<${typeName(type.option)}>`
  if (Object.hasOwn(type, "list")) return `List<${typeName(type.list)}>`
  if (Object.hasOwn(type, "map")) return `Map<${typeName(type.map[0])}, ${typeName(type.map[1])}>`
  return type
}

/**
 * The query of GET api/_trace as spec-service/4 takes it (spec docs/build.md §5.1, Reads): each
 * parameter once, its value the percent-encoded JSON text of one tagged value of spec-model/2
 * (contracts §1), here `limit` an int and `initial` a bool; anything else is an error, which the
 * server answers with bad-input.
 */
function traceQuery(search) {
  const kinds = {limit: "int", initial: "bool"}
  const given = {}
  for (const pair of search.replace(/^\?/, "").split("&").filter(p => p !== "")) {
    const at = pair.indexOf("=")
    const name = decodeURIComponent(at < 0 ? pair : pair.slice(0, at))
    if (!Object.hasOwn(kinds, name)) return {error: `no query parameter ${name}`}
    if (Object.hasOwn(given, name)) return {error: `the query parameter ${name} is given twice`}
    let value
    try {
      value = JSON.parse(decodeURIComponent(pair.slice(at + 1)))
    } catch {
      return {error: `the query parameter ${name} is no JSON text`}
    }
    if (at < 0 || !isTagged2(value) || value.kind !== kinds[name]) return {error: `the query parameter ${name} is no tagged ${kinds[name]} value`}
    given[name] = value.value
  }
  for (const name of Object.keys(kinds)) if (!Object.hasOwn(given, name)) return {error: `no value for the query parameter ${name}`}
  return given
}

const sorted = values => Object.fromEntries(Object.keys(values).sort().map(k => [k, values[k]]))
const texts = list => list?.kind === "list" ? list.items.filter(i => i.kind === "text").map(i => i.value) : []

/** Starts a server on a free local port with a fresh copy of the fixture. */
const GOLDEN = new URL("../golden/", import.meta.url)
const TYPES = {
  css: "text/css; charset=utf-8",
  html: "text/html; charset=utf-8",
  js: "text/javascript; charset=utf-8",
  svg: "image/svg+xml",
  ttf: "font/ttf",
}

/** Where the address /golden/`rest` leads: the address of a golden page that has one of its own, or a file with its
    media type, or null. */
function goldenFile(rest) {
  const own = new URL(rest, GOLDEN)
  if (!own.href.startsWith(GOLDEN.href)) return null
  const named = Object.entries({...FILES, ...RUN_FILES}).find(([, [, file]]) => file.href === own.href)
  if (rest.endsWith(".html") && named) return {address: named[0]}
  const shared = {"app.css": new URL("marks-page/app.css", GOLDEN), "app.js": new URL("../../runtime/app.js", import.meta.url)}
  const file = existsSync(own) ? own : shared[rest.split("/").slice(1).join("/")]
  return file ? {file, type: TYPES[file.href.split(".").at(-1)]} : null
}

export async function start() {
  const collections = structuredClone(FIXTURE)
  const collections4 = structuredClone(FIXTURE4)
  let step4 = 0
  const log = []
  const failing = {get: false, post: false, runError: null, runErrors: {}, twice: null, panic: false}
  const trace = []
  // The steps the console's API took, and the answer to each by its instance and key (run.md rev 5, Retries).
  const steps = []
  const answers = new Map()
  const studio = {types: [], sims: {}}
  const report = {jobs: []}
  const machine = {sims: {}, live: {}}
  const run = {isolated: true, csp: null, program: null}
  const workbench = {diagnostics: {errors: [], warnings: [], obligations: {}, decided: {kind: "member", name: "1.0"}}, scenarios: [], past: [], future: [], seed: null, plan: null, params: [], fired: null}
  let step = 0

  /** An instance as GET lists it: its fields in error out of its values and in its runErrors. */
  function listed(collection, i) {
    const errors = failing.runErrors[i.name] ?? {}
    const values = Object.fromEntries(Object.entries(i.values).filter(([field]) => !Object.hasOwn(errors, field)))
    const item = {name: i.name, type: collection.type, state: i.state, values}
    return Object.keys(errors).length ? {...item, runErrors: sorted(errors)} : item
  }

  function answer(res, status, body) {
    res.writeHead(status, {"content-type": "application/json"})
    res.end(stringifyJson(body))
  }

  // A path no route has is the router's 404, and 405 when another method has the path; neither
  // body is part of the API (run.md rev 5, docs/e2e.md §4): the Go service's router answers a text.
  function noRoute(res, status) {
    res.writeHead(status, {"content-type": "text/plain; charset=utf-8"})
    res.end(status === 405 ? "Method Not Allowed\n" : "404 page not found\n")
  }

  function fire(collection, instance, event, args) {
    const owner = ([arg, field]) => texts(instance.values[field]).includes(args[arg]?.value)
    const rule = collection.rules.find(r =>
      r.event === event &&
      (r.from === undefined || r.from === instance.state) &&
      (r.owner === undefined || owner(r.owner)) &&
      (r.notOwner === undefined || !owner(r.notOwner)) &&
      (r.filled === undefined || (args[r.filled]?.value ?? "") !== ""))
    step += 1
    const line = {step, instance: instance.name, event, from: instance.state, to: instance.state}
    if (!rule) return {...line, outcome: "refused"}
    if (rule.refusal) return {...line, outcome: "moved", refusal: rule.refusal}
    const set = {}
    for (const [field, arg] of Object.entries(rule.copy ?? {})) {
      instance.values[field] = args[arg]
      set[field] = canonical(args[arg])
    }
    instance.values = sorted(instance.values)
    instance.state = rule.to
    return {...line, to: rule.to, outcome: "moved", ...(Object.keys(set).length ? {set} : {})}
  }

  const server = http.createServer((req, res) => {
    const chunks = []
    req.on("data", c => chunks.push(c))
    req.on("end", () => {
      const url = new URL(req.url, "http://localhost")
      const path = url.pathname
      const body = Buffer.concat(chunks).toString("utf8")
      log.push({method: req.method, path, query: url.search, headers: req.headers, body})
      const runFile = RUN_FILES[path]
      if (req.method === "GET" && runFile) {
        let bytes
        try {
          bytes = path === "/echo-api.wasm" && run.program ? run.program : readFileSync(runFile[1])
        } catch {
          return noRoute(res, 404)
        }
        if (path.endsWith(".html")) bytes = withServedDigests(bytes.toString("utf8"))
        const headers = {"content-type": runFile[0], ...(run.isolated ? ISOLATION : {})}
        if (run.csp && (path.endsWith(".html") || path === "/entaxis-host-web.js")) headers["content-security-policy"] = run.csp
        res.writeHead(200, headers)
        res.end(bytes)
        return
      }
      const file = FILES[path]
      if (req.method === "GET" && file) {
        let bytes
        try {
          bytes = readFileSync(file[1])
        } catch {
          return noRoute(res, 404)
        }
        res.writeHead(200, {"content-type": file[0]})
        res.end(bytes)
        return
      }
      const parts = path.split("/").slice(1).map(decodeURIComponent)
      if (parts[0] === "golden") {
        const found = req.method === "GET" ? goldenFile(parts.slice(1).join("/")) : null
        if (!found?.type && !found?.address) return noRoute(res, 404)
        res.writeHead(found.address ? 302 : 200, found.address ? {location: found.address} : {"content-type": found.type})
        res.end(found.address ? "" : readFileSync(found.file))
        return
      }
      if (parts[0] === "_" && parts[1] === "machine") {
        if (req.method !== "GET") return noRoute(res, 405)
        if (parts.length === 4 && parts[3] === "live") {
          const live = machine.live[parts[2]]
          return live ? answer(res, 200, live) : answer(res, 404, {code: "unknown-type", error: `no type ${parts[2]}`})
        }
        if (parts.length !== 3) return noRoute(res, 404)
        const sim = machine.sims[parts[2]]
        return sim ? answer(res, 200, sim) : answer(res, 404, {code: "unknown-type", error: `no type ${parts[2]}`})
      }
      if (parts[0] === "_" && parts[1] === "studio") {
        if (req.method === "POST" && path === "/_/studio/forget") return answer(res, 200, studio.types.splice(0, 1))
        if (req.method !== "GET") return noRoute(res, 405)
        if (parts.length === 3 && parts[2] === "types") return answer(res, 200, studio.types)
        if (parts.length === 4 && parts[2] === "sim") {
          const sim = studio.sims[parts[3]]
          return sim ? answer(res, 200, sim) : answer(res, 404, {code: "unknown-type", error: `no type ${parts[3]}`})
        }
        return noRoute(res, 404)
      }
      if (parts[0] === "v2" && parts[1] === "api") {
        const collection = collections4[parts[2]]
        if (!collection || parts[2] === "enums") return noRoute(res, 404)
        if (req.method === "GET" && parts.length === 3) return answer(res, 200, collection.instances)
        if (req.method !== "POST" || parts.length !== 5) return noRoute(res, 404)
        let json
        try {
          json = parseJson(body)
        } catch {
          return answer(res, 400, {code: "bad-body", error: "the body is no JSON object"})
        }
        if (json === null || typeof json !== "object" || Object.keys(json).some(k => !["facts", "args", "out"].includes(k))) {
          return answer(res, 400, {code: "bad-body", error: "the body is no object of facts, args and out"})
        }
        const signature = collection.signatures[parts[4]]
        if (!signature) return answer(res, 404, {code: "unknown-operation", error: `${collection.type} has no operation ${parts[4]}`})
        const args = json.args ?? {}
        for (const [name, value] of Object.entries(args)) {
          if (!Object.hasOwn(signature, name)) return answer(res, 400, {code: "bad-input", error: `the argument "${name}": no input of ${parts[4]}`})
          const problem = argumentProblem4(value, signature[name], collections4.enums)
          if (problem) return answer(res, 400, {code: "bad-input", error: `the argument "${name}": ${problem}`})
        }
        const instance = collection.instances.find(i => i.name === parts[3])
        if (!instance) return answer(res, 404, {code: "unknown-instance", error: `no instance ${parts[3]}`})
        step4 += 1
        const set = {}
        for (const field of collection.copies[parts[4]] ?? []) {
          if (!Object.hasOwn(args, field)) continue
          instance.state[field] = args[field]
          set[field] = canonical(args[field], MODEL2)
        }
        return answer(res, 200, {
          step: step4, instance: instance.name, event: parts[4],
          transition: `system:${collection.type}/operation:${parts[4]}/outcome:0`,
          from: instance.lifecycle, to: instance.lifecycle, outcome: "moved",
          ...(Object.keys(set).length ? {set} : {}),
        })
      }
      if (parts[0] !== "api") return noRoute(res, 404)
      if (req.method === "GET" && path === "/api/report/jobs") return answer(res, 200, report.jobs)
      if (req.method === "GET" && path === "/api/workbench/diagnostics") return answer(res, 200, workbench.diagnostics)
      if (req.method === "GET" && path === "/api/workbench/scenarios") return answer(res, 200, workbench.scenarios)
      if (req.method === "GET" && path === "/api/workbench/params") return answer(res, 200, workbench.params)
      if (req.method === "POST" && (path === "/api/workbench/undo" || path === "/api/workbench/redo")) {
        const key = req.headers["idempotency-key"]
        if (typeof key !== "string" || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
        if (body !== "{}") return answer(res, 400, {code: "bad-body", error: "undo and redo take no input"})
        const [from, to] = path.endsWith("/undo") ? [workbench.past, workbench.future] : [workbench.future, workbench.past]
        if (from.length) {
          to.push(workbench.diagnostics)
          workbench.diagnostics = from.pop()
        }
        return answer(res, 200, {undo: workbench.past.length, redo: workbench.future.length})
      }
      if (req.method === "POST" && parts[1] === "workbench" && parts[2] === "scenarios" && parts.length === 5 && parts[4] === "run") {
        const key = req.headers["idempotency-key"]
        if (typeof key !== "string" || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
        if (body !== "{}") return answer(res, 400, {code: "bad-body", error: "a run takes its scenario in its path"})
        const scenario = workbench.scenarios.find(s => s.name === parts[3])
        if (!scenario) return answer(res, 404, {code: "not-found", error: "no such scenario"})
        scenario.status = workbench.outcome ?? "passed"
        return answer(res, 200, scenario)
      }
      if (req.method === "POST" && path === "/api/workbench/seed") {
        const key = req.headers["idempotency-key"]
        if (typeof key !== "string" || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
        let args
        try {
          args = parseJson(body).args
        } catch {
          return answer(res, 400, {code: "bad-body", error: "no JSON"})
        }
        const seed = args?.seed
        const whole = v => typeof v === "bigint" || Number.isSafeInteger(v)
        if (Object.keys(args ?? {}).length !== 1 || seed?.kind !== "int" || !whole(seed.value) || Object.keys(seed).length !== 2) {
          return answer(res, 400, {code: "bad-input", error: "the seed is an int of spec-model/2"})
        }
        workbench.seed = seed
        return answer(res, 200, {seed})
      }
      if (req.method === "POST" && path === "/api/workbench/plan") {
        const key = req.headers["idempotency-key"]
        if (typeof key !== "string" || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
        let args
        try {
          args = parseJson(body).args
        } catch {
          return answer(res, 400, {code: "bad-body", error: "no JSON"})
        }
        // As spec-service/4: a member of spec-model/2 names its enum, here WorkbenchPriority.
        const member = v => v?.kind === "member" && v.type === "WorkbenchPriority" && ["Low", "High"].includes(v.name) && Object.keys(v).length === 3
        const {priority, levels, rates} = args ?? {}
        const taken = Object.keys(args ?? {}).length === 3 && member(priority) &&
          levels?.kind === "list" && Array.isArray(levels.items) && levels.items.every(member) &&
          rates?.kind === "map" && Array.isArray(rates.entries) && rates.entries.every(e => member(e.key) && e.value?.kind === "int")
        if (!taken) return answer(res, 400, {code: "bad-input", error: "no value of kind \"member\" without its type"})
        workbench.plan = args
        return answer(res, 200, {priority})
      }
      if (req.method === "POST" && path === "/api/workbench/fire") {
        const key = req.headers["idempotency-key"]
        if (typeof key !== "string" || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
        let args
        try {
          args = parseJson(body).args
        } catch {
          return answer(res, 400, {code: "bad-body", error: "no JSON"})
        }
        // As spec-service/4: each input a member of spec-model/2 named with its parameter's enum.
        const taken = workbench.params.every(({name, typeName, members}) => {
          const v = args?.[name]
          return v?.kind === "member" && v.type === typeName && members.includes(v.name) && Object.keys(v).length === 3
        }) && Object.keys(args ?? {}).length === workbench.params.length
        if (!taken) return answer(res, 400, {code: "bad-input", error: "no value of kind \"member\" without its type"})
        workbench.fired = args
        return answer(res, 200, {inputs: {kind: "int", value: workbench.params.length}})
      }
      if (req.method === "GET" && path === "/api/_trace") {
        const query = traceQuery(url.search)
        if (query.error) return answer(res, 400, {code: "bad-input", error: query.error})
        const lines = query.initial ? trace : trace.filter(l => l.outcome !== "initial")
        return answer(res, 200, lines.slice(-query.limit || lines.length))
      }
      const collection = collections[parts[1]]
      if (!collection) return noRoute(res, 404)
      if (failing.panic) return req.socket.destroy()
      if (req.method === "GET" && parts.length === 2) {
        if (failing.get) return answer(res, 503, {code: "busy", error: "the queue is full", effect: "none"})
        const listedTwice = collection.instances.flatMap(i => i.name === failing.twice ? [i, i] : [i])
        return answer(res, 200, listedTwice.map(i => listed(collection, i)))
      }
      if (req.method === "POST" && parts.length === 3) return noRoute(res, 405)
      if (req.method !== "POST" || parts.length !== 4) return noRoute(res, 404)
      const key = req.headers["idempotency-key"]
      if (typeof key !== "string" || key.length > 64 || !KEY.test(key)) return answer(res, 400, {code: "bad-key", error: "a missing or malformed Idempotency-Key"})
      let json
      try {
        json = parseJson(body)
      } catch {
        return answer(res, 400, {code: "bad-body", error: "the body is no JSON object"})
      }
      if (json === null || typeof json !== "object" || Object.keys(json).some(k => !["facts", "args", "out"].includes(k))) {
        return answer(res, 400, {code: "bad-body", error: "the body is no object of facts, args and out"})
      }
      for (const [name, value] of Object.entries(json.facts ?? {})) {
        if (typeof value !== "boolean") return answer(res, 400, {code: "bad-input", error: `facts.${name} is neither true nor false`})
      }
      const args = json.args ?? {}
      for (const member of ["args", "out"]) {
        for (const [name, value] of Object.entries(json[member] ?? {})) {
          if (!isTagged(value)) return answer(res, 400, {code: "bad-input", error: `${member}.${name} is no tagged value`})
        }
      }
      const signature = collection.signatures?.[parts[3]]
      if (!signature) return answer(res, 404, {code: "unknown-event", error: `no event ${parts[3]}`})
      for (const name of Object.keys(args)) {
        if (!Object.hasOwn(signature, name)) return answer(res, 400, {code: "bad-input", error: `args.${name}: ${parts[3]} has no parameter ${name}`})
      }
      for (const [name, type] of Object.entries(signature)) {
        if (!Object.hasOwn(args, name)) {
          if (Object.hasOwn(type, "option")) continue
          return answer(res, 400, {code: "bad-input", error: `args.${name} is missing`})
        }
        const problem = argumentProblem(args[name], type)
        if (problem) return answer(res, 400, {code: "bad-input", error: `args.${name}: ${problem}`})
      }
      if (failing.post) return answer(res, 503, {code: "store-failed", error: "the store failed", effect: "none"})
      const instance = collection.instances.find(i => i.name === parts[2])
      if (!instance) return answer(res, 404, {code: "unknown-instance", error: `no instance ${parts[2]}`})
      if (failing.runError) {
        return answer(res, 500, {
          code: "run-error",
          error: `event "${parts[3]}" at instance "${instance.name}" stopped with a run error`,
          runError: failing.runError,
          effect: "none",
        })
      }
      const held = answers.get(instance.name + " " + key)
      if (held && held.request !== parts[3] + body) return answer(res, 422, {code: "key-reused", error: `the key was used with another request at ${instance.name}`})
      const line = held?.line ?? fire(collection, instance, parts[3], args)
      if (!held) {
        steps.push(line)
        answers.set(instance.name + " " + key, {request: parts[3] + body, line})
      }
      answer(res, 200, line)
    })
  })
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve))
  return {
    url: `http://127.0.0.1:${server.address().port}/`,
    log,
    collections,
    failing,
    trace,
    steps,
    studio,
    report,
    machine,
    workbench,
    run,
    close: () => new Promise(resolve => {
      server.close(resolve)
      server.closeAllConnections()
    }),
  }
}

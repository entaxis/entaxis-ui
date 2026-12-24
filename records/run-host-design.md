# Run host: a program run in the page

Status: approved by entaxis-org on 2026-12-18 (74d22d0, §10); built by the steps of §11, each recorded in §12, and on main since the merge §12 records last. A compiled program and a cir/1 program run in the page; the console against an in-page service (B5) waits on the gaps §12 names at step 8. Org asked for it to serve the owner's wish of a service running as WebAssembly in the browser, with contracts connected. Today a consumer hosts such a run on a static page outside entaxis-ui, with hand-written script, because nothing in the kit can host a run. This entry gives the kit a run host with no raw script and no page JavaScript: every part is declared data, and the runtime and the writer are fixed code.

Sources read: entaxis-host main 40dd2e0 (`docs/web-host.md` §2 to §4, `crates/entaxis-host-web/js/entaxis-host-web.js`, `src/http.rs`, `src/lib.rs`); cir main 27304e7 (`docs/cir.md` §3.4, `docs/browser-host.md`); spec main 67f83c4 (`docs/run.md` §1.5, `docs/routes.md` §7 and §8, `docs/resources.md` §1, `docs/build.md` §1); this tree at b951db0 (records/console-design.md §4, D125, D160, D161, D165; `writers/ui-web/runtime/app.js`; `writers/ui-web/serve.mjs`).

## 1. Scope

- **In scope.** A page starts a declared program in a worker on entaxis-host-web. It shows the run's status and exit, gives Start and Stop controls and turns the run's output into a data source (a log view). It sends the requests of chosen HTTP uses to the run's `fetch` in place of the network, so an authored screen such as the service console talks to the service in the page exactly as it talks to a remote one.
- **Not in scope.**
  - entaxis-host's stage 2: webdb, HTTP out and a stop row (`docs/web-host.md` §6).
  - The library form `{interpreter, library}`, which calls functions one at a time.
  - State kept across reloads: a run is the page's, and a reload or a restart starts it fresh.
  - A file input of the person's own program.
- **Who owns what.** The rules (the grant, the phases, the messages, the binding of uses to runs) are IR in `.model/` and are checked without a target. The worker, `Atomics.wait` and the host stay in entaxis-host's module. Loading that module, routing `fetch` and splitting the output are the web target's: the fixed runtime `app.js`. The writer refuses a page that its target cannot serve.

## 2. IR additions

A new unit `.model/run.spec`, plus edits to `ir.spec`, `interaction.spec`, `page.spec`, `live.spec` and `semantics.spec`. These are proposals and have not been checked yet; step 1 of §11 checks them with `spec check .model`.

```spec
spec 0.1

package ui

use std::core::{Resource}

# How the program reaches the host in the worker (entaxis-host docs/web-host.md §4):
# a module the browser compiles and runs on the host's own build (`{wasm}`), or the
# bytes of a cir/1 module that cir's interpreter cir-run-web runs (`{interpreter,
# module}`, cir docs/cir.md §3.4).
type ProgramForm = Compiled | Interpreted

# What the run may reach: the capabilities a page host answers (web-host.md §3),
# written as the grant JSON of entaxis-host's README. `records` names record
# collections (ReadWrite); no page provider exists yet (§10, HOST-4), so the writer
# refuses a nonempty list by name until one does.
type RunGrant {
    stdio : Bool = true
    process : Bool = false
    envNames : List<Text> = []
    clock : Bool = false
    entropy : Bool = false
    listeners : List<Text> = []
    records : List<Text> = []

    check unique(envNames)
    check unique(listeners)
    check unique(records)
    check nonempty(envNames) implies process
    check all n in listeners : matches(n, "[a-z][a-z0-9-]*")
}

# The route table a listener answers by `http_listen`'s `routes` (spec docs/routes.md
# §7.3): none (`[]`), or the table of the build the page calls, the
# WriterRequest.routes of its Build's `routesOf` (D160).
type ListenerTable = Empty | Served

type RunListener {
    name : Text
    table : ListenerTable = Empty

    check name != ""
}

# A program the page runs: its bytes as a declared Product resource, the grant, the
# arguments, the environment, stdin, the listeners, whether the page starts it when
# it loads, how many lines of output it keeps, and how long Stop waits for the run to
# end before the page ends its worker.
type ProgramRun {
    name : Text
    form : ProgramForm
    program : Resource
    grant : RunGrant
    args : List<Text> = []
    env : Map<Text, Text> = []
    stdin : Text = ""
    listeners : List<RunListener> = []
    autostart : Bool = true
    keep : Natural = 1000
    stopGrace : Duration = 10s

    check matches(name, "[a-z][a-z0-9-]*")
    check program.placement == Product
    check keep > 0
    check stopGrace > 0ms
    check unique(listeners.name)
    check all l in listeners : contains(grant.listeners, l.name)
    check all n in grant.listeners : contains(listeners.name, n)
    check all k in keys(env) : contains(grant.envNames, k)
    check nonempty(args) or nonempty(keys(env)) implies grant.process
}

type OutputStream = Stdout | Stderr | Channel

# One line of a run's output, numbered in the order the run wrote it; the
# numbering keys a log's repetition.
type OutputLine {
    seq : Natural
    stream : OutputStream
    text : Text
}

# Where a use's requests go on a page: the run's listener, in place of the page's
# origin (§8). A use without a base calls the origin, as before.
type ApiBase {
    use : HttpUse
    run : ProgramRun
    listener : Text

    check contains(run.listeners.name, listener)
}

# The Body form Program: a scope over its body bound under `as` to the page's run
# of `run` (live.spec RunState). Two scopes of one ProgramRun on one page show the
# same run. `messages` name its failures: isolation, start, load, refused, trap.
type ProgramScope {
    run : ProgramRun
    as : Text
    body : Body
    messages : List<MessageText> = []

    check as != ""
    check unique(messages.code)
    check all m in messages : m.code == "isolation" or m.code == "start" or m.code == "load" or m.code == "refused" or m.code == "trap"
}

type RunCommand = Start | Stop
```

`live.spec` gains the run's machine. The runtime fires its events, as it does for `Loaded<T>`:

```spec
# What a Program scope binds: the phase of the page's run, the exit status once it
# ended, the refused primitive and the failure's message, the last `keep` lines of
# output and how many were dropped, and the listeners the run holds. `wrote` and
# `listened` give the whole new window and list, so no update appends.
type RunState {
    phase : Idle | Starting | Running | Stopping | Ended | Failed = Idle
    status : Natural = 0
    refusal : Text = ""
    error : Text = ""
    output : List<OutputLine> = []
    dropped : Natural = 0
    listening : List<Text> = []

    start : () -> ()
    started : () -> ()
    listened : (names : List<Text>) -> ()
    wrote : (output : List<OutputLine>, dropped : Natural) -> ()
    stop : () -> ()
    ended : (status : Natural, refusal : Text, error : Text) -> ()
    failed : (error : Text) -> ()

    Idle -> Starting on start
    Ended -> Starting on start set status = 0, refusal = "", error = "", output = [], dropped = 0, listening = []
    Failed -> Starting on start set error = "", output = [], dropped = 0, listening = []
    Starting -> Running on started
    Starting -> Failed on failed set error = failed.in.error
    Running -> Failed on failed set error = failed.in.error
    Running -> Running on listened set listening = listened.in.names
    Running -> Running on wrote set output = wrote.in.output, dropped = wrote.in.dropped
    Stopping -> Stopping on wrote set output = wrote.in.output, dropped = wrote.in.dropped
    Running -> Stopping on stop
    Running -> Ended on ended set status = ended.in.status, refusal = ended.in.refusal, error = ended.in.error
    Stopping -> Ended on ended set status = ended.in.status, refusal = ended.in.refusal, error = ended.in.error

    require phase == Failed implies error != ""
    require phase != Ended and phase != Failed implies error == "" and refusal == ""
}
```

Edits to existing types:

| Type | Change |
|---|---|
| `BodyForm`, `Body` (`ir.spec`) | the member `Program` and `Body.program : Option<ProgramScope>`; each of the seven form checks gains `absent(program)`, and one check is added for `Program`. All eight are open obligations that wait on `present` and `absent` at check time, as their peers do. |
| `Action` (`interaction.spec`) | `run : Option<ProgramRun>`, `command : Option<RunCommand>`, and the open check `runAction(transport, run, command, parameters)`: an action has a transport or a run, never both; it has a command exactly when it has a run; a run action takes no parameters. The check needs paths through `Option`. |
| `Page` (`page.spec`) | `bases : List<ApiBase> = []`, `check unique(bases.use)`: one base per use on a page |
| `Role` (`semantics.spec`) | `Log`: ARIA `log`, a polite live region whose new lines are announced and old ones are not |

New open obligations: `runAction`, plus the `Program` form check of `Body`. The seven edited form checks stay open as before. Every other new check is one that batch 2b's checker decides: `keys`, `matches`, the projections, and a quantifier over a list.

Name choices: a text run is already `ui::Run`, so the scope is `ProgramScope`, its form `Program` and its JSX tag `<Program>`. The tag is read the way `<Query>` is read (`writers/ui-reader`, `self.body(.., "Query", ..)`).

## 3. Kit and JSX

### 3.1 The tag and the actions

- `<Program run="todoRun" as="run" isolationMessage=".." startMessage=".." loadMessage=".." refusedMessage=".." trapMessage="..">body</Program>`. `run` names a `ProgramRun` declared in a transport unit, as `source` names a use for `<Query>`. The body binds `run`, typed `ui::RunState`.
- Start and Stop are declared `Action`s with `run` and `command`. They are pressed like any action: `onPress={startTodo()}`. Concurrency stays Exclusive, and the machine ignores a start while the run is Running and a stop outside it.

### 3.2 Kit components (new files in `kit/`)

`kit/` has no `ActionButton` yet; 0.6.x `1-kit` has one. It comes over with the control and variant it had:

```jsx
---
summary: A button that requests its action when pressed; its variant sets its emphasis as a SubmitButton's does, and enabled false disables it. label, when given, is its accessible name in place of its text.
args:
  id: Text
  variant: Text = "primary"
  enabled: Bool = true
  label: Option<Text>
  children: html
---
<Text id={id} role="button" control="ActionButton" variant="kit-action" emphasis={variant} enabled={enabled} label={label}>{children}</Text>
```

`RunStatus.jsx`:

```jsx
---
summary: The phase of a run in the page as a badge, toned by the phase, and its exit status once it has ended.
args:
  id: Text
  run: ui::RunState
  exitLabel: Text = "exit"
---
<Inline id={id}>
  <Badge id="phase" tone={run.phase} tones="Running=ok, Starting=info, Stopping=info, Failed=error, *=neutral">{run.phase}</Badge>
  <If test={run.phase == Ended}>
    <Label id="exit">{exitLabel} {run.status}</Label>
  </If>
</Inline>
```

`RunLog.jsx`:

```jsx
---
summary: The lines a run in the page wrote, oldest first, each toned by its stream (standard error as an error, the host's channel as a warning), in a scrolling block that keeps its end in view; above them, the count of lines dropped past the run's keep.
args:
  id: Text
  label: Text
  lines: List<ui::OutputLine>
  dropped: Natural
  droppedLabel: Text = "earlier lines dropped"
---
<Stack id={id} variant="kit-run-log">
  <If test={dropped > 0}>
    <Label id="dropped">{dropped} {droppedLabel}</Label>
  </If>
  <Column id="lines" role="log" label={label} variant="kit-run-lines">
    <Each of={lines} as="line">
      <Text id="line" key={line.seq} role="code" variant="kit-run-line" tone={line.stream} tones="Stderr=error, Channel=warn, *=neutral">{line.text}</Text>
    </Each>
  </Column>
</Stack>
```

The end stays in view through the style sheet, not script. `kit-run-lines` is a scroller laid out as `display: flex; flex-direction: column-reverse` with one inner block, so the browser holds the bottom while lines arrive and leaves the position alone once the person scrolls up. Each line is a text node.

### 3.3 Example: the todo console against a todo service in the page

The transport unit of a project that depends on `entaxis-ui-console`:

```spec
spec 0.1

use std::core::{Resource}
use ui::{Action, ApiBase, Page, ProgramRun, RunGrant, RunListener}

todoModule : Resource {
    path = "program/todo.cir.json"
    media = "application/json"
}

todoGrant : RunGrant {
    clock = true
    entropy = true
    listeners = ["api"]
    records = ["instances"]
}

apiListener : RunListener {
    name = "api"
    table = Served
}

todoRun : ProgramRun {
    name = "todo"
    form = Interpreted
    program = todoModule
    grant = todoGrant
    listeners = [apiListener]
}

startTodo : Action {
    name = "startTodo"
    run = todoRun
    command = Start
}

stopTodo : Action {
    name = "stopTodo"
    run = todoRun
    command = Stop
}

instancesHere : ApiBase {
    use = instances
    run = todoRun
    listener = "api"
}

fireHere : ApiBase {
    use = fire
    run = todoRun
    listener = "api"
}

todoPage : Page {
    file = "index.html"
    title = "Todo in this page"
    entry = todoInPage
    bases = [instancesHere, fireHere]
}
```

The entry `TodoInPage.jsx` reuses the console's `TypeScreen` unchanged:

```jsx
---
summary: The todo console beside the todo service that runs in this page; the service's status, Start and Stop, and output, then one screen per type, whose reads and events go to the service in the page.
args:
  service: ui::Service
---
<AppShell id="app">
  <PageHeader id="header">
    <Brand id="title">Todo in this page</Brand>
  </PageHeader>
  <PageMain id="main">
    <Program run="todoRun" as="run" isolationMessage="This page is not cross-origin isolated: {detail}" startMessage="The service did not start: {code}: {detail}" loadMessage="The service does not load: {detail}" refusedMessage="The service was refused {primitive}: {detail}" trapMessage="The service stopped: {detail}">
      <Panel id="service">
        <PanelHeader id="head">
          <SectionHeading id="title" level={2}>Service</SectionHeading>
          <RunStatus id="status" run={run} />
        </PanelHeader>
        <ActionRow id="controls">
          <If test={run.phase == Running}>
            <ActionButton id="stop" variant="secondary" onPress={stopTodo()}>Stop</ActionButton>
            <Else>
              <ActionButton id="start" onPress={startTodo()}>Start</ActionButton>
            </Else>
          </If>
        </ActionRow>
        <If test={run.error != ""}>
          <AccessNotice id="error">{run.error}</AccessNotice>
        </If>
        <RunLog id="log" label="Service output" lines={run.output} dropped={run.dropped} />
      </Panel>
    </Program>
    <SegmentedTabs id="types" label="Service types">
      <Each of={service.types} as="type">
        <Tab id="type" key={type.name} label={type.name}>
          <TypeScreen type={type} />
        </Tab>
      </Each>
    </SegmentedTabs>
  </PageMain>
</AppShell>
```

The Build is the console's Build of D160 (`routesOf` names the served build). The served table therefore reaches both the console's calls and the run's listener `api`, so the in-page service serves the paths the console calls. The program is the served build's cir/1 module (`Cir/CirVm`, `<name>.cir.json`), which spec does not write yet (§9.5, SPEC-1).

## 4. Runtime contract (`ui-web/11`)

### 4.1 Live program

The schema moves from `ui-web/10` to `ui-web/11`, with four additions in one batch:

```json
"runs": [{
  "name": "todo", "form": "interpreted",
  "program": {"path": "program/todo.cir.json", "digest": "sha256:<hex>"},
  "grant": {"stdio": {}, "clock": {}, "entropy": {}, "httpIn": {"listeners": ["api"]},
            "records": {"collections": ["instances"], "mode": "ReadWrite"}},
  "args": [], "env": {}, "stdin": "",
  "routes": {"api": [{"route": "todoTaskList", "method": "GET", "path": "/api/todotasks", "target": "list TodoTask"}]},
  "listeners": ["api"], "autostart": true, "keep": 1000, "stopGrace": 10000
}],
"uses": {"instances": {"...": "...", "base": {"run": 0, "listener": "api"}}},
"bindings": [{"program": 0, "as": "run", "messages": {"isolation": ["..."], "start": ["..."]}}],
"actions": {"startTodo": {"run": 0, "command": "start"}}
```

- `runs` holds one entry per `ProgramRun` the page names, through a scope, a base or an action, in the page's order. A run is the page's, not the scope's: two scopes of one run show one worker.
- `grant` is entaxis-host's grant JSON, written by the writer from `RunGrant`. `routes` comes from `ListenerTable`: `Served` writes the build's table as the binding list of routes.md §7.2, and `Empty` writes `[]`.
- `program.digest` is the SHA-256 of the bytes the writer wrote.

### 4.2 Loading the host module and its worker

- `hostModule(root)` works like `layoutModule` (D125). It runs once per page, at the first start: `import(new URL(root + "entaxis-host-web.js", document.baseURI))`, then checks that `start` is a function. It also checks the protocol constant if entaxis-host adds one (HOST-2). A failure is the scope's `load` message, and the next start tries again.
- entaxis-host's module starts its worker from itself: `new Worker(import.meta.url, {type: "module"})`. The worker is a same-origin module, with no `blob:` and no `eval`. The worker loads:
  - for `Compiled`: the host's wasm-bindgen output `entaxis_host_web.js` and `entaxis_host_web_bg.wasm`, beside the module (its default `program.host`);
  - for `Interpreted`: `cir_run_web.js` and `cir_run_web_bg.wasm`, which the runtime names by an absolute URL, `new URL(root + "cir_run_web.js", document.baseURI)`.
- The program's bytes are fetched by the runtime from `root + program.path`, not by the module. The runtime checks the digest with `crypto.subtle.digest("SHA-256")`, which a cross-origin isolated page always has because isolation requires a secure context. It hands over the bytes: `{wasm: bytes}` or `{interpreter: url, module: bytes}`. A mismatch is the `load` message naming both digests, and nothing starts.

### 4.3 Start

`start` fires the machine's `start`, then calls `host.start({program, grant, args, env, stdin, routes, onOutput})`:

| Outcome | Event | Message |
|---|---|---|
| the call resolves | `started`; then `listening(name)` for each listener, each answer firing `listened` with the list so far | |
| throws with `code` `not-isolated` | `failed` | `isolation` `{detail}` |
| throws otherwise | `failed` | `start` `{code, detail}` |
| `ended` settles `{status: 78, code, error}`: a start refused in the worker (`unknown-provider`, `bad-options`, `over-granted`, `not-granted`) | `failed` | `start` `{code, detail}` |

Autostart runs each run with `autostart` once the page is bound.

### 4.4 Output as a data source

- `onOutput(stream, text)` appends `text` to that stream's pending text. Each complete line, split at `\n`, becomes an `OutputLine` with the next `seq`, and a partial line waits for its end or for the run's end.
- One `wrote` per microtask carries the last `keep` lines and the new dropped count, so a burst renders once.
- `RunLog`'s repetition keys by `seq`, so a surviving line keeps its node and only new lines are cloned.
- Text enters the page through text nodes only.

### 4.5 Fetch: the API base

The client becomes per use. `rt.apiOf(use)` returns the page's client (`client(io.fetch, root)`, as today) for a use without a base. A use with a base gets `client(runFetch(run, listener), "")`:

```js
// The fetch of a use whose base is a run: a Response-like answer of run.fetch.
function runFetch(handle, listener) {
  return async (path, init) => {
    const run = handle.current
    if (!run || handle.phase() !== "Running") throw new TypeError(`the run ${handle.name} is not running`)
    await Promise.race([run.listening(listener), handle.endedError()])
    const answer = run.fetch(listener, {method: init.method, target: "/" + path, headers: init.headers ?? {}, body: init.body ?? ""})
    const res = await (init.signal ? Promise.race([answer, aborted(init.signal)]) : answer)
    return {ok: res.status >= 200 && res.status < 300, status: res.status, text: async () => res.body}
  }
}
```

- The target is the use's path relative to the site's root, with its leading `/` restored. That is the table's path (routes.md §8.4) that the service main matches. The way up `root` belongs to the page's origin and is not used here.
- A run that is not running, has ended, or rejects a fetch (`not-listening`, `ended`) throws a `TypeError`. The Query and the form show it as their existing `network` message, `network: the run todo is not running`, exactly as for a remote service that is down. No new message case is needed.
- The sender's timeout and its `AbortSignal` drop a late answer; the run cannot cancel a request it has taken (HOST-5). The Idempotency-Key the sender already sets on every POST (`sender`) passes through, and so does every header.
- `queryView` and `sender` call `rt.apiOf(use)` where they call `rt.api` today. Nothing else in the transport changes: decoding, polling, `after` and errors are the same code.

### 4.6 Stop, end and restart

- Stop fires `stop`, calls `run.stop()` (the host answers `http_accept` with `stopped`) and sets a timer of `stopGrace`. If `ended` has not settled when it fires, `run.terminate()` follows, which settles `{status: 70, error: "terminated by the page"}` as a `trap` (HOST-6).
- `ended` sets the machine's `ended` with:
  - `status` as given;
  - `refusal`, the primitive of `refused` (e.g. `http_respond`), empty otherwise;
  - `error`, the `refused` message `{primitive, refused, detail}` for a refusal, the `trap` message `{detail}` for an `error`, and empty for a plain exit.
- A pending partial line is written out before `ended`.
- Start after Ended or Failed calls `start` again: a new worker and a fresh state. Uses bound to the run fail as `network` until it listens again.
- The page's unload ends every worker. Nothing is stored.

### 4.7 What the runtime never does

It evaluates no text as code, writes no `innerHTML`, uses no storage or cookies, and makes no request beyond the site's own files and the declared uses. The program's bytes are data handed to the host. The browser compiles wasm in the worker, which needs `'wasm-unsafe-eval'` under a CSP, as `graph.wasm` already does (§7).

## 5. How the program and the host reach the page

### 5.1 The program: a declared resource

- `ProgramRun.program` is a `std::core::Resource` of placement Product. The checker holds its file (`resource-missing`), and spec-plugin/3 carries its bytes in `WriterRequest.resources` by its path. An installed package's resources travel with it (S-14, D164).
- ui-web writes it byte for byte beside the pages at the resource's path, as a binary file (`WrittenFile::from(BinaryFile)`), as it writes a raster image (D161). It puts the digest in the live program.
- It checks the bytes against the form and refuses a mismatch by name:
  - `Compiled`: the wasm magic `\0asm` and version 1;
  - `Interpreted`: a JSON object, UTF-8, with cir/1's module version key. The cir/1 check is cir's (CIR-2).
- The program's path is a front-end file: a route of the table that takes it is `front-end-route` (D160).
- Gap: the in-page service is the product of another Build of the same unit (`spec build --target cir --entry service`). A resource must exist when the unit is checked, so today this is a two-step build: the service first, then the page's unit that declares its product. The analogue of `routesOf` for a product (`programOf`) is spec's to decide (SPEC-2).

### 5.2 The host module and the interpreter: built into spec-ui, as `graph.wasm` is (D165)

Recommended: spec-ui builds them in, and the writer answers them as front-end files in the site's root directory, only on a site with a page that runs a program, and only the ones its forms need.

| File | Kind | Shipped when | From |
|---|---|---|---|
| `entaxis-host-web.js` | text | any run | entaxis-host, at the pinned revision |
| `entaxis_host_web.js` | text | a `Compiled` run | entaxis-host `task web:build` (wasm-bindgen `--target web`) |
| `entaxis_host_web_bg.wasm` | binary | a `Compiled` run | the same |
| `cir_run_web.js` | text | an `Interpreted` run | cir's `cir-run-web` build, at a cir revision that pins the same entaxis-host revision |
| `cir_run_web_bg.wasm` | binary | an `Interpreted` run | the same |

- **Why built in.** D165's reason holds. The module belongs to the writer's runtime, not to a project. Its worker messages and the `WebHost` constructor must match what `app.js` drives and what cir-run-web links. Every site of one spec-ui then ships the same bytes, and no project declares or installs a product of this repository.
- **Why not a resource.** As a resource of the console's package, a project could pair an ES module from one entaxis-host revision with an interpreter linking another, and the mismatch would surface only inside the worker.
- **How.** `writers/run-host/Cargo.toml` pins one revision of cir, whose `cir-run-web` links the page host at a revision of its own; `Cargo.lock` holds both. The task `run-host` (`RunHost.yml`) builds the two at those revisions into `build/run-host/`, so the module, the host and the interpreter are of one revision of entaxis-host. spec-ui holds the files with its feature `run-host`. Without the feature it builds without them and refuses a page that runs a program, naming the feature and the task.
- **No file of them is in this repository.** entaxis-host and cir are private, and this repository is public. A site with a page that runs a program ships their compiled files. No public site with a page that runs a program is published before the owner has said yes to it.
- **Cost.** spec-ui grows by the two `.wasm` files and their glue. Their sizes have not been measured: neither is built in this tree. Step 3 of §11 measures them, as D165 measured `graph.wasm`.
- **Without the files.** A writer that does not carry them refuses a page that runs a program, by name, as it refuses a live graph without the layout module.

## 6. Headers

entaxis-host's module needs `SharedArrayBuffer`, which needs a cross-origin isolated page: `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: require-corp` (web-host.md §2).

- **serve.mjs.**
  - Every file it serves carries both headers and `Cross-Origin-Resource-Policy: same-origin`, whether or not the site runs a program. A ui-web site loads nothing from another origin (scripts are its own, and pictures are declared resources with no external URL, D161), so isolation costs such a site nothing.
  - Answers forwarded from the upstream stay byte for byte; they are same-origin fetches, which COEP does not touch.
  - `--upstream` becomes optional: without it every path is a file, for a site whose service runs in the page.
  - `serve.test.mjs` holds the headers on a file and the bytes of a forwarded answer.
- **The writer's option `serving`.**
  - `static` (the default) means a host that sets no response headers. `isolated` means a server that sends the two headers on every page and file.
  - It sits beside `output`, and a context block can amend it per profile like any option. Builds that run no program are unchanged.
- **Which targets can or cannot set the headers:**

| Target | Sets the headers | A page that runs a program |
|---|---|---|
| `serve.mjs` | yes | built with `serving = isolated` and served |
| the browser tests' harness server | yes, and once without them for the refusal case | as serve.mjs |
| spec deploy's front-end proxy (caddy, spec docs/run.md §9.5) | caddy can, but spec's configuration writes no `header` directive today | refused with `serving = static`; with `isolated` it fails at run time with the isolation message until spec writes them (SPEC-3) |
| GitHub Pages (this repository's site workflow) and any static host | no | refused: `serving = static` |
| `output = single-file` (a file opened from disk, mailed or archived) | no | refused, whatever `serving` says |
| the headless writer, SwiftUI, Linux | no browser host | the `Program` form and run actions are refused by name as unsupported surfaces, each a gap of its target |

- **The refusals** (`ui-web-unsupported`, at the page, naming the run):
  - `the page index.html runs the program todo (ui::ProgramRun todoRun), which needs a cross-origin isolated page; output = single-file writes a file that no server sends Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy: require-corp with`
  - `the page index.html runs the program todo (ui::ProgramRun todoRun), which needs a cross-origin isolated page; serving = static is a host that sends no headers: build with serving = isolated for a server that sends Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy: require-corp`
- **At run time** the host's own check (`not-isolated`) still answers, as the scope's isolation message, so a site built `isolated` and served without the headers says why.

## 7. Security

- **The grant.**
  - The run reaches only what `RunGrant` names. The writer refuses at build time a capability the page host has no provider for: `records` until HOST-4, and no field exists for `files`, `exec`, `streamOut`, `kv` or HTTP out. entaxis-host-web refuses the same at start (`unknown-provider`).
  - A listener and an environment name must be granted, and every granted listener declared.
  - A compiled module's requirement is held to the grant under `Least` at start: a wider grant is `over-granted` (78), shown with the start message. Whether the interpreter path does the same is HOST-3.
- **What the run can reach.**
  - stdout, stderr and the host's channel reach the page's log as text.
  - Its arguments, environment and stdin are the declared data.
  - It gets the page's clock and the browser's entropy.
  - HTTP in comes only from the page: no socket exists, nothing outside the page can send the service a request, and `peer` is `page`.
  - It has no HTTP out, no files, no storage and no other JavaScript. The worker runs only entaxis-host's module and glue and the bytes it was given.
- **What the page can reach of the run.** Only the declared listeners, through the uses the page binds. Answers are decoded by the use's declared type, as a remote service's are (`decodeAnswer`), and shown through text nodes.
- **No eval.** No `eval`, `new Function`, `innerHTML` or `blob:` worker. The CSP such a page needs is `script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'`; the browser test serves one run page with that policy (§9).
- **Integrity.** The runtime starts only bytes whose SHA-256 is the digest of the resource the build declared (§4.2).
- **Exposure.** The program, its arguments and its environment ship with the site: the program as a file, the rest in the live program inside `index.html`. Anyone who loads the page has them. They are public data, so a grant must hold no secret. The writer refuses nothing on this account today; whether it should refuse `env` values is ORG-6.
- **Isolation's side effects.**
  - COOP same-origin cuts the page off from windows of other origins.
  - COEP require-corp blocks subresources of other origins without CORP or CORS; a ui-web page has none. A later HTTP out (stage 2) meets CORS and COEP, which is entaxis-host's to design.
- **Limits.**
  - Per run: one worker and one 4 MiB request channel.
  - Per request, `LocalHttpIn`'s limits: a head of 64 KiB, a body of 1 MiB, a queue of 64 with a 10 s wait, answered 431, 413 or 503.
  - A runaway program loads its worker's core, not the page's thread, and Stop ends it after `stopGrace`.

## 8. Route plans and API bases

- The console's plans stay as they are: `listRoute` and `fireRoute` take `{path...}`, the call gives `type.listPath` and `event.firePath` (D160), and nothing in `console/` changes.
- The base is a binding of the page (`Page.bases`), as routes are a binding of the build (adr-0046). The screen says what it calls and the page says where it lives: the same console calls a remote service on one page and the in-page one on another.
- Per use: `instances` and `fire` each get a base. A use without one calls the page's origin, so a page may mix both.
- The paths agree by construction. A listener with `table = Served` gets the table of the build the console calls (`WriterRequest.routes`), so the in-page service main matches exactly the paths the writer put into the calls. The held paths of D67 and `front-end-route` hold as before, with the host's files and the program's path among the front-end files.
- The runner's service main requires an `Idempotency-Key` on every POST (spec docs/run.md §1.5, Retries). The runtime already sends one (`sender`), with the page's clock, which is the run's clock in a real page (`Date.now()` in both).
- `Spec-Service` is not required, as today (A-9).
- Two scopes on two pages can share one ProgramRun declaration. Each page runs its own worker, and state is not shared between pages or tabs.

## 9. Test plan

Every command runs through the build pool, as AGENTS.md says. `node --test` and Playwright run through `task` with workers as the Taskfile sets them.

### 9.1 Without a browser

- **`spec check .model`**: the new types; `spec sim` of `RunState` (no start while Running, no stop outside it, no failure without a message, a restart clearing the window).
- **Reader**: `<Program>` read into a golden unit, its refusals (no `run`, no `as`, an unknown message code) in `writers/fixtures/jsx/refusals/`, and the kit units of `ActionButton`, `RunStatus` and `RunLog`.
- **ui-web** (a new `tests/run.rs`):
  - the live program of a run page against a golden page (`tests/golden/run-page/`, written by the writer, reviewed);
  - the program written byte for byte with its digest;
  - the host files written only on a run site, and only the form's;
  - `front-end-route` on a host file and on the program;
  - each refusal by name: single-file, `serving = static`, `records` before HOST-4, an ungranted listener or environment name, a base on a listener the run lacks, two bases for one use, bytes that are not their form, a build without the host files.
- **spec-ui protocol test**: the run page's answer valid against the `/3` writer-answer schema, its binary files equal to `build/run-host/`.
- **Runtime** (`runtime/run.test.mjs`, `node --test`) against a stub of entaxis-host's `start` with no worker:
  - line splitting across chunks, streams and the end;
  - the `keep` window and `dropped`;
  - one `wrote` per burst;
  - `runFetch`'s target, headers, abort and its failures before listening, after the end and on `not-listening`;
  - the mapping of every `ended` and start failure to its event and message;
  - Stop's grace leading to `terminate`;
  - a restart after Ended and after Failed;
  - a use without a base still calling the origin.
- **serve.mjs**: the three headers on a file, an answer forwarded byte for byte, files only without `--upstream`.

### 9.2 Playwright (`tests/browser/run.spec.mjs`)

The browser comes from the Playwright of the existing suite, and Chromium is the one proven by entaxis-host's T2 and cir's T3.

- **B1, a tiny compiled program.**
  - The fixture `writers/fixtures/run/echo-api.wat` is synthetic and written here. The test compiles it with the `wat` crate (a dev-dependency) into `build/`; no binary fixture is committed.
  - It listens on `api`, writes one line to stderr at start, answers `GET /api/items` with a JSON list and `POST /api/items` with its body, writes one stdout line per request, and returns on `stopped`.
  - Its page has a Program scope with `RunStatus`, `RunLog`, Start and Stop, a Query on `items` and a form on `add`, both bound to the run.
  - Checks:
    - autostart reaches Running;
    - the log shows the stderr line toned as an error, then one line per request in order;
    - the Query shows the items and the form's answer;
    - Stop ends with exit 0, and the Query then shows `network: the run echo is not running`;
    - Start runs it fresh;
    - a page served without the headers shows the isolation message, and no worker starts;
    - a program file changed after the build shows the load message with both digests;
    - a grant wider than the module's requirement shows `over-granted`;
    - no request leaves the page for the run's uses: `page.on("request")` sees only the site's files.
- **B2, the interpreted form.** `Mirror.jsx` runs `mirror.json`, a cir/1 program written here that listens on `api` and answers as B1's program does, with cir's interpreter: the log, a Query, a form, Stop and the exit.
- **B3, two actors in one page.**
  - Yes, in one page. Two browser contexts would each run their own service, so the console suite's A and B contexts (records/console-design.md §5.4) cannot share one in-page service.
  - The test page calls the same screen twice, in `actor-a` and `actor-b`, both bound to one run. Acting in A shows the move in B after B's poll.
  - The page clock is installed at the real time: the worker's clock is not the page's (HOST-11), and the Idempotency-Key's time must lie in the service's window.
- **B4, two runs in one page.** Two programs, each with a use bound to it. Each use reaches its own run, and stopping one leaves the other serving.
- **B5, the todo console against an in-page todo service.** No wasm todo service exists today (§9.5). It waits for spec's service main (docs/run.md §1.5, design, not built) and for `records` in the page host (entaxis-host-web's `unknown-provider`). Once both close, a test runs the console's todo-docker scenarios (`*.expected.jsonl`) with B3's two actors in one page.
- **CSP.** B1's page is served once with `Content-Security-Policy: default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'` and runs.

### 9.3 Whether a wasm todo service exists (checked 2026-12-18)

- **spec.** `spec build --entry service` writes the Go service (`spec-go-service`, `net/http`), which runs natively. The runner's service main is a cir/1 `main` over `HttpIn` and `RecordStore` (spec docs/run.md §1.5), which `Cir/CirVm` would write as `<name>.cir.json` and `Cir/WasiWasm32` as `<name>.wasm`. That document is "design, not built" at spec main 67f83c4: `crates/lower/src/service.rs` holds the service manifest only (SPEC-1).
- **The records need.** Once built, the service main needs `records` (`rec_list`, `rec_get`, `rec_put`), which entaxis-host-web refuses (HOST-4).
- **cir.** A Go service read by cir's Go reader and run by cir-run-web (cir docs/browser-host.md §1, §5) keeps its store in memory, so it needs no `records`. But the reader of what a service's `main` reaches is work in progress there, and spec's todo service is not Go source cir reads.
- **So:** B1 to B4 can be built now on a synthetic program; B5 waits on SPEC-1 and HOST-4.

## 10. Open questions

### 10.1 For entaxis-org

Org approved the design on 2026-12-18 (74d22d0): every row stands as proposed, with the two additions in the last column.

| ID | Question | Proposed | Org's answer |
|---|---|---|---|
| ORG-1 | Where a use's base is declared | on the Page (`Page.bases`), as routes are a binding; alternatives are a field of the use (which would split the console's package per site) or a scope given by the `<Program>` tag (which would tie screens to runs) | as proposed |
| ORG-2 | The host module and the interpreter built into spec-ui (§5.2) or declared resources | built in, as D165 | as proposed, pinned by revision with their SHA-256 recorded in the build; `start` checks the program's and the module's digests |
| ORG-3 | The option `serving` (`static` by default, `isolated`) and its name | as proposed | as proposed |
| ORG-4 | A run's lifetime | the page's: one worker per ProgramRun per page, fresh at each start and load; webdb is entaxis-host's stage 2 | as proposed |
| ORG-5 | B5 as an expected failure until SPEC-1 and HOST-4 close | yes, D163's rule | as proposed; B5 stays a named pending case (SPEC-1 below) |
| ORG-6 | Whether the writer refuses `env` values or `stdin` as possible secrets | no refusal; §7 says they are public | env, args and stdin of a page run are public, so the writer refuses by name any value of a secret type bound to them (adr-0028), and a page run never receives a secret |
| ORG-7 | The consumer's static page | moves onto this once the consumer's service runs as a program form here; that is the application's own work, outside this repository | as proposed |

### 10.2 For entaxis-host (sent 2026-12-18)

The session `entaxis-host` could not be reached from this design's session (SendMessage: no agent of that name). The questions were relayed through the coordinating session, and entaxis-host answered on 2026-12-18.

| ID | Question | Answer, 2026-12-18 |
|---|---|---|
| HOST-1 | Delivery: is `task web:build` byte-reproducible at a revision, so its SHA-256 can be pinned, or will entaxis-host publish release assets with checksums? What are the sizes of `entaxis_host_web_bg.wasm` and `cir_run_web_bg.wasm`? | `task web:build` is byte-reproducible at a revision on one node (two runs, one SHA-256). `entaxis_host_web_bg.wasm` is 989,538 bytes (207,013 with gzip -9), `entaxis_host_web.js` 22,375 and `entaxis-host-web.js` 12,753. The wasm embeds the build node's cargo registry path (panic locations), so another `CARGO_HOME` gives other bytes and a site would ship that path: entaxis-host adds `--remap-path-prefix` to `web:build` and sends the revision, and checksums are pinned from that revision on. No release assets until spec has a release workflow (adr-0023): build from a pinned revision. `cir_run_web_bg.wasm`'s size and the same path issue are entaxis-cir's. |
| HOST-2 | A protocol constant exported by `entaxis-host-web.js` (for example `entaxis-host-web/1`) and checked against the wasm-bindgen output in the worker, so a mismatched pair fails start by name | Yes: the module exports `VERSION = "entaxis-host-web/1"`, the wasm-bindgen output the same text, the worker compares them, and a mismatch fails the start with `host-mismatch`, status 78. It lands after entaxis-host's branch host-web-libs, at a revision to follow. |
| HOST-3 | On the interpreter path, is the program's requirement held to the grant at start (`Least`: `over-granted`, `not-granted`), or refused only at call time? If only at call time, could `entaxis_web_run`'s path answer the requirement first, as `entaxis_web_load` answers `requires`? | Today the grant is checked at call time only: the first call outside it ends the run (70), and a wider grant is never refused. Agreed with cir: `WebHost::admit(requirement)`, which cir-run-web calls with the requirement it derives from the module (or the page's) before `main` and before any library call, ending 78 with nothing run. Until both land, call time only; the writer's build-time check of the grant stands, and the host's start-time check is pending. |
| HOST-4 | `records` in a page: entaxis-host-local's in-memory `RecordStore` as a stage-1 provider of `WebHost`, with no persistence, for spec's service main | No `records` in stage 1; stage 2 is a browser store (web-host.md §6), which org decides with cir's §4. A grant with `records` fails the start with `unknown-provider` (78), which the writer's refusal by name matches. |
| HOST-5 | fetch: is the response body always a string, and what becomes of content that is not UTF-8? Are header names lower case, with one value each? Can a pending request be cancelled, or does the page drop the answer? | The response body is always a string (UTF-8 texts; byte rows are entaxis-wasm/4, later). Response headers are an object of one value per name, the names as the module wrote them, so the page compares them case-insensitively; `content-length`, `connection` and `transfer-encoding` are dropped. The host's own answers 413, 431, 400 `bad-body` and 503 `busy` carry `content-type: application/json`, and 503 `retry-after: 1`. Request headers reach the module lower-cased, a repeated header's values joined with `, `; a request body that is not UTF-8 is answered 400 `bad-body`. No cancel: a taken request stays pending until answered, and the page can only drop the answer. A request queued past 10 s is answered 503 `busy` when a take reaches it. |
| HOST-6 | Stop: the recommended grace before `terminate()`. Does `terminate()` always settle `{status: 70, error: "terminated by the page"}`? Is a restart a new `start`? | The page host has no request deadline; a stop is seen at the module's next `http_listen`, `http_accept`, `http_try_accept` or `wait`. Recommended grace 10000 ms (spec run.md §1.6, §4.2 `requestDeadline`), which `ProgramRun.stopGrace` now defaults to. `terminate()` settles `{status: 70, error: "terminated by the page"}` only if `ended` has not settled. A restart is a new `start`: a new worker, a new SharedArrayBuffer and a fresh host. |
| HOST-7 | Output: is `text` one row call's text, decoded UTF-8, perhaps without a final newline? Is there a bound on one text, and is a chatty program batched? | One `onOutput(stream, text)` per row call; stdout and stderr text exactly as passed (UTF-8, no newline added or removed). A plain module's `fd_write` gives one text per write; an incomplete UTF-8 sequence at its end is kept for the next write, an invalid one becomes U+FFFD, and bytes held when the run ends are dropped (a known gap of the host). The stream channel holds at most 64 KiB per run. No bound on one text but the module's memory, and no batching (one `postMessage` per call): the runtime batches (§4.4). |
| HOST-8 | Two `start`s in one page: is there any module-level state the runs share, and any limit on their number? | No shared state: each start has its own worker, a SharedArrayBuffer of 4 MiB and 16 bytes, its glue and its wasm instance. No limit in code; the browser's limits apply (not measured). |
| HOST-9 | CSP: do the module and the glue run under `script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'`, without `unsafe-eval` or `blob:`? | A static search finds no `new Function`, `eval(` or `blob:` in `entaxis-host-web.js` and `entaxis_host_web.js`. The worker is `new Worker(import.meta.url, {type: "module"})` and the wasm compiles in it (`'wasm-unsafe-eval'`); a program given as a URL is fetched (`connect-src`). Neither has run under a CSP before: this repository's browser test of a CSP is the first run. |
| HOST-10 | Is `routes[listener]` the bindings list of four-text objects (spec docs/routes.md §7.2)? | Yes: `routes` is an object of listener name to an array of `{route, method, path, target}`, four texts and no other key (`deny_unknown_fields`). `http_listen` hands it to the module unchanged as JSON, `[]` when absent. A key that is no granted listener fails the start with `bad-options` (78). The host checks no route's content; spec's service main does. |
| HOST-11 | Under Playwright's page clock, the worker's `Date.now()` and `performance.now()` stay real, right? | The host reads the worker's own `Date.now()` (`clock`) and `performance.now()` (`clock_ns`, `wait`). Whether Playwright's page clock reaches a dedicated worker is untested, so the run tests do not rely on the page clock. |

### 10.3 For cir and spec

| ID | To | Question | Answer, 2026-12-18 |
|---|---|---|---|
| CIR-1 | cir | A public cir/1 fixture that serves HTTP on one listener and exits on `stopped` (T3's program at a pinned revision, or a way to write one from source with `cir translate`), for B2 | No committed fixture serves until stopped today. The nearest is T3 (`crates/cir-run-web/src/check.rs`, `t3()`), built from builders; `run-web prepare <out-dir>` writes it under `<out-dir>/programs/`. It prints its args, `PORT`, the clock and `random_bytes`, listens on `api`, answers two requests with their target and body, and exits 0. cir adds a committed fixture under `crates/cir-run-web/tests/web/`: one listener, every request echoed (target and body), exit 0 when `http_accept` answers `stopped`, kept valid by `task xcheck:run-web`; cir sends the commit to pin. Not through `cir translate`: the Go reader reports `net/http` handlers as entries. Until then B2 goes as far as T3 allows. |
| CIR-2 | cir | The check that tells cir/1 module bytes from other JSON (the version key), for the writer's form check | A cir/1 document is one JSON object whose first key is `format` = `"cir/1"` (cir docs/cir.md §0.1), then `name`, `reader` {language, name, version}, `types`, `funcs`, `layout` and `externs` (left out when empty), pretty or compact, with no JSON number. That is the form check. Validity is `cir check <file>` (exit 0; the validator with the entaxis-wasm/1 boundary table) or `cir::Validator`. A program has a function `main`; a library has exports and no `main`. |
| SPEC-1 | spec | The runner's service main on `Cir/CirVm` and `Cir/WasiWasm32` (docs/run.md §1.5), which a page runs as the in-page service | Design only, not scheduled; org ruled it comes after the systems/N switch. B5 stays a named pending case. |
| SPEC-2 | spec | A Build's product as a resource of another Build of the unit (`programOf`, as `routesOf` is for tables), so a page's unit can declare the service it runs without a two-step build | Designed on spec w16-docs-ui 2e902399, landing on spec main with the next batch: `std::build::ProgramOf {build, program, resource}`, one per program (a manifest may hold two on one page's build); `Resource.origin = File \| Built`, so the page's unit checks before the program exists; `build.json` gains `programs: [{program, target, resource, path, digest}]`; exactly one of `Cir/CirVm` and `Cir/WasiWasm32`, from the Build's target, whose form the runtime checks the bytes against; refusals `program-cycle`, `foreign-program`, `program-target`, `program-resource`, `no-program-of`. The program's digest may come from `build.json`'s entry or from the writer request. Until spec builds it, a page run's program is a declared File resource: `ProgramRun.program` takes ProgramOf's Built resource then, with no other change to the IR (§5.1). |
| SPEC-3 | spec | The front-end proxy of `spec deploy` (docs/run.md §9.5) sending the two headers for a front end that runs a program | Designed on the same branch: `HostDeployment.frontEndOf`; the proxy sends COOP same-origin and COEP require-corp on every response of a front end whose build a ProgramOf names; refusal `bad-front-end-of`. Deploy itself is not built. |

## 11. Order of work, after review

Each step has its own commit and its own test:

1. The IR of §2, with `spec check .model` and the obligation count recorded.
2. The reader's `<Program>` tag and the kit's `ActionButton`, `RunStatus` and `RunLog`.
3. `task run-host` and spec-ui's built-in files, with their sizes measured.
4. ui-web: `ui-web/11`, the files, the option `serving` and the refusals.
5. The runtime: run host, `runFetch`, output, and the node tests.
6. serve.mjs.
7. B1, B3, B4 and the CSP case; B2; B5 once its gaps close.
8. A roadmap entry and this record's decisions.

## 12. Build record

One entry per step of §11, with what it built and how it was checked.

- **Step 1, the IR.** `.model/run.spec` (new) with `ProgramForm`, `RunGrant`, `ListenerTable`, `RunListener`, `ProgramRun`, `OutputStream`, `OutputLine`, `ApiBase`, `RunCommand` and `ProgramScope`; `live.spec` `RunState`; `ir.spec` the Body form Program; `interaction.spec` `Action.run` and `Action.command`; `page.spec` `Page.bases`; `semantics.spec` `Role` Log. `stopGrace` defaults to 10s (HOST-6). ORG-6 at the type level: `env`, `args` and `stdin` take declared texts alone, so a value of any other type, a secret's included, is `invalid-value` at the check, and a Host program, how adr-0028 binds a secret, fails `program.placement == Product`. Spec has no secret type (std declares none), so no refusal can name one: the refusal by name waits for spec B14 secret type (the octets and secrets value form of spec's B14 design entry under adr-0028; org's ruling, 2026-12-18), and is one more writer rule once the type exists. Checked with the pinned spec command line (d458bb2) and spec main 67f83c4: `.model` and the console's project 0 errors and 79 open obligations (78 before, `runAction` added), `spec fmt --check .model` canonical, the probes and `spec sim` of records/ir-mapping.md, Run host.

- **Step 2, the reader and the kit.** `<Program run="…" as="…" …Message>` is a control tag of the slice (`jsx_syntax::Program`, the codes of `RUN_MESSAGES`), read into a Body of form Program and its `ProgramScope` (`_program`); the resolver holds `run` to a `ui::ProgramRun` of the model and types the scope `ui::RunState`. A call binds `onPress` on the button its component's body is, as D142 lets it bind `onSubmit` on its form, and takes no scope with it; the writer forwards that Press to the root ActionButton (`press_of`). New in `kit/`: `ActionButton` (the 0.6.x control), `RunLine` (one line, toned by its stream), `RunStatus` and `RunLog`; the two last compose the kit's components and declare no slot, the kit's first such components. Deviations from §3: the kit's portable Text takes no `enabled` in the slice, so the example shows Stop while the run is Running and Start otherwise (`<If>`), and the machine refuses a start or a stop in another phase; a log line is the kit's `RunLine`, since a portable Text holds `{children}` alone. Fixtures: `writers/fixtures/jsx/run/` (`Echo.jsx`, its page with two bases, its transport with the program run, and `echo-api.wat` and `echo-api.wasm`, the binary held to its text by `ui-web/tests/run.rs`), the read unit `writers/fixtures/run/Echo.spec`, the four kit units, and three refusal fixtures (a Program without `as`, one with a message of another code, a call with onPress and onSubmit). Tests: jsx-syntax, ui-model, ui-reader and ui-web pass (117 refusal rows); `ui-reader/tests/run.rs` holds the read unit, its check with the read kit, the transport and the page, its spans and coverage, and the refusals of an unknown run and of onPress on no button by name. With the pinned spec command line the console's project checks with the four new kit units: 0 errors, 79 open obligations.

- **Step 3, the run host in spec-ui.** `writers/run-host/` pins entaxis-host at 40dd2e0 and cir at main 27304e7 (a package that compiles nothing; `cargo metadata` finds their sources), and `task run-host` (`writers/run-host/build.sh`) builds each in its own workspace with its own `Cargo.lock` for `wasm32-unknown-unknown`, as entaxis-host's `web:build` and cir's `xcheck-run-web` do, so cir-run-web keeps the 8 MiB stack its build script links: `entaxis-host-web.js`, `entaxis_host_web.js` and `entaxis_host_web_bg.wasm`, `cir_run_web.js` and `cir_run_web_bg.wasm`, and `run-host.json` with the revisions and the size and SHA-256 of each file. cir-run-web links entaxis-host-web at b79a0b9, whose page module the build holds byte for byte to the pinned one, so the worker messages and the WebHost match until HOST-2's version is in the pin. The wasm named the build machine's cargo registry in its panic locations (HOST-1): the build remaps those prefixes (`--remap-path-prefix`, as entaxis-host's `web:build` will) and fails on a file that still names a path of the machine. The pin is provisional and no checksum is committed (HOST-1); two builds on the build node gave the same SHA-256 for every file. Sizes: the host 989,410 bytes, its glue 22,327, the module 12,753, the interpreter 2,637,806, its glue 25,585. spec-ui builds them in (`spec_ui::RUN_HOST`, `RUN_HOST_RECORD`; `build.rs` stops without them and names the task) and ui-web takes them as `RunHost` (`Options::run_host`, `write_carrying`); `writers`, `writers:test` and `install` run `run-host` first. Tests: every writer test passes (66 test binaries), `spec-ui/tests/run_host.rs` among them: the carried files are the built ones, the record names the pinned revisions and each file's digest, and no file names a path of the machine that built it.

- **Step 3, the pin moved to entaxis-host 0313f7f.** entaxis-host's main 0313f7f builds its page host without the build node's paths (`web:build` remaps the workspace root to `/entaxis-host` and the cargo home to `/cargo`, `task web:paths` checks it) and exports `VERSION = "entaxis-host-web/1"` from the module and the wasm (HOST-2), with the start option `requirement` and the promise `admitted` (HOST-3). The pin is no longer provisional: `writers/run-host/run-host.sha256` records the SHA-256 of entaxis-host's two identical builds of it, `entaxis_host_web_bg.wasm` 1,019,879 bytes, `entaxis_host_web.js` 25,883, `entaxis-host-web.js` 15,312; `task run-host` builds the host with `web:build`'s own flags (the checkout's root mapped last, as it lies in the cargo home) and fails unless its files have those digests, and spec-ui's `build.rs` checks them again when spec-ui is built. `task run-host` on the build node gave those three digests byte for byte. The interpreter waits: cir's pin 27304e7 links entaxis-host-web at b79a0b9, whose interpreter the new module refuses (`host-mismatch`), so `task run-host` builds none and `run-host.json` says why (`interpreter.pending`), spec-ui carries none (`RunHost.interpreter` is `None`), and the writer refuses an `Interpreted` program by name until cir's pin moves (B2 waits for it).

- **The admission and the log's key, before step 4.** entaxis-host 0313f7f answers `admitted` beside `ended` (HOST-3, org's relay of 2026-12-18): the requirement keys it admitted open (`{open: [{key, why}]}`), the refusal of the start (`{status: 78, code, error}`), or nothing. `RunState` gains `open : List<Text> = []` and the event `admitted(open)`, `Running -> Running`, cleared by a new start; `RunStatus` shows the open keys after `openLabel` when there are any, and a refused start is the machine's `failed` with the start message as §4.3 says. This replaces the note of HOST-3 that the grant is checked at call time only, for the host's builds (a compiled program); the interpreter waits for cir's pin. `OutputLine` declares `check identity(seq)` (an open obligation, 80 now), which the writer requires of the key of a repetition (records/console-design.md D46), so `RunLog` keys its lines by `seq`. `RunLog` holds its lines in an inner group inside the log, so the scroller laid out from its end (`column-reverse`) keeps the oldest line first.

- **Step 4, the writer.** `ui-web/src/run.rs` reads each `ProgramRun` a Program scope, a run action or a base names into the entry of the live program's `runs` (§4.1): its program's path and `sha256:` digest, entaxis-host's grant JSON, its arguments, environment and stdin, each listener's routes (`[]` for Empty, the build's table for Served), `autostart`, `keep` and `stopGrace`. The schema is `ui-web/10`. A Program scope is a template binding `{"program": run, "as", "messages"}`, typed `ui::RunState`, which requires the messages of the five codes once its body reads `error`; a run action binds `{"run", "command", "exclusive"}` on a button's Press, and a form that submits one is refused; a base sets `uses[key].base = {"run", "listener"}`. The live program carries `host`, the SHA-256 of each file of the run host the page loads (ORG-2), which the runtime checks with the program's. The option `serving` (`static`, the default, or `isolated`) sits beside `output` and `overlay`. The writer answers `entaxis-host-web.js` beside the pages, the host's glue and wasm for a compiled program, the interpreter's for a cir/1 one, and each program at its resource's path, once. Refused by name: the two isolation refusals of §6 (`ui-web-unsupported` at the page); a writer without the run host; a cir/1 program while the interpreter waits; a program that is no file of the site, has no bytes in the request, or is not its form's (a WebAssembly module of version 1; a cir/1 document by CIR-2's form check); a Host program; a grant of record collections (HOST-4); a Served listener in a build without a route table; a base on a use the page does not call, on a listener its run lacks, or a second base of one use; two runs of one name. The role Log is a `div role="log"` named by its label, a polite live region; `app.css` styles `kit-action` as `kit-submit` and the log by tokens (no taller than `--ui-measure-card`). Deviations from §4.1: a run action stands in its Press binding, as every action does, not in a table `actions`; and `host` is new. The fixture's program answers `{"target": "<target>"}`, its type `Echo`, since the runtime decodes a record type of the model and no bare text, and its transport is of the root package, where the reader resolves an answer type. Tests: `ui-web/tests/run.rs` holds the page byte for byte to `tests/golden/run-page/echo.html`, the files beside it, the live program's `runs`, `host`, bases, scope and commands, the log's region, and the refusals; `run.rs`'s unit tests hold the cir/1 form check and the digest. Every golden page moves to `ui-web/10`, and `app.css`'s golden takes the new rules; every writer test passes, and the runtime's node tests with the schema test moved to `ui-web/10`.

- **Step 5, the runtime.** `app.js` runs each entry of the live program's `runs` (`runHandle`), and the machine of `RunState` is `runStep`. The state holds the failure (`RunFailure`, its case and values), and each Program scope fills its `error` from its own messages, or names the code when it has none (`runErrorText`), so two scopes of one run share one worker. `hostModule` loads entaxis-host's module once per page. Before that it fetches each file the live program's `host` names and holds it to its digest; the program is held to its digest the same way (`verifiedFile`, Web Crypto; ORG-2). A file that is missing or changed is the `load` message naming it. A module whose `VERSION` is not `entaxis-host-web/1` is the start message with the code `host-mismatch`; the worker's own `host-mismatch` (78) reaches the same message through `ended`. `start` passes the program (`{wasm}`, or `{interpreter, module}` for cir/1), the grant, the declared grant again as `requirement` (HOST-3), args, env, stdin and the listeners' routes. Outcomes map as follows:
  - `not-isolated` is the isolation message; any other throw, and an end of 78 with a code, is the start message `{code, detail}`.
  - `admitted` with open keys fires `admitted` (RunStatus shows them); its refusal arrives as the end of 78 and is the start message.
  - `ended` is the exit status, the refusal's primitive and refused message, or the trap message.

  The rest of the contract:
  - **Output.** Lines are split at `\n` per stream; one `wrote` per microtask carries the last `keep` lines and the count dropped before them. Partial lines are written out before the end. Bytes the host still holds at the end are dropped there, a known gap of the host (HOST-7).
  - **Stop.** Stop calls `run.stop()` and terminates the run after `stopGrace` (HOST-6), which ends it as a trap.
  - **Bases.** A use with a base gets its own client and sender over `runFetch`: the target is `/` and the use's path from the site's root, with every header and the body as they are. A request waits while the run starts and until it listens on its listener; a run that is not running, has ended or refuses the request throws, which shows as `network`. An abort drops a late answer.
  - **Autostart.** A run whose `autostart` holds starts before the page is bound, so its uses wait for the listener instead of failing; a Query of such a use reloads when the run listens again after a restart.
  - **Interpreter path.** cir/1 programs keep the call-time note of HOST-3 until cir's pin links 0313f7f.

  Tests: `runtime/run.test.mjs` has 10 node tests covering the machine's steps and refusals, the ends and failures with their messages, the digests and the version, start options against a stand-in of the page module, output batching and the kept window, stop with and without its grace, a refused start and a restart, and runFetch (target, headers, body, waiting, not running, end, abort). The rule of `strings.test.mjs` (IR-11) counts a RunFailure's values and a TypeError's or DOMException's reason as diagnostics, as it counts a ValueError's, and adds the run's machine tokens. Runtime node tests: 155 pass.

- **Step 6, serve.mjs.** Each file and each answer of the server's own carries `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: require-corp` and `Cross-Origin-Resource-Policy: same-origin` (`ISOLATION`). Forwarded answers stay byte for byte, without them. `--upstream` is optional: without it every path is a file, and a seed or a command after `--` is refused by name. `serve.test.mjs` checks the headers on files and refusals, their absence on forwarded answers, a site without an upstream, and the refusal: 13 pass.

- **Step 7, the browser tests.** The run fixtures grew to four screens of the package `run`:
  - `Echo.jsx` (B1);
  - `Actors.jsx`, two calls of `Actor.jsx`, each a read and a form (B3);
  - `Pair.jsx`, two Program scopes of two runs of the program, `echoRun` and `otherRun` (B4);
  - `Narrow.jsx`, a run on a grant without the environment name the program requires (`narrowRun`).

  `echo-api.wat` now counts the POSTs a run took and answers `{"target", "posts"}`, so a post of one actor shows in the other. The four pages are golden pages of `ui-web/tests/run.rs`. That test writes them with the run host `task run-host` built, each file held to `run-host.sha256`, so their `host` digests are the pin's and the browser can load what the server serves. `tests/browser/server.mjs` serves the pages beside `build/run-host/` and the program, cross-origin isolated while `run.isolated` holds, with `run.csp` and `run.program` for the failure cases. `tests/browser/run.spec.mjs`, all passing in Chromium:
  - B1: autostart reaches Running; the log shows stderr toned as an error, NAME, and one line per request; the Query and the form answer; Stop ends with `exit 0` and the last line `stopped`; then the form and the Query show `network: the run echo is not running`; Start runs a fresh window in a second worker and the failed Query reads again. No request of the uses reaches the server.
  - Without the headers the isolation message shows and no worker starts.
  - A changed program shows `Not loaded: echo-api.wasm has the digest <changed>, not <built> of the page`.
  - The narrow grant shows `Not started: requirement-mismatch: refused (requirement-mismatch): requirement-mismatch: ProcessInfo is derived and not required`. With the declared grant passed as `requirement` (HOST-3), a grant wider than the module needs is never `over-granted`; a narrower one is refused as a requirement mismatch, so the case the design listed as `over-granted` is this one.
  - CSP (HOST-9): served with `Content-Security-Policy: default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'` on the page and on the worker's script, the page runs, its Query and form answer, and Chromium reports no violation.
  - B3: two actors in one page share one worker; a post of either shows `posts 1`, then `posts 2`, in both.
  - B4: two runs, three workers over the test; each use reaches its own run; stopping `other` leaves `echo` serving while `other`'s read fails as `network`; restarting it reads `other posts 0`.

  The expected failures follow D163's rule:
  - B2 (`cir pin and CIR-1, expected to fail`) fails first at `run-host.json`'s `interpreter.pending`.
  - B5 (`SPEC-1 and HOST-4, expected to fail`, in `service.spec.mjs`, `task writers:service`) builds the todo service with `spec build build.spec routes.spec --target cir --entry service`. That build succeeds, writing a cir/1 module of the service's functions, but no `main`, and the test fails there (SPEC-1). Next would come HOST-4, then the console's page beside its run, written once the program exists, since its resource must exist for `spec check`.

  Changes along the way: the runtime reloads a Query of a based use only when it had failed, once its run listens again (a waiting Query read twice before); `task run-host` is up to date while `build/run-host` holds the files its record names for the pinned revisions (`locate.mjs current`), so the browser task does not rebuild it on a machine with another wasm-bindgen; `build.sh` names the wasm-bindgen version it needs, 0.2.130. Results: `task writers:browser` 109 passed (B2 as expected), `task writers:service` 4 passed (B5 as expected), every writer test, the runtime's 155 node tests.

- **Step 8, the roadmap and the decisions.** The roadmap's rule sends new work of the Entaxis Spec line to the records, not to new epics in `roadmap.spec`. So the entry is item 7 of the open compatibility checks in `records/roadmap.md`, with its open gaps by name, and a line in `records/migration.md` names the run host among the binary files a writer answers. Decisions this build took, each recorded at its step above:
  - ORG-2: digests are checked at `task run-host`, at the build of spec-ui, and in the page before a start.
  - HOST-3: the declared grant is the page's `requirement`, so a narrower grant fails `requirement-mismatch` and a wider one is admitted.
  - A run action is a Press binding.
  - `host` digests are part of the live program.
  - A based Query reloads on its run's listen only when it had failed.
  - `task run-host` is up to date while `build/run-host` is the pinned build.

  Open, each with its owner:
  - B2: cir's pin of cir-run-web and CIR-1, cir.
  - B5: SPEC-1, spec; HOST-4, entaxis-host.
  - SPEC-3: the deploy proxy's isolation headers, spec.
  - The refusal of a secret bound to a page run: spec B14 secret type.
  - HOST-7: the bytes the host holds at a run's end, entaxis-host.
  - The refusal of `Program` by each writer of another target, once that writer exists here (none yet besides ui-web).

- **The run host tool replaces the scripts (owner rule, relayed by org on 2026-12-18).** The rule: no Python or shell script in the repository on any branch, and no shell logic in a Taskfile `cmds` block. `writers/run-host/build.sh` and its node helper `locate.mjs` are gone. In their place is `run-host`, a Rust binary of the writers workspace (`writers/run-host-tool`), which `task run-host` calls as one command:
  - `run-host build` does what the script did: it checks for wasm-bindgen 0.2.130; reads the pinned crates from `cargo metadata`; builds the host with web:build's path remapping; holds its three files to `run-host.sha256`; builds the interpreter only when it links the pinned page module; fails on a file that names a path of the machine; and writes `run-host.json`.
  - `run-host current` is the task's `status`.

  Its unit tests cover the metadata, the pins, the digest file, the path scan and the current check. Rebuilt on the build node with `task --force run-host`, the host's three files have the pinned digests byte for byte. `cargo fmt --all` now leaves the writers workspace unchanged; the Rust files of steps 2 to 7 were formatted.

- **The merge onto main (2026-12-22).** The sixteen commits of the branch came onto main in one merge (records/console-design.md D209). What changed on the way:
  - The model of the branch is in the frozen model `writers/fixtures/model-01`, and `.model/run.spec` is its spec 0.3 form. The rule that a program is a Product resource is the open obligation `runProgram`: a rule of spec 0.3 names no member of `std::core::Placement` (gap `spec-rule-names-no-member-of-a-standard-enum`). The writer refuses another placement, held by `tests/run.rs`.
  - The live program's schema is `ui-web/11`, since main took `ui-web/10` for the evaluated values.
  - `cir-run-web` is pinned at cir 2cf559dd, which links entaxis-host at d5ecf8cc and holds a program that serves HTTP. So the interpreter is built with the host, the writer carries both or none, and B2 runs `mirror.json` in Chromium. It is a program of this repository; `cir check` accepts it.
  - Sizes of the build at the pin: the host 1,677,397 bytes, its glue 27,577, the module 15,683, the interpreter 4,283,133, its glue 31,593. The cargo home is remapped to `/cargo`, and `spec-ui/tests/run_host.rs` holds that no file names a path of the machine that built it.
  - The interpreter links the page host of the module, so a cir/1 program's requirement is held to its grant at the start, as a compiled program's is (HOST-3).
  - Main gave a code block a ground and an outline, which boxed every line of the log. A line of the log has neither.
  - Dropped: the tool `writers/run-host-tool`, the digests `run-host.sha256` and the record `run-host.json`. The two pins were held together by them; with one pin and its lock file nothing is left to compare. The task calls cargo and wasm-bindgen itself.
  - Dropped: the expected failure of B5 in `service.spec.mjs`, which could not pass once its gaps close. §9.2 names what it waits for.
  - The golden pages hold the digests of a stand-in of the host, not those of a build. The test server puts the digests of the files it serves in their place, so a new pin changes no golden page.
  - Since 2026-12-24 `cir-run-web` is pinned at cir 9a59644a, which links entaxis-host at ae01652b (first at 1cc9cece with 0528313f). `CIR_REV` of `Layout.yml` names the same commit (records/console-design.md D229).
  - A request to a run that is not running was never sent. A form keeps no request for it and says nothing of an unknown outcome (D208).

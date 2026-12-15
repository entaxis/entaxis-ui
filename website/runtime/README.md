# Running the playground offline

[Playground](../entaxis-ui-site/playground.spec) and [Grid hill climb](../entaxis-ui-site/climb.spec) share the [worker host](../assets/interpreter.js).
The [website project](../entaxis.ui.json) opts in with `"playground": true`.
The [launcher](../../runner.go) hashes its embedded interpreter.
The [Entaxis runtime packer](../../studio/web/entaxis-ui-offline.spec) verifies the digest
and selects the starter and listing imports from the installed SDK. The launcher writes the
same interpreter bytes and the selected files to a local script and copies the release notices.
A project opts in with the flag alone. It never supplies the interpreter binary. The script works over `file:` without a server or a fetch.
A project created with `entaxis-ui init` does not carry the interpreter.

[The browser adapter](../assets/playground.js) keeps the editable files in memory
for this tab. The editor colors come from the interpreter's `tokens` request. Run sends
the two files to a worker that runs `simulate` on `entaxis-ui-starter/Site` with
scenario `publish`. Each execution starts with a fresh WebAssembly instance.
The preview puts the resulting stylesheet inside a sandboxed frame and directs local
links back into that frame. Both switchers use the kit's Tabs. HTML and Page tree
use Code with the original build outputs. [Highlight](../../studio/web/entaxis-ui-output.spec)
runs in the same checked world and verifies that the colored runs reproduce the HTML
and JSON byte for byte. The adapter replaces text nodes inside the two listings.
Save file writes the active file. Closing or reloading the page loses unsaved edits.

The playground supports the single-page convention. It accepts up to 24,576 characters
per file and a 4 MiB interpreter response. A build stops after ten seconds. These
limits apply to the editor. It has no project filesystem, HTTP service or login.
Use the command for custom projects, live form hosts, scenarios and layout searches.

## Open the docs in Studio

The [Pages workflow](../../.github/workflows/site.yml) builds the documentation
first. A [separate publication](../entaxis-ui-try.spec) creates `try.html`
and `session.json`. Its allowed packages must match the transitive imports of
the site's publisher. The [exporter](../../studio/web/entaxis-ui-sandbox.spec)
reads checked declarations and logical source names. It includes the layout
and measurement policies. It never reads a developer's working directory,
history or API responses. Only use it for code intended to be public.

The [Studio host](../../runner/assets/dev.js) shares the site's WebAssembly
interpreter. The worker executes the publisher and the scenario on demand.
The component catalog comes from the same revision at build time. Live
previews allow scripts in a frame with an opaque origin. Layout measurements
use script-free copies. The browser keeps proposals and KPI history in memory.
The hosted session never calls a local developer server.

## Watch one search

Open `climb.html`. The [worker](../assets/climb.js) loads the [fitting model](../../0-spec/entaxis-ui-fitting.spec),
the [Watch system](../entaxis-ui-climb.spec) and the two portable page files.
Only the first request supplies the files. Each subsequent `tick` receives the previous
cursor and the selected sizes. The first two turns in a round each score one neighboring
point. The third compares the two trials with the current best and either moves or stops.
The CLI calls the same trial and decision functions in a single scenario.

Run requests the next frame after the current one is displayed. Pause cancels the
next request and terminates any worker that is still computing. Step issues one request. The browser
also pauses a run when the tab is hidden. Restart or changing a size clears the path.
The map draws visited points, and the two previews use the model's column counts at
the first viewport affected by the proposed move. The final preview compares the
starting layout with the chosen layout. The demo leaves the tutorial files unchanged.

## Reproducing the module

Use the same unpacked [Entaxis 0.7.2 release](../../README.md) as the command line.
It includes the interpreter with no host imports in `lib/entaxis_systems.wasm`.
Its Apache 2.0 license and distribution notices ship with the generated playground.
From this directory, compress that release file using GNU gzip.

```sh
gzip -n -9 -c "$ENTAXIS_HOME/lib/entaxis_systems.wasm" > entaxis_systems.wasm.gz
sha256sum "$ENTAXIS_HOME/lib/entaxis_systems.wasm" entaxis_systems.wasm.gz
```

The raw SHA-256 is `843dc9d3cb747810a824ea51c9beeeb97efd7ca96d898c46a7b79ac6f824e2e4`.
The distributed gzip SHA-256 is `02b13e36846dbc77b03e163e0349dc6238b90685096424a65ada770dd64d1895`.
The [browser tests](../review.mjs) compare the generated starter HTML and tree with
the 0.7.2 CLI and run both edits from Get started.

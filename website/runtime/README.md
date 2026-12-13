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

The browser target arrived after the Entaxis 0.6.2 command-line release. The module
comes from [Entaxis Core at 699156e](https://github.com/entaxis/entaxis-core/tree/699156e28e242f8d1415a85f696dd1f8f24c5e23).
It exports the page interpreter with no host imports. Its Apache 2.0 license and
the distribution notices ship alongside the generated playground. Build it from
that revision with Zig 0.16.0 and gzip.

```sh
zig build interpreter-module -Doptimize=ReleaseSmall
gzip -n -9 -c zig-out/lib/entaxis_systems.wasm > entaxis_systems.wasm.gz
sha256sum zig-out/lib/entaxis_systems.wasm entaxis_systems.wasm.gz
```

The raw SHA-256 is `14bccc0bd01f1800d0515a34584d507ffd373c1322fd859162d1e074477ac808`.
The distributed gzip SHA-256 is `5607638626307ccf620a35c3b69196752e76068e3042911221e9f240a8c1bbc1`.
The [browser tests](../review.mjs) compare the generated starter HTML and tree with
the 0.6.2 CLI and run both edits from Get started.

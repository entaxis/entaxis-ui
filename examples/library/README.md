# Borrow the last copy

The host keeps one book in memory. Two browser sessions can see the same offer. The first
successful loan wins. The second reader gets a conflict and sees the new availability without
losing a draft.

## Run the fixture

From the repository root, set `ENTAXIS_HOME` to the unpacked [Entaxis 0.7.2 release](../../README.md).
Use Node with Playwright and its matching Chromium. If Playwright is installed with the
tutorial, export `NODE_PATH` pointing to its `ux/tool/node_modules` directory.
The demo needs a full Chromium browser and a display. The automated test also works
with the headless shell. Set `CHROMIUM_PATH` to select a compatible executable.

Generate the three assets and compare a second rendering byte for byte.

```sh
library_systems() {
  "$ENTAXIS_HOME/bin/entaxis-systems" -w 0-spec -w examples/library -w targets/interactive \
    -w "$ENTAXIS_HOME/systems/specs" --closure entaxis-ui-interactive "$@"
}
mkdir -p build/library/site
library_systems query 'package entaxis-ui-interactive | select eui_digest(eui_borrow_definition())' \
  --lines --exit-status > build/library/definition
library_systems query 'package entaxis-ui-interactive | select library_check("web-interactive/1") == "index.html,library.css,library.js"' \
  --lines --exit-status
for asset in index.html library.css library.js; do
  query="package entaxis-ui-interactive | select library_artifacts(\"web-interactive/1\").files[\"$asset\"]"
  library_systems query "$query" --lines --exit-status > "build/library/site/$asset"
  library_systems query "$query" --lines --exit-status | cmp - "build/library/site/$asset"
done
```

Open two reader windows.

```sh
node examples/library/browser.mjs "$ENTAXIS_HOME/bin/entaxis-realize" 0-spec build/library --demo
```

1. Leave both windows on the initial offer. Enter a reading note in the second.
2. Borrow in the first, then in the second. The second note survives the conflict.
3. Close both windows to end the local service. A new run starts with a free copy.

## Run the checks

In the same shell, check the host and client models and run the automated browser test.
The reports go to `build/library/`. Set `HEADED=1` to watch the browser test.

```sh
library_systems check
library_systems test --full
for system in entaxis-ui-library/LibraryHost entaxis-ui-interactive/BorrowSession; do
  prefix="build/library/${system##*/}"
  library_systems check-model "$system" > "$prefix.model.json"
  library_systems derive-suite "$system" > "$prefix.derived" 2>&1
  library_systems mutants "$system" > "$prefix.mutants" 2>&1
done
node examples/library/browser.mjs "$ENTAXIS_HOME/bin/entaxis-realize" 0-spec build/library
```

## Implementation and trust boundary

- [The host](entaxis-ui-library.spec) validates the signed caller, membership, book, request ID
  and observed revision. `GET /offer` returns the public `BorrowView`. `POST /borrow` accepts
  `book`, `revision` and `request`. `GET /receipts/{request}` returns the current offer and a
  commitment flag scoped to the caller. A replay cannot create a second loan.
- [The interactive target](../../targets/interactive/entaxis-ui-interactive.spec) owns the
  control policy and the model of request and view lifetimes. It compiles the shared
  `BorrowControl` as a page, stylesheet and browser binding. The binding captures the live
  instance, sends one request, then reconciles through a receipt. A failed receipt read leaves
  borrowing disabled until refresh. Draft text stays on the page.
- [The test driver](browser.mjs) starts Entaxis Realize on loopback with a fresh public key.
  The signing key stays in the driver process. The two readers and guest are isolated test
  identities. Production would require an application issuer, session binding and durable
  operation storage.

## Checks and limits

[Browser evidence](../../records/library.json) covers a double activation, a stale reader,
a lost acknowledgement after commit and a lost receipt read. The driver also checks keyboard
activation, focus recovery, draft preservation, guest denial and receipt isolation. It writes
screenshots and machine-readable observations under `build/library/`. Rebuilds compare each
asset byte for byte. The static target refuses this view with UI401 and produces no files.

The host model explores the six input records in `LibraryHost.explore`, including both readers.
The client model bounds replacement to three generations and uses two request IDs. Its verification
obligation is single submission while a request is unresolved. The model and live browser run
are separate evidence. No screen-reader announcement or production service is certified here.

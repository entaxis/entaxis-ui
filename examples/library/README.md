# Borrow the last copy

The host keeps one book in memory. Two browser sessions can see the same offer. The first
successful loan wins. The second reader gets a conflict and sees the new availability without
losing a draft.

## Run the fixture

Use the repository's Entaxis release and Node with Playwright and its matching Chromium.
`NODE_PATH` may point to the tutorial's existing `ux/tool/node_modules`. The demo needs the
full Chromium browser and a display. The automated test also works with the headless shell.

1. Run `slot --here task library:demo`.
2. Leave both windows on the initial offer. Enter a reading note in the second.
3. Borrow in the first, then in the second. The second note survives the conflict.
4. Close both windows to end the local service. A new run starts with a free copy.

`slot --here task library:check` runs the model and browser checks. Set `HEADED=1` to watch
the test with a full browser. `CHROMIUM_PATH` selects a specific compatible executable.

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

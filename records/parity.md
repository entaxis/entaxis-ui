# Feature parity ledger

The owner's rule of 2026-12-17: no feature of UI 0.6.x may be lost when this repository moves from entaxis:systems/1 to Entaxis Spec (spec 0.1), ergonomics included. This ledger lists every check of the 0.6.x gate and every user-facing feature. Each later phase proves its rows on the new line. The phases are those of [Move to Entaxis Spec](migration.md#move-to-entaxis-spec).

Source: the full `task check` gate of commit 5e03c91 on Linux x86_64 with Entaxis 0.7.3: 25 test runs, 4,166 scenarios, 0 failed. Rows follow the order of the gate, grouped by task. Commands are shortened: `ES` is `entaxis-systems`, `ER` is `entaxis-realize`, and world flags are left out where the Taskfiles name them in a variable (`UI`, `PROOF`, `HTTP`, `LIBRARY`, `BOOKS`, `LAYOUT_STATIC`, `LAYOUT_BROWSER`, `DRIVER`, `LIBES`, `OBSERVE`, `EXERCISE`, `STUDIO`). A check that runs once per output or width says so in its row.

The recipes that a row names are those of revision `391c0d9`: `Taskfile.yml`, `Layout.yml`, `Library.yml`, `Pages.yml`, `Tutorial.yml` and `.github/workflows/site.yml`. They run the engine that org adr-0075 stopped and were removed on 22 December 2026 (D204 in [console-design.md](console-design.md)). The removal proves nothing: a row without a check on the new line stays open, and the sources it names stay.

Columns:

- **id**: stable row id. `P-<task>-NN` for a gate check, `U-<kind>-NN` for a user-facing feature, `R-<area>-NN` for a reviewed record that no gate check produces.
- **0.6.x evidence**: the task and the command or tested system. A tested system's scenario count is in bold; only bold counts enter the totals.
- **feature**: what the check protects.
- **packages**: from the [package table](migration.md#package-classes), with their phase. A used package is named when it raises the phase. Inputs outside the table (toolchain, catalog, tutorial repository, Qt reader) are named as such.
- **phase**: the phase that must carry the row: the latest phase of the packages named. A package's direct `use` of a later-phase package raises it. `ThemeSearch` follows the table's judgement call and moves with Studio. Toolchain pins take phase 1, the first phase on the new toolchain. The legacy release and the tutorial repository take phase 3, the tutorial comparison; the Qt reader takes phase 4, the page comparison. `-` means the row protects no feature of this repository.
- **new line**: the check on the Entaxis Spec line. `open` until a phase proves it. Phase 6 rows are proven in entaxis-studio, the new line's Studio (owner, 2026-12-17); the sources of their 0.6.x checks stay in this repository until then.

## Ledger

### `pins`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-pins-01 | `ES --version` names 0.7.3, commit deb06b0c, zigrealize 31137c16 | Checks run on the pinned engine | toolchain | 1 | open |
| P-pins-02 | `ER --version` names 0.7.3, commit 31137c16 | Realizations run on the pinned realize engine | toolchain | 1 | open |
| P-pins-03 | `grep` of catalog commit 52ace167 in the release's `release.json` | The release catalog is the pinned one | toolchain | 1 | open |
| P-pins-04 | `sha256sum --check` of the release's `lib/entaxis_systems.wasm` (9f9fdee2…) | The browser interpreter is the pinned build | toolchain | 1 | open |
| P-pins-05 | `gzip -dc website/runtime/entaxis_systems.wasm.gz \| cmp` with the release interpreter | Playground and Grid hill climb ship the release interpreter unchanged | `entaxis-ui-site` (3), uses `entaxis-ui-climb` (5) | 5 | open |

### `portable`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-portable-01 | `ES -w 3-web/entaxis-ui-http.spec --closure entaxis-ui-http check` | The HTTP transport contract checks alone, without catalog or target | `entaxis-ui-http` (5) | 5 | proven: `served/fixtures/door/.spec` checks `served/entaxis-ui-http.spec` with no file of the catalog and no target |
| P-portable-02 | `HTTP check` | Contract, web binding and HTTP fixtures check together | `entaxis-ui-http` (5), `entaxis-ui-http-web` (5), `entaxis-ui-http-fixtures` (5) | 5 | proven: `served/fixtures/.spec` checks the contract, the page writer and the app together (`task served`) |
| P-portable-03 | `HTTP test --full`: `entaxis-ui-http-fixtures/Shelf`, **1 scenario** (recover) | Only operations the app uses enter its request plan | `entaxis-ui-http-fixtures` (5) | 5 | proven: the examples of `desk_requests` in `served/fixtures/shelf-desk.spec` |
| P-portable-04 | same run: examples of `http_fixture_problems` 2, `http_fixture_record` 1, `http_fixture_script` 1, **4 scenarios** | No step is inferred from a label or route; request and response fields keep separate wire contracts; the generated script uses only the declared session opener and the screen's operations | `entaxis-ui-http-fixtures` (5) | 5 | proven: `two buttons of one operation reach the service over its routes` in `writers/ui-web/tests/browser/served.spec.mjs` holds every request of the page with its wire names, the opening command and no other |
| P-portable-05 | same run: examples of `http_binding_check` 1, `http_origin_ok` 6, `http_path_ok` 12, `http_precondition_check` 1, `http_session_check` 1, **21 scenarios** | One route, path argument and body field per checked write; the gateway owns the authenticated header; only the deployment origin receives the credential; literal path segments; complete preconditions; identity policies | `entaxis-ui-http` (5) | 5 | open: the examples of `served/entaxis-ui-http.spec` hold routes, paths, origins and the header of the gateway; sessions, preconditions and identities wait for the owner's answer on the credential of an app |
| P-portable-06 | `ES --no-stdlib -w 0-spec --closure entaxis-ui-engine check` (3 packages, 313 declarations) | The engine checks without the catalog | `entaxis-ui-engine` (1) | 1 | open |
| P-portable-07 | `ES fmt --check 0-spec/entaxis-ui-graph.spec` | Graph layout source stays canonical | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-08 | `entaxis-ui-graph test --full`: `entaxis-ui-graph/GraphSearch`, **8 scenarios** | Graph fitting: projection, resize, geometry, one and many columns, measured labels, unsupported input, safety property | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-09 | `check-model entaxis-ui-graph/GraphSearch --no-reduce` (7 states, 56 transitions) | Repeated width changes keep the graph layout safe | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-10 | `optimize entaxis-ui-graph/GraphSearch readable --param width=278`, then `query … --exit-status` | The search covers all 348 candidates and its best choice is feasible and selected, at width 278 | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-11 | same at width 333 | Same, at width 333 | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-12 | same at width 348 | Same, at width 348 | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-13 | same at width 428 | Same, at width 428 | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-14 | same at width 496 | Same, at width 496 | `entaxis-ui-graph` (3) | 3 | open |
| P-portable-15 | `ES --no-stdlib -w studio/analysis/entaxis-ui-discovery.spec test --full`: examples of `checked_suite` 3, `choose_suite` 3, `describe_suite` 1, `initial_scenario` 4, `source_file` 4, **15 scenarios** | Suite discovery refuses unavailable selections before resolving paths, orders choices stably, prefers the journey then the first scenario, and keeps logical source names | `entaxis-ui-discovery` (6) | 6 | open |
| P-portable-16 | `UI check` (13 packages, 485 declarations), first line printed | The portable model, tools, web, headless and SwiftUI targets and fixtures check together | `entaxis-ui` (1), `entaxis-ui-engine` (1), `entaxis-ui-web` (3), `entaxis-ui-headless` (2), `entaxis-ui-swiftui` (5), `entaxis-ui-tools` (6) | 6 | open |
| P-portable-17 | `UI test --full`: `information/Sampler`, **1 scenario** (half-step) | Catalog example; runs because the world loads the catalog | catalog | - | open |
| P-portable-18 | same run: examples of `fixture_alias` 7, `fixture_palette` 2, **9 scenarios** | A bad color alias cannot inherit a platform color; final layers and reduced motion resolve | `appearance-fixtures` (1) | 1 | open |
| P-portable-19 | same run: examples of `fixture_jsx` 1, `fixture_malformed` 1, `fixture_native_check` 1, `fixture_ready` 1, `fixture_shared` 3, **7 scenarios** | JSX bindings validate without reading a tag; corrupt projections emit nothing; a missing native route is a build error; the engine and the tutorial adapter agree on every field | `entaxis-ui-delivery` (2), uses `entaxis-ui-swiftui` (5), `entaxis-ui-tools` (6) | 6 | open |
| P-portable-20 | same run: examples of `eui_complex_edit` 1, `eui_edit_probe` 5, `eui_format_probe` 1, **7 scenarios** | Source edits address the intended literal after multibyte comments, refuse literals inside expressions, and survive reformatting | `entaxis-ui-tools` (6) | 6 | open |
| P-portable-21 | same run: examples of `eui_borrow` 1, `eui_route_problem` 5, `valid_layout` 3, `valid_page` 9, **18 scenarios** | The library contract refuses ambiguous layouts, unsafe selectors, impossible tracks, unsupported hosts, duplicate identities and non-local routes | `entaxis-ui` (1) | 1 | proven: `valid_layout_1` to `3` in `writers/layout/tests/fitting.rs`; in `writers/ui-web/tests/page_rules.rs`, `valid_page` 1 and 2 by `a_link_holds_a_text_or_children_and_no_link`, 3, 4 and 8 by `a_layout_is_one_the_model_declares`, 5 by `an_id_is_unique_in_its_page`, 6 by `a_link_goes_to_a_document_of_the_site`, 7 and 9 by `a_slot_and_a_kind_are_declared_ones`, `eui_route_problem` 1, 4 and 5 by `a_link_goes_to_a_document_of_the_site`, 2 and 3 by `a_destination_by_route_is_refused`, and `eui_borrow` 1 by `a_button_is_disabled_unless_it_is_available` |
| P-portable-22 | same run: `logic/smallest_quorum`, **3 scenarios** | Catalog example; runs because the world loads the catalog | catalog | - | open |
| P-portable-23 | same run: examples of `fixture_asset` 1, `fixture_bad` 17, `fixture_calls` 2, `fixture_keys` 1, `fixture_markup` 3, `fixture_projection` 3, `fixture_read` 1, `fixture_rebind` 1, `fixture_recheck` 1, `fixture_reorder` 1, `fixture_slot` 3, `fixture_target` 5, `fixture_translation` 2, **41 scenarios** | Portable profiles: component expansion, named translations, semantic routes, escaped markup, host map agreement, reorder with focus and drafts, keys, no inert controls, slots, capability findings, rebinding, negative definitions, empty asset keys | `portable-fixtures` (1), uses `entaxis-ui-headless` (2), `entaxis-ui-web` (3) | 3 | open |
| P-portable-24 | `PROOF test --system ui-proof/Boundary --full`, **3 scenarios** (source-and-imports, projects, reject-crossings) | Package placement, permitted imports, the 135-file freeze and the Go file and byte budgets | `ui-proof` (8) | 8 | open |
| P-portable-25 | `ES fmt --check ui-proof.spec ui-install.spec 3-web/entaxis-ui-command.spec 3-web/entaxis-ui-command` (5 files) | Proof, installation and command sources stay canonical | `ui-proof` (8), `ui-install` (8), `entaxis-ui-command` (8) | 8 | open |
| P-portable-26 | `PROOF test --system ui-proof/Contract --full`, **8 scenarios** (one-tree, unknown-capability, nested-choice, semantic-controls, pager-focus, filter-disclosure, row-action-menu, safety property) | One table drives filters and row action menus; focus survives every layout and user event | `ui-proof` (8) | 8 | open |
| P-portable-27 | `PROOF check-model ui-proof/Contract --no-reduce` (6 states, 96 transitions) | Every layout and event from every starting focus stays safe | `ui-proof` (8) | 8 | open |
| P-portable-28 | `ES fmt --check 1-kit/entaxis-ui-appearance.spec 1-kit/entaxis-ui-appearance fixtures/books.spec` (4 files) | Appearance and Books theme sources stay canonical | `entaxis-ui-appearance` (1), `books` (1) | 1 | open |
| P-portable-29 | `books test --full`: `entaxis-ui-appearance/ThemeSearch`, **10 scenarios** (alternative, release, selected, too-tight, faded, unknown-profile, unknown-wash, compact-only, high-contrast-only, safety property) | The theme design search revisits trials only after discarding them and keeps every decision | `entaxis-ui-appearance` (1); `ThemeSearch` moves with Studio (6) | 6 | open |
| P-portable-30 | same run: examples of `books_search`, `books_seed_change`, `books_selection`, `checked_pool_bounds`, `checked_theme_pool`, `checked_theme_preferences`, `checked_theme_seeds`, `checked_theme_set`, `damaged_default`, `evolving_collection`, `identity_drives_theme`, `reserved_family`, `selection_bounds`, 1 each, **13 scenarios** | Theme generation: search order, seed recoloring, light, dark and system modes, pool bounds, malformed seeds, a broken default blocks publication, revisions keep IDs, identity drives tokens, reserved families | `books` (1) | 1 | open |
| P-portable-31 | same run: examples of `theme_duration`, **4 scenarios** | Reduced motion; a malformed or excessive duration suppresses animation | `entaxis-ui-appearance` (1) | 1 | open |
| P-portable-32 | same run: examples of `jsx_key` 2, `jsx_value` 11, **13 scenarios** | JSX keys stay distinct when an ID contains the separator; a value resolves once and cannot become another binding | `entaxis-ui-author` (4) | 4 | open |
| P-portable-33 | same run: `entaxis-ui` examples again, **18 scenarios** | Repeat of P-portable-21 in this world | `entaxis-ui` (1) | 1 | proven: as P-portable-21 |
| P-portable-34 | `check-model entaxis-ui-appearance/ThemeSearch --no-reduce` (73 states, 217 transitions) | The theme search graph stays safe | `entaxis-ui-appearance` (1); `ThemeSearch` moves with Studio (6) | 6 | open |
| P-portable-35 | `ui-action-checks test --system ui-action-checks/Inventory --full`, **17 scenarios** (edit-spread … inherit-path) | Studio's action inventory from the public projection: spreads, tabs, nested and computed controls, row confirmation, repeated commands, anonymous siblings, unknown actions | `ui-action-checks` (6), uses `entaxis-ui-edits` (6) | 6 | open |
| P-portable-36 | `ui-composition-checks test --system ui-composition-checks/Library --full`, **6 scenarios** (page, nested-frame, included-sources, reused-editors, guarded-text, invalid) | Composition of reads, named actions, deferred editors and refusals | `ui-composition-checks` (4), uses `entaxis-ui-author` (4) | 4 | open |
| P-portable-37 | discovery `test --full` again, **15 scenarios** | Repeat of P-portable-15 | `entaxis-ui-discovery` (6) | 6 | open |
| P-portable-38 | `ES fmt --check studio/analysis/entaxis-ui-review.spec fixtures/http/entaxis-ui-replies.spec` | Review and reply sources stay canonical | `entaxis-ui-review` (6), `entaxis-ui-replies` (5) | 6 | open |
| P-portable-39 | review, static and jobs `test --full`: `entaxis-ui-jobs/LocalJob`, **7 scenarios** (request, duplicate, retry, incomplete, measured, walk-samples, missing-walk-reading) | Local jobs take facts only from the workspace host; a worker never receives a URL, credential, path or shell command from a client | `entaxis-ui-jobs` (6) | 6 | open |
| P-portable-40 | same run: `entaxis-ui-static/Review`, **11 scenarios** (verdict, truncated, affected-gap, missing-impact, shifted-cost, run, derive, supported, responsive, local-controls, partial) | A static review uses only a fresh browser capture and never modifies the site | `entaxis-ui-static` (6) | 6 | open |
| P-portable-41 | same run: examples of `job_decision` 13, `job_measure` 2, **15 scenarios** | Decide before claiming a job; inspection never starts a worker; a measured zero is kept | `entaxis-ui-jobs` (6) | 6 | open |
| P-portable-42 | same run: examples of `review_examples` 1, `review_site` 3, **4 scenarios** | A double-bound operation needs evidence for both; readback follows a browser action | `entaxis-ui-review` (6) | 6 | open |
| P-portable-43 | same run: examples of `classify` 7, `gesture` 15, `improves_layout` 4, `pending_interactions` 2, `review_satisfied` 6, **34 scenarios** | Keyboard evidence never explains clipping; gestures need local unambiguous targets; spacing proposals must improve real pages without shifting cost; missing witnesses block a proposal | `entaxis-ui-static` (6) | 6 | open |
| P-portable-44 | `entaxis-ui-replies test --system entaxis-ui-replies/Save --full --derived`, **9 scenarios** (refreshed, conflict, 6 derived, safety property) | A submit alone never confirms an edit; a failed or outdated read keeps it pending | `entaxis-ui-replies` (5) | 5 | open |
| P-portable-45 | `mutants entaxis-ui-replies/Save --derived` (8 killed, 0 survived) | The reply suite detects every mutant | `entaxis-ui-replies` (5) | 5 | open |
| P-portable-46 | `ES --no-stdlib -w 3-web/entaxis-ui-command.spec test --full --derived`: `entaxis-ui-command/Commands`, **21 scenarios** (7 declared, 14 derived plan and publish cases) | The command planner: commands, helpers, model, Studio, manifest, refusals, publication; refuses unknown commands, bad options, bad manifests, invalid, occupied, missing or modified receipts and output | `entaxis-ui-command` (8) | 8 | open |
| P-portable-47 | `realize entaxis-ui-command/Commands --entry cli --mode machine-sys --conform`, then `grep` `"ok": true` and `"exit": 0` in `conform.json` | The native command conforms to the interpreted one (5 of 5 boundary records equal, exit 0) | `entaxis-ui-command` (8) | 8 | open |
| P-portable-48 | `entaxis-ui-offline test --system entaxis-ui-offline/Runtime --full`, **3 scenarios** (public-sources, private-sources, invalid-runtime) | The offline packer keeps consumer sources out, attaches the private project only locally and refuses a bad interpreter | `entaxis-ui-offline` (6) | 6 | open |
| P-portable-49 | `ES fmt --check` of 16 files: `entaxis-ui`, page, engine, tools, HTTP, HTTP fixtures, `2-headless`, SwiftUI, portable, delivery, appearance fixtures | Core sources stay canonical | `entaxis-ui` (1), `entaxis-ui-engine` (1), `entaxis-ui-tools` (6), `entaxis-ui-http` (5), `entaxis-ui-swiftui` (5), `entaxis-ui-headless` (2), fixtures | 6 | open |
| P-portable-50 | `find targets/web … -exec ES fmt --check` (5 files, binding part excluded) | Web target sources stay canonical | `entaxis-ui-web` (3), `entaxis-ui-kit-web` (3), `entaxis-ui-styles` (3), `entaxis-ui-http-web` (5), `entaxis-ui-surface-web` (5) | 5 | open |

### `build` (with `source`, `format-test` and `render`)

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-build-01 | `source`: `git show` of the chapter and library example at tutorial 8228cd1 | The chapter build reads only the pinned tutorial sources | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |
| P-build-02 | `format-test` (D01): prepend two lines, inspect, `ES fmt`, inspect again; `cmp` digests, line shift of 2, `cmp` with the source | Reformatting keeps the chapter definition's digest and moves the source map with the text | `entaxis-ui` (1), `entaxis-ui-tools` (6) | 6 | open |
| P-build-03 | `render` (twice): `query fixture_ready() --exit-status` | The model checks before any artifact is written | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |
| P-build-04 | `render` (twice): `query eui_inspect()` to `source-map.json` | Stable node IDs and binding spans of the source | `entaxis-ui-tools` (6) | 6 | open |
| P-build-05 | `render` (twice): `query fixture_manifest(it) --raw --exit-status` to `manifest.json` | A reproducible manifest binds source, features, theme and compiler inputs | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |
| P-build-06 | `render` (twice): `query fixture_swift(it)[file] --exit-status` for `Package.swift`, `TutorialView.swift`, `EntaxisTutorialApp.swift`, `TutorialTests.swift` | The SwiftUI tutorial package is generated from the chapter | `entaxis-ui-delivery` (2), `entaxis-ui-swiftui` (5), uses `entaxis-ui-tools` (6) | 6 | open |
| P-build-07 | `render` (twice): queries to `chapter.json`, `chapter.html` (`PortableChapter`), `observation.json` (`fixture_read`), `chapter.css` | The chapter definition, its web card, its headless observation and its style | `portable-fixtures` (1), `entaxis-ui-web` (3), `entaxis-ui-headless` (2) | 3 | open |
| P-build-08 | `render` (twice): `sha256sum --check SHA256SUMS` built from the manifest's assets (8 files) | Every emitted asset matches the digest in the manifest | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |
| P-build-09 | `diff -ru build/first build/second` | Two builds produce identical bytes | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |

### `http-browser`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-http-browser-01 | `HTTP query bapp_model("…/Desk") --exit-status` to `app.json` | The app model of the direct HTTP page derives from the declaration | `entaxis-ui-http-fixtures` (5), `entaxis-ui-http` (5) | 5 | proven: `DeskPage/render` in `served/fixtures/shelf-desk.spec` writes `app.json` from the app given as a value |
| P-http-browser-02 | `HTTP query http_app_script("…/Desk", "connect") --exit-status` to `app.js` | The browser client is generated from the same declaration | `entaxis-ui-http-web` (5), `entaxis-ui-http-fixtures` (5) | 5 | proven: `DeskPage/render` writes `app.js` from the same value, and `served.spec.mjs` runs it |
| P-http-browser-03 | `HTTP query http_fixture_browser() --exit-status` to `verify.cjs` | The browser verifier is generated, not hand-written | `entaxis-ui-http-fixtures` (5) | 5 | open |
| P-http-browser-04 | `node build/http/verify.cjs`: 25 cases (accepted, lost, refused, anonymous, expired, invalid-reply, query-denied, forged-header, traversal, busy-refresh, read-after-write, switched, switched-refresh, switched-focus, history, same-user, viewer-offline, viewer-unknown, viewer-expired, logout, race-post, race-get, race-return, forged-precondition, missing-readback) | The direct HTTP client with intercepted requests: sessions, refusals, forged headers and preconditions, traversal, user switches, history, logout and races | `entaxis-ui-http-web` (5), `entaxis-ui-http-fixtures` (5) | 5 | open: `served.spec.mjs` holds accepted, lost, refused, traversal and read-after-write; the cases of a session wait for the owner's answer on the credential of an app |

### `books`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-books-01 | `ES fmt --check` of controls, compose, screen-web, screen-tools, Books app, Books checks, `ui-preview`, `ui-screen` (10 files) | Books and screen sources stay canonical | `entaxis-ui-compose` (1), `entaxis-ui-screen-web` (5), `entaxis-ui-screen-tools` (6), `ui-books` (2), `ui-book-checks` (2), `ui-preview` (5), `ui-screen` (5) | 6 | open |
| P-books-02 | `LIBRARY test --system ui-books/Library --full`, **3 scenarios** (change, discard, safety property) | A new status changes only the draft; only Save changes the catalog | `ui-books` (2), uses `entaxis-ui-author` (4) | 4 | open |
| P-books-03 | `LIBRARY check-model ui-books/Library --no-reduce --graph` (20 states, 92 transitions) | Every reachable Books state is safe and the graph is written for review | `ui-books` (2), uses `entaxis-ui-author` (4) | 4 | open |
| P-books-04 | `LIBRARY derive-suite ui-books/Library --depth 12` (14 witnesses over 20 states, 0 targets unreached) | Every Books state and command has a witness | `ui-books` (2), uses `entaxis-ui-author` (4) | 4 | open |
| P-books-05 | `LIBRARY explore ui-books/Library --random 16 --depth 12` | 16 random walks run on the Books model | `ui-books` (2), uses `entaxis-ui-author` (4) | 4 | open |
| P-books-06 | `ER BOOKS simulate --system ui-preview/Preview --scenario publish --field files --as tree` | The Books web page is published from the JSX and the model | `ui-preview` (5) | 5 | open |
| P-books-07 | `ES BOOKS query books_review(it) --in graph.json --lines --exit-status` | The Headless plan, components and tunables cover the whole graph | `ui-book-checks` (2), uses `entaxis-ui-screen-tools` (6) | 6 | open |
| P-books-08 | `node runner/review.mjs --screen build/books`: widths 320, 375, 768, 1280, each 472 attempts, 88 paths, 20 states, 72 keyboard steps | Every reachable Books gesture gives the same outcome on Web and Headless at four widths | `entaxis-ui-screen-web` (5), `entaxis-ui-screen-headless` (2), `ui-preview` (5) | 5 | open |
| P-books-09 | `ui-screen test --system ui-screen/Screen --full`, **6 scenarios** (same-outcomes, browser-evidence, keyboard, exploration, component-search, reject-incomplete) | Model graph and actual captures are both required; no sample receipt replaces them | `ui-screen` (5), uses `entaxis-ui-screen-tools` (6) | 6 | open |

Note on the Books exploration rows P-books-05 and P-books-09 (its `exploration` scenario reads that run's `ok`): when the run moves from `entaxis-systems explore` to `spec explore`, the outcome at the depth bound changes. entaxis-systems answers `ok: true` and exits 0 when `--depth` leaves a node unexpanded; `spec explore` answers `unknown (depth <d>)` with `ok: null` and exits 3 (spec `docs/temporal.md` at d06abb3, §4.2 and §7). Only a complete graph gives `holds` and `ok: true`; the Books run is not truncated at depth 12 today (P-books-09 requires that). The change needs its own decision under the no-feature-loss rule before these rows move.

### `layout:analytic`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-layout-analytic-01 | `ES fmt --check` of layout, placement, `fixtures/layout`, `targets/layout` | Layout sources stay canonical | `entaxis-ui-layout` (3), `entaxis-ui-placement` (3), layout fixtures (3), `entaxis-layout-gallery` (3), `entaxis-layout-web` (3), `entaxis-layout-browser` (5) | 5 | open |
| P-layout-analytic-02 | `LAYOUT_STATIC check` | Gallery, placement cases and edges check without a browser | `entaxis-layout-gallery` (3), `entaxis-placement-cases` (3), `entaxis-layout-edges` (3) | 3 | open |
| P-layout-analytic-03 | `LAYOUT_STATIC test --full`: examples of `eui_layout_codes` 14, `eui_layout_evidence` 1, `eui_sizes` 6, **21 scenarios** | Stable layout diagnostic codes, independent geometry, constraint families | `entaxis-layout-cases` (3) | 3 | proven: the 21 tests of the same names in `writers/layout/tests/layout_cases.rs` |
| P-layout-analytic-04 | same run: examples of `layout_edges_at_scale` 3, `layout_repeated_caps` 3, `layout_single_offset` 4, **10 scenarios** | Shared edges stay coincident; caps freeze in rounds; a single item adds no gaps | `entaxis-layout-edges` (3) | 3 | proven: the 10 tests of the same names in `writers/layout/tests/layout_edges.rs` |
| P-layout-analytic-05 | same run: examples of `eui_frame_style` 1, `eui_layout_cell_sample` 2, **3 scenarios** | Stage scale and browser-independent cell assertions | `entaxis-layout-web` (3) | 3 | proven: the 3 tests of the same names in `writers/layout/tests/web_cells.rs`; the escaped text is `a_literal_with_markup_characters_stays_literal` in `writers/ui-web/tests/document.rs`. The markup around the cells is the gallery's, P-layout-build-01 to 03 |
| P-layout-analytic-06 | same run: examples of `placement_bad_case` 5, `placement_chapter_case` 3, `placement_list_case` 2, **10 scenarios** | Placement refuses invalid sizes, uses named ancestors and keeps keys distinct | `entaxis-placement-cases` (3) | 3 | proven: the 10 tests of the same names in `writers/layout/tests/placement_cases.rs` |
| P-layout-analytic-07 | same run: examples of `eui_variant`, **9 scenarios** | Variants are chosen from complete ordered predicates | `entaxis-ui-layout` (3) | 3 | proven: the 9 tests of the same names in `writers/layout/tests/layout_examples.rs` |
| P-layout-analytic-08 | same run: `entaxis-ui` examples again, **18 scenarios** | Repeat of P-portable-21 in this world | `entaxis-ui` (1) | 1 | proven: as P-portable-21 |

### `layout:build` (with `layout:render`)

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-layout-build-01 | `render` (twice): `query layout_gallery()` and `layout_gallery_style()`, `grep "<!doctype html>"`, `test -s layout.css` | The static gallery is a complete document with a stylesheet | `entaxis-layout-gallery` (3) | 3 | open |
| P-layout-build-02 | `render` (twice): `! grep -qi "<script"` | The gallery has no script | `entaxis-layout-gallery` (3) | 3 | open |
| P-layout-build-03 | `diff -ru build/layout/site build/layout/replay` | Two gallery builds are identical | `entaxis-layout-gallery` (3) | 3 | open |

### `layout:check`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-layout-check-01 | `LAYOUT_BROWSER check` | The browser driver checks with the catalog's CDP | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-02 | `LAYOUT_BROWSER test --under targets/layout/vendors --full`: `entaxis-layout-browser/Browser`, **4 scenarios** (recorded-open, no-browser, other-release, geometry) | A dry run exercises the protocol and refuses a missing or different browser | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-03 | same run: examples of `layout_probe`, **6 scenarios** | Injected browser observations hit the rejection paths | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-04 | `measure` 375×1320 light: `run --execute … --scenario geometry`, `query layout_record`, `grep ui-evidence/1`, gallery digests in the record, screenshot | Measured browser edges and Stack paint order, bound to the gallery bytes | `entaxis-layout-browser` (5), `entaxis-layout-gallery` (3) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-05 | same at 375×1320 dark | Same, narrow and dark | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-06 | same at 1280×1000 light | Same, wide and light | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |
| P-layout-check-07 | same at 1280×1000 dark, then `cat` of the four records to `evidence.jsonl` | Same, wide and dark | `entaxis-layout-browser` (5) | 5 | open: `entaxis-ui-page-places-no-layout` |

### `tutorial:build`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-tutorial-build-01 | per edition: `grep` of v0.3.0 in the legacy `release.json` and `--version` names commit f02aa549 | The tutorial builds with its own pinned 0.3.0 release | toolchain (legacy) | 3 | open |
| P-tutorial-build-02 | baseline: `git archive` of 8228cd1, `task build`, `diff -qr build/site.prev site` | The original edition reproduces its committed site | tutorial repository | 3 | open |
| P-tutorial-build-03 | portable: `git apply component.patch`, copy `entaxis-ui.spec` and `entaxis-ui-web.spec`, `task tutorial-labels walk-script`, `task build`, `grep data-eui="chapter"` | The portable chapter card replaces the original card in the tutorial's own build | `entaxis-ui` (1), `entaxis-ui-web` (3) | 3 | open |

### `tutorial:compare`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-tutorial-compare-01 | baseline `task check` of the tutorial, **1,817 scenarios** | The tutorial's own suite passes on the original edition | tutorial repository | 3 | open |
| P-tutorial-compare-02 | portable `task check` of the tutorial, **1,829 scenarios** | The tutorial's own suite passes with the portable card | `entaxis-ui` (1), `entaxis-ui-web` (3), tutorial repository | 3 | open |
| P-tutorial-compare-03 | per edition: file list and `sha256sum`, rebuild, `sha256sum -c`, `diff -qr build/site.prev site` | Each edition rebuilds byte for byte | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-04 | `diff -u baseline.files portable.files` | Both editions publish the same files | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-05 | `diff -u baseline.links portable.links` | Same links and script tags on every page | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-06 | `cmp baseline.scripts portable.scripts` (node extracts inline scripts) | Same inline scripts | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-07 | `diff -qr` of both sites, except `index.html`, `style.css`, `how-this-site-is-made.html` | All other pages are identical | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-08 | `sed` restores the original card markup in the portable `index.html`, `cmp` with the baseline | The portable card differs from the original only in the card markup | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-compare-09 | printed: site bytes (9,619,508 and 9,622,160), first build (1,451 ms and 962 ms), `style.css` (47,823 and 48,871 bytes), digests of both file maps | Size and build-time ergonomics of the portable edition; the digests feed P-reviewed-04 | `entaxis-ui-web` (3) | 3 | open |

### `tutorial:browser`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-tutorial-browser-01 | `ES fmt --check vendors/tutorial-browser.spec` | The tutorial driver stays canonical | `tutorial-browser` (5) | 5 | open |
| P-tutorial-browser-02 | `DRIVER check` | The CDP driver checks with the catalog | `tutorial-browser` (5) | 5 | open |
| P-tutorial-browser-03 | `DRIVER test --system tutorial-browser/Browser --full`, **4 scenarios** (recorded-open, no-browser, other-release, card) | The driver refuses a missing or different browser and replays a recorded card run | `tutorial-browser` (5) | 5 | open |
| P-tutorial-browser-04 | 32 live runs `run --execute --scenario card -p sample=0…31`, evidence copied, `sha256sum` of the 375 and 1280 light and dark screenshots | The live card matrix in Chromium, 32 samples, with screenshots in both color modes at two widths | `tutorial-browser` (5), `entaxis-ui-web` (3) | 5 | proven: the eight tests of a chapter's card in `writers/ui-web/tests/browser/links.spec.mjs`, on the synthetic page `writers/fixtures/jsx/links`: four titles, 320, 375, 768 and 1280 px, both modes, both directions, the text at its size and at twice its size, the order of the keyboard, the ring and Enter, each with a screenshot |

### `tutorial:ux`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-tutorial-ux-01 | `node ux/tool/round.mjs site ../ux-round --gates`: 15 pages, 150 runs, 0 gate failures, 0 serious axe findings, 0 horizontal scroll, 0 small targets at 390, 0 unseen focus | The tutorial's accessibility and layout gates pass on the portable edition | `entaxis-ui-web` (3) | 3 | open |
| P-tutorial-ux-02 | `node ux/tool/screen-user.mjs site ux/scenarios`: 6 tasks, 48 of 48 runs completed (two widths, both modes, pointer and keyboard), 0 hidden focus | A screen-only user completes every tutorial task with pointer and keyboard | `entaxis-ui-web` (3) | 3 | open |

### `check:build`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-check-build-01 | `install` the native host, `go build -trimpath -ldflags "-X=main.hostDigest=…"` | The launcher links the native planner's SHA-256 | `entaxis-ui-command` (8) | 8 | open |
| P-check-build-02 | `build/entaxis-ui --help \| cmp - CLI.txt` with no release | The printed help equals `CLI.txt` and needs no engine | `entaxis-ui-command` (8) | 8 | open |
| P-check-build-03 | pair with a replaced host: `! entaxis-ui info website/hello`, `grep "entaxis-ui-host checksum mismatch"` | A modified native host is refused before it runs | `entaxis-ui-command` (8) | 8 | open |
| P-check-build-04 | `go test -count=1 -v .`: `TestRunnerSources` | Runner discovery reads only the model's own files and keeps the form's three scenarios and the selected one | `entaxis-ui-command` (8), `entaxis-ui-discovery` (6) | 8 | open |
| P-check-build-05 | same: `TestRunnerSourceBoundaries` | Overlapping roots are accepted; siblings, other roots and `..` escapes are refused | `entaxis-ui-command` (8) | 8 | open |

### `commands`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-commands-01 | `ES fmt --check ui-exercise.spec ui-exercise ui-results.spec ui-gallery.spec` (5 files) | Exercise, result and gallery sources stay canonical | `ui-exercise` (8), `ui-results` (8), `ui-gallery` (8) | 8 | open |
| P-commands-02 | `EXERCISE check` (26 packages, 1,292 declarations) in an empty environment | The exercise world checks against the installed release only | `ui-exercise` (8) | 8 | open |
| P-commands-03 | `EXERCISE observe ui-exercise/Installed`, `plan --to ui-exercise/Captured --checked` (12 steps) | The installed CLI is observed and a checked plan covers every step | `ui-exercise` (8) | 8 | open |
| P-commands-04 | `run`, step `first`: help, no-overwrite (exit 1), source, jsx, same-page, example, absent (exit 1) | `init` writes one starter and refuses to overwrite; build and render agree; the starter source is plain JSX without host calls | `ui-exercise` (8), `entaxis-ui-starter` (4), `entaxis-ui-command` (8) | 8 | open |
| P-commands-05 | step `restrict`: two-files, test-import, render-import, review-import (exit 1) | A starter publishes two files and cannot import beyond its declared closure | `ui-exercise` (8), `entaxis-ui-command` (8) | 8 | open |
| P-commands-06 | step `reject`: reject-theme (exit 1), retain-page | An unreadable theme is refused and the published page stays | `ui-exercise` (8), `app-theme` (4) | 8 | open |
| P-commands-07 | step `repair`: repaired-model | A repaired theme rebuilds | `ui-exercise` (8), `app-theme` (4) | 8 | open |
| P-commands-08 | step `protect`: same-starter, refuse-edit (exit 1), retain-edit | A manual edit of generated output is refused and kept | `ui-exercise` (8), `entaxis-ui-publication` (4) | 8 | open |
| P-commands-09 | step `stylesheet`: unmodified-tree, linked-page, literal-css, reject-link (exit 1) | A project stylesheet is linked by build and render; a linked asset is refused | `ui-exercise` (8), `entaxis-ui-command` (8) | 8 | open |
| P-commands-10 | step `publisher`: fixture | The parameterized publisher fixture is read once | `ui-exercise` (8), `publication` (8) | 8 | open |
| P-commands-11 | step `publish`: invalid-settings, strict-json, occupied-receipt, recursive-output, escape, absolute, dot-prefix, double-slash, parent, dot, null, blank, boolean (exit 1); unchanged-receipt, no-installation, untouched, extension-isolation | Six unsafe paths, three invalid page values, a reserved receipt and recursive output are refused; the original output stays usable | `ui-exercise` (8), `entaxis-ui-command` (8), `entaxis-ui-publication` (4) | 8 | open |
| P-commands-12 | step `separate`: private-output, aliased-output, private-input (exit 1); alias-is-a-link, no-new-directory, nothing-copied | Publication refuses private output, a directory alias and a copied review; nothing is written | `ui-exercise` (8), `entaxis-ui-command` (8) | 8 | open |
| P-commands-13 | step `link`: reject-asset-link (exit 1), preserve-page | A symbolic link in assets is refused and the page is kept | `ui-exercise` (8), `entaxis-ui-command` (8) | 8 | open |
| P-commands-14 | step `sources`, check `format`: `ES fmt --check` of author, JSX, fitting, kit, website, form, `3-web`, document, code-web, runner, studio, surface, forms, navigation, fields and authoring fixtures | Every public entry point and part stays canonical | `ui-exercise` (8), `entaxis-ui-command` (8), Studio packages (6) | 8 | open |
| P-commands-15 | `sources`, `check-author` | Authoring tests check | `entaxis-ui-author-tests` (4) | 4 | open |
| P-commands-16 | `sources`, `test-author` (`test --full`, count not in the log) | JSX authoring projection | `entaxis-ui-author-tests` (4), `entaxis-ui-author` (4) | 4 | open |
| P-commands-17 | `sources`, `check-chapter` | The JSX chapter checks against web and headless | `author-chapter` (4), uses `entaxis-ui-chapter-jsx` (4) | 4 | open |
| P-commands-18 | `sources`, `test-chapter` (count not in the log) | The JSX chapter equals the typed chapter on web and headless | `author-chapter` (4) | 4 | open |
| P-commands-19 | `sources`, `kit` (`test --under fixtures --full`, count not in the log) | Kit components on the web target | `entaxis-ui-kit-tests` (3), uses `entaxis-ui-author` (4) | 4 | open |
| P-commands-20 | `sources`, `fit` (`test --system entaxis-ui-fitting/Fit`, count not in the log) | The grid fitting model behind `optimize` and `hill-climb` | `entaxis-ui-fitting` (3) | 3 | open |
| P-commands-21 | `sources`, `check-site` | The website checks with three catalog packages | `entaxis-ui-site` (3), uses `entaxis-ui-climb` (5) | 5 | open |
| P-commands-22 | `sources`, `target` (`test --under 2-web --under targets/web`, count not in the log) | Web document, code, styles, kit and surface targets | `entaxis-ui-document` (3), `entaxis-ui-code-web` (3), `entaxis-ui-screen-web` (5), `entaxis-ui-surface-web` (5), `entaxis-ui-http-web` (5) | 5 | open |
| P-commands-23 | `sources`, `site` (`test --under website`, count not in the log) | Website pages, samples, gallery and climb | `entaxis-ui-site` (3), `entaxis-ui-landing` (4), `entaxis-ui-gallery` (4), `entaxis-ui-climb` (5) | 5 | open |
| P-commands-24 | `sources`, `profile` (`entaxis-ui-form test --full`, count not in the log) | The signed profile form model | `entaxis-ui-form` (5) | 5 | open |
| P-commands-25 | `sources`, `discovery` (third discovery run, count not in the log) | Same as P-portable-15, from the installed release | `entaxis-ui-discovery` (6) | 6 | open |
| P-commands-26 | `sources`, `publication`: `build/entaxis-ui test website` | The CLI's `test` runs the website's publication scenario | `entaxis-ui-command` (8), `entaxis-ui-site` (5) | 8 | open |
| P-commands-27 | `sources`, `fields` (count not in the log) | Form field fixtures | `form-fixtures` (4) | 4 | open |
| P-commands-28 | `sources`, `navigation` (count not in the log) | Navigation surface fixtures | `navigation-fixtures` (1), `entaxis-ui-surface` (1) | 1 | open |
| P-commands-29 | `sources`, `drawer`: `check-model navigation-fixtures/Drawer --no-reduce` | The navigation drawer is safe in every state | `navigation-fixtures` (1) | 1 | open |
| P-commands-30 | `sources`, `journeys` (`test --under studio`, count not in the log) | Studio edits, layout search and journeys | `entaxis-ui-edits` (6), `entaxis-ui-layout-search` (6), `entaxis-ui-journeys` (6) | 6 | open |
| P-commands-31 | `sources`, `observations` (count not in the log) | Studio observations | `entaxis-ui-observations` (6) | 6 | open |
| P-commands-32 | `sources`, `history` (count not in the log) | KPI history | `entaxis-ui-history` (6) | 6 | open |
| P-commands-33 | `sources`, `evolve` (`test --system entaxis-ui-evolve/Search`, count not in the log) | The Evolve UI search | `entaxis-ui-evolve` (6) | 6 | open |
| P-commands-34 | `sources`, `studio` (`entaxis-ui-runner` `test --under studio`, count not in the log) | Studio's runner and web packages | `entaxis-ui-runner` (6), uses `entaxis-ui-surface-web` (5) | 6 | open |
| P-commands-35 | step `examples`: `entaxis-ui render` of the README's first JSX example | The README's JSX example compiles in a fresh directory | `entaxis-ui-command` (8), `entaxis-ui-kit` (1) | 8 | open |
| P-commands-36 | `examples`: `ui-gallery test --except <catalog> --full` (count not in the log) | Gallery gate model | `ui-gallery` (8) | 8 | open |
| P-commands-37 | `examples`: `ui-gallery gate run ui-gallery/Examples` to `gallery.log` | Every published example renders as a standalone project with its own home | `ui-gallery` (8), `entaxis-ui-gallery` (4) | 8 | open |
| P-commands-38 | `examples`: `check-model entaxis-ui-form/ProfileForm` to `form-model.json` | The profile form is safe in all 7 states | `entaxis-ui-form` (5) | 5 | open |
| P-commands-39 | `examples`: `entaxis-ui simulate examples/form --scenario save`, `refuse`, `retry` | The CLI prints the trace of each form scenario | `entaxis-ui-command` (8), `entaxis-ui-form` (5) | 8 | open |
| P-commands-40 | `examples`: `entaxis-ui derive examples/form` | The CLI derives scenarios from the model | `entaxis-ui-command` (8), `entaxis-ui-form` (5) | 8 | open |
| P-commands-41 | `examples`: `entaxis-ui random-walk examples/form --walks 100 --depth 5` | The CLI runs random walks | `entaxis-ui-command` (8), `entaxis-ui-form` (5) | 8 | open |
| P-commands-42 | `examples`: `entaxis-ui optimize` and `hill-climb --param min_card=320`, `360`, `385`; then `all-reports` | The CLI searches the grid and prints the climb, at three widths | `entaxis-ui-command` (8), `entaxis-ui-fitting` (3) | 8 | open |
| P-commands-43 | `ui-results test --except 0-spec --full`: `ui-results/Commands`, **7 scenarios** (starter, repair, stylesheet, readme, examples, exploration, layouts) | Actual CLI output: title, tree, escaped text, theme, stylesheet link, README tabs without script, three form outcomes, distinct witnesses, 100 walks over 7 states, grid optimum equals the climb | `ui-results` (8), uses `entaxis-ui-fitting` (3) | 8 | open |
| P-commands-44 | same run: examples of `improving`, **5 scenarios** | Every climb improvement scores better at the proposed layout | `ui-results` (8) | 8 | open |

### `studio`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-studio-01 | `ES fmt --check ui-studio.spec` | The Studio plan stays canonical | `ui-studio` (6) | 6 | open |
| P-studio-02 | `STUDIO check` in an empty environment | The Studio plan checks against the installed release only | `ui-studio` (6) | 6 | open |
| P-studio-03 | `STUDIO observe ui-studio/Workspace`, `plan --to ui-studio/Protected --checked` (14 steps) | A checked plan covers every Studio step | `ui-studio` (6) | 6 | open |
| P-studio-04 | `run`, step `publish`: owner-only (mode 700) | Private reviews are created owner-only | `ui-studio` (6), `entaxis-ui-command` (8) | 8 | open |
| P-studio-05 | step `index`: deferred | The first document is read back from disk | `ui-studio` (6) | 6 | open |
| P-studio-06 | step `archive`: model-only; missing-scenario, extra-parameters, protect-private, invalid-build, protect-public (exit 1); ordinary | `test --ui --out` archives only the requested model; public and private publications cannot replace each other | `ui-studio` (6), `entaxis-ui-offline` (6), `entaxis-ui-command` (8) | 8 | open |
| P-studio-07 | step `separate`: no-leak | No private file appears in the public output | `ui-studio` (6) | 6 | open |
| P-studio-08 | step `starter`: starter-path | A private review of the starter rebuilds unchanged; build uses the default output | `ui-studio` (6), `entaxis-ui-starter` (4), `entaxis-ui-command` (8) | 8 | open |
| P-studio-09 | step `playground`: public-sources; damaged-module (exit 5) | The packaged playground carries the public sources; a corrupt interpreter is refused before any byte | `ui-studio` (6), `entaxis-ui-offline` (6) | 6 | open |
| P-studio-10 | step `read_starter`: starter, source-archive | The archived starter sources equal the SDK and catalog inputs | `ui-studio` (6), `entaxis-ui-offline` (6) | 6 | open |
| P-studio-11 | step `standalone`: separate-reviews | A model without a UI manifest gets its suite by discovery | `ui-studio` (6), `entaxis-ui-discovery` (6) | 6 | open |
| P-studio-12 | step `read_counter`: standalone | A failing scenario still has a reviewable page | `ui-studio` (6), `counter` (6) | 6 | open |
| P-studio-13 | step `website`: `node examples/form/verify.mjs` | The signed form over real HTTP: a page without a host stays disabled; a cached page re-reads the session | `entaxis-ui-form-site` (5), `entaxis-ui-form` (5) | 5 | open |
| P-studio-14 | step `website`: `ER simulate --system entaxis-ui-try/Studio --scenario publish` to `build/try` | The hosted Studio page builds from the published sources | `entaxis-ui-try` (6) | 6 | open |
| P-studio-15 | step `website`: `node website/review.mjs build/site build/site-proof` | The website in Chromium: offline grid search, Pause, Step and timers | `entaxis-ui-site` (3), uses `entaxis-ui-climb` (5) | 5 | open |
| P-studio-16 | step `interact`: `node runner/interaction-test.mjs` | Derived routes through a real menu; a second form from one owner declaration | `entaxis-ui-runner` (6), runner review models (5) | 6 | open |
| P-studio-17 | step `interact`: `node runner/observation-test.mjs` | Labels project scalars on visible and accessible surfaces; correction keeps component keys | `entaxis-ui-observations` (6) | 6 | open |
| P-studio-18 | step `interact`: `node targets/web/navigation-test.mjs` | The surface adapter with history, a confirmation dialog and focus restore | `entaxis-ui-surface` (1), `entaxis-ui-surface-web` (5) | 5 | open |
| P-studio-19 | step `interact`: `node runner/proposal-test.mjs` | A layout proposal is offered only on real frames and full-page rasters | `entaxis-ui-evolve` (6), `entaxis-ui-spacing` (6) | 6 | open |
| P-studio-20 | step `interact`: `node runner/replay-test.mjs` | The browser interpreter gives the same graph and shortest witnesses as native Core | `entaxis-ui-runner` (6), `entaxis-ui-offline` (6) | 6 | open |
| P-studio-21 | step `interact`: `node runner/inline-test.mjs`; check local-review | A standalone review against a disposable app with distinct oracles stays inside the workspace | `entaxis-ui-inline` (5), `entaxis-ui-runner` (6) | 6 | open |
| P-studio-22 | step `review`: `node runner/review.mjs` (form, failure, page, starter, inline) | Studio in Chromium: run, failure, reload, search, verified source, evolution, jobs, stateful walks, measurements, optimization fixture, screenshots | `entaxis-ui-runner` (6), Studio packages (6), `ui-optimization` (6) | 6 | open |
| P-studio-23 | step `change`: refuse-overwrite (exit 1) | A rebuild refuses to overwrite an edited review | `ui-studio` (6), `entaxis-ui-command` (8) | 8 | open |
| P-studio-24 | step `protect`: preserved | The edit survives the refused rebuild | `ui-studio` (6) | 6 | open |

### `check:studio`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-check-studio-01 | `node runner/review.mjs --install build/runner-proof …` | Standalone install with empty `PATH`: `init`, `build`, `test`, `render` equals the published page, `dev --ui` heading on start, after an edit, during a syntax error and after repair | `ui-install` (8), `entaxis-ui-command` (8) | 8 | open |
| P-check-studio-02 | `ui-install test --full`: `entaxis-ui-command/Commands` again, **7 scenarios** | Repeat of the declared scenarios of P-portable-46 | `entaxis-ui-command` (8) | 8 | open |
| P-check-studio-03 | same run: `ui-install/Install`, **4 scenarios** (one-package, standalone-files, reject-leaks, reject-stale-preview) | Only a recorded run satisfies the installation: one package, the listed files, no leaks, no stale preview | `ui-install` (8) | 8 | open |

### `library:*`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-library-01 | `models`: `LIBES check` | The interactive profile and the lending host check with the catalog | `entaxis-ui-interactive` (5), `entaxis-ui-library` (5) | 5 | open |
| P-library-02 | `models`: `LIBES test --full`: `entaxis-ui-interactive/BorrowSession`, **4 scenarios** (double-activation, reconcile, replace-while-pending, single-flight property) | A request belongs to one view generation and book; a lost transport keeps its key for a receipt check | `entaxis-ui-interactive` (5) | 5 | proven: `after a lost answer no press sends before a read, and the same request takes no second step` in `writers/ui-web/tests/browser/console.spec.mjs` (one request at a time, the kept key, one entry), `after a lost answer of the real todo service a press sends no request before a read arrives` in `service.spec.mjs`, and `a FormScope steps as .model/live.spec` in `writers/ui-web/runtime/interpreter.test.mjs` (a disposed form takes no answer) |
| P-library-03 | same run: `entaxis-ui-library/LibraryHost`, **5 scenarios** (readers-race, lost-response, deny, one-loan and both-can-borrow properties) | One loan at a time; either reader can borrow; refusals | `entaxis-ui-library` (5) | 5 | open |
| P-library-04 | same run: `information/Sampler`, **1 scenario** | Catalog example; runs because the world loads the catalog | catalog | - | open |
| P-library-05 | same run: examples of `library_check`, **3 scenarios** | A target mismatch returns only the stable diagnostic | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-06 | same run: examples of `library_request`, **3 scenarios** | The caller's request ID is a bounded URL segment | `entaxis-ui-library` (5) | 5 | open |
| P-library-07 | same run: `entaxis-ui` examples again, **18 scenarios** | Repeat of P-portable-21 in this world | `entaxis-ui` (1) | 1 | proven: as P-portable-21 |
| P-library-08 | same run: `logic/smallest_quorum`, **3 scenarios** | Catalog example; runs because the world loads the catalog | catalog | - | open |
| P-library-09 | `models`: `ES fmt --check` of the library and interactive sources | Lending sources stay canonical | `entaxis-ui-library` (5), `entaxis-ui-interactive` (5) | 5 | open |
| P-library-10 | `models`: `check-model entaxis-ui-library/LibraryHost` (3 states, 5 transitions, 2 properties) | The host keeps one loan in every state | `entaxis-ui-library` (5) | 5 | open |
| P-library-11 | `models`: `derive-suite …/LibraryHost`, `grep ' 0 target(s) unreached'` (15 witnesses) | Every host state and command has a witness | `entaxis-ui-library` (5) | 5 | open |
| P-library-12 | `models`: `mutants …/LibraryHost`, `grep ' 0 survived'` (20 killed) | The host suite detects every mutant | `entaxis-ui-library` (5) | 5 | open |
| P-library-13 | `models`: `check-model entaxis-ui-interactive/BorrowSession` (14 states, 65 transitions) | The browser session stays single-flight in every state | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-14 | `models`: `derive-suite …/BorrowSession`, `grep ' 0 target(s) unreached'` (13 witnesses over 39 states) | Every session state and command has a witness | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-15 | `models`: `mutants …/BorrowSession`, `grep ' 0 survived'` (21 killed) | The session suite detects every mutant | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-16 | `build`: `query eui_digest(eui_borrow_definition()) --exit-status` to `definition` | The lending definition's digest, compared in P-reviewed-02 | `entaxis-ui-interactive` (5), `entaxis-ui` (1) | 5 | open |
| P-library-17 | `build`: `query library_check("web-interactive/1") == "index.html,library.css,library.js" --exit-status` | The interactive profile emits exactly three files | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-18 | `build`: `query library_artifacts(…).files[f] --exit-status` for the three files | The lending page, its style and its external binding are generated | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-19 | `build`: the same queries again, `cmp` with each file | Generation is deterministic | `entaxis-ui-interactive` (5) | 5 | open |
| P-library-20 | `browser`: `node examples/library/browser.mjs ER 0-spec build/library`: I01, I02, I03 pass, 10 screenshots, unauthenticated borrow refused | Live borrower, two readers, lost acknowledgement and receipt query, authorization; credentials stay at the transport | `entaxis-ui-interactive` (5), `entaxis-ui-library` (5) | 5 | open: I01 and I03 are held as P-library-02, two readers by `two actors: one sees the other's move after the poll, and a refusal is shown by name` in `console.spec.mjs`. The sign-in and the receipt of one reader wait for `entaxis-ui-no-session-of-an-app` |

### `pages:*`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-pages-01 | `build`: `g++ … targets/linux/pages.cpp` with Qt 6 widgets | The native Linux reader builds | Qt reader (no package); serves `tutorial (part)` (4) | 4 | open |
| P-pages-02 | `check`: `OBSERVE check` (4 packages, 323 declarations) | The page check model checks | `entaxis-ui-page-check` (2) | 2 | open |
| P-pages-03 | `check`: `OBSERVE test --full`: examples of `expected_nodes` 1, `verified_pages` 1, **2 scenarios** | Nodes read in document order; each viewport holds every page once in publication order | `entaxis-ui-page-check` (2) | 2 | open |
| P-pages-04 | same run: `entaxis-ui` examples again, **18 scenarios** | Repeat of P-portable-21 in this world | `entaxis-ui` (1) | 1 | proven: as P-portable-21 |
| P-pages-05 | `book`: `git apply tutorial.patch`, `cmp 0-spec/entaxis-ui/page.spec` with the patched copy | The tutorial's page types equal this checkout's | `entaxis-ui` (1), `tutorial (part)` (4) | 4 | open |
| P-pages-06 | `book`: copy controls, index, JSX and author; the tutorial's `task pages` and `task build`; `diff -qr build/site.prev site` | The tutorial at 62f684a builds its committed site with this repository's page vocabulary | `tutorial (part)` (4), `entaxis-ui-author` (4) | 4 | open |
| P-pages-07 | `book`: `sha256sum build/pages.json` equals d206c3bb… | The exported pages keep their reviewed digest | `tutorial (part)` (4) | 4 | open |
| P-pages-08 | `book`: export again, `cmp first.json pages.json` | The page export is deterministic | `tutorial (part)` (4) | 4 | open |
| P-pages-09 | `book` with `SAMPLE=probe`: tile frame changed, builds | A changed tile layout builds | `tutorial (part)` (4) | 4 | open |
| P-pages-10 | `sample` book: `entaxis-pages … --verify`, `OBSERVE query verified_pages(…) --exit-status` (15 pages, 3 graphs, 14 card activations, 28 card and 377 link observations, two widths) | The Qt reader shows every page, card and link of the edition | `entaxis-ui-page-check` (2), `tutorial (part)` (4) | 4 | open |
| P-pages-11 | `sample` probe: same | Same with the changed tiles | `entaxis-ui-page-check` (2), `tutorial (part)` (4) | 4 | open |
| P-pages-12 | `check`: node with Playwright compares Chromium and Qt: book 3 columns and 16 px gap, probe 2 columns and 24 px gap, 15 pages, screenshots | Both renderers place the tiles alike before and after the layout change | `entaxis-ui-page-check` (2), `tutorial (part)` (4) | 4 | open |

### `reviewed`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| P-reviewed-01 | `diff -u records/chapter/*.json build/first/*` (chapter, manifest, observation, source-map) | The chapter definition, manifest, observation and source map equal the reviewed records | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6) | 6 | open |
| P-reviewed-02 | `read_record records/library.json 'it.definition'`, `cmp` with `build/library/definition` | The lending definition equals the reviewed record | `entaxis-ui-interactive` (5) | 5 | open |
| P-reviewed-03 | `read_record build/first/manifest.json 'it.definitions.BorrowControl'`, `cmp` with the same | The chapter manifest and the lending build agree on the borrow control | `entaxis-ui-delivery` (2), uses `entaxis-ui-tools` (6); `entaxis-ui-interactive` (5) | 6 | open |
| P-reviewed-04 | `sha256sum --check` of `baseline.sha256` and `portable.sha256` from `records/tutorial/matrix.json` | Both tutorial editions keep their reviewed file maps | `entaxis-ui-web` (3) | 3 | open |
| P-reviewed-05 | `sha256sum --check` of the lending site files from `records/library.json` | The lending page keeps its reviewed bytes | `entaxis-ui-interactive` (5) | 5 | open |
| P-reviewed-06 | `sha256sum --check` of the comparison sources from the matrix: `component.patch`, `entaxis-ui.spec`, `entaxis-ui-web.spec`, `tutorial-browser.spec`, `Tutorial.yml` | The tutorial comparison runs on its reviewed inputs | `entaxis-ui` (1), `entaxis-ui-web` (3), `tutorial-browser` (5) | 5 | open |
| P-reviewed-07 | `grep` of the gallery's `index.html` and `layout.css` digests in `records/layout.jsonl` | The layout gallery keeps the bytes the browser evidence measured | `entaxis-layout-gallery` (3) | 3 | open |

## User-facing features

### Commands of `CLI.txt`

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| U-cli-01 | `init DIR`: P-commands-04, P-studio-08, P-check-studio-01 | Create one editable `index.spec`; refuse an existing project | `entaxis-ui-command` (8), `entaxis-ui-starter` (4) | 8 | open |
| U-cli-02 | `build`: P-commands-04 to 13, P-studio-04, P-check-studio-01 | Compile HTML, CSS and assets into `--out DIR` (default `build/site`) with receipts, refusals and the original output kept | `entaxis-ui-command` (8), `entaxis-ui-publication` (4) | 8 | open |
| U-cli-03 | `render`: P-commands-04, 35, P-check-studio-01 | Print HTML for `--page` (default `index.html`), equal to the published page | `entaxis-ui-command` (8) | 8 | open |
| U-cli-04 | `tree`: P-commands-09, 43 | Print the checked page tree for `--page` | `entaxis-ui-command` (8) | 8 | open |
| U-cli-05 | `info`: P-check-build-03, P-commands-11 | List the entry point and its packages; refuse a bad manifest | `entaxis-ui-command` (8) | 8 | open |
| U-cli-06 | `test`: P-commands-05, 26, P-check-studio-01 | Test the publication scenario only | `entaxis-ui-command` (8) | 8 | open |
| U-cli-07 | `dev --ui`, `--port N`: P-check-studio-01, P-studio-22 | Open the app and scenario tools with live `.spec` reload on a loopback port | `entaxis-ui-command` (8), `entaxis-ui-runner` (6) | 8 | open |
| U-cli-08 | `test . --ui`, `--no-open`, `--out DIR`: P-studio-06, 08 to 12, 23, P-portable-48 | Open the offline scenario runner; print the path; write a private copy with the model | `entaxis-ui-command` (8), `entaxis-ui-offline` (6) | 8 | open |
| U-cli-09 | `simulate`: P-commands-39, 43 | Run the project's scenario and print its trace | `entaxis-ui-command` (8) | 8 | open |
| U-cli-10 | `derive`: P-commands-40, 43 | Derive scenarios from the declared model | `entaxis-ui-command` (8) | 8 | open |
| U-cli-11 | `random-walk`, `--walks`: P-commands-41, 43 | Explore transitions and run random walks | `entaxis-ui-command` (8) | 8 | open |
| U-cli-12 | `optimize`: P-commands-42 to 44 | Search the grid objective with Entaxis | `entaxis-ui-command` (8), `entaxis-ui-fitting` (3) | 8 | open |
| U-cli-13 | `hill-climb`: P-commands-42 to 44 | Print the grid search trace and the chosen layout | `entaxis-ui-command` (8), `entaxis-ui-fitting` (3) | 8 | open |
| U-cli-14 | shared options and help: P-check-build-02, P-portable-46 | `PROJECT` defaults to the current directory; `--system`, `--scenario`, `--param key=value`; `ENTAXIS_HOME` selects the release; `--help` prints `CLI.txt` | `entaxis-ui-command` (8) | 8 | open |

Note on the `random-walk` row U-cli-11 (P-commands-41 and 43): when `random-walk` moves from `entaxis-systems explore <system> --depth <d> --random <walks>` to `spec explore --depth <d> --random <n>`, its outcome at the depth bound changes from `ok: true` and exit 0 to `unknown (depth <d>)`, `ok: null` and exit 3, so `random-walk` exits 3 for a model whose graph is deeper than `<d>` (spec `docs/temporal.md` at d06abb3, §4.2 and §7). The form example's run is not truncated at depth 5 today (P-commands-43 requires that). As for the Books exploration rows, the change needs its own decision under the no-feature-loss rule before the row moves.

### Taskfile tasks a developer runs directly

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| U-task-01 | `task check:release`, `task` and `task check` until D199: the whole ledger | Run the conformance suite | all | 8 | open |
| U-task-02 | `task check:build`: P-pins to P-commands, P-check-build | Check model, targets and CLI and build the pair used by Studio | all up to `entaxis-ui-command` (8) | 8 | open |
| U-task-03 | `task check:studio`: P-studio, P-check-studio, P-library, P-pages, P-reviewed | Check Studio and the installation against the pair | `ui-install` (8) | 8 | open |
| U-task-04 | `task releases`: added after 5e03c91, not in the gate | Download the pinned 0.3.0 and 0.7.3 releases and check their SHA-256 | toolchain | 1 | open |
| U-task-05 | `task pins`: P-pins-01 to 05 | Check the release and catalog before reading inputs | toolchain, `entaxis-ui-site` (5) | 5 | open |
| U-task-06 | `task portable`: P-portable-01 to 50 | Check the model alone, then the targets and fixtures | to `ui-proof` (8) | 8 | open |
| U-task-07 | `task build`: P-portable, P-build | Produce the chapter and observations twice and compare every byte | to `ui-proof` (8) | 8 | open |
| U-task-08 | `task books`: P-books-01 to 09 | Compare every reachable Books gesture on Web and Headless | to `ui-screen` (6) | 6 | open |
| U-task-09 | `task http-browser`: P-http-browser-01 to 04 | Check a generated direct HTTP page with intercepted requests | `entaxis-ui-http-web` (5) | 5 | open |
| U-task-10 | `task inspect`: not in the gate | List source revision, stable node IDs and binding spans | `entaxis-ui-tools` (6) | 6 | open |
| U-task-11 | `task preview EDIT=…`: not in the gate | Validate one binding change and print its semantic difference; a stale base fails with UI501 | `entaxis-ui-tools` (6) | 6 | open |
| U-task-12 | `task apply EDIT=…`: not in the gate | Apply an edit only while its base revision matches; check and digest before replacing | `entaxis-ui-tools` (6) | 6 | open |
| U-task-13 | `task format-test`: P-build-02 | Rebuild a reformatted source and verify the source map moved | `entaxis-ui-tools` (6) | 6 | open |
| U-task-14 | `task reviewed`: P-reviewed-01 to 07 | Compare definitions, bindings and assets with reviewed records | to `entaxis-ui-tools` (6) | 6 | open |
| U-task-15 | `task commands`: P-commands-01 to 44 | Run the installed CLI and check its reports with Entaxis | `ui-exercise` (8) | 8 | open |
| U-task-16 | `task studio`: P-studio-01 to 24 | Verify reviews, signed form and website in a fresh private workspace | `ui-studio` (6), `entaxis-ui-command` (8) | 8 | open |
| U-task-17 | `task layout:analytic`: P-layout-analytic-01 to 08 | Check geometry, sizing, snapping and diagnostics without a browser | to `entaxis-layout-browser` (5) | 5 | open |
| U-task-18 | `task layout:build`: P-layout-analytic-01 to 08, P-layout-build-01 to 03 | Generate and compare the static layout gallery twice | `entaxis-layout-gallery` (3); format check to `entaxis-layout-browser` (5) | 5 | open |
| U-task-19 | `task layout:check`: P-layout-check-01 to 07 | Compare browser edges and paint order at two widths and both modes | `entaxis-layout-browser` (5) | 5 | open |
| U-task-20 | `task tutorial:build EDITION=baseline\|portable`: P-tutorial-build-01 to 03 | Build either tutorial edition | `entaxis-ui-web` (3) | 3 | open |
| U-task-21 | `task tutorial:compare`: P-tutorial-compare-01 to 09 | Run both productions and verify file maps, links and scripts | `entaxis-ui-web` (3) | 3 | open |
| U-task-22 | `task tutorial:browser`, `LOCAL_CDP=1`: P-tutorial-browser-01 to 04 | Drive Chromium with the CDP adapter against the portable build | `tutorial-browser` (5) | 5 | open |
| U-task-23 | `task tutorial:ux-deps`: runs in the gate, no check of its own | Reuse the pinned Playwright and axe installation | tutorial repository (`ux/tool`) | 3 | open |
| U-task-24 | `task tutorial:ux`: P-tutorial-ux-01, 02 | Run the tutorial's axe and screen-user suites on the portable build | `entaxis-ui-web` (3) | 3 | open |
| U-task-25 | `task tutorial:check`: compare, browser, ux | Compare both editions and run the live matrix and tutorial checks | `tutorial-browser` (5) | 5 | open |
| U-task-26 | `task pages:build`: P-pages-01 | Build the native reader with Qt 6 | Qt reader | 4 | open |
| U-task-27 | `task pages:book SAMPLE=book\|probe`: P-pages-05 to 09 | Realize the pinned tutorial with its own distribution | `tutorial (part)` (4) | 4 | open |
| U-task-28 | `task pages:check`: P-pages-01 to 12 | Compare both renderers before and after a tile layout change | `tutorial (part)` (4) | 4 | open |
| U-task-29 | `task library:build`: P-library-16 to 19 | Generate the lending page and its external binding | `entaxis-ui-interactive` (5) | 5 | open |
| U-task-30 | `task library:models`: P-library-01 to 15 | Check, test and audit the host and the browser state machine | `entaxis-ui-interactive` (5) | 5 | open |
| U-task-31 | `task library:browser`: P-library-20 | Run the live borrower, two readers, lost acknowledgement and authorization fixtures | `entaxis-ui-interactive` (5) | 5 | open |
| U-task-32 | `task library:demo`: not in the gate | Open two isolated reader windows from a temporary local issuer | `entaxis-ui-interactive` (5) | 5 | open |
| U-task-33 | `task library:check`: models and browser | Check the borrowing model and run the live Chromium fixtures | `entaxis-ui-interactive` (5) | 5 | open |

### Steps of the README user guide

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| U-guide-01 | Try an interactive page: P-books-06, 08 | Books: edit a book, change its status, Save or Cancel in a native dialog; runs offline and resets on reload | `ui-preview` (5), `entaxis-ui-screen-web` (5) | 5 | open |
| U-guide-02 | same section: P-books-02 to 05, 07 | Headless replays the same model without a browser | `ui-books` (2), uses `entaxis-ui-author` (4) | 4 | open |
| U-guide-03 | same section: P-books-08, P-studio-22 | Run and replay keyboard walks of Books at four widths in Studio | `entaxis-ui-runner` (6) | 6 | open |
| U-guide-04 | Build a page, install: P-check-studio-01, 03 | Extract Entaxis 0.7.3, verify the add-on's `.sha256`, unpack, set `ENTAXIS_HOME` and `PATH`; no checkout needed | `entaxis-ui-command` (8), `ui-install` (8) | 8 | open |
| U-guide-05 | `entaxis-ui init hello`, `build hello`: P-commands-04, P-check-studio-01 | First page in two commands; edit the greeting and rebuild | `entaxis-ui-command` (8), `entaxis-ui-starter` (4), `app` (4) | 8 | open |
| U-guide-06 | `Index()` and `theme.spec`: P-commands-06, 07, 43 | The compiler starts with `Index()` in package `app`; a `theme.spec` beside it sets a custom theme | `app-theme` (4), `entaxis-ui-command` (8) | 8 | open |
| U-guide-07 | refusals: P-commands-08, 11 to 13 | The tool refuses to replace an unknown directory or overwrite changed generated files | `entaxis-ui-command` (8) | 8 | open |
| U-guide-08 | `entaxis-ui build website`: P-commands-21, 23, P-studio-15 | Publish the component gallery at `build/site/components.html` | `entaxis-ui-site` (5), `entaxis-ui-command` (8) | 8 | open |
| U-guide-09 | `info`, `test`, `tree`, `render hello`: U-cli-03 to 06 | Inspect packages, test, print the tree and the HTML | `entaxis-ui-command` (8) | 8 | open |
| U-guide-10 | interpreted build: `go build`, `build website --out build/guide`, `tree website --page guide.html` | Build the launcher without the native planner and publish the guide | `entaxis-ui-command` (8) | 8 | open |
| U-guide-11 | guide pages: P-commands-23, 37, P-studio-15 | Get started and Reference with 25 components in both themes; the logo returns to the overview | `entaxis-ui-site` (5), `entaxis-ui-gallery` (4) | 5 | open |
| U-guide-12 | Playground: P-studio-09, 15, P-pins-05 | Five editable projects; Run shows preview, HTML and page tree; Save file downloads the active file | `entaxis-ui-site` (5), `entaxis-ui-offline` (6) | 6 | open |
| U-guide-13 | Grid hill climb: P-studio-15, P-commands-20 | Run, Pause and Step the search; change the minimum card width or gap | `entaxis-ui-climb` (5) | 5 | open |
| U-guide-14 | pages from disk: P-studio-15, P-commands-43 | All seven pages open from disk; generated starter pages have no scripts | `entaxis-ui-site` (5), `entaxis-ui-command` (8) | 8 | open |
| U-guide-15 | Compose a page: P-commands-35, 43 | The README's `Tabs` example compiles to native radio controls without script | `entaxis-ui-kit` (1), `entaxis-ui-kit-web` (3), `entaxis-ui-author` (4), `entaxis-ui-command` (8) | 8 | open |
| U-guide-16 | form controls and `Access`: P-studio-13, P-commands-24, 38 | Form controls start disabled; the profile editor uses a signed test workflow; `Access` renders from a public decision | `entaxis-ui-forms` (1), `entaxis-ui-form-site` (5), `entaxis-ui-form` (5) | 5 | open |
| U-guide-17 | Verify behavior: P-commands-39 to 41, 43 | `simulate examples/form --scenario save`, `derive`, `random-walk --walks 100 --depth 5` | `entaxis-ui-command` (8), `entaxis-ui-form` (5) | 8 | open |
| U-guide-18 | hosted Studio: P-studio-14, 22 | Pick a page and width; Run scenario, Measurements at three widths, Browser evidence at four, Try these steps, Evolve UI, Try in this tab; reload resets | `entaxis-ui-try` (6) | 6 | open |
| U-guide-19 | `entaxis-ui dev --ui` in `examples/form`: P-check-studio-01, P-studio-22 | Live preview at three widths; a save rebuilds and resets stale results; a failed build keeps the last page beside the error | `entaxis-ui-command` (8), `entaxis-ui-runner` (6) | 8 | open |
| U-guide-20 | Explore states: P-studio-16, 22 | Progressively deeper bounds, then random walks; the scenario's own measures | `entaxis-ui-runner` (6) | 6 | open |
| U-guide-21 | Components and Source: P-studio-22, P-portable-20 | List declarations and uses; open the original JSX at file and line; page owners link to declarations | `entaxis-ui-tools` (6), `entaxis-ui-screen-tools` (6) | 6 | open |
| U-guide-22 | Declared scenarios and Scenarios: P-studio-16, 20 to 22, P-portable-35, 40 | Run one derived witness, all matching cases or every state and command pair; refusals show the guard and a replayable trace; browser writes stay isolated | `entaxis-ui-runner` (6), `entaxis-ui-edits` (6), `entaxis-ui-static` (6) | 6 | open |
| U-guide-23 | Measurements: P-studio-17, 22, P-portable-39 to 43 | Check all, thresholds on a component or subtree, Random walk, Compare layouts, the clean build KPI | `entaxis-ui-observations` (6), `entaxis-ui-jobs` (6) | 6 | open |
| U-guide-24 | automatic exploration: P-studio-22, P-portable-40, 43 | Discover pages of a local HTML directory, run keyboard interactions at four viewports, list steps, failures and unsupported controls | `entaxis-ui-static` (6) | 6 | open |
| U-guide-25 | KPI history: P-commands-32, P-studio-22 | Baseline on the first complete check; compare a page, viewport or component over time; kept across restarts | `entaxis-ui-history` (6) | 6 | open |
| U-guide-26 | Evolve UI and Component KPIs: P-commands-30, 33, P-studio-19, 22 | Measure a local publication without configuration at three widths; spacing changes for all components; filter and open comparisons | `entaxis-ui-evolve` (6), `entaxis-ui-spacing` (6), `entaxis-ui-layout-search` (6) | 6 | open |
| U-guide-27 | Review, Verify, Accept, Undo: P-studio-19, 22, P-portable-43, P-commands-09 | Pair screenshots and KPIs; Preview and Discard; Verify replays both versions; a regression blocks Accept; Accept writes `entaxis.ui.css`, which build and render include; Undo restores | `entaxis-ui-evolve` (6), `entaxis-ui-static` (6), `entaxis-ui-command` (8) | 8 | open |
| U-guide-28 | Optimize compact: P-studio-22 | A named objective in the form publisher edits its parameter defaults | `entaxis-ui-form-site` (5), `ui-optimization` (6) | 6 | open |
| U-guide-29 | local process: P-check-studio-01 | `entaxis-systems serve` on a free loopback port; `--port N`, `--no-open`, Ctrl+C | `entaxis-ui-command` (8) | 8 | open |
| U-guide-30 | Run scenarios offline: P-studio-06, 08 to 12, 20, P-portable-48, P-check-build-04 | `test examples/form --ui`: Run all, retry, Previous and Next; `--no-open`; `--system`, `--scenario`; `--out` outside the site and its assets | `entaxis-ui-command` (8), `entaxis-ui-offline` (6), `entaxis-ui-runner` (6) | 8 | open |
| U-guide-31 | runner timings: P-studio-20, 22 | Runner load, trace render, Page preview and simulation times | `entaxis-ui-runner` (6) | 6 | open |
| U-guide-32 | grid experiment: P-commands-42 to 44 | `optimize` and `hill-climb --param min_card=320` report candidates and edit nothing | `entaxis-ui-command` (8), `entaxis-ui-fitting` (3) | 8 | open |
| U-guide-33 | graph layout: P-portable-07 to 14 | `graph_fit` at render time; `GraphSearch` checks the choice against all 348 candidates | `entaxis-ui-graph` (3) | 3 | open |

### Reviewed records outside the gate

| id | 0.6.x evidence | feature | packages | phase | new line |
|---|---|---|---|---|---|
| R-headless-01 | `records/headless/offer.json`: `eui_observe_offer` over the one example of `eui_borrow` (command in `records/headless/README.md`) | The headless observation of an offer: a disabled offer with availability `unknown`; an enabled offer and a non-ASCII status have no 0.6.x example | `entaxis-ui-headless` (2) | 2 | open |

## Totals

| phase | ledger rows | user-facing rows | scenarios |
|---|--:|--:|--:|
| 1 | 16 | 1 | 116 |
| 2 | 3 | 0 | 2 |
| 3 | 36 | 5 | 3,748 |
| 4 | 21 | 4 | 22 |
| 5 | 55 | 16 | 64 |
| 6 | 52 | 18 | 151 |
| 7 | 0 | 0 | 0 |
| 8 | 42 | 36 | 55 |
| - | 4 | 0 | 8 |
| total | 229 | 80 | 4,166 |

- The bold counts sum to 4,166, the gate's total over its 25 test runs. The difference is 0.
- 3,646 of them are the tutorial repository's own suites on the two editions (P-tutorial-compare-01 and 02). The portable edition runs 12 more than the baseline; the log does not list them. 8 are catalog examples that load with the catalog.
- 94 are repeats: the 18 `entaxis-ui` examples in four more worlds (72), the second discovery run (15) and the 7 declared command scenarios in `ui-install` (7). The gate runs 418 distinct scenarios of this repository.
- Not in the 4,166: the `commands` plan runs 21 source checks, 16 of them test runs, and the gallery test inside its steps and logs only their exit codes (P-commands-14 to 36). Their rows exist; their scenarios are uncounted. Browser scripts, node checks and Go tests print no scenario count.
- Phase 7 has no row. No gate check reads `systems-ui`, the only phase 7 package. The roadmap is a unit of Entaxis Spec, `.model/plan/roadmap.spec`, which `task plan` checks.
- 9 of the 0.6.x kit components are not yet in `kit/`, the new line's kit: Code, TextLink, LinkButton, InfoCard, Form, ActionButton, Dialog, Tiles and Access (records/console-design.md §3.6). They stay in the frozen `1-kit/` for 0.6.x users, and must be carried into `kit/` before the users switch (phase 7). TextLink is in `kit/` since records/console-design.md D172.
- Not in the gate: `task releases` (added after 5e03c91), `inspect`, `preview`, `apply` and `library:demo`. Their user-facing rows have no 0.6.x check.

# Integration decisions and migration

This is the replacement path for UI authoring. Existing callers stay on their present implementations while each consumer is tested. The tutorial [page change](https://github.com/entaxis/tutorial/pull/1) has its own review. The [Linux target and page comparison](pages.md) use the pinned tutorial edition.

## Host investigation

- [Entaxis Core, language §10.20](https://github.com/entaxis/entaxis-core/blob/935d6f2369cda3e0529dfa917fda7ddf3d24f4b9/docs/01-language.md#L26633-L26646) makes a function component callable through `draw_component`. Calling it returns a drawing string. The chapter prototypes on both pinned releases produced strings. Before drawing, `decl("component:entaxis-ui-web/PortableChapter").template` exposes the conditional, iteration and attributes. [The host contract fixture](../fixtures/delivery.spec) inspects that structure, including the link name, URL and both text positions. The language owns parsing, typing, formatting, tokens and byte positions.
- The [original definition](../0-spec/entaxis-ui.spec) uses typed constructors. The [JSX adapter](authoring.md) now reads the host's structured component declaration before rendering. It can preserve chapter field references until a snapshot is supplied and expand page components into typed nodes. The web and headless adapters still consume structured projections. No language change was needed.
- [Entaxis Realize](https://github.com/entaxis/entaxis-realize/blob/aef6e71c8c5c3dbe586fb7204a414a6e3238c729/src/commands/serve.zig#L170-L190) already owns screen mounts and HTTP serving. A rendered screen or an action plus values alone does not establish a receipt scoped to a reader and request. Entaxis UI uses ordinary Entaxis functions for projection and the existing signed caller and HTTP operations for that protocol. Realize needs no new command or plugin.
- [Developer tools](https://github.com/entaxis/entaxis-dev-tools/blob/864fc7b/plugin/skills/ui/SKILL.md) leave translation and design with the application. Entaxis UI supplies a typed vocabulary and target adapters. The tutorial keeps its site design. `inspect`, `preview` and `apply` use the compiler's `spec_source`, `spec_tokens` and `spec_lower`. A developer-tool integration can call these same functions. It must not infer ownership by searching a rendered page.
- [The website](https://github.com/entaxis/website/blob/088271d08fc4a7d3ccdf8b764a881f58c178edf3/AGENTS.md) has two different producers. Keep `website-front/Publisher` in charge of the front page and guides, and `website/Site` in charge of the field guide, feature IDs and bookmarks. Preserve the comparison with `dialects/rendered/` for the two companion dialects. A future trial can replace one inner fragment under its own production switch. The website has no dependency on this repository.

## Command host on Entaxis 0.7.3

The [source gate](../ui-proof.spec) caps Go at 35,032 bytes across six files,
down 2,588 bytes and one file since the 0.7.2 migration. Five launcher files account for 30,450 bytes.
The remaining host test file accounts for 4,582.

The planner selects [the SDK commands](../3-web/entaxis-ui-command/distribution.spec)
for stylesheet linking and interpreter packaging. Only build and render can link a
project stylesheet. A live review of a playground receives two independent commands.
The public runtime carries the starter sources. Studio receives live inspection
policies, while an offline review takes an archived source snapshot. The launcher
resolves these commands within the installed SDK, supplies the renderer output
path or interpreter bytes and attaches application data only to the private review.

[The command planner](../3-web/entaxis-ui-command.spec) reads a
[typed manifest](../3-web/entaxis-ui-command/manifest.spec). The file host validates
JSON syntax and sends one compact line on standard input. A blank line means the
file was absent. A present null document or empty object selects a project. Missing
or null fields inherit defaults. An explicitly empty scenario leaves the model
without a publisher. The planner selects the live preview, explicit scenario
policy, public playground, information heading and default build directory.
Preview settings travel only to a live session. Unknown fields, including
`stateful`, stay with their owning tools.

The launcher still accepts case-insensitive keys. Conflicting spellings of a known
key, such as `scenario` and `Scenario` with different values, now refuse the plan.
The 0.7.3 interpreter iterates document keys in input order and the native target
iterates them alphabetically. Choosing the last entry would select different
journeys. The file host keeps strict JSON framing because the document parser
also accepts YAML and the native ABI supports line input but refuses whole stdin.

[Installed command checks](../ui-exercise/publication.spec) use a
[parameterized publisher](../testdata/publication/site.spec). They exercise
six unsafe paths, three invalid page values, a reserved receipt, recursive output
and a linked asset. Successful builds before and after the refusals check that
the original output remains usable. Native and interpreted commands produced
byte-identical website files and offline reviews for the form and counter.

## Command host on Entaxis 0.7.2

The [source gate](../ui-proof.spec) capped Go at 37,620 bytes across seven files,
down from 39,897 bytes across eight. Five launcher files account for 31,284 bytes.
Two host test files account for 6,336. The gate checks both ceilings independently.

- [Commands.plan](../3-web/entaxis-ui-command.spec) gives the launcher the same catalog
  paths and interpreter notices used to [stage a distribution](../3-web/entaxis-ui-command/distribution.spec).
- [Studio discovery](../studio/analysis/entaxis-ui-discovery.spec) chooses the scenario
  and refuses unknown systems, empty suites and unavailable explicit requests before
  returning any source paths. The file host still authorizes each read.
- [Runtime.bundle](../studio/web/entaxis-ui-offline.spec) takes the public compressed
  interpreter on standard input as base64. It checks SHA-256, chooses the public,
  archived or live payload and returns its script name and binding. Only the local
  launcher can attach the private project. The checksum-only `pack` entry remains
  available to existing callers.
- [The installed Studio checks](../ui-studio.spec) read the public website output and
  the starter archive produced by the real command. They compare archived source text
  with six SDK and catalog inputs, validate every logical path and require a corrupt
  interpreter to exit 5 with empty output. A valid full interpreter is exercised here.
  The bounded Runtime model supplies small damaged modules and checks the manifest
  separately. It cannot witness a valid module or corrupt a trusted package.

On Linux x86_64 the 0.7.2 interpreter and `machine-sys` agree on positional CLI
arguments, including spaces. Both reject declared flags, repeated options and
trailing arguments. Raw `boundary::args` does not supply their parsing rules.
The native reports refuse `spawn`, `spawn_wait` and `kill` with ES503. The
`machine-host` target emits code for those operations, but that result alone
does not verify a portable installed process lifecycle. Neither target accepts
`fs_list` or `fs_read_octets` in the tested ABI. The file boundary rejects a
mode on `fs_write` and exposes no mode on `fs_stat`. Retain the launcher for flag
decoding, process supervision, exclusive file creation, permissions, symlink
checks and publication with rollback until those guarantees are available.

## Catalog inventory

The [catalog snapshot inspected](https://github.com/entaxis/systems/tree/e490cbcdc8a3bbfc971975de54e1d05de2a98d95/specs) differs from the release catalog in the [build manifest](chapter/manifest.json). Paths below are relative to its `specs/`. The dependency direction here is from a caller toward its current provider.

- **Generated documentation.** `examples/ui-demo.spec` uses `std/ui.spec`. This branch supplies card, badge and table renderers by object kind for the web drawing pipeline. First compare one data-backed card, including slot overrides and link ownership. Keep the existing renderer selected for every unmigrated kind.
- **Screen vocabulary.** `std/ui-web.spec`, `std/lab-page.spec` and `domains/website.spec` consume `std/ui-core.spec`. It catalogs existing screen and UI node declarations, examples and renderer bindings. Preserve those host declarations while moving each presentation behind a typed adapter. Compare IDs, order and tokens before enabling an adapter.
- **Themes and kits.** `std/ui-theme.spec` uses both `ui-core` and `ui-web`. `domains/ui-kit.spec` uses those plus `ui-terminal`. `domains/ui-terminal.spec` depends on `ui-core` and `terminal-ui`. Keep the terminal branch working until a terminal profile has its own measurements, input and accessibility contract. Do not silently substitute web geometry.
- **Application views.** `domains/browser-app.spec` uses `views-kit`, HTML, branding and theme data. Its importers include `examples/browser-app/app-demo.spec` and `vendors/runpod/runpod-desk.spec`. Other `views-kit` consumers include `consumer-site` and the design-system, planning, knowledge, delivery, layering and product view packages. Treat each as an application migration. A page-level producer retains session and navigation policy.
- **Observation.** `domains/ui-journey.spec` is used by its example, `vendors/cdp/cdp.spec`, `cdp-journey.spec` and `cdp-docs-site.spec`. Keep the driver independent of the renderer. The private checks already reuse CDP. `domains/ui-activity.spec` covers consent and event retention. `std/ui-improve.spec` measures rendered pages. Neither needs a rewrite to introduce this vocabulary.
- **Server assets.** [The existing UI repository](https://github.com/entaxis/ui/tree/d27c962) supplies assets to the language server distribution. Keep its ownership and version pins intact.

## Tutorial activation and rollback

[The patch](../examples/tutorial/component.patch) applies only to a Git archive of [the pinned tutorial](https://github.com/entaxis/tutorial/tree/8228cd133f7d1648acb6614101492634c59996da). The tutorial still constructs chapter records, derives destinations from composed pages, owns `Doc(p, nav)`, the list and the production file map. The original anchor wrapped all four spans. The portable card wraps the four pieces in a column and puts the anchor on the visible title. A positioned hit area covers the card. This keeps the visible link text and accessible name aligned. The skip link uses the logical start edge to avoid overflow in RTL.

[Build both editions](../examples/tutorial/README.md) from the same Git archive. [The observed differences](tutorial/README.md) include all paths, scripts, CSS size and keyboard behavior. Open `build/tutorial/baseline/site/index.html` for the original edition with no generated styles. The comparison builds locally and leaves the published site unchanged. The separate page revision retains the original card switch. Returning to the preceding commit restores the earlier page shell.

For each later consumer, pin its source and dependencies, collect a baseline, substitute a single component at its typed boundary, and compare the semantic fixture and rendered output in both modes. Keep the old selection until the consumer owner reviews accessibility, rollback and any semantic differences. Only retire a provider once its remaining imports and generated references are accounted for. The provisional package name `entaxis-ui` avoids a collision with the catalog's `ui`.

## Move to Entaxis Spec

The `.spec` sources here use entaxis:systems/1, which the owner deprecated in org decision `adr-0001`. Org decision `adr-0008` of 2026-12-17 moves this repository to Entaxis Spec (spec 0.1) in phases. Both decisions are records in `decisions.spec` of the private entaxis/org repository; `adr-0008` is at its commit c0b5674. entaxis-ui stays its own repository. Each phase starts when the spec feature it needs is on spec main and ends with its own comparison and rollback:

0. An owner session, this inventory and a freeze of the old format.
1. The library IR as spec units in `.model/`. It needs the spec 0.1 declaration and the Writer protocol, then collections, quantifiers and queries, which spec batch 2b brings (the writers pin it; records/console-design.md D59 to D66).
2. A headless writer whose observations on the existing fixtures equal the reviewed records of `task reviewed`.
3. A static web writer. The tutorial chapter card and org's board match the reviewed records, semantically and in screenshots in light and dark.
4. A JSX reader owned by this repository. JSX stays the authoring form and is read into spec units through the Reader protocol. Every unsupported construct is refused with a class.
5. Interactive web, the browser runner as a provider with host grants, then the SwiftUI portability test.
6. Studio. By the owner's decision of 2026-12-17 the new line's Studio is the separate repository entaxis-studio, one studio for UI and non-UI models. It uses this repository's writers, JSX reader and components. The 0.6.x Studio stays here until entaxis-studio covers its rows of the [parity ledger](parity.md).
7. The users switch: org's board, the tutorial and the catalog.
8. The cut-over to UI 1.0, by its own decision. UI 0.6.x stays maintained while any user remains on it.

Realizations become writers against spec-plugin/3 (spec b09f2d9, records/console-design.md D162; as published on spec main at d458bb2, D164), which carries a service's route table to them (D69, D160) and lets them answer binary files such as ui-layout's wasm module (D165) and entaxis-host's page host with the program a page runs ([run host](run-host-design.md)), and spec-plugin/2 before it (spec batch 2b). Layout, placement, fitting and graph layout, with the searches behind `optimize` and `hill-climb`, are the Rust library `ui-layout` in writers/layout (org decision `adr-0040`, which replaces `adr-0017`). cir-read-rust reads it into cir/1, cir's writers carry it to every target, and spec units call its functions as built-ins. Widget measurement is writer implementation.

### Freeze of the old format

UI 0.6.x receives fixes and release maintenance only. Add no package, part, system, function, query or scenario in entaxis:systems/1. A fix changes existing declarations and puts its check into an existing scenario or `examples` block. The `source-and-imports` scenario of `ui-proof/Boundary` holds the tracked `.spec` files at 134. Lower that ceiling when a file is retired.

### Package classes

- **library contract**: the types and vocabulary an application writes against: the IR of `entaxis-ui.md` §5, the JSX elements, the kit components, the surface and the HTTP transport. Each becomes spec 0.1 types whose per-instance rules are `check` clauses (records/ir-mapping.md).
- **rule**: portable behavior over the contract without a target: projection, composition, form binding, appearance tokens, layout, placement and fitting. Checks on records become `check`, state invariants become `require`, interactions become events and transitions, and layout computation is the cir/1 library `ui-layout` (`adr-0040`).
- **realization code**: emits or observes one platform: static HTML and CSS, the browser surface, the HTTP client binding, SwiftUI and the headless observations. Each becomes a writer against spec-plugin/1.
- **tool**: the command, publication, Studio, the runner's review models, the browser drivers and this repository's own checks. A browser driver becomes a provider with host grants. Most repository checks stay with the 0.6.x line until the cut-over; `ui-preview`, `ui-screen` and `ui-studio` are replaced with the writer or Studio they check.
- **record**: data and expectations without behavior shipped to an application: fixtures, examples, website content, test data, the roadmap and the catalog inventory. A fixture is a comparison input of the phase in its row. The website and example screens are JSX the phase 4 reader must accept.

The phase column names the phase that replaces the package or, for a record, the first phase that compares against it. `8` means the package stays with the 0.6.x line until the cut-over. Files and lines include a package's parts and count the tracked files at 8f980f0.

| Package | Class | Phase | Files | Lines |
|---|---|---|--:|--:|
| [`entaxis-ui-jsx`](../0-spec/entaxis-ui-jsx.spec) | library contract | 1 | 1 | 55 |
| [`entaxis-ui-surface`](../0-spec/entaxis-ui-surface.spec) | library contract | 1 | 1 | 1365 |
| [`entaxis-ui`](../0-spec/entaxis-ui.spec) | library contract | 1 | 3 | 496 |
| [`entaxis-ui-kit`](../1-kit/entaxis-ui-kit.spec) | library contract | 1 | 3 | 231 |
| [`entaxis-ui-http`](../3-web/entaxis-ui-http.spec) | library contract | 5 | 1 | 270 |
| [`entaxis-ui-compose`](../0-spec/entaxis-ui-compose.spec) | rule | 1 | 3 | 832 |
| [`entaxis-ui-engine`](../0-spec/entaxis-ui-engine.spec) | rule | 1 | 4 | 940 |
| [`entaxis-ui-appearance`](../1-kit/entaxis-ui-appearance.spec) | rule | 1 | 3 | 829 |
| [`entaxis-ui-forms`](../1-kit/entaxis-ui-forms.spec) | rule | 1 | 1 | 625 |
| [`entaxis-ui-fitting`](../0-spec/entaxis-ui-fitting.spec) | rule | 3 | 1 | 224 |
| [`entaxis-ui-graph`](../0-spec/entaxis-ui-graph.spec) | rule | 3 | 1 | 446 |
| [`entaxis-ui-layout`](../0-spec/entaxis-ui-layout.spec) | rule | 3 | 3 | 589 |
| [`entaxis-ui-placement`](../0-spec/entaxis-ui-placement.spec) | rule | 3 | 1 | 255 |
| [`entaxis-ui-author`](../0-spec/entaxis-ui-author.spec) | rule | 4 | 2 | 973 |
| [`entaxis-ui-headless`](../2-headless/entaxis-ui-headless.spec) | realization code | 2 | 1 | 39 |
| [`entaxis-ui-page-check`](../2-headless/entaxis-ui-page-check.spec) | realization code | 2 | 1 | 142 |
| [`entaxis-ui-screen-headless`](../2-headless/entaxis-ui-screen-headless.spec) | realization code | 2 | 1 | 275 |
| [`entaxis-ui-code-web`](../2-web/entaxis-ui-code-web.spec) | realization code | 3 | 1 | 247 |
| [`entaxis-ui-document`](../2-web/entaxis-ui-document.spec) | realization code | 3 | 3 | 308 |
| [`entaxis-ui-sheet`](../2-web/entaxis-ui-sheet.spec) | realization code | 3 | 1 | 53 |
| [`entaxis-layout-gallery`](../targets/layout/entaxis-layout-gallery.spec) | realization code | 3 | 1 | 105 |
| [`entaxis-layout-web`](../targets/layout/entaxis-layout-web.spec) | realization code | 3 | 1 | 138 |
| [`entaxis-ui-kit-web`](../targets/web/entaxis-ui-kit-web.spec) | realization code | 3 | 1 | 71 |
| [`entaxis-ui-styles`](../targets/web/entaxis-ui-styles.spec) | realization code | 3 | 1 | 85 |
| [`entaxis-ui-web`](../targets/web/entaxis-ui-web.spec) | realization code | 3 | 1 | 53 |
| [`entaxis-ui-screen-web`](../2-web/entaxis-ui-screen-web.spec) | realization code | 5 | 1 | 43 |
| [`entaxis-ui-interactive`](../targets/interactive/entaxis-ui-interactive.spec) | realization code | 5 | 4 | 409 |
| [`entaxis-ui-swiftui`](../targets/swiftui/entaxis-ui-swiftui.spec) | realization code | 5 | 3 | 380 |
| [`entaxis-ui-http-web`](../targets/web/entaxis-ui-http-web.spec) | realization code | 5 | 2 | 492 |
| [`entaxis-ui-surface-web`](../targets/web/entaxis-ui-surface-web.spec) | realization code | 5 | 1 | 1084 |
| [`entaxis-ui-site`](../website/entaxis-ui-site.spec) | tool | 3 | 5 | 759 |
| [`entaxis-ui-publication`](../3-web/entaxis-ui-publication.spec) | tool | 4 | 1 | 18 |
| [`entaxis-ui-starter`](../3-web/starter/entaxis-ui-starter.spec) | tool | 4 | 1 | 50 |
| [`entaxis-ui-browser`](../3-web/entaxis-ui-browser.spec) | tool | 5 | 1 | 24 |
| [`tutorial-browser`](../examples/tutorial/vendors/tutorial-browser.spec) | tool | 5 | 1 | 452 |
| [`entaxis-ui-autosave`](../runner/autosave/entaxis-ui-autosave.spec) | tool | 5 | 1 | 82 |
| [`entaxis-ui-collection-model`](../runner/collections/entaxis-ui-collection-model.spec) | tool | 5 | 1 | 123 |
| [`entaxis-ui-creation`](../runner/collections/entaxis-ui-creation.spec) | tool | 5 | 1 | 109 |
| [`entaxis-ui-edit-model`](../runner/edits/entaxis-ui-edit-model.spec) | tool | 5 | 1 | 256 |
| [`entaxis-ui-inline`](../runner/inline/entaxis-ui-inline.spec) | tool | 5 | 1 | 83 |
| [`entaxis-layout-browser`](../targets/layout/vendors/entaxis-layout-browser.spec) | tool | 5 | 1 | 267 |
| [`ui-preview`](../ui-preview.spec) | tool | 5 | 1 | 36 |
| [`ui-screen`](../ui-screen.spec) | tool | 5 | 1 | 253 |
| [`entaxis-ui-climb`](../website/entaxis-ui-climb.spec) | tool | 5 | 1 | 147 |
| [`entaxis-ui-discovery`](../studio/analysis/entaxis-ui-discovery.spec) | tool | 6 | 1 | 254 |
| [`entaxis-ui-edits`](../studio/analysis/entaxis-ui-edits.spec) | tool | 6 | 1 | 1222 |
| [`entaxis-ui-evolve`](../studio/analysis/entaxis-ui-evolve.spec) | tool | 6 | 1 | 269 |
| [`entaxis-ui-history`](../studio/analysis/entaxis-ui-history.spec) | tool | 6 | 1 | 369 |
| [`entaxis-ui-jobs`](../studio/analysis/entaxis-ui-jobs.spec) | tool | 6 | 1 | 344 |
| [`entaxis-ui-layout-search`](../studio/analysis/entaxis-ui-layout-search.spec) | tool | 6 | 1 | 252 |
| [`entaxis-ui-observations`](../studio/analysis/entaxis-ui-observations.spec) | tool | 6 | 1 | 1046 |
| [`entaxis-ui-review`](../studio/analysis/entaxis-ui-review.spec) | tool | 6 | 1 | 163 |
| [`entaxis-ui-screen-tools`](../studio/analysis/entaxis-ui-screen-tools.spec) | tool | 6 | 1 | 251 |
| [`entaxis-ui-spacing`](../studio/analysis/entaxis-ui-spacing.spec) | tool | 6 | 1 | 380 |
| [`entaxis-ui-static`](../studio/analysis/entaxis-ui-static.spec) | tool | 6 | 1 | 416 |
| [`entaxis-ui-tools`](../studio/analysis/entaxis-ui-tools.spec) | tool | 6 | 1 | 310 |
| [`entaxis-ui-journeys`](../studio/web/entaxis-ui-journeys.spec) | tool | 6 | 1 | 204 |
| [`entaxis-ui-offline`](../studio/web/entaxis-ui-offline.spec) | tool | 6 | 1 | 232 |
| [`entaxis-ui-output`](../studio/web/entaxis-ui-output.spec) | tool | 6 | 1 | 36 |
| [`entaxis-ui-runner`](../studio/web/entaxis-ui-runner.spec) | tool | 6 | 1 | 579 |
| [`entaxis-ui-sandbox`](../studio/web/entaxis-ui-sandbox.spec) | tool | 6 | 1 | 129 |
| [`ui-studio`](../ui-studio.spec) | tool | 6 | 1 | 680 |
| [`entaxis-ui-try`](../website/entaxis-ui-try.spec) | tool | 6 | 1 | 75 |
| [`entaxis-ui-command`](../3-web/entaxis-ui-command.spec) | tool | 8 | 3 | 983 |
| [`ui-exercise`](../ui-exercise.spec) | tool | 8 | 3 | 978 |
| [`ui-gallery`](../ui-gallery.spec) | tool | 8 | 1 | 89 |
| [`ui-install`](../ui-install.spec) | tool | 8 | 1 | 107 |
| [`ui-proof`](../ui-proof.spec) | tool | 8 | 1 | 709 |
| [`ui-results`](../ui-results.spec) | tool | 8 | 1 | 216 |
| [`entaxis-ui-plan`](../.model/plan/roadmap.spec), replaced on 2026-12-22 | record | 7 | 1 | 714 |
| [`appearance-fixtures`](../fixtures/appearance.spec) | record | 1 | 1 | 75 |
| [`books`](../fixtures/books.spec) | record | 1 | 1 | 311 |
| [`navigation-fixtures`](../fixtures/navigation.spec) | record | 1 | 1 | 71 |
| [`portable-fixtures`](../fixtures/portable.spec) | record | 1 | 1 | 439 |
| [`ui-books`](../examples/books/books-app.spec) | record | 2 | 1 | 183 |
| [`ui-book-checks`](../fixtures/books-targets.spec) | record | 2 | 1 | 195 |
| [`entaxis-ui-delivery`](../fixtures/delivery.spec) | record | 2 | 1 | 198 |
| [`entaxis-ui-kit-tests`](../fixtures/kit.spec) | record | 3 | 1 | 243 |
| [`entaxis-layout-cases`](../fixtures/layout/entaxis-layout-cases.spec) | record | 3 | 1 | 263 |
| [`entaxis-layout-edges`](../fixtures/layout/entaxis-layout-edges.spec) | record | 3 | 1 | 55 |
| [`entaxis-placement-cases`](../fixtures/layout/entaxis-placement-cases.spec) | record | 3 | 1 | 115 |
| [`ui-markup-checks`](../fixtures/markup.spec) | record | 3 | 1 | 70 |
| [`app-theme`](../3-web/defaults/theme.spec) | record | 4 | 1 | 8 |
| [`tutorial (part)`](../examples/pages/index.spec) | record | 4 | 1 | 62 |
| [`author-chapter`](../fixtures/author-chapter.spec) | record | 4 | 1 | 154 |
| [`entaxis-ui-author-tests`](../fixtures/author.spec) | record | 4 | 1 | 306 |
| [`ui-composition-checks`](../fixtures/composition.spec) | record | 4 | 1 | 550 |
| [`entaxis-ui-chapter-jsx`](../fixtures/entaxis-ui-chapter-jsx.spec) | record | 4 | 1 | 195 |
| [`form-fixtures`](../fixtures/fields.spec) | record | 4 | 1 | 521 |
| [`entaxis-ui-gallery`](../website/entaxis-ui-gallery.spec) | record | 4 | 1 | 83 |
| [`entaxis-ui-landing`](../website/entaxis-ui-landing.spec) | record | 4 | 1 | 372 |
| [`entaxis-ui-samples`](../website/entaxis-ui-samples.spec) | record | 4 | 1 | 58 |
| [`app`](../website/hello/index.spec) | record | 4 | 1 | 13 |
| [`app-theme`](../website/hello/theme.spec) | record | 4 | 1 | 8 |
| [`entaxis-ui-form-site`](../examples/form/entaxis-ui-form-site.spec) | record | 5 | 1 | 127 |
| [`entaxis-ui-form`](../examples/form/entaxis-ui-form.spec) | record | 5 | 1 | 228 |
| [`entaxis-ui-library`](../examples/library/entaxis-ui-library.spec) | record | 5 | 1 | 254 |
| [`entaxis-ui-http-fixtures`](../fixtures/http/entaxis-ui-http-fixtures.spec) | record | 5 | 2 | 482 |
| [`entaxis-ui-replies`](../fixtures/http/entaxis-ui-replies.spec) | record | 5 | 1 | 106 |
| [`ui-action-checks`](../fixtures/action-inventory.spec) | record | 6 | 1 | 677 |
| [`ui-optimization`](../fixtures/optimization.spec) | record | 6 | 1 | 62 |
| [`counter`](../testdata/studio/counter.spec) | record | 6 | 1 | 38 |
| [`systems-ui`](../systems-ui.spec) | record | 7 | 1 | 290 |
| [`publication`](../testdata/publication/site.spec) | record | 8 | 1 | 31 |

- library contract: 5 packages, 9 files, 2,417 lines
- rule: 9 packages, 19 files, 5,713 lines
- realization code: 16 packages, 24 files, 3,924 lines
- tool: 39 packages, 47 files, 12,952 lines
- record: 35 packages, 36 files, 7,557 lines
- total: 104 packages, 135 files, 32,563 lines

Judgement calls in the table:

- `entaxis-ui-site` publishes the website and counts as a tool. Its part `website/entaxis-ui-site/web.spec` holds five HTML components, which move with the phase 3 writer.
- `entaxis-ui-appearance` generates the token pairs in phase 1. Its `ThemeSearch` system in `1-kit/entaxis-ui-appearance/search.spec` searches a design space and moves with Studio in phase 6.
- `entaxis-ui-author` projects checked JSX declarations today. The phase 4 reader replaces it.
- The packages under `runner/` are the review models of Studio's browser runner. They move with the runner provider in phase 5.
- `examples/pages/index.spec` is a part of the tutorial's package, which lives in the tutorial repository.
- Each `app-theme` row is a separate world: the default theme of `3-web` and the starter theme of `website/hello`.
- `entaxis-ui-plan` belongs to phase 7, because its one reader outside this repository is org's check of its product links. `.model/plan/` replaced it on 2026-12-22, a project of its own beside the IR, so the installed IR keeps its digest. Each field of its 4 goals, 13 measures, 4 milestones, 16 epics and 2 roles is equal to the old file's. The new unit checks what org's query checked: each goal names its measures and each name resolves. It also refuses an epic that waits for one of a later milestone. The commands to inspect progress with Entaxis 0.7.3 are left out, since they run the old engine; they are in `roadmap.spec` at 49b257f. The scenario `first-action`, the frontier before any run, has no counterpart: the unit has no run records to compute one from.

### Second classification

A second classification, made without this table, agreed on the class of 100 of the 104 packages and on class and phase of 73. This table took 19 of its phase changes; after them the two agree on 90 packages. The remaining differences follow the plan:

- `entaxis-ui-compose`, `entaxis-ui-forms` and `entaxis-ui-appearance` stay in phase 1, with the `books` fixture. They are rules outside layout, and the plan turns semantics into `check` and interactions into transitions in the library IR.
- The website pages, the hello sample and the `fields` fixture stay in phase 4. They are JSX, and phase 3 compares only the tutorial chapter card and org's board.
- `entaxis-ui-site` stays a tool because it publishes the site. `entaxis-ui-climb` stays a tool because it drives the fitting model in the browser; it moves with interactive web in phase 5.
- `entaxis-layout-gallery` stays realization code because it emits the gallery's HTML and CSS (`layout_gallery`, `layout_gallery_style`).
- The default `app-theme` stays a record because it holds theme values only.

### Feature parity

The owner, 2026-12-17: no feature of the first iteration may be lost in the migration, including ergonomics. UI 0.6.x is the reference. A phase may add; it may not drop.

Rules:

- **Ledger.** Every feature and every check of the 0.6.x line has a row in [the parity ledger](parity.md): the 0.6.x evidence (scenario, task or record), the phase that carries it, and the check on the new line that proves it. The 0.6.x gate at 5e03c91 ran 4,166 scenarios in 25 test runs; the ledger accounts for all of them in 228 rows, 80 of them user-facing.
- **Users switch (phase 7) and cut-over (phase 8)** need every ledger row proven on the new line. Phase 8 in the package table means "replaced before the cut-over", never "dropped".
- **The JSX reader (phase 4)** maps every construct the 0.6.x corpus uses: this repository's JSX, the tutorial, the examples, the website and the catalog's users. It refuses only what 0.6.x also refuses. It keeps source locations, so Studio's jump to source and revision-checked edits keep working.
- **Ergonomics** are measured on 0.6.x before phase 1 and may not get worse without the owner's decision: authoring stays JSX; `init DIR` creating one editable `index.spec`, and the two handwritten files of the hello starter; the 13 commands of `CLI.txt` and their options; the website build time; the browser interpreter's weight (4,175,593 bytes for 0.7.3); the steps of the user guide.
- **Language tools.** The suite uses `test` (20 calls in the Taskfiles), `query` (30), `fmt` (13), `check-model` (5), `derive-suite` (2), `observe` (2), `explore`, `optimize`, `mutants` and `simulate` (1 each). A package that depends on one moves only when the new line offers it; otherwise it stays on 0.6.x and the gap goes to the spec session. The spec session answered on 2026-12-17 for spec main 1a9594c: `fmt --check` exists; `test` (project-level expectations), `simulate` (a field as a file tree) and `observe`/`plan`/`run` exist in part; `query` over the world, `check-model`, `derive-suite`, `explore`, `optimize` and `mutants` are gaps in its backlog. Org set the order on 2026-12-17: 1 project-level `test`; 2 `check-model`, `derive-suite` and `explore`; 3 `simulate` file-tree output and `optimize`/`hill-climb` (`optimize` waits on the layout decision); 4 `query` over the world, `observe`/`plan`/`run` and `mutants`. Phase 1 starts on types alone; its fixtures become tests when item 1 lands.

Plan gaps found in the review, sent to org on 2026-12-17:

1. No phase rebuilds the command. `CLI.txt` offers `init`, `build`, `render`, `tree`, `info`, `test`, `dev --ui`, `test --ui`, `simulate`, `derive`, `random-walk`, `optimize` and `hill-climb`, and the command publishes with receipts and rollback. Org decided on 2026-12-17: each writer phase (3-6) brings its own command entries, receipts and rollback included, and the cut-over needs all 13 commands passing their current tests. The last five need the language tools listed above.
2. Layout as writer implementation: today layout is one portable model (`entaxis-ui-layout`, `entaxis-ui-placement`, `entaxis-ui-fitting`, `entaxis-ui-graph`) checked against shared fixtures; `check-model` and `optimize` run on `entaxis-ui-graph`, and the CLI's `optimize` and `hill-climb` search the fitting grid. A separate layout in each writer can give each target different geometry and loses those searches. The owner decided on 2026-12-17 (org adr-0017, replacing adr-0008's layout per writer) that layout stays one portable model held to the existing fixtures, and then (org adr-0040, "cir/1 library") that this model is a library: Layout, placement, fitting and graph layout, with the searches behind `optimize` and `hill-climb`, are the Rust library `ui-layout` in writers/layout (org decision `adr-0040`, which replaces `adr-0017`). cir-read-rust reads it into cir/1, cir's writers carry it to every target, and spec units call its functions as built-ins. Its tests are the 0.6.x fixtures, examples and system scenarios; its remaining differences from 0.6.x are listed in writers/layout/README.md.
3. Phase 5 names "interactive web" only. Parity there covers autosave, creation, inline edits, the edit model, the direct HTTP client, sessions and the signed form, the reply choices, keyboard and RTL behavior and accessibility names.
4. Phases 2-3 compare output on fixtures. The ledger extends the comparison to every check.

## Parked feature work

The freeze of the old format stops runner work begun on 2026-12-13: sharing development updates between open browser tabs. Its uncommitted changes to `runner/assets/dev.js`, `runner/assets/live.js`, `runner/entaxis-ui-runner.spec` and `runner/replay-test.mjs` over commit 8f0fe55 are kept as the `worktree` archive `eui-live-tabs` of this repository's managed worktrees. Never prune that archive. When runner work resumes after phase 5, apply its `dirty.patch` to 8f0fe55 and carry the behavior into the runner provider.

# Entaxis UI

A private experiment in building portable views in Entaxis. The [same chapter definition](spec/entaxis-ui.spec) describes the link in the tutorial, its [headless observation](records/chapter/observation.json) and the input to a SwiftUI navigation link. The [lending example](examples/library/README.md) connects two browser sessions to one authoritative Entaxis system.

[Complete tutorial pages](records/pages.md) · [Linux reader](targets/linux/README.md) · [Design](entaxis-ui.md) · [Conformance and limits](records/review.md) · [Existing consumers and migration](records/migration.md)

## Try a complete page

The [page layout](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/tutorial/page.spec#L16-L52)
controls the overview, chapter columns, card grids and compact navigation in the browser and
Qt Widgets. Use a tutorial clone containing [62f684a](https://github.com/entaxis/tutorial/tree/62f684aad1b2c7af6b49b6d3d103f7353752e14d).
The two repositories share the same [typed page vocabulary](spec/entaxis-ui/page.spec).
The verification task compares those files before building.

```sh
slot --here task pages:build
slot --here task pages:book
build/pages/entaxis-pages build/pages/book/build/pages.json
```

The Linux build requires g++, pkg-config and Qt 6 Widgets. The full check uses those tools and
the browser dependencies below. `task pages:check` also changes one grid definition in a scratch
copy and measures the result in both targets.

## Try the chapter

Use an isolated checkout on Linux x86-64. The Taskfile expects Task v3, Git, standard GNU tools, the release directory and a tutorial clone containing [8228cd1](https://github.com/entaxis/tutorial/tree/8228cd133f7d1648acb6614101492634c59996da). The archive is read from the object database. Its branch and uncommitted changes are irrelevant.

```sh
slot --here task build
cat build/first/chapter.html
cat build/first/observation.json
```

The build produces two copies and compares them, including the native source files. Each manifest gives the definition digests, resolved theme digest, versions, capabilities and asset checksums. The source map lives beside it so line numbers can move without changing UI identity.

## Run the examples

- [Tutorial](examples/tutorial/README.md) · `slot --here task pilot:build EDITION=portable` builds the complete private copy. Open `build/pilot/portable/site/index.html`. Use `EDITION=baseline` for the original card and stylesheet.
- [Layout](records/layout.md) · `slot --here task layout:check` renders the geometry fixtures. Open `build/layout/site/index.html`.
- [Two readers](examples/library/README.md) · After installing the browser dependencies with the full check below, run `CHROMIUM_PATH=/usr/bin/brave slot --here task library:demo` on a graphical desktop. Borrow in the first window, then the second. Close both to stop the fixture.
- [SwiftUI](targets/swiftui/README.md) · The generated package is in `build/first/swift`. Native execution is deferred until the repository is public.

## Reproduce the checks

```sh
slot --here --timeout 30m task check
```

The full run also needs `patch`, Node, npm, a local Chromium-family browser and the legacy release. The tutorial suite installs its pinned Playwright, axe-core and Chromium headless shell into local caches. Use `slot --here task portable` for the Entaxis fixtures alone. In other environments the Task tasks themselves have no dependency on the workspace scheduler.

Override paths with Task variables. Release paths point to unpacked archives with their original `release.json` and catalog.

- `RELEASE` defaults to `~/.cache/entaxis-ui/entaxis-0.6.2-x86_64-unknown-linux-gnu`. Use the [0.6.2 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.6.2%2Bzigcore.69c78ee6.zigrealize.534686b4.systems.7a7f6539). The Linux archive has SHA-256 `07922f64ff5c68c628863c37aff5906e9aec646dea526fa23b5cc818c8543bb3`.
- `LEGACY` defaults to `~/entaxis/entaxis/dist/entaxis-0.3.0-x86_64-unknown-linux-gnu`. Use the [0.3.0 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.3.0%2Bcore.f02aa549.systems.6928f15d). The Linux archive has SHA-256 `13d00b9610517e5333a7cb04fb45c2dae6d61cc36f5497021c121bf73370c7cf`.
- `TUTORIAL` defaults to `~/entaxis/tutorial`. `UX_TOOL` defaults to `~/.cache/entaxis-ui/ux-tool`.

## Author a view

Use a typed `UiDefinition` with explicit node IDs, child order and references to permitted fields. The [chapter and offer](spec/entaxis-ui.spec) show the two contracts. The [portable examples](fixtures/portable.spec) show expansion, slots, named translations, keys, reordering and invalid input.

1. Call `eui_compile(definition, target)`. Resolve any findings before emission. Unsupported profiles and features produce UI401.
2. Pass the program, a public `UiSnapshot` and `eui_empty()` or the last valid tree to `eui_project`. Inspect the returned findings before replacing the view. Invalid input retains the prior tree.
3. For measured layout, pass the group path, frame, resolved lengths and intrinsic measurements to `eui_place_group`. The [layout notes](records/layout.md) describe measurement requests and breakpoints.
4. Use the typed chapter or lending adapter for the supported targets. The application owns the route registry and session. Renderers only receive the public projection.

### Edit one binding

Run `slot --here task inspect` for the current source revision and IDs. Save this request with that revision as `build/edit.json`.

```json
{
  "baseRevision": "sha256:<revision from inspect>",
  "component": "ChapterLink",
  "node": "lead",
  "property": "text",
  "binding": "c.minutes"
}
```

`slot --here task preview EDIT=build/edit.json` shows the change from the lead to the reading time across every card. `slot --here task apply EDIT=build/edit.json` writes that one checked binding. A stale base or ambiguous mapping fails with UI501. The same binding produces an empty change list. A changed definition needs a new review of the affected fixtures and records. There is no automatic update of reviewed output.

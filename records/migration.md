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

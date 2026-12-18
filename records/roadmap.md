# UI boundaries and open work

Use the [product roadmap](../roadmap.spec) for ownership and delivery order. These
notes describe existing behavior and its limits. Close an item with a link to a
passing example and the limits of that example. Keep application records, service
addresses and test data with the consumer. [Migration decisions](migration.md)
record what existing callers need to keep working.

## Ownership

- **Entaxis Core** owns language semantics, finite input domains, execution,
  model checking, exploration, derivation, scoring and optimization. Put
  `explore.inputs` on the system owning an operation. Use lists for constrained
  tuples and maps for independent choices. Inputs derived before search are fixed.
  Guards decide whether a choice applies in each state. Keep accepted state
  transitions, explicit refusals and unvisited targets separate.
- **Portable UI** owns component identity and composition, screens, navigation
  intent, controls, input policies, accessible state, commands, view bindings,
  typed measurement trees, KPI definitions, invariants and tunable choices.
  A headless test must be able to evaluate these without a browser or a server.
  A logical action can bind to an owner operation. The owner still enforces it.
- **Targets** translate intent and collect evidence. Web owns HTML, CSS, browser
  focus, DOM geometry, paint timing, browser journeys and screenshots. Native
  targets use native controls and measurements. An unsupported measurement is
  unavailable. Zero is a measured value. Report unsupported interactions as gaps.
- **Developer tools** join the Core run, source revision, target evidence and
  review in UI Studio. The inspector runs in a browser. Its scoring policy should
  produce the same result from the same observation on every host.
- **Entaxis Web** is the web application framework in this repository. It builds on UI
  and its web target. First reuse the catalog and Realize for HTTP, hosting and
  persistence. Keep route matching and history, session lifecycle, browser
  transport, cache policy, live delivery, deployment and service integration
  there. The application supplies its contracts, authorization, domain rules,
  isolated fixture and independent owner readback.

## Evidence of progress

The [static publication review](interactions.md#static-publications) measures
generated files at declared viewports. [The browser fixture](../runner/static-test.mjs)
checks hidden controls after activation, keyboard scrolling, clipping, occlusion,
responsive alternatives and an independent stylesheet trial. The local Evolve
projection supports design experiments. Recheck any selected change against
the complete browser plan before adoption.

The static publication review from `eb57c23` adds two browser adapters and
one fixture. The [boundary check](../ui-proof.spec) counts all 52 tracked host files
after retiring the Go Studio test and limits the three imports separately. The policy runs in
[Studio analysis](../studio/analysis/entaxis-ui-static.spec). The v0.1.0 release
had nine Go files totaling 58,259 bytes. Moving SDK and starter path selection
into Entaxis reduced the limit to 58,146 bytes. The Studio plan and logical
source archive lowered the ceiling to 57,503 bytes across nine files. The checked
command and Studio plans reduced that to 45,700 bytes across eight files.
The [standalone page checks](../ui-exercise/page.spec) reduced it to 42,051 bytes.
The [gallery gate](../ui-gallery.spec) brought it to 39,897 bytes.
The [command host changes](migration.md#command-host-on-entaxis-072) reduced it
to 37,620 bytes in seven files. Moving [manifest handling](migration.md#command-host-on-entaxis-073)
and installed publication cases into Entaxis lowered that to 35,348 bytes
in six files. The [stylesheet and runtime commands](../3-web/entaxis-ui-command/distribution.spec)
lowered that ceiling to 35,032 bytes. Five launcher files use 30,450 bytes and one test uses 4,582.
The source gate caps both separately.

Use [KPI history](interactions.md#kpi-history) to establish a baseline and
test a proposed change on matching samples. Report the affected scopes,
unchanged measures, regressions and missing coverage along with the gains.
Track correctness and independent owner readback separately from layout
or timing. A successful response by itself cannot establish a durable
effect. Require a reviewed inventory of supported and retired operations
before claiming an existing application can be replaced.

Keep reusable behavior in this library or its targets. Add a consumer
declaration only for information that cannot be derived from its
components, contracts and owner policies. Exercise a second consumer
before requiring an application to supply a new adapter.

## Host migration

The [one-package check](../ui-install.spec) requires a fresh Chromium observation
for the [Linux installation](../DEVELOPMENT.md#check-a-standalone-installation).
The starter uses the native pair, two engines, three catalog sources and two
notices. The preview starts with one project file and no global Entaxis settings.
The check covers startup, reload, a failed edit and recovery. The optional
catalog client and signed applications have separate checks.

[Commands.plan](../3-web/entaxis-ui-command.spec) selects the
[Studio inputs and commands](../3-web/entaxis-ui-command/distribution.spec).
Studio builds in its own package closure. Only a live preview can add a second
closure for a publisher in a different package. Offline reviews return no
server arguments. Project metadata and local directories stay in the launcher.

[Studio discovery](../studio/analysis/entaxis-ui-discovery.spec) selects a suite and its
package closure. The `automatic` query accepts only one eligible suite. A model
with no suite or multiple choices gets an explicit diagnostic. The `suites`
query remains available to pickers. With `archive=true`, discovery assigns the browser's logical
filenames in declaration order. The host checks for duplicate names and authorizes
each read under its permitted roots. The [offline packer](../studio/web/entaxis-ui-offline.spec) checks the
interpreter, follows the starter and listing imports and selects live policies. Go still
launches the tools, checks filesystem access, frames local script files and publishes outputs.
The [command checks](../ui-exercise.spec) use a Core observation, a checked plan and a
real execution with an empty PATH. A Core gate derives its checks from the gallery
examples. Each check observes the installed command rendering one isolated project
and records its output digest. [Result scenarios](../ui-results.spec) check
the reports independently. [Studio verification](../ui-studio.spec) checks
the private output and the browser on the same fixtures, including an independent
read after refusal. It runs the existing target tests. No browser code moved into
the portable packages. See [the reproduction steps](../DEVELOPMENT.md#exercise-the-installed-command).

The 0.7.2 Linux host can obtain raw arguments via `boundary::args` in a quiet
process. Named CLI bindings still refuse flags both in the interpreter and in
native lowering. The file host needs exclusive creation, mode selection,
link checks, directory replacement and rollback. `machine-sys` refuses
`spawn` with ES503. Keeping the existing flag decoder and process lifecycle
avoids a second command grammar or an unverified replacement for those operations.

[The source gate](../ui-proof.spec) measures all remaining Go files and bytes, including
tests. The `spec-host` item in the plan orders their replacement and blocks Web delivery
until the command, publication, development and zero-Go checks have evidence.

## Studio jobs

Use the [published UI add-on](../README.md#build-a-page) on Entaxis 0.7.3 with the
[matching driver](exploration.md#verify-a-change-in-studio).
[Finite screens and disposable services](interactions.md#run-and-replay-stateful-interactions-in-studio)
share the local job protocol with publication checks. The browser verifies
proposals across the searched sizes and an independent 320 px viewport.
The application inventory keeps unsupported controls and bounded gaps visible.

A local IDE can start `entaxis-ui-browser studio ACTION` in the trusted
project directory. Send one JSON object on standard input. Each invocation
returns one `entaxis-ui/studio/1` summary. Set `ENTAXIS_HOME` to the release
and keep the same CLI and driver on PATH across invocations.

| Action | Request | Result |
| --- | --- | --- |
| `inspect` | `{}` | Current revision and any matching job |
| `run` | `{"revision":"…"}` | A new job or the existing active job |
| `status` | `{}` | Latest status, including stale or interrupted work |
| `replay` | `{"revision":"…","id":"…"}` | A fresh run of the last matching terminal job |

[LocalJob](../studio/analysis/entaxis-ui-jobs.spec) decides when to start,
when a result is incomplete and which KPI units and directions apply.
The [Web host](../targets/web/static-review.mjs) owns process launch, browser
access and private local receipts. An atomic claim prevents two workers
from starting on the same previous job. The worker survives a client restart.
A lost worker requires explicit retry. A source change requires inspection
and a new run. Replay uses a fresh browser and, for Shelf, a new empty journal.

Publication jobs report clean output build time, maximum page load time,
scrolling and body height. Clean build time covers one CLI build into a
fresh directory. Tool binaries and filesystem caches can be warm.
Stateful jobs report the observed controls, states, submissions and refusals.
Studio builds with Books also report finite-screen walk and step counts
across viewports, blocked walks and maximum reach in pixels. A missing
reading suppresses the peak. Repeated visits stay separate from the
distinct keyboard paths. The detailed trace stays in Studio.
The IDE can compare counts and numeric measurements and open reported
workspace-relative `.spec` locations. An unlocated failure has an empty name
and line zero. Values, credentials, screenshots and browser logs stay out
of the summary. Only Studio can approve a proposal.

To check the unpacked add-on, set `ENTAXIS_HOME` to the matching runtime
and run `node runner/review.mjs --stateful build/studio-test` in the matching
UI checkout with the browser dependencies available. This uses the installed
commands, browser driver and sample files. For a source build, append
`"$PWD/build/entaxis-ui"` to stage the SDK from the checkout instead.
This covers the Studio controls,
the IDE job interface, stale and competing requests, interruption, two
refusals and independent readback after restart. The screen target requires
a finite model. The served test uses the packaged Shelf owner exclusively.

## Open compatibility checks

1. **Extend portability.** [Books](interactions.md#one-screen-on-web-and-headless)
   compares a finite public model on Headless and Web. Preserve the same component
   identities and action checks for live reads and server-sorted collections.
   Record target-only gaps. Move any policy that examines HTML selectors out
   of portable packages. Require an adapter test for each new target signal.
2. **Separate web runtime responsibilities.** Inventory the catalog browser
   application writer, the declared HTTP adapter, client navigation and the
   disposable host. Keep reusable web behavior in [Entaxis Web](../3-web/).
   Review extraction separately under the [product plan](../roadmap.spec). Migrate one read,
   one guarded submit and one fresh readback with rollback. Leave existing
   callers working until parity is demonstrated. [Record confirmation](interactions.md#confirming-saved-records)
   now checks declared create and edit associations, including
   [replacement of child records](interactions.md#replacing-child-records).
   Track conditional writes and owner revision checks, list-only owners,
   write-only values, owner-specific transformations, eventual consistency
   and restart durability separately. Preserve the draft on ambiguous saves.
3. **Cover more journeys.** Derive from owner operations and the same component
   policies used to render. [Served catalog apps](interactions.md#served-catalog-apps)
   can sequence explicitly selected buttons, text and choices, with projected
   owner assertions. Row and context selection still need bound fixtures.
   [Required fields](interactions.md#required-fields)
   cover blank forms and isolated omissions through direct, row, tab and
   nested dialog actions. [Disposable record editors](interactions.md#disposable-record-editors)
   derive fresh identities, conflicts, exact patches and separate form
   measurements for direct row dialogs. Extend this to parent-scoped rows,
   choice prerequisites, conditional groups and recovery after navigation.
   [JSX form components](interactions.md#jsx-form-components)
   supply text and label controls for rendering and exploration.
   [Autosaving JSX groups](interactions.md#autosaving-jsx-groups) add
   bounded integers and toggles. [Shared save commands](interactions.md#shared-save-commands)
   select those groups by static owner reads. The application owns the
   fixture model and the service owns write permissions and state changes.
   Extend composition to choices, write-only
   secrets and conditional groups. Keep owner formats in the application library.
   [Autosaves](interactions.md#autosaving-forms) cover binary configurations,
   directed single-field changes and invalid integer drafts. Dev replays
   the recorded change and tracks remaining transitions down to the field.
   Extend those checks to conditional controls and competing writers. The
   [coverage history](interactions.md#kpi-history) keeps pending combinations
   visible for the same inventory. [Collection journeys](interactions.md#collection-journeys)
   cover flat creation and confirmed removal on an isolated owner.
   [Creation drafts](interactions.md#creating-records-with-optional-fields)
   cover supplied and omitted controls, including refused submissions. Extend them
   to dependent choices, conditional or tabbed forms, updates, paging and
   deletion refusals. Add file controls and asynchronous changes. Show which cases are
   structural, model-executed, browser-executed or verified by the owner.
   Keep the isolated owner and session fixture opt-in. Never replay a write
   against a developer's open application.
4. **Extend measurement coverage.** [Compact drawers](interactions.md#responsive-navigation)
   check entry and focus return. [Filters and secondary row actions](interactions.md#compact-filters-and-row-actions)
   check resizing, history, keyboard navigation and focus after a confirmed or
   cancelled action. [Static discovery](exploration.md) now checks individual
   disclosures, tabs, local fragments and described tooltips. Extend this to
   multi-step activation paths, dynamically replaced nodes and more input
   modes. Record first usable interaction, component
   render intervals, lazy content readiness and focus reachability after scroll.
   Retain viewport, target, units, direction, sample count and missing values.
   Distinguish a walk over measured states from visiting a running application.
   [Finite screens](interactions.md#run-and-replay-stateful-interactions-in-studio)
   now replay seeded keyboard walks in the browser and compare each visit.
   Extend this to disposable service fixtures with a reset between walks,
   verified writes and an independent read after each accepted change.
5. **Improve proposals.** [Graph search](graph-layout.md) fits a labelled grid
   to an available width. [Studio](scenarios.md#tunable-layouts-and-components)
   compares approved component measurements and images for each viewport.
   The offline browser driver replays proposed CSS against the source publication.
   Connecting that independent run to a one-click review remains open.
   [Theme search](authoring.md#theme-search) explores
   the kit's finite choices. It checks token contrast and layout constraints.
   The target still needs to measure the rendered components and compare
   all matching nodes and viewport samples.
   Reject lost controls and new violations before ranking a change. Include
   the failing trace, affected screenshot, source diff and reversible acceptance.
   Recheck after application. Track handwritten consumer files as a lower-is-better
   project KPI. Move repeated adapters into the owning library.
6. **Retire the Go host.** Use the [ordered host checks](../roadmap.spec)
   for each replacement. Preserve a single developer command
   and the existing zero-framework static output path. Support raw target
   assets in dev builds before moving the navigation emitter into separate
   files. The dev source reader currently rejects these inputs.

7. **Run programs in the page.** The [run host](run-host-design.md) runs a
   declared program on entaxis-host's page host in a page that ui-web writes. It
   shows the run's status, output and exit, gives Start and Stop, and sends
   chosen uses to the run instead of the origin. The browser tests B1, B3, B4,
   CSP and the refusals pass for a compiled program. Open, each by name:
   - B2, a cir/1 program, needs cir's pin of cir-run-web to link
     entaxis-host 0313f7f (`host-mismatch` until then) and cir's echo
     fixture (CIR-1).
   - B5, the todo console against a todo service in the page, needs the
     runner's service main (SPEC-1) and record collections in the page host
     (HOST-4).
   - spec's deploy proxy sends no isolation headers (SPEC-3).
   - A secret bound to a page run is refused once spec has its secret type
     (B14).
   - The host drops the bytes it holds at a run's end (HOST-7).
   - A writer of another target refuses the `Program` form by name when it
     exists.

See [scenario tooling](scenarios.md) and [interaction evidence](interactions.md)
for implemented interfaces and current proof boundaries.

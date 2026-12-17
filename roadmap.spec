/// Entaxis UI | architecture and delivery plan | 2026-12-15
///
/// The entaxis-ui repository holds a portable UI library, independent targets, a web framework and
/// a development tool. A directory can have its own package, public contract and tests long before
/// it needs its own repository. The direction is approved. The distribution names are candidates. A
/// future scenario is missing evidence until it runs. The roadmap grants no release, extraction or
/// approval.
///
/// What an application author gets
///
/// The following distribution is planned. Install @entaxis/web with npm or Yarn. A local
/// entaxis-web dev command opens the app and UI Studio, watches its specifications and reloads the
/// affected views. entaxis-web build produces deployable files. A pinned CDN build supplies the
/// browser runtime. The default browser build has zero third-party runtime dependencies. Local
/// source, builds, history and approvals require a local host. The package name is a candidate.
///
/// A consumer writes a page, its own components and the bindings to its systems in .spec. JSX in
/// component declarations is an authoring form. The compiler preserves component identity and
/// source locations when it expands a declaration. Studio can jump from a rendered control to the
/// declaration and show every other use. Application vocabulary, data policies, permissions and
/// command outcomes stay with the application and its service owners. A generic Field knows how to
/// display a validation failure. The owner decides whether a particular value is acceptable.
///
/// Project boundaries inside entaxis-ui
///
/// 0-spec/ defines typed components, layout, state, actions, read and command ports, accessibility
/// semantics, constraints, tunables, units, observations and target capabilities. One checked tree
/// preserves instance paths and reusable definitions. The same state transitions drive interactive
/// targets and headless exploration. Every unsupported capability needs a diagnostic naming the
/// component and target.
///
/// 1-kit/ uses 0-spec. It provides layouts, tokens, themes, inputs, forms, collections, navigation
/// and feedback. A compound component expands to ordinary checked nodes. Its invariants, examples
/// and search bounds follow the component into every app.
///
/// 2-headless/ and 2-web/ each consume 0-spec. Headless checks transitions, outcomes and bounded
/// reachability. Web emits semantic HTML and CSS, adds interactions when required and observes the
/// DOM, focus, layout, timing and screenshots. Static pages compile before the first request.
/// Headless cannot certify browser visibility. 2-qt/, 2-swift/ and 2-tui/ own their respective
/// platform mappings. Optional 2-web-react/ and 2-web-vue/ are adapters for applications that
/// already use those hosts. Share web mappings as a library if needed. Keep both out of default
/// builds.
///
/// 3-web/ is the framework. Its runtime assembles 1-kit and 2-web with routing, URL history,
/// loading, caching, sessions, declared HTTP transport, live updates and hosting. The service owns
/// authentication, authorization and durable writes. The web target can render a control without
/// importing any of those facilities. The development entry point wires Studio to targets and host
/// capabilities. The production entry point cannot import Studio or an IDE.
///
/// studio/ owns the target-independent inspection and experiment operations. Its standalone view
/// uses 1-kit and 2-web. It can inspect a Qt run through the same observation contract. Keep its
/// operations free of browser and IDE imports. The SDK distribution includes Studio on demand. A
/// developer needs no second app.
///
/// Development contract
///
/// The CLI, standalone view and IDE call the same versioned operations. Inspect returns the
/// component catalog, source links, page tree and target capabilities. Run records a revision,
/// target, fixture, seed, bounds, observations and trace. Compare requires matching measurement
/// definitions and profiles. Propose returns a source diff, affected instances and evidence.
/// Approval belongs to the host. A stale revision invalidates the proposal. Each operation works
/// without a graphical interface.
///
/// For example, a collection should retain the selected row when sorted. The kit states the
/// invariant. The app supplies the stable row identity. The target emits focus and selection
/// observations. Entaxis Web maintains the live subscription. Studio replays the failing action and
/// links the instance to the source. The IDE presents the change for review. Each behavior has one
/// owner.
///
/// Entaxis IDE owns files, history, agent jobs, review and integration. Share typed operations and
/// results now. First read them in Run, Verify and Metrics with links to the component source.
/// Later present Studio as an IDE workspace using the same operations. Keep standalone access. The
/// current IDE uses its own translator (ide/docs/ui.md). Copying the current runner would bring its
/// html import and browser scripts along. An IDE extension point still needs a compatibility proof.
///
/// Source and ownership
///
/// Every authored file in the new projects, including CLI behavior, tests, packaging rules and
/// Studio, is .spec. No foreign programs embedded in strings. Emit manifests, binaries and target
/// assets only as build outputs. First prove how to package the pinned Entaxis toolchain and invoke
/// the dev host on a clean machine. A missing host facility stays an explicit gap. Record the
/// smallest failing spec, its expected result and the responsible layer. Ask the owner before
/// forwarding any language gap to Core. Use no local substitute for a missing API.
///
/// Current source boundaries
///
/// 0-spec and 1-kit check without the catalog. 2-headless and 2-web read the portable packages
/// independently. The latter uses the catalog HTML vocabulary. 3-web owns the starter, default
/// theme selection and the combination of consumer and kit declarations. studio/analysis checks
/// without a target. studio/web imports HTML and the existing browser adapters. The numbered
/// directories and studio contain only .spec. Run @ui-proof/projects to inspect each root, part and
/// import. The current 3-web publication still calls the existing web stylesheet emitters. Moving
/// the HTML expected by the escaping test to fixtures accounts for one fewer measured literal. No
/// target implementation was retired by this move.
///
/// The Commands system in 3-web selects the project, model, publication and invocation before
/// loading any consumer declarations. The command package declares the SDK roots and the nine files
/// in the standalone starter check. Install.one-package checks the live receipt in the integration
/// suite. The Linux package compiles plan and publish into one Entaxis executable. A source build
/// can run those entries through the interpreter. Both receive typed arguments. The launcher checks
/// its pinned companion and cannot silently switch implementations. Core 0.7.2 rejects a named flag
/// in run and native lowering despite decision B898. Keep flag decoding in the launcher until the
/// same command line executes through Entaxis. The embedded CLI.txt reference makes help available
/// before the release or a writable working directory is available. The 2-web entaxis-ui-sheet
/// package scopes pages and links an optional project stylesheet.
///
/// Commands.publish accepts only an unoccupied destination and receipt, or an unchanged managed
/// directory with its regular receipt. Keep the public and Studio receipts separate. The host
/// observes file types without following links and verifies the fingerprint. Exclusive creation,
/// same-filesystem staging and rollback of the directory and receipt require file operations beyond
/// the 0.7.2 boundary. Keep those guarantees when migrating the remaining file host.
///
/// The Studio command plan names the build and serve arguments and required SDK files. The Go
/// launcher still handles file and process access, publication, development host startup and
/// browser script framing. Entaxis selects the default suite and the scenario, traverses imports
/// and assigns logical names to the project sources. Runtime.bundle checks interpreter integrity,
/// selects public or private content and names the script and binding. Its world uses trusted SDK
/// sources. Studio keeps consumer file access confined to checked roots. Exercise each path before
/// removing its host code. Track all Go files and bytes, including tests, toward zero. Keep sample
/// operations in fixtures.
///
/// The repository checks use Core observers and checked adapter plans. ui-exercise runs the
/// installed command on public inputs, including a new project, failed imports, theme repair,
/// external styles and preservation of manual edits. ui-results checks the published files, form
/// outcomes and fit model. ui-studio runs the browser tests and checks private output, access modes
/// and refusal to replace a changed file. The Linux tests use cp, cmp, ln and stat. Core 0.7.2
/// fs_stat does not report permission bits. Track launcher and test bytes independently.
///
/// On Linux x86_64 the unchanged website at 8f0fe55 produced 24 identical files totaling 3,276,683
/// bytes in three new output directories. With the 0.6.2 toolchain and a prebuilt CLI, elapsed
/// times including scheduling were 267, 279 and 273 ms. These are local observations, unsuitable as
/// portable limits.
///
/// With the 0.7.2 release, the browser interpreter comes from the same distribution as both
/// commands. Compare ordinary and playground builds separately. The starter remains HTML and CSS
/// only. The optional compressed interpreter grew from 4,135,795 to 4,142,594 bytes. Track its
/// weight and the clean build time separately from the rendered pages. The 0.7.3 interpreter weighs
/// 4,175,593 bytes. Local publication jobs now measure a fresh output build in ms. ReviewPlan
/// records each application site separately. A composed surface can have a checked editor while
/// other actions still need owner grants. Keep the pending count in every comparison.
///
/// Where the direction and evidence live
///
/// entaxis/org owns the mission in spec/purpose.spec and cross-project constraints in
/// spec/goals.spec. Its spec/portfolio.spec proposal links the stable product ID, user outcome,
/// accountable owner, measure, current home and local plan. Record a proposed extraction there with
/// its reason, destination, evidence, decision and rollback. Update spec/entaxis.spec and
/// spec/layout.spec only after a real move. Repository moves and publication remain separate owner
/// decisions.
///
/// For example, the portfolio can keep the ID entaxis-web when its home changes from
/// entaxis-ui/3-web to a separate repository. The public package name and consumer imports stay
/// stable. An extraction should solve an observed ownership or release problem. A new renderer
/// alone needs only a new target directory.
///
/// This plan orders the work. records/roadmap.md describes implementation evidence and limits. The
/// IDE can present the frontier, outstanding evidence and approvals. Run records and measure
/// history determine progress. Link by plan ID and revision. Keep a single list of work. The
/// systems catalog's EntaxisPlan example is a reference for the model. Consumer-specific plans stay
/// with consumers. Compare like revisions, targets, environments, viewports, seeds and data
/// profiles. Keep demo, isolated served and live evidence separate. Missing data stays unknown.
/// Share aggregate outcomes and evidence IDs. Keep customer data and captures local.
///
/// Catalog migration
///
/// systems-ui.spec assigns the catalog's presentation responsibilities and derives direct callers
/// from the loaded world. The UI library supersedes the existing UI authoring and rendering paths
/// in systems. Keep shared protocols, standards, domain systems and their scenario semantics in
/// place. Migrate each caller from a clean comparison, including consumers outside the catalog. No
/// import count authorizes retirement. Avoid a dependency from systems into the development tools.
///
/// Move to Entaxis Spec
///
/// Org decision adr-0008 of 2026-12-17 moves entaxis-ui to Entaxis Spec in phases. From that date
/// an owner session in the workspace carries the migration and sends its decisions to org. The
/// epics below describe the 0.6.x line, which gets fixes and release maintenance only. New work
/// follows the phases and package classes in records/migration.md, not new epics here.
///
/// How to inspect progress with Entaxis 0.7.3
///
/// Use the same run home for each invocation. Start at the repository root with staged paths.
/// Select the release catalog with -w <release>/systems/specs. Add -w 0-spec -w 1-kit -w 2-web -w
/// 2-headless -w 3-web -w studio -w runner -w targets -w fixtures -w examples/books -w
/// website/hello/index.spec -w ui-proof.spec -w systems-ui.spec -w roadmap.spec. Select the
/// closures ui-proof, systems-ui, ui-composition-checks, ui-action-checks and entaxis-ui-plan. Test
/// ui-proof/Boundary, ui-proof/Contract, entaxis-ui-offline/Runtime, ui-composition-checks/Library,
/// ui-action-checks/Inventory and entaxis-ui-plan/UiPlan. After the isolated browser run, add -w
/// ui-install.spec and --closure ui-install to include the checked receipt in the plan. Run test
/// --system ui-install/Install --full. After the Books browser run include -w ui-preview.spec -w
/// ui-screen.spec --closure ui-screen and test ui-screen/Screen. After the command checks add -w
/// ui-results.spec --closure ui-results and test ui-results/Commands. Keep these inputs for the
/// frontier. Inspect query @ui-proof/inventory. For systems-ui/Inventory and query
/// @systems-ui/map-ui use the complete systems checkout with -w <checkout>/specs -w systems-ui.spec
/// and no closure. Read frontier --plan entaxis-ui-plan/UiPlan --gaps
/// <release>/systems/docs/gaps.yaml with --run <run-home>/.entaxis-run and the same closures. Keep
/// current catalog evidence separate from the release pin. These plans and checks are independent
/// of application publications.
package entaxis-ui-plan;
layer world;
use planning;

/// The work needed to deliver the portable library, Entaxis Web and UI Studio.
domain ui-products within planning::planning;

/// Ordered delivery and proof obligations, including the migration of catalog UI.
#[extends(planning::Plan), domain(ui-products)]
system UiPlan {
    params {
        title = "Entaxis UI, Entaxis Web and UI Studio";
        vision: String = "Define a working screen once, render it on independent targets and \
            improve it from reproducible observations without adding consumer glue.";
        purpose: String = "Ship web apps with one dependency and keep UI semantics portable.";
        intent: String = "Keep the projects together, write only .spec and obtain the owner's \
            permission before taking a language gap to the Core maintainer.";
        goals = [
            {
                id: "succession",
                title: "Keep one supported UI implementation for each capability",
                measures: ["unclassified", "parity"],
            },
            {
                id: "portable",
                title: "Preserve behavior across targets",
                measures: ["parity", "violations"],
            },
            {
                id: "adoption",
                title: "One dependency and no consumer integration code",
                measures: [
                    "dependencies",
                    "browser-deps",
                    "glue",
                    "foreign",
                    "go-files",
                    "go-bytes",
                    "embedded",
                    "clean-build",
                ],
            },
            {
                id: "evolution",
                title: "Make each proposed improvement independently reproducible",
                measures: ["coverage", "replay", "violations"],
            },
        ];
        measures = [
            {
                id: "unclassified",
                title: "Unassigned catalog component providers and UI families",
                better: "lower",
                target: 0,
                reads: "systems-ui/Inventory.unclassified",
            },
            {
                id: "parity",
                title: "Passing required scenario and target pairs divided by all required pairs",
                better: "higher",
                target: 1,
            },
            {
                id: "violations",
                title: "Reachable invariant failures per declared profile",
                better: "lower",
                target: 0,
            },
            {
                id: "dependencies",
                title: "Direct dependencies for a new default web consumer",
                target: 1,
            },
            {
                id: "glue",
                title: "Handwritten integration files in the consumer",
                better: "lower",
                target: 0,
            },
            {
                id: "browser-deps",
                title: "Third-party runtime dependencies shipped by the default web target",
                better: "lower",
                target: 0,
            },
            {
                id: "foreign",
                title: "Handwritten implementation and check files in legacy host languages",
                baseline: "51 tracked files at 8f0fe55 including site and fixtures",
                reads: "ui-proof/Boundary.foreign_files",
                better: "lower",
                target: 0,
            },
            {
                id: "go-files",
                title: "Remaining Go files in the SDK and its tests",
                baseline: "10 tracked files at 5730b00",
                reads: "ui-proof/Boundary.go_files",
                better: "lower",
                target: 0,
            },
            {
                id: "go-bytes",
                title: "Remaining Go source including tests",
                baseline: "62262 bytes at 5730b00",
                unit: "bytes",
                reads: "ui-proof/Boundary.go_bytes",
                better: "lower",
                target: 0,
            },
            {
                id: "embedded",
                title: "Foreign-code literals detected in measured framework packages",
                baseline: "22 literals at 8f0fe55 including examples",
                reads: "ui-proof/Boundary.foreign_strings",
                better: "lower",
                target: 0,
            },
            {
                id: "clean-build",
                title: "Median clean frontend build time on the same host and input",
                unit: "ms",
                better: "lower",
            },
            {
                id: "coverage",
                title: "Exercised declared interactions divided by all declared interactions",
                better: "higher",
                target: 1,
            },
            {
                id: "replay",
                title: "Accepted proposals reproduced from their original baseline and seed",
                measure: "Share of all accepted proposals",
                better: "higher",
                target: 1,
            },
        ];
        milestones = [
            {
                id: "boundary",
                title: "Prove the source and host boundary",
                acceptance: "A minimal package starts a .spec dev workflow from one \
                    installation. The import graph and existing sources are inventoried.",
                moves: ["foreign", "embedded", "dependencies", "unclassified"],
            },
            {
                id: "screen",
                title: "Prove one interactive screen",
                acceptance: "One checked JSX page drives headless and browser scenarios.",
                moves: ["parity", "violations", "glue"],
            },
            {
                id: "product",
                title: "Run, measure and improve an app",
                acceptance: "A consumer can develop and ship the app without a separate IDE. The \
                    IDE can inspect the same run.",
                moves: ["coverage", "replay", "clean-build", "violations", "browser-deps"],
            },
            {
                id: "independence",
                title: "Prove independence before deciding on repository changes",
                acceptance: "One native target and two independent consumers exercise the \
                    published contract. The owner reviews each extraction separately.",
                moves: ["parity", "glue", "foreign"],
            },
        ];
        items = [
            {
                id: "ownership",
                kind: "epic",
                milestone: "boundary",
                title: "Classify the existing packages, assets, launchers and tests",
                summary: "Map author, page, surface, kit, runner and each target to an owner. \
                    Bound tracked host files and foreign code in the static graph. Detect \
                    imports that break the layer order, misplaced roots and parts, and \
                    unclassified paths.",
                scenarios: [
                    "ui-proof/Boundary#source-and-imports",
                    "ui-proof/Boundary#projects",
                    "ui-proof/Boundary#reject-crossings",
                ],
            },
            {
                id: "catalog",
                kind: "epic",
                milestone: "boundary",
                title: "Identify the catalog providers, consumers and comparison criteria",
                scenarios: [
                    "systems-ui/Inventory#catalog-inventory",
                    "systems-ui/Inventory#visible-new-provider",
                ],
            },
            {
                id: "host",
                kind: "epic",
                milestone: "boundary",
                depends: ["ownership"],
                title: "Prove the one-install development host in isolation",
                summary: "A clean consumer installs a local package, builds one page, starts a \
                    local preview, changes one spec and observes reload. Identify every native \
                    tool, distribution artifact and missing capability. Test without a global \
                    Entaxis install or project-specific setup scripts.",
                scenarios: [
                    "entaxis-ui-offline/Runtime#public-sources",
                    "entaxis-ui-offline/Runtime#private-sources",
                    "entaxis-ui-offline/Runtime#invalid-runtime",
                    "ui-install/Install#one-package",
                ],
            },
            {
                id: "spec-host",
                kind: "epic",
                milestone: "boundary",
                depends: ["ownership"],
                title: "Retire the Go launcher and its tests through checked Entaxis entry points",
                summary: "Move project selection and the command interface first. Preserve \
                    confined source reads, temporary output and receipt checks before replacing \
                    publication. Then migrate preview startup, reload, browser launch and the \
                    host tests. Exercise each removal on a clean installation with an empty \
                    PATH. Keep missing host operations explicit. The SDK and its tests must \
                    reach zero Go source.",
                scenarios: [
                    "entaxis-ui-command/Commands#commands",
                    "entaxis-ui-command/Commands#model",
                    "entaxis-ui-command/Commands#studio",
                    "entaxis-ui-command/Commands#manifest",
                    "entaxis-ui-command/Commands#refusals",
                    "entaxis-ui-command/Commands#publication",
                    "entaxis-ui-offline/Runtime#public-sources",
                    "entaxis-ui-offline/Runtime#private-sources",
                    "entaxis-ui-offline/Runtime#invalid-runtime",
                    "ui-results/Commands#starter",
                    "ui-results/Commands#repair",
                    "ui-results/Commands#stylesheet",
                    "ui-results/Commands#readme",
                    "ui-results/Commands#examples",
                    "ui-results/Commands#exploration",
                    "ui-results/Commands#layouts",
                    "ui-proof/Install#commands",
                    "ui-proof/Install#safe-publication",
                    "ui-proof/Install#development",
                    "ui-proof/Install#zero-go",
                ],
            },
            {
                id: "projection",
                kind: "epic",
                milestone: "screen",
                depends: ["ownership"],
                title: "Bind JSX to an existing interactive surface",
                summary: "Check nested controls, local reads, named children and deferred views \
                    on the existing runtime contract. Forward caller elements once through \
                    nested JSX layouts. Preserve form operands and per-view IDs. Count declared \
                    actions and uploads once per occurrence in either literal or structural \
                    values. No second renderer or consumer-authored expression indexes.",
                scenarios: [
                    "ui-composition-checks/Library#page",
                    "ui-composition-checks/Library#nested-frame",
                    "ui-composition-checks/Library#included-sources",
                    "ui-composition-checks/Library#invalid",
                    "ui-action-checks/Inventory#static-actions",
                    "ui-action-checks/Inventory#structured-actions",
                    "ui-action-checks/Inventory#mixed-actions",
                    "ui-action-checks/Inventory#repeated-command",
                    "ui-action-checks/Inventory#anonymous-siblings",
                    "ui-action-checks/Inventory#action-spreads",
                    "ui-action-checks/Inventory#unknown-actions",
                    "ui-action-checks/Inventory#inherit-path",
                    "ui-action-checks/Inventory#nested-spread",
                    "ui-action-checks/Inventory#nested-actions",
                    "ui-action-checks/Inventory#computed-controls",
                    "ui-action-checks/Inventory#row-confirmation",
                    "ui-action-checks/Inventory#tab-controls",
                    "ui-action-checks/Inventory#tab-spread",
                    "ui-action-checks/Inventory#collection-spread",
                    "ui-action-checks/Inventory#tab-replaced",
                    "ui-action-checks/Inventory#edit-spread",
                ],
            },
            {
                id: "contract",
                kind: "epic",
                milestone: "screen",
                depends: ["projection"],
                title: "Unify the static and interactive definitions",
                summary: "Resolve JSX once into a typed tree and transition model. Preserve \
                    stable IDs, bindings, definition spans and instance paths. Lower the same \
                    kit form, dialog and collection to that contract. Reject unsupported actions \
                    when selecting a target. Define form, action and tab semantics independently \
                    of appearance tokens. Changing a theme must leave their behavior intact. The \
                    kit owns bounded theme exploration and checks both color modes, geometry, \
                    contrast and uniqueness before accepting a complete collection. Applications \
                    own the brief, approved recipes, stored preferences and revision history. \
                    Preserve choices nested in form fields, columns and row actions as \
                    independently measurable controls. Preserve the unique fields operand used \
                    by form composition. Let a deferred view consume a typed command receipt and \
                    resume a pending operation. Entaxis Web delivers the receipt. The \
                    application owns the status read, identity, polling bounds and completion \
                    criteria. Test acceptance followed by reload, progress, failure and \
                    independently observed completion. At 375px keep FilterBar search visible \
                    and group even two choices behind a Filters disclosure with an active count. \
                    On a book list, opening, closing and resizing must preserve the genre, \
                    author, query and URL. Check Clear, browser history and keyboard focus. Let \
                    Collection keep Edit visible and offer Delete in a keyboard-operated \
                    secondary menu. Keep the row key through sorting and confirmation. Escape or \
                    Cancel restores focus to the visible trigger without sending a command. \
                    Confirm sends once for the selected row. Reuse the declared controls and \
                    verify identical action and confirmation inventories across layouts.",
                scenarios: [
                    "ui-proof/Contract#one-tree",
                    "ui-proof/Contract#unknown-capability",
                    "ui-proof/Contract#nested-choice",
                    "ui-proof/Contract#semantic-controls",
                    "ui-proof/Contract#pending-operation",
                    "ui-proof/Contract#filter-disclosure",
                    "ui-proof/Contract#row-action-menu",
                    "entaxis-ui-appearance/ThemeSearch#alternative",
                    "entaxis-ui-appearance/ThemeSearch#compact-only",
                    "entaxis-ui-appearance/ThemeSearch#high-contrast-only",
                ],
            },
            {
                id: "slice",
                kind: "epic",
                milestone: "screen",
                depends: ["contract"],
                title: "Exercise the same collection and edit flow on headless and plain web",
                summary: "Use synthetic data. Cover loading, empty, live refresh after server \
                    sorting, edit, refusal, retry, save and independent readback. Check focus, \
                    clipping and keyboard access at mobile, tablet and desktop sizes on web. A \
                    952px collection on a 1280px screen with seven data columns, a choice and \
                    two buttons must avoid splitting short words such as Available. Preserve the \
                    card layout at 375px. Dismissing a row action confirmation with Escape or \
                    Cancel must restore keyboard focus to the invoker without a command. Consume \
                    a navigation hint once on valid submit even after refusal, retaining the \
                    retry destination. When a form switch hides its trigger, move focus to the \
                    incoming form title or first control. Let a status readout share a cell with \
                    its choice control while preserving both paths, reading order, sort and one \
                    dispatch. Map statuses to declared tones with a neutral fallback. Never put \
                    raw values into style names. Keep keyboard focus in the same pager when the \
                    triggering button becomes disabled at either boundary.",
                scenarios: [
                    "ui-screen/Screen#same-outcomes",
                    "ui-screen/Screen#browser-evidence",
                    "ui-screen/Screen#component-search",
                    "ui-screen/Screen#keyboard",
                    "ui-screen/Screen#exploration",
                    "ui-proof/Contract#pager-focus",
                    "ui-proof/Screen#live-after-server-sort",
                    "ui-proof/Screen#collection-width",
                    "ui-proof/Screen#cancel-focus",
                    "ui-proof/Screen#submit-attempt",
                    "ui-proof/Screen#switch-focus",
                    "ui-proof/Screen#status-choice",
                ],
            },
            {
                id: "web",
                kind: "epic",
                milestone: "product",
                depends: ["host", "spec-host", "slice"],
                title: "Deliver Entaxis Web with separate development and production entry points",
                summary: "Prove static output and a served workflow with declared HTTP bindings, \
                    session changes, live updates and durable readback. Test the pinned CDN \
                    runtime. Exclude unused adapters, tools and development credentials from \
                    production. Remove superseded launchers after parity.",
                scenarios: ["ui-proof/Web#served", "ui-proof/Web#static", "ui-proof/Web#runtime"],
            },
            {
                id: "observe",
                kind: "epic",
                milestone: "product",
                depends: ["slice"],
                title: "Make the same observation contract readable by Studio and IDE",
                summary: "Show used and available components, page and instance trees, source, \
                    inherited and local KPIs. Separate app load, render, layout, accessibility, \
                    flow and build measurements. Reject unprojected object text on exposed \
                    controls and labels. Store counts only. Unsupported observations have a \
                    reason. The IDE inspects, runs and replays local jobs through the installed \
                    observer. Keep edits and approvals in Studio. Refuse stale revisions.",
                scenarios: [
                    "entaxis-ui-jobs/LocalJob#request",
                    "entaxis-ui-jobs/LocalJob#duplicate",
                    "entaxis-ui-jobs/LocalJob#retry",
                    "entaxis-ui-jobs/LocalJob#incomplete",
                    "entaxis-ui-jobs/LocalJob#measured",
                    "entaxis-ui-jobs/LocalJob#walk-samples",
                    "entaxis-ui-jobs/LocalJob#missing-walk-reading",
                    "ui-proof/Observe#same-run",
                    "ui-proof/Observe#unsupported",
                    "entaxis-ui-observations/Inspector#exposed-text",
                ],
            },
            {
                id: "explore",
                kind: "epic",
                milestone: "product",
                depends: ["observe"],
                title: "Run derived and authored journeys over the whole project",
                summary: "Use existing model checking, derived suites, simulations and seeded \
                    walks. Project state-dependent choices in UI. Record refusal traces, bounds, \
                    missing inputs and pending interactions. Replay failures across viewport and \
                    input profiles. Keep unexecuted sites in the denominator.",
                scenarios: [
                    "entaxis-ui-static/Review#derive",
                    "entaxis-ui-static/Review#supported",
                    "entaxis-ui-static/Review#responsive",
                    "entaxis-ui-static/Review#local-controls",
                    "entaxis-ui-static/Review#truncated",
                    "entaxis-ui-http-fixtures/Shelf#recover",
                    "ui-proof/Explore#bounded",
                    "ui-proof/Explore#refused",
                ],
            },
            {
                id: "studio",
                kind: "epic",
                milestone: "product",
                depends: ["web", "explore"],
                title: "Compare variants, review the source diff and reproduce the result",
                summary: "Tune declared parameters within bounds. Reject broken invariants \
                    before ranking mutations and hill-climbing steps. Show the affected uses, \
                    before and after captures, distributions and tradeoffs. Apply only an \
                    approved diff to its original revision. Recheck on held-out profiles, \
                    preserve KPI history and rehearse rollback.",
                scenarios: [
                    "entaxis-ui-graph/GraphSearch#resize",
                    "entaxis-ui-graph/GraphSearch#measured-labels",
                    "entaxis-ui-observations/Inspector#preservation",
                    "entaxis-ui-static/Review#affected-gap",
                    "entaxis-ui-static/Review#missing-impact",
                    "entaxis-ui-static/Review#shifted-cost",
                    "ui-optimization/Site#publish",
                    "ui-proof/Studio#replay",
                    "ui-proof/Studio#regression-refused",
                ],
            },
            {
                id: "migration",
                kind: "epic",
                milestone: "product",
                depends: ["catalog", "web", "explore"],
                title: "Prove the migration on one static site and one served application",
                summary: "Start with an isolated consumer-site and the browser-app example. \
                    Match the existing pages, journeys, permissions, refusal behavior and \
                    readback against the same fixtures. Demonstrate rollback in both modes.",
                scenarios: [
                    "ui-proof/Migration#static-parity",
                    "ui-proof/Migration#served-parity",
                ],
            },
            {
                id: "retirement",
                kind: "epic",
                milestone: "independence",
                depends: ["migration", "reuse"],
                title: "Retire superseded UI implementations individually",
                summary: "Recheck the live import graph and external consumers. For every \
                    retired implementation record the replacement revision, user-visible parity, \
                    owner decision and rollback. Preserve shared contracts and unsupported \
                    profiles.",
                approval: "owner",
                scenarios: ["ui-proof/Migration#callers-accounted-for"],
            },
            {
                id: "native",
                kind: "epic",
                milestone: "independence",
                depends: ["slice"],
                title: "Prove the portable contract on a native target",
                summary: "Start with Qt on Linux. Prove the same screen and transitions with \
                    native controls. Gate each further adapter on consumer demand and an \
                    explicit capability matrix. Keep macOS runs for public work only.",
                scenarios: ["ui-proof/Native#same-screen"],
            },
            {
                id: "reuse",
                kind: "epic",
                milestone: "independence",
                depends: ["studio"],
                title: "Prove reuse without per-consumer drivers",
                summary: "Two independent applications use the same release. Compare setup, \
                    handwritten file counts, supplied policies, runtime cost and coverage. Test \
                    IDE integration without duplicating Studio behavior.",
                scenarios: ["ui-proof/Adoption#independent-apps"],
            },
            {
                id: "extraction-review",
                kind: "epic",
                milestone: "independence",
                depends: ["reuse", "native"],
                title: "Review whether any package needs an independent release",
                summary: "Keep it in the umbrella by default. A candidate needs a maintainer, \
                    independent release demand, acyclic imports, a versioned public contract, \
                    conformance evidence, migration and rollback. Record the owner's decision in \
                    the portfolio. Passing the review cannot move or publish a repository.",
                approval: "owner",
                scenarios: ["ui-proof/Extraction#reversible"],
            },
        ];
        roles: List<planning::PlanRole> = [
            {name: "engineer", may: ["implement", "add-evidence", "resolve-gap"]},
            {name: "owner", may: ["review"], summary: "The project owner"},
        ];
    }

    /// The source graph and catalog can be inspected independently at the start.
    scenario first-action {
        step frontier();
        step evaluate();
        expect {
            state.frontier.state.current == "boundary";
            len(state.frontier.next) == 2;
            any(state.frontier.next, |x| x.id == "ownership");
            any(state.frontier.next, |x| x.id == "catalog");
            any(state.frontier.blocked, |x| x.id == "host");
            any(state.frontier.blocked, |x| x.id == "contract");
            state.frontier.just_done_total == 0;
            state.frontier.refused == [];
            plan_violations(state.frontier, state.result) == [];
        }
    }
}

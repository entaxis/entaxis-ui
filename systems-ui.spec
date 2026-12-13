/// UI succession in the systems catalog. The catalog checkout is an input to this inventory only. A
/// consumer of the UI library never loads this package. Run @systems-ui/map-ui with systems/specs
/// and this file as the world. Each entry describes a responsibility, never a package rename or a
/// deletion.
package systems-ui;
layer world;

/// The future owner of presentation and the criteria for moving a caller.
domain succession;

/// Replace a UI implementation, split presentation from shared semantics, or reuse a service
/// unchanged. All three are read-only inventory decisions.
enum Change { replace, split, reuse }

/// One comparison applies to each of the listed packages.
struct Route {
    packages: List<String>,
    change: Change,
    destination: String,
    compare: String,
}

/// Facts read from the compiled world. A package can supply UI without naming ui-core in its
/// imports, for example when it declares a component directly.
struct Package {
    name: String,
    imports: List<String>,
    components: Int,
}

/// A missing provider is distinct from a provider with no visible callers.
struct Mapping {
    provider: String,
    present: Bool,
    change: Change,
    destination: String,
    callers: List<String>,
    compare: String,
}

/// Existing UI definitions become fixtures for the new contract. Keep application rules and domain
/// queries with their owners. No business data belongs here.
fn ui_routes() -> List<Route> {
    [
        {
            packages: ["ui-core"],
            change: "replace",
            destination: "0-spec",
            compare: "Keep node IDs, roles, view bindings, actions and refusal traces across \
                targets. Core continues to own the language constructs.",
        },
        {
            packages: ["ui", "ui-kit", "views-kit", "ui-theme"],
            change: "replace",
            destination: "1-kit",
            compare: "Match accessible names, control states, design tokens, keyboard actions \
                and layout invariants in both themes.",
        },
        {
            packages: ["brand", "theme"],
            change: "split",
            destination: "1-kit",
            compare: "Bind existing brand and contrast data to the kit. Keep brand instances, \
                identity and design data with the project that declares them.",
        },
        {
            packages: ["ui-web", "web"],
            change: "replace",
            destination: "2-web",
            compare: "Render the same page tree to static and served pages. Compare links, \
                landmarks, focus and measured layout. Put URL and server behavior in 3-web.",
        },
        {
            packages: ["ui-terminal", "terminal-ui"],
            change: "replace",
            destination: "2-tui",
            compare: "Replay the same keys at several terminal widths. Match focus, cell layout, \
                reachable screens and refusal behavior.",
        },
        {
            packages: ["browser-app"],
            change: "replace",
            destination: "3-web",
            compare: "Compare the demo and served writers independently. Prove declared HTTP \
                routes, session changes, keyboard forms and independent durable readback.",
        },
        {
            packages: ["lab-page", "website", "consumer-site"],
            change: "replace",
            destination: "3-web",
            compare: "Build the same site, preserving public paths, anchors, metadata, \
                navigation, static assets and the option to restore the previous publisher.",
        },
        {
            packages: [
                "delivery-roadmap-views",
                "design-system-views",
                "development-views",
                "gap-record-views",
                "knowledge-sources-views",
                "layering-views",
                "planning-views",
                "product-catalog-views",
                "requirements-views",
                "software-lifecycle-views",
            ],
            change: "split",
            destination: "consumer",
            compare: "Rewrite each view with the kit. Preserve the domain's own queries, counts, \
                empty states, filters, source links and publication tests.",
        },
        {
            packages: ["synthesis", "runpod-desk", "breakdown-view", "airliner-view"],
            change: "split",
            destination: "consumer",
            compare: "Move page controls to consuming applications. Keep synthesis, service \
                calls, geometry, animation and scene rendering with their existing owners.",
        },
        {
            packages: [
                "ui-demo",
                "ui-journey-fixture",
                "app-demo",
                "views-demo",
                "design-demo",
                "ux-loop-example",
                "frontend-load-site",
                "cdp-docs-site",
            ],
            change: "split",
            destination: "fixtures",
            compare: "Keep the original scenarios as independent tests while migrating each UI. \
                Compare model semantics, observed interactions and rendered sites separately.",
        },
        {
            packages: [
                "board",
                "ladder",
                "load-runs",
                "pages",
                "probe-runs",
                "resources-view",
                "devloop",
                "engineering-disciplines",
                "markdown-document",
            ],
            change: "split",
            destination: "consumer",
            compare: "Keep domain evidence, document semantics and route identities. Move page \
                generation to kit components compiled by Entaxis Web.",
        },
        {
            packages: ["ui-improve"],
            change: "replace",
            destination: "studio",
            compare: "Reproduce a measured proposal, rejected variant and rollback given \
                identical seeds, profiles, constraints and KPI directions.",
        },
        {
            packages: [
                "ui-journey",
                "ui-activity",
                "ux",
                "ux-loop",
                "frontend-load",
                "visual-check",
            ],
            change: "split",
            destination: "studio",
            compare: "Studio presents the evidence. Reuse the journey dialect, consent model, \
                measurement semantics, optimization rules, load facts and image comparison.",
        },
        {
            packages: ["html", "web-framework", "web-formats", "cdp", "cdp-journey"],
            change: "reuse",
            destination: "systems",
            compare: "Use the existing element vocabulary, service request pipeline, protocols \
                and browser driver. Keep these shared contracts independently testable.",
        },
    ]
}

/// The world can include consumer packages. Report their imports too.
fn ui_world() -> List<Package> {
    map(
        decl("world").packages,
        |name| {
            let p = decl("package:" + name);
            {
                name: name,
                imports: default(p.uses, []),
                components: len(filter(default(p.members, []), |d| d.kind == "component")),
            }
        },
    )
}

/// Direct imports are a lower bound. External projects and runtime lookups require a separate check
/// with their owners before deprecation.
fn ui_callers(packages: List<Package>, provider: String) -> List<String> {
    pluck(filter(packages, |p| contains(p.imports, provider)), "name")
}

examples ui_callers {
    case(
        [
            {name: "app", imports: ["kit"], components: 0},
            {name: "kit", imports: ["view"], components: 1},
        ],
        "view",
    ) => ["kit"];
}

/// A new component provider or UI family needs an explicit owner.
fn ui_unclassified(packages: List<Package>, covered: List<String>) -> List<String> {
    pluck(
        filter(
            packages,
            |p| (p.components > 0 || p.name == "ui" || startswith(p.name, "ui-")
                || endswith(p.name, "-views"))
                && !contains(covered, p.name),
        ),
        "name",
    )
}

/// Construct one comparison per provider from the observed world.
fn ui_mappings(packages: List<Package>) -> List<Mapping> {
    let present = pluck(packages, "name");
    flatten(
        map(
            ui_routes(),
            |r| map(
                r.packages,
                |name| {
                    provider: name,
                    present: contains(present, name),
                    change: r.change,
                    destination: r.destination,
                    callers: ui_callers(packages, name),
                    compare: r.compare,
                },
            ),
        ),
    )
}

/// The inventory gate is run over the whole catalog. Missing packages cannot masquerade as an empty
/// list of dependents.
#[domain(succession)]
system Inventory {
    let packages = ui_world();
    let covered = flatten(pluck(ui_routes(), "packages"));

    #[better(lower)]
    measure unclassified = len(ui_unclassified(let.packages, let.covered));

    #[better(lower)]
    measure missing = len(filter(let.covered, |p| !contains(pluck(let.packages, "name"), p)));

    scenario catalog-inventory {
        expect {
            len(let.covered) == len(set(let.covered)) && len(let.covered) > 0;
            measures.unclassified == 0;
            measures.missing == 0;
            all(ui_routes(), |r| len(r.packages) > 0 && r.destination != "" && r.compare != "");
        }
    }

    scenario visible-new-provider {
        expect {
            ui_unclassified(
                [
                    {name: "owner", components: 1, imports: []},
                    {name: "ui-new", components: 0, imports: []},
                    {name: "other", components: 0, imports: ["ui"]},
                ],
                ["ui"],
            )
                == ["owner", "ui-new"];
        }
    }
}

/// The current catalog and its immediate callers. No application inputs, source text, repository
/// paths or session data appear in this report.
query map-ui {
    package systems-ui
    | answer ui_mappings(ui_world())
}

/// UI project ownership. Run this package on the repository, outside the application build.
package ui-proof;
layer world;
use entaxis-ui-appearance, entaxis-ui-command, entaxis-ui-compose, entaxis-ui-starter,
    entaxis-ui-placement, entaxis-ui-fitting, entaxis-ui-forms, entaxis-ui-tools,
    entaxis-ui-headless, entaxis-ui-page-check, entaxis-ui-document, entaxis-ui-web,
    entaxis-ui-swiftui, entaxis-layout-web, entaxis-ui-runner, entaxis-ui-journeys,
    entaxis-ui-edits, entaxis-ui-collection-model, entaxis-ui-autosave, entaxis-ui-edit-model,
    entaxis-ui-history, entaxis-ui-observations, entaxis-ui-inline, entaxis-ui-spacing,
    entaxis-ui-layout-search, entaxis-ui-offline, entaxis-ui-sandbox, ui-markup-checks,
    ui-action-checks, entaxis-ui-surface, entaxis-ui-http-web, entaxis-ui-static, entaxis-ui-graph,
    ui-book-checks, entaxis-ui-jobs, entaxis-ui-review;

layering {
    /// Existing vocabulary of HTML elements in the release catalog.
    markup [html] uses [];
    /// Existing scenario dialect in the release catalog.
    journeys [ui-journey] uses [];
    /// The catalog supplies the signed application's page and operation declarations.
    application [browser-app] uses markup;
    /// Values and behavior at 0-spec.
    portable [entaxis-ui-compose, entaxis-ui, entaxis-ui-engine, entaxis-ui-jsx, entaxis-ui-author,
        entaxis-ui-fitting, entaxis-ui-graph, entaxis-ui-surface, entaxis-ui-layout,
        entaxis-ui-placement] uses [];
    /// Reusable controls at 1-kit.
    kit [entaxis-ui-kit, entaxis-ui-forms, entaxis-ui-appearance] uses portable;
    /// Each placement is independent of every other placement.
    headless [entaxis-ui-headless, entaxis-ui-page-check, entaxis-ui-screen-headless] uses portable;
    swift [entaxis-ui-swiftui] uses portable;
    browser [entaxis-ui-code-web, entaxis-ui-document, entaxis-ui-sheet, entaxis-ui-screen-web] uses portable, markup;
    /// Existing host adapters are downstream of rendering. No new target may require them.
    adapters [entaxis-ui-web, entaxis-ui-surface-web, entaxis-layout-web] uses portable, markup;
    styles [entaxis-ui-styles] uses [];
    skin [entaxis-ui-kit-web] uses kit;
    /// The starter selects a page, a theme and one renderer.
    sample [app] uses kit;
    composition [app-theme, entaxis-ui-publication, entaxis-ui-browser] uses kit, portable;
    assembler [entaxis-ui-starter] uses portable, sample, composition, browser, styles, skin;
    /// The web contract is self-contained. Only its client imports the catalog application.
    transport [entaxis-ui-http] uses [];
    client [entaxis-ui-http-web] uses transport, application;
    /// Studio operations can execute without a renderer.
    analysis [entaxis-ui-discovery, entaxis-ui-tools, entaxis-ui-edits, entaxis-ui-evolve,
        entaxis-ui-spacing, entaxis-ui-observations, entaxis-ui-history, entaxis-ui-static,
        entaxis-ui-jobs, entaxis-ui-review, entaxis-ui-layout-search, entaxis-ui-screen-tools] uses portable;
    /// The runner supplies a per-session profile to these isolated models.
    models [entaxis-ui-collection-model, entaxis-ui-edit-model, entaxis-ui-autosave,
        entaxis-ui-inline] uses [];
    /// Only the web view imports markup, adapters and the shared journey dialect.
    inspector [entaxis-ui-runner, entaxis-ui-journeys] uses analysis, journeys, browser, adapters, styles, markup;
    listing [entaxis-ui-output] uses browser;
    /// The Studio packer reads a trusted installation, including the sample and listing packages.
    exporter [entaxis-ui-offline] uses assembler, listing, analysis, composition;
    /// Core counts destinations in command arguments as references. The planner names the starter,
    /// optimizer, inspector, stylesheet linker and packer. It cannot import any of them.
    entry [entaxis-ui-command] uses assembler, portable, inspector, browser, exporter;
    /// Only an explicit publication may combine a source archive with the live inspector.
    sandbox [entaxis-ui-sandbox] uses exporter, inspector, analysis, portable;
}

/// Ownership and import direction of the SDK and its tools.
domain boundaries;

/// Return the project's own ownership entries even in a world with catalog file sets.
fn ui_owners(path: String) -> List<String> {
    pluck(
        filter(sets_covering(path), |s| s.kind == "ui-owner" && s.package == "ui-proof"),
        "name",
    )
}

examples ui_owners {
    case("0-spec/state.spec") => ["ui-proof/portable"];
    case("2-web/render.spec") => ["ui-proof/browser"];
    case("tools/ui-build/src/main.rs") => ["ui-proof/writers"];
    case("tools/unrelated/src/main.rs") => [];
    case("3-web/server.go") => [];
    case("studio/assets/mutate.js") => [];
    case("runner/assets/another.js") => [];
    case("2-qt/binding.cpp") => [];
}

/// Only named, owned assets can join the generated documentation. New files in a workspace or in
/// the Studio cache do not extend the public archive.
fn ui_public_asset(path: String) -> Bool {
    let owners = ui_owners(path);
    path == "website/entaxis.ui.css" && owners == ["ui-proof/site"]
        || startswith(path, "website/assets/")
            && (owners == ["ui-proof/site"] || owners == ["ui-proof/assets"])
        || startswith(path, "runner/assets/") && owners == ["ui-proof/studio"]
}

examples ui_public_asset {
    case("website/assets/site.css") => true;
    case("website/assets/inter-deck.woff2") => true;
    case("runner/assets/runner.js") => true;
    case("website/assets/review/project.js") => false;
    case("runner/assets/extra.js") => false;
    case("runner/assets/.env") => false;
    case("website/entaxis.ui.json") => false;
}

/// Every import of a project package must resolve to a named layer. This also catches an unused
/// import that declaration-level dependency checking cannot see.
fn ui_import_problems(source: String, imports: List<String>) -> List<String> {
    let placement = layering("ui-proof");
    let own = placement.packages[source];
    let allowed = if own == "entry" { [] } else { [own] + placement.allow[own] };
    filter(imports, |target| !contains(allowed, default(placement.packages[target], "")))
}

/// Detect a new package or part left out of the measured world. The template for creation reads a
/// per-consumer profile and is checked by the isolated runner. The Entaxis Spec units under
/// .model/ and 2-tui/, the writers' fixtures under writers/ and the console's unit under console/
/// are no packages of this world.
fn ui_bound_source(path: String) -> Bool {
    let owners = ui_owners(path);
    endswith(path, ".spec") && path != "runner/collections/entaxis-ui-creation.spec"
        && !any(
            owners,
            |owner| contains(
                [
                    "ui-proof/project",
                    "ui-proof/site",
                    "ui-proof/demonstrations",
                    "ui-proof/spec_model",
                    "ui-proof/writers",
                    "ui-proof/console",
                    "ui-proof/jsx_kit",
                    "ui-proof/served",
                    "ui-proof/terminal",
                ],
                owner,
            ),
        )
}

/// The file sets name the permitted source locations for each layer. The sample app lives in the
/// website. Page selection and the production that uses it share 3-web.
fn ui_location(layer: String, path: String) -> Bool {
    let owner = if layer == "sample" {
        "site"
    } else if layer == "assembler" || layer == "entry" || layer == "transport" {
        "composition"
    } else if layer == "client" {
        "adapters"
    } else if contains(["exporter", "listing", "sandbox"], layer) {
        "inspector"
    } else {
        layer
    };
    ui_owners(path) == ["ui-proof/" + owner]
}

/// Resolve files relative to the check itself. An unrelated checkout ending in the same suffix
/// cannot stand in for a tracked project file.
fn ui_package_sources(name: String) -> List<String> {
    let root = decl("package:" + name);
    let proof = decl("package:ui-proof").file;
    let base = slice(proof, 0, len(proof) - len("ui-proof.spec"));
    map(
        [root.file] + default(root.parts, []),
        |source| if startswith(source, base) {
            slice(source, len(base), len(source))
        } else {
            source
        },
    )
}

/// A valid import graph alone cannot detect a kit file inside the portable distribution.
fn ui_misplaced(name: String, paths: List<String>) -> List<String> {
    let layer = layering("ui-proof").packages[name];
    filter(ui_package_sources(name), |p| !contains(paths, p) || !ui_location(layer, p))
}

/// All placement records come from the same package graph as the checker.
fn ui_packages() -> List<String> {
    filter(
        keys(layering("ui-proof").packages),
        |p| !contains(["html", "ui-journey", "browser-app"], p),
    )
}

/// Existing target templates only. The new projects have zero allowance. The CSS for the static
/// document and its code panels is counted once in the existing web adapter.
fn ui_literal_budget(p: String, paths: List<String>) -> Int {
    if len(paths) == 0 || !all(paths, |path| startswith(path, "targets/")) {
        0
    } else if p == "entaxis-layout-web" {
        1
    } else if p == "entaxis-ui-styles" {
        5
    } else if p == "entaxis-ui-kit-web" {
        1
    } else if p == "entaxis-ui-surface-web" {
        10
    } else if p == "entaxis-ui-swiftui" {
        2
    } else if p == "entaxis-ui-web" || p == "entaxis-ui-http-web" {
        1
    } else {
        0
    }
}

/// Inspect staged paths and the working contents of those paths. Run from the repository root. No
/// project host, consumer input or server is started.
#[domain(boundaries)]
system Boundary {
    let files = ui_files();
    let packages = ui_packages();
    let roots = map(let.packages, |p| decl("package:" + p));
    let paths = pluck(let.files, "path");
    let sources = flatten(map(let.packages, |p| ui_package_sources(p)));

    #[better(lower)]
    measure unowned = len(filter(let.files, |f| len(ui_owners(f.path)) != 1));

    #[better(lower)]
    measure unplaced = len(filter(let.paths, |p| ui_bound_source(p) && !contains(let.sources, p)));

    #[better(lower)]
    measure misplaced = sum(map(let.packages, |p| len(ui_misplaced(p, let.paths))));

    #[better(lower)]
    measure bad_imports = sum(
            map(let.roots, |r| len(ui_import_problems(r.name, default(r.uses, [])))),
        );

    /// The Entaxis Spec writers under writers/ are the new line's realization code (org adr-0015);
    /// they do not count against the ceiling of the old line's host files.
    #[better(lower)]
    measure foreign_files = len(
            filter(
                let.files,
                |f| contains(["go", "js", "mjs", "css", "cpp", "hpp"], f.ext)
                    && !startswith(f.path, "writers/"),
            ),
        );

    /// The separately developed static browser review brings two existing adapters and one test.
    /// Retiring any of these files must leave the ceiling on the other projects unchanged.
    #[better(lower)]
    measure static_driver_files = len(
            filter(let.files, |f| ui_owners(f.path) == ["ui-proof/static_driver"]),
        );

    /// Count all remaining Go, including integration tests, wherever it lives.
    #[better(lower)]
    measure go_files = len(filter(let.files, |f| f.ext == "go"));

    #[better(lower)]
    measure go_bytes = sum(pluck(filter(let.files, |f| f.ext == "go"), "bytes"));

    /// Shrinking the test harness must never pay for adding code to the installed launcher.
    #[better(lower)]
    measure go_host_bytes = sum(
            pluck(filter(let.files, |f| f.ext == "go" && !endswith(f.path, "_test.go")), "bytes"),
        );

    #[better(lower)]
    measure go_test_bytes = sum(
            pluck(filter(let.files, |f| endswith(f.path, "_test.go")), "bytes"),
        );

    #[better(lower)]
    measure foreign_strings = sum(map(let.packages, |p| len(foreign_code(p))));

    /// entaxis:systems/1 is deprecated and frozen here (records/migration.md). A fix changes an
    /// existing file; no new source file joins the old format. The Entaxis Spec units under
    /// .model/, 2-tui/, writers/, console/, kit/ and served/ also end in .spec and are not counted.
    #[better(lower)]
    measure spec_files = len(
            filter(
                let.files,
                |f| f.ext == "spec" && !startswith(f.path, ".model/")
                    && !startswith(f.path, "2-tui/")
                    && !startswith(f.path, "writers/")
                    && !startswith(f.path, "console/")
                    && !startswith(f.path, "kit/")
                    && !startswith(f.path, "served/"),
            ),
        );

    /// Keep a ceiling on the existing adapters. Expected HTML is checked in the independent markup
    /// fixture, outside the packages shipped to applications.
    scenario source-and-imports {
        expect {
            len(let.files) > 0 && len(let.packages) > 0;
            measures.unowned == 0;
            measures.unplaced == 0;
            measures.bad_imports == 0;
            measures.static_driver_files <= 3;
            measures.foreign_files <= 47 + measures.static_driver_files;
            measures.go_files <= 6;
            measures.go_bytes <= 35025;
            measures.go_host_bytes <= 30450;
            measures.go_test_bytes <= 4575;
            measures.go_bytes == measures.go_host_bytes + measures.go_test_bytes;
            measures.foreign_strings <= 21;
            measures.spec_files <= 134;
            all(
                let.packages,
                |p| len(foreign_code(p)) <= ui_literal_budget(p, ui_package_sources(p)),
            );
        }
    }

    /// Match the physical source tree to the checked deployment boundaries. A misplaced part and an
    /// adapter import both invalidate a standalone renderer.
    scenario projects {
        expect {
            measures.misplaced == 0;
            ui_location("kit", "1-kit/entaxis-ui-kit/forms.spec");
            !ui_location("kit", "0-spec/entaxis-ui-kit/forms.spec");
            !ui_location("analysis", "studio/web/entaxis-ui-history.spec");
            ui_location("entry", "3-web/entaxis-ui-command.spec");
            ui_import_problems(
                "entaxis-ui-command",
                ["app", "html", "entaxis-ui-kit", "entaxis-ui-starter", "entaxis-ui-fitting"],
            )
                == ["app", "html", "entaxis-ui-kit", "entaxis-ui-starter", "entaxis-ui-fitting"];
            ui_import_problems(
                "entaxis-ui-command",
                ["entaxis-ui-runner", "entaxis-ui-sheet", "entaxis-ui-offline"],
            )
                == ["entaxis-ui-runner", "entaxis-ui-sheet", "entaxis-ui-offline"];
            ui_import_problems("entaxis-ui-document", ["entaxis-ui", "html"]) == [];
            ui_import_problems("entaxis-ui-document", ["entaxis-ui-kit", "entaxis-ui-styles"])
                == ["entaxis-ui-kit", "entaxis-ui-styles"];
            ui_import_problems("entaxis-ui-starter", ["entaxis-ui-history", "entaxis-ui-runner"])
                == ["entaxis-ui-history", "entaxis-ui-runner"];
            ui_import_problems("entaxis-ui-output", ["entaxis-ui-history", "entaxis-ui-runner"])
                == ["entaxis-ui-history", "entaxis-ui-runner"];
            ui_import_problems("entaxis-ui-starter", ["entaxis-ui-surface-web"])
                == ["entaxis-ui-surface-web"];
            ui_literal_budget(
                "entaxis-ui-swiftui",
                [
                    "targets/swiftui/entaxis-ui-swiftui.spec",
                    "2-swift/entaxis-ui-swiftui/templates.spec",
                ],
            )
                == 0;
            form_escaping();
            sheet_links();
        }
    }

    /// The same rule blocks upward imports, peers and an unknown dependency.
    scenario reject-crossings {
        expect {
            ui_import_problems("entaxis-ui-kit", ["entaxis-ui"]) == [];
            ui_import_problems("entaxis-ui", ["entaxis-ui-kit"]) == ["entaxis-ui-kit"];
            ui_import_problems("entaxis-ui-headless", ["entaxis-ui-web"]) == ["entaxis-ui-web"];
            ui_import_problems("entaxis-ui-http", ["browser-app"]) == ["browser-app"];
            ui_import_problems("entaxis-ui-http-web", ["entaxis-ui-http", "browser-app"]) == [];
            ui_import_problems("entaxis-ui", ["entaxis-ui-http"]) == ["entaxis-ui-http"];
            ui_import_problems("entaxis-ui-evolve", ["html", "missing"]) == ["html", "missing"];
        }
    }
}

/// The same table drives the filters and each row's own action menu. Let Core cross every layout
/// and user event with every possible starting focus.
#[domain(boundaries)]
system Contract {
    state {
        mode: entaxis-ui-surface::PanelMode = "docked";
        focus: entaxis-ui-surface::PanelFocus = "keep";
    }

    let rules = disclosure_policy();

    invariant state.focus != "panel" || state.mode != "closed";
    invariant state.focus != "trigger" || state.mode == "closed";

    operation present(event: entaxis-ui-surface::PanelEvent,
        current: entaxis-ui-surface::PanelFocus) {
        let next = let.rules.changes[state.mode][event][current];
        update {
            mode: next.mode,
            focus: next.focus,
        }
    }

    scenario one-tree {
        expect {
            same_books();
        }
    }

    scenario unknown-capability {
        expect {
            refused_books();
        }
    }

    scenario nested-choice {
        expect {
            nested_choices();
        }
    }

    scenario semantic-controls {
        expect {
            semantic_books();
        }
    }

    scenario pager-focus {
        expect {
            pager_policy().next == ["next", "previous", "size"];
            pager_policy().previous == ["previous", "next", "size"];
            pager_policy().size == ["size"];
        }
    }

    scenario filter-disclosure {
        step present(event: "compact", current: "panel") expect {
            state.mode == "closed" && state.focus == "trigger";
        };
        step present(event: "activate", current: "trigger") expect {
            state.mode == "opened" && state.focus == "panel";
        };
        step present(event: "compact", current: "panel") expect {
            state.mode == "opened" && state.focus == "keep";
        };
        step present(event: "escape", current: "panel") expect {
            state.mode == "closed" && state.focus == "trigger";
        };
        step present(event: "dock", current: "trigger") expect {
            state.mode == "docked" && state.focus == "panel";
        };
        expect {
            let.rules.compact == {limit: 0, keep: 0};
            let.rules.wide == {limit: 4, keep: 3};
        }
    }

    scenario row-action-menu {
        step present(event: "compact", current: "keep");
        step present(event: "activate", current: "trigger") expect {
            state.mode == "opened" && state.focus == "panel";
        };
        step present(event: "leave", current: "panel") expect {
            state.mode == "closed" && state.focus == "keep";
        };
        step present(event: "activate", current: "trigger");
        step present(event: "escape", current: "panel") expect {
            state.mode == "closed" && state.focus == "trigger";
        };
        expect {
            let.rules.menu == {primary: false, secondary: true, field: false};
            let.rules.edge == {up: "last", down: "first", home: "first", end: "last"};
            let.rules.inside == {up: "previous", down: "next", home: "first", end: "last"};
            books_sites() == ["pages/books/confirm", "pages/books/list/remove"];
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 6;
        seed: 104729;
    }
}

/// Read the same package graph the gate judges, including part files and direct dependencies.
query projects {
    package ui-proof
    | answer map(
        ui_packages(),
        |p| {
            name: p,
            layer: layering("ui-proof").packages[p],
            sources: ui_package_sources(p),
            imports: default(decl("package:" + p).uses, []),
            embedded: len(foreign_code(p)),
        },
    )
}

/// Per-file ownership, including uncovered and multiply covered paths.
query inventory {
    package ui-proof
    | answer map(ui_files(), |f| {path: f.path, owners: ui_owners(f.path), bytes: f.bytes})
}

/// Derive publication inputs from the same Git inventory as the source gate.
query public_assets {
    package ui-proof
    | answer filter(pluck(ui_files(), "path"), |path| ui_public_asset(path))
}

/// The sources actually tracked by Git, including handwritten and recorded evidence.
data-input ui_files {
    tree: {root: ".", tracked: true, files: ["**"]};
}

/// A file belongs to one UI owner. Name every non-spec exception, so a new script cannot be added
/// under an existing directory. Retire each exception with its file.
file-set portable {
    kind: "ui-owner";
    paths: ["0-spec/**.spec"];
}

/// Reusable controls and themes.
file-set kit {
    kind: "ui-owner";
    paths: ["1-kit/**.spec"];
}

/// Host-neutral transitions and assertions.
file-set headless {
    kind: "ui-owner";
    paths: ["2-headless/**.spec"];
}

/// Static rendering from the portable tree.
file-set browser {
    kind: "ui-owner";
    paths: ["2-web/**.spec"];
}

/// Existing platform emitters, styles and browser drivers.
file-set adapters {
    kind: "ui-owner";
    paths: [
        "targets/layout/entaxis-layout-web.spec",
        "targets/web/entaxis-ui-web.spec",
        "targets/web/entaxis-ui-http-web.spec",
        "targets/web/entaxis-ui-http-web/binding.spec",
        "targets/web/entaxis-ui-surface-web.spec",
        "targets/web/web-driver.mjs",
        "targets/web/inline-review.mjs",
        "targets/web/navigation-test.mjs",
    ];
}

/// Existing shared style templates, including the code styles used by the inspector.
file-set styles {
    kind: "ui-owner";
    paths: ["targets/web/entaxis-ui-styles.spec"];
}

/// Theme binding shared by the current publishers.
file-set skin {
    kind: "ui-owner";
    paths: ["targets/web/entaxis-ui-kit-web.spec"];
}

/// The Qt reader renders the tutorial page format.
file-set qt {
    kind: "ui-owner";
    paths: [
        "2-qt/**.spec",
        "targets/linux/README.md",
        "targets/linux/document.hpp",
        "targets/linux/pages.cpp",
        "targets/linux/verify.hpp",
    ];
}

/// SwiftUI rendering and target checks.
file-set swift {
    kind: "ui-owner";
    paths: ["2-swift/**.spec", "targets/swiftui/**.spec", "targets/swiftui/README.md"];
}

/// The rows, the keys and the screen of a terminal, in the active Spec, and their cases.
file-set terminal {
    kind: "ui-owner";
    paths: ["2-tui/**"];
}

/// Web composition and packaging, including the current command entry points.
file-set composition {
    kind: "ui-owner";
    paths: ["3-web/**.spec", "CLI.txt", "dev.go", "go.mod", "main.go", "publish.go"];
}

/// Inspection and experiments shared by standalone and IDE tools.
file-set analysis {
    kind: "ui-owner";
    paths: ["studio/analysis/**.spec"];
}

/// The browser view and the catalog journey adapter.
file-set inspector {
    kind: "ui-owner";
    paths: ["studio/web/**.spec"];
}

/// Session-specific models used by the existing host.
file-set models {
    kind: "ui-owner";
    paths: [
        "runner/collections/entaxis-ui-collection-model.spec",
        "runner/collections/entaxis-ui-creation.spec",
        "runner/autosave/entaxis-ui-autosave.spec",
        "runner/edits/entaxis-ui-edit-model.spec",
        "runner/inline/entaxis-ui-inline.spec",
    ];
}

/// Existing static publication browser adapter and its isolated end-to-end fixture.
file-set static_driver {
    kind: "ui-owner";
    paths: [
        "targets/web/static-evidence.mjs",
        "targets/web/static-review.mjs",
        "runner/static-test.mjs",
    ];
}

/// Existing development host and runner assets.
file-set studio {
    kind: "ui-owner";
    paths: [
        "runner.go",
        "runner_sources.go",
        "runner_sources_test.go",
        "runner/edits/profile.json",
        "runner/autosave/profile.json",
        "runner/plan.mjs",
        "runner/review.mjs",
        "runner/inline-test.mjs",
        "runner/interaction-test.mjs",
        "runner/observation-test.mjs",
        "runner/proposal-test.mjs",
        "runner/replay-test.mjs",
        "runner/assets/components.js",
        "runner/assets/dev.js",
        "runner/assets/evolve.js",
        "runner/assets/geometry.js",
        "runner/assets/history.js",
        "runner/assets/library.js",
        "runner/assets/metrics.js",
        "runner/assets/navigate.js",
        "runner/assets/observation.js",
        "runner/assets/preview.js",
        "runner/assets/replay.js",
        "runner/assets/review.js",
        "runner/assets/runner.css",
        "runner/assets/runner.js",
        "runner/assets/screenshots.js",
        "runner/assets/tuning.js",
    ];
}

/// Migration fixtures and examples, including chapter and lending vocabulary.
file-set demonstrations {
    kind: "ui-owner";
    paths: [
        "fixtures/**.spec",
        "testdata/studio/counter.spec",
        "testdata/publication/site.spec",
        "examples/**.spec",
        "examples/books/entaxis.ui.json",
        "examples/*/README.md",
        "examples/form/assets/editor.js",
        "examples/form/entaxis.ui.json",
        "examples/form/verify.mjs",
        "examples/library/browser.mjs",
        "examples/pages/tutorial.patch",
        "examples/tutorial/component.patch",
        "targets/interactive/**.spec",
        "targets/layout/entaxis-layout-gallery.spec",
        "targets/layout/vendors/*.spec",
    ];
}

/// The project's own consumer and public examples.
file-set site {
    kind: "ui-owner";
    paths: [
        "website/**.spec",
        "website/campaign.mjs",
        "website/review.mjs",
        "website/entaxis.ui.css",
        "website/entaxis.ui.json",
        "website/runtime/README.md",
        "website/assets/climb.css",
        "website/assets/climb.js",
        "website/assets/interpreter.js",
        "website/assets/playground.css",
        "website/assets/playground.js",
        "website/assets/site.css",
        "website/assets/layers.svg",
        "website/assets/mark.svg",
    ];
}

/// Distributed dependencies and licenses for Entaxis UI.
file-set assets {
    kind: "ui-owner";
    written: "vendor";
    paths: [
        "website/assets/OFL.txt",
        "website/assets/inter-deck.woff2",
        "website/runtime/entaxis_systems.wasm.gz",
    ];
}

/// The Entaxis Spec (spec 0.1) units of the migration and their manifest (records/migration.md).
file-set spec_model {
    kind: "ui-owner";
    paths: [".model/**"];
}

/// Entaxis Spec writers, their fixtures and the writer build tool.
file-set writers {
    kind: "ui-owner";
    paths: ["writers/**", "tools/ui-build/**"];
}

/// The generic service console of the new line: its JSX screens and the hand-written spec 0.1 unit
/// of its page and transport (records/console-design.md §1).
file-set console {
    kind: "ui-owner";
    paths: ["console/**"];
}

/// The new line's kit as JSX components for the JSX reader; 1-kit/ stays frozen for 0.6.x users.
/// Named apart from the file set kit, which places the layer kit.
file-set jsx_kit {
    kind: "ui-owner";
    paths: ["kit/**"];
}

/// The page of a served app over a route table, in the active Spec.
file-set served {
    kind: "ui-owner";
    paths: ["served/**"];
}

/// Existing review records.
file-set evidence {
    kind: "ui-owner";
    written: "record";
    paths: ["records/**.md", "records/**.json", "records/**.jsonl"];
}

/// Repository operations and the plans themselves.
file-set project {
    kind: "ui-owner";
    paths: [
        ".github/workflows/site.yml",
        ".gitignore",
        "AGENTS.md",
        "CLAUDE.md",
        "DEVELOPMENT.md",
        "LICENSE",
        "README.md",
        "THIRD-PARTY-NOTICES",
        "entaxis-ui.md",
        "entaxis.world.yaml",
        "Layout.yml",
        "Library.yml",
        "Pages.yml",
        "Taskfile.yml",
        "Tutorial.yml",
        "ui-proof.spec",
        "ui-install.spec",
        "ui-exercise.spec",
        "ui-exercise/page.spec",
        "ui-exercise/publication.spec",
        "ui-gallery.spec",
        "ui-results.spec",
        "ui-studio.spec",
        "ui-preview.spec",
        "ui-screen.spec",
        "systems-ui.spec",
    ];
}

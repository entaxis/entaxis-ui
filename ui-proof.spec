/// UI project ownership. Run this package on the repository, outside the application build.
package ui-proof;
layer world;
use entaxis-ui-compose, entaxis-ui-starter, entaxis-ui-placement, entaxis-ui-fitting,
    entaxis-ui-forms, entaxis-ui-tools, entaxis-ui-headless, entaxis-ui-page-check,
    entaxis-ui-document, entaxis-ui-web, entaxis-ui-swiftui, entaxis-layout-web, entaxis-ui-runner,
    entaxis-ui-journeys, entaxis-ui-edits, entaxis-ui-collection-model, entaxis-ui-autosave,
    entaxis-ui-edit-model, entaxis-ui-history, entaxis-ui-observations, entaxis-ui-inline,
    entaxis-ui-spacing;

layering {
    /// Existing vocabulary of HTML elements in the release catalog.
    markup [html] uses [];
    /// Existing scenario dialect in the release catalog.
    journeys [ui-journey] uses [];
    /// Values and behavior at 0-spec.
    portable [entaxis-ui-compose, entaxis-ui, entaxis-ui-engine, entaxis-ui-jsx, entaxis-ui-author,
        entaxis-ui-fitting, entaxis-ui-surface, entaxis-ui-layout, entaxis-ui-placement] uses [];
    /// Reusable controls at 1-kit.
    kit [entaxis-ui-kit, entaxis-ui-forms] uses portable;
    /// Each placement is independent of every other placement.
    headless [entaxis-ui-headless, entaxis-ui-page-check] uses portable;
    swift [entaxis-ui-swiftui] uses portable;
    browser [entaxis-ui-web, entaxis-ui-surface-web, entaxis-ui-code-web, entaxis-layout-web] uses portable, markup;
    /// Existing page and kit bindings at the web composition boundary.
    composition [entaxis-ui-document, entaxis-ui-kit-web] uses portable, kit, browser, markup;
    /// The starter compiles a consumer page with the default theme.
    project [app, app-theme] uses kit;
    assembler [entaxis-ui-starter] uses portable, project, composition;
    /// Studio operations can execute without a renderer. The creation template requires the
    /// consumer's generated profile and is inventoried as a file.
    analysis [entaxis-ui-tools, entaxis-ui-edits, entaxis-ui-collection-model,
        entaxis-ui-edit-model, entaxis-ui-autosave, entaxis-ui-evolve, entaxis-ui-spacing,
        entaxis-ui-observations, entaxis-ui-history, entaxis-ui-inline] uses portable;
    /// The inspector opens in a browser and binds the shared journey dialect.
    inspector [entaxis-ui-runner, entaxis-ui-journeys] uses analysis, journeys, browser, markup;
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
    case("3-web/server.go") => [];
    case("studio/assets/mutate.js") => [];
    case("runner/assets/another.js") => [];
    case("2-qt/binding.cpp") => [];
}

/// Every import of a project package must resolve to a named layer. This also catches an unused
/// import that declaration-level dependency checking cannot see.
fn ui_import_problems(source: String, imports: List<String>) -> List<String> {
    let placement = layering("ui-proof");
    let own = placement.packages[source];
    let allowed = [own] + placement.allow[own];
    filter(imports, |target| !contains(allowed, default(placement.packages[target], "")))
}

/// Detect a new package or part left out of the measured world. The template for creation reads a
/// per-consumer profile and is checked by the isolated runner.
fn ui_bound_source(path: String) -> Bool {
    let owners = ui_owners(path);
    endswith(path, ".spec") && path != "runner/collections/entaxis-ui-creation.spec"
        && any(
            owners,
            |owner| contains(
                [
                    "ui-proof/portable",
                    "ui-proof/kit",
                    "ui-proof/headless",
                    "ui-proof/browser",
                    "ui-proof/swift",
                    "ui-proof/qt",
                    "ui-proof/terminal",
                    "ui-proof/composition",
                    "ui-proof/studio",
                ],
                owner,
            ),
        )
}

/// All placement records come from the same package graph as the checker.
fn ui_packages() -> List<String> {
    filter(keys(layering("ui-proof").packages), |p| !contains(["html", "ui-journey"], p))
}

/// Counts at the baseline revision, per package. A new package starts with a budget of zero.
fn ui_literal_budget(p: String) -> Int {
    if p == "entaxis-layout-web" {
        1
    } else if p == "entaxis-ui-code-web" {
        1
    } else if p == "entaxis-ui-document" {
        5
    } else if p == "entaxis-ui-kit-web" {
        1
    } else if p == "entaxis-ui-surface-web" {
        11
    } else if p == "entaxis-ui-swiftui" {
        2
    } else if p == "entaxis-ui-web" {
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
    let sources = flatten(map(let.roots, |r| [r.file] + default(r.parts, [])));

    #[better(lower)]
    measure unowned = len(filter(let.files, |f| len(ui_owners(f.path)) != 1));

    #[better(lower)]
    measure unplaced = len(
            filter(
                let.files,
                |f| ui_bound_source(f.path)
                    && !any(let.sources, |p| p == f.path || endswith(p, "/" + f.path)),
            ),
        );

    #[better(lower)]
    measure bad_imports = sum(
            map(let.roots, |r| len(ui_import_problems(r.name, default(r.uses, [])))),
        );

    #[better(lower)]
    measure foreign_files = len(
            filter(let.files, |f| contains(["go", "js", "mjs", "css", "cpp", "hpp"], f.ext)),
        );

    #[better(lower)]
    measure foreign_strings = sum(map(let.packages, |p| len(foreign_code(p))));

    /// These counts describe the baseline revision, with the goal of zero.
    scenario source-and-imports {
        expect {
            len(let.files) > 0 && len(let.packages) > 0;
            measures.unowned == 0;
            measures.unplaced == 0;
            measures.bad_imports == 0;
            measures.foreign_files <= 51;
            all(let.packages, |p| len(foreign_code(p)) <= ui_literal_budget(p));
        }
    }

    /// The same rule blocks upward imports, peers and an unknown dependency.
    scenario reject-crossings {
        expect {
            ui_import_problems("entaxis-ui-kit", ["entaxis-ui"]) == [];
            ui_import_problems("entaxis-ui", ["entaxis-ui-kit"]) == ["entaxis-ui-kit"];
            ui_import_problems("entaxis-ui-headless", ["entaxis-ui-web"]) == ["entaxis-ui-web"];
            ui_import_problems("entaxis-ui-evolve", ["html", "missing"]) == ["html", "missing"];
        }
    }
}

/// Per-file ownership, including uncovered and multiply covered paths.
query inventory {
    package ui-proof
    | answer map(ui_files(), |f| {path: f.path, owners: ui_owners(f.path), bytes: f.bytes})
}

/// The sources actually tracked by Git, including handwritten and recorded evidence.
data-input ui_files {
    tree: {root: ".", tracked: true, files: ["**"]};
}

/// A file belongs to one UI owner. Name every non-spec exception, so a new script cannot be added
/// under an existing directory. Retire each exception with its file.
file-set portable {
    kind: "ui-owner";
    paths: [
        "0-spec/**.spec",
        "spec/entaxis-ui.spec",
        "spec/entaxis-ui/*.spec",
        "spec/entaxis-ui-author.spec",
        "spec/entaxis-ui-author/*.spec",
        "spec/entaxis-ui-engine.spec",
        "spec/entaxis-ui-engine/*.spec",
        "spec/entaxis-ui-fitting.spec",
        "spec/entaxis-ui-jsx.spec",
        "spec/entaxis-ui-layout.spec",
        "spec/entaxis-ui-layout/*.spec",
        "spec/entaxis-ui-placement.spec",
        "spec/entaxis-ui-surface.spec",
    ];
}

/// Theme conventions and reusable controls.
file-set kit {
    kind: "ui-owner";
    paths: [
        "1-kit/**.spec",
        "spec/entaxis-ui-kit.spec",
        "spec/entaxis-ui-kit/*.spec",
        "spec/entaxis-ui-forms.spec",
        "targets/defaults/theme.spec",
    ];
}

/// Host-neutral transitions and assertions.
file-set headless {
    kind: "ui-owner";
    paths: ["2-headless/**.spec", "targets/headless/*.spec"];
}

/// Browser rendering, observation and driver contracts.
file-set browser {
    kind: "ui-owner";
    paths: [
        "2-web/**.spec",
        "2-web-react/**.spec",
        "2-web-vue/**.spec",
        "targets/layout/entaxis-layout-web.spec",
        "targets/web/entaxis-ui-web.spec",
        "targets/web/entaxis-ui-surface-web.spec",
        "targets/web/entaxis-ui-code-web.spec",
        "targets/web/web-driver.mjs",
        "targets/web/inline-review.mjs",
        "targets/web/navigation-test.mjs",
    ];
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

/// The terminal target can grow independently.
file-set terminal {
    kind: "ui-owner";
    paths: ["2-tui/**.spec"];
}

/// Web composition and packaging, including the current command entry points.
file-set composition {
    kind: "ui-owner";
    paths: [
        "3-web/**.spec",
        "targets/web/entaxis-ui-document.spec",
        "targets/web/entaxis-ui-document/*.spec",
        "targets/web/entaxis-ui-kit-web.spec",
        "targets/starter/*.spec",
        "dev.go",
        "go.mod",
        "main.go",
        "main_test.go",
        "integration_test.go",
        "playground.go",
        "publish.go",
    ];
}

/// Development-only inspection, experiments and runner assets.
file-set studio {
    kind: "ui-owner";
    paths: [
        "studio/**.spec",
        "spec/entaxis-ui-tools.spec",
        "runner/**.spec",
        "runner.go",
        "runner_test.go",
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
        "examples/**.spec",
        "examples/*/README.md",
        "examples/form/assets/editor.js",
        "examples/form/entaxis.ui.json",
        "examples/form/verify.mjs",
        "examples/library/browser.mjs",
        "examples/pages/tutorial.patch",
        "examples/tutorial/component.patch",
        "spec/entaxis-ui-chapter-jsx.spec",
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
        ".gitignore",
        "AGENTS.md",
        "CLAUDE.md",
        "DEVELOPMENT.md",
        "README.md",
        "entaxis-ui.md",
        "entaxis.world.yaml",
        "Layout.yml",
        "Library.yml",
        "Pages.yml",
        "Taskfile.yml",
        "Tutorial.yml",
        "roadmap.spec",
        "ui-proof.spec",
        "systems-ui.spec",
    ];
}

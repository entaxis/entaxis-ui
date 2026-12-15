part entaxis-ui-command;

/// Relative paths in a standalone Linux installation. A source build also needs the toolchain at
/// build time. The installed command resolves its own neighbours.
struct Distribution {
    launcher: String,
    companion: String,
    release: List<String>,
    examples: List<String>,
}

/// Run a trusted helper against the installed catalog and one SDK root. Application packages and
/// private paths never contribute to these arguments.
struct SdkCommand {
    source: String,
    args: List<String>,
}

/// Studio can embed a snapshot or read a running project. The playground receives neither.
enum RuntimeMode { playground, archive, live }

/// Build Studio in its own closure. Only the file host supplies the project metadata, output
/// directory and site path. An offline review has no server command.
struct StudioPlan {
    sdk: List<String>,
    assets: List<String>,
    build: List<String>,
    serve: List<String>,
    runtime: SdkCommand,
}

/// The launcher appends the renderer's output path only when the project has a stylesheet.
fn stylesheet_command() -> SdkCommand {
    {
        source: "2-web/entaxis-ui-sheet.spec",
        args: [
            "--closure",
            "entaxis-ui-sheet",
            "query",
            "@entaxis-ui-sheet/link",
            "--lines",
            "--exit-status",
            "--in",
        ],
    }
}

/// The interpreter arrives on stdin. The public playground and private reviews use separate
/// invocations, including when a live review serves the playground as its application.
fn bundle_command(mode: RuntimeMode) -> SdkCommand {
    {
        source: ".",
        args: [
            "--closure",
            "entaxis-ui-offline",
            "run",
            "--system",
            "entaxis-ui-offline/Runtime",
            "--entry",
            "bundle",
            "--execute",
            "--arg",
            str(mode == "archive"),
            "--arg",
            str(mode == "live"),
        ],
    }
}

/// A separate preview package belongs only to the live server. Loading the two systems from the
/// same package or discovering one standalone suite needs no additional closure.
fn studio_plan(live: Bool, suite: String, preview: String, port: Int) -> StudioPlan {
    let owner = first(split(preview, "/"));
    let extra = if owner == first(split(suite, "/")) { [] } else { ["--closure", owner] };
    {
        sdk: [
            "2-web/entaxis-ui-code-web.spec",
            "targets/web/entaxis-ui-styles.spec",
            "targets/web/entaxis-ui-surface-web.spec",
            "0-spec/entaxis-ui-surface.spec",
        ],
        assets: ["interpreter.js", "site.css", "mark.svg", "inter-deck.woff2", "OFL.txt"],
        build: [
            "--closure",
            "entaxis-ui-runner",
            "simulate",
            "--system",
            "entaxis-ui-runner/App",
            "--scenario",
            "build",
            "--field",
            "files",
            "--as",
            "json",
            "--param",
        ],
        serve: if live {
            extra + ["serve", "--addr", "127.0.0.1:" + str(port), "--site"]
        } else {
            []
        },
        runtime: bundle_command(if live { "live" } else { "archive" }),
    }
}

/// Only a starter needs the built-in page assembler. The application cannot contribute paths under
/// the embedded SDK root.
fn project_sources(starter: Bool) -> List<String> {
    let common = ["0-spec", "1-kit", "2-web", "targets/web", "3-web/entaxis-ui-publication.spec"];
    if starter { common + ["3-web/starter"] } else { common }
}

/// The starter, stylesheet reader and Studio all resolve the same narrow catalog.
fn catalog_files() -> List<String> {
    [
        "systems/specs/std/html.spec",
        "systems/specs/pillars/information.spec",
        "systems/specs/pillars/logic.spec",
    ]
}

/// Distribute both notices with the interpreter and the installed command.
fn runtime_notices() -> List<String> {
    ["LICENSE", "THIRD-PARTY-NOTICES"]
}

/// Both the installed archive and every invocation use these relative paths.
fn distribution() -> Distribution {
    {
        launcher: "bin/entaxis-ui",
        companion: "bin/entaxis-ui-host",
        release: ["bin/entaxis-systems", "bin/entaxis-realize"] + catalog_files()
            + runtime_notices(),
        examples: ["examples/books/books-app.spec", "examples/books/entaxis.ui.json"],
    }
}

/// Keep the optional browser observer separate from the standalone starter. The same relative paths
/// are installed under entaxis-ui/browser and checked in isolation. A trailing slash selects
/// regular .spec files only, including part files needed for a linked screen or synthetic owner.
fn browser_package() -> List<String> {
    [
        "targets/web/static-review.mjs",
        "targets/web/static-evidence.mjs",
        "targets/web/inline-review.mjs",
        "targets/web/web-driver.mjs",
        "runner/plan.mjs",
        "runner/assets/observation.js",
        "website/assets/interpreter.js",
        "website/runtime/entaxis_systems.wasm.gz",
        "runner/assets/preview.js",
        "runner/inline/entaxis-ui-inline.spec",
        "runner/edits/",
        "runner/autosave/",
        "runner/collections/",
        "studio/web/entaxis-ui-journeys.spec",
        "3-web/entaxis-ui-http.spec",
        "3-web/entaxis-ui-command.spec",
        "3-web/entaxis-ui-command/",
        "3-web/entaxis-ui-publication.spec",
        "0-spec/",
        "1-kit/",
        "2-headless/",
        "2-web/",
        "targets/web/",
        "studio/analysis/",
        "fixtures/http/",
    ]
}

/// The same inputs stage a fresh local installation and describe the minimum package.
query installation {
    package entaxis-ui-command
    | answer distribution()
}

/// Stage the verified browser driver in the development add-on.
query observer {
    package entaxis-ui-command
    | answer browser_package()
}

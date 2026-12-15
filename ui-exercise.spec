/// Check the installed CLI, recorded examples and the models behind Studio. These are repository
/// checks. An application needs neither this package nor access to the developer's tools.
package ui-exercise;
layer world;
use app, app-theme, boundary, entaxis-ui-site;

/// The observed binary, the source suites and the command outputs read by ui-results.
domain commands;

/// Every call passes paths as individual arguments. A single closure declaration serves both
/// validation and testing. An unrelated application cannot supply a missing package.
fn roots(paths: List<String>, packages: List<String>) -> List<String> {
    flatten(map(paths, |path| ["-w", path])) + flatten(map(packages, |name| ["--closure", name]))
}

/// Stage the reference examples as standalone projects. Validate the paths before any writes.
fn gallery_files() -> Map<String, String> {
    from_entries(map(gallery_projects(), |p| {key: p.name + "/app/index.spec", value: p.source}))
}

/// Compile the checks against the paths of the same installed release.
fn suites(release: String) -> Map<String, List<String>> {
    let compiler = [release + "/bin/entaxis-systems"];
    let catalog = release + "/systems/specs";
    let surface = "0-spec/entaxis-ui-surface.spec";
    let studio = ["studio", surface];
    let web = [
        "2-web/entaxis-ui-code-web.spec",
        "targets/web/entaxis-ui-styles.spec",
        "targets/web/entaxis-ui-surface-web.spec",
    ];
    let site = ["0-spec", "1-kit", "2-web", "website", "targets/web"];
    let standard = map(
        ["std/html.spec", "pillars/information.spec", "pillars/logic.spec"],
        |file| catalog + "/" + file,
    );
    {
        author: compiler + roots(["0-spec", "fixtures/author.spec"], ["entaxis-ui-author-tests"]),
        chapter: compiler + roots(
            [
                "0-spec",
                "fixtures/entaxis-ui-chapter-jsx.spec",
                "fixtures/author-chapter.spec",
                "targets/web",
                "2-headless",
                catalog,
            ],
            ["author-chapter"],
        ),
        kit: compiler + roots(
            ["0-spec", "1-kit", "targets/web/entaxis-ui-kit-web.spec", "fixtures/kit.spec"],
            ["entaxis-ui-kit-tests"],
        ),
        fit: compiler + roots(["0-spec"], ["entaxis-ui-fitting"]),
        gallery: compiler + ["--no-stdlib"] + roots(["ui-gallery.spec", catalog], ["ui-gallery"]),
        form: compiler + roots(["examples/form/entaxis-ui-form.spec"], ["entaxis-ui-form"]),
        site: compiler + ["--no-stdlib"] + roots(site + standard, ["entaxis-ui-site"]),
        fields: compiler + roots(["0-spec", "1-kit", "fixtures/fields.spec"], ["form-fixtures"]),
        navigation: compiler + roots([surface, "fixtures/navigation.spec"], []),
        journeys: compiler + roots(
            studio + [catalog],
            ["entaxis-ui-edits", "entaxis-ui-layout-search", "entaxis-ui-journeys"],
        ),
        observations: compiler + roots(["studio/analysis/entaxis-ui-observations.spec"], []),
        history: compiler + roots(["studio/analysis/entaxis-ui-history.spec"], []),
        evolve: compiler + roots(["studio/analysis/entaxis-ui-evolve.spec"], []),
        studio: compiler + roots(studio + web + [catalog], ["entaxis-ui-runner"]),
    }
}

/// Keep each public entry point and every source part in the formatting check.
fn formatted() -> List<String> {
    [
        "0-spec/entaxis-ui-author.spec",
        "0-spec/entaxis-ui-author",
        "0-spec/entaxis-ui-jsx.spec",
        "fixtures/entaxis-ui-chapter-jsx.spec",
        "0-spec/entaxis-ui-fitting.spec",
        "1-kit/entaxis-ui-kit.spec",
        "1-kit/entaxis-ui-kit",
        "targets/web/entaxis-ui-kit-web.spec",
        "fixtures/kit.spec",
        "website",
        "examples/form",
        "3-web",
        "targets/web/entaxis-ui-styles.spec",
        "2-web/entaxis-ui-document.spec",
        "2-web/entaxis-ui-document",
        "2-web/entaxis-ui-code-web.spec",
        "runner",
        "studio",
        "0-spec/entaxis-ui-surface.spec",
        "1-kit/entaxis-ui-forms.spec",
        "fixtures/navigation.spec",
        "fixtures/fields.spec",
    ]
        + pluck(authoring(), "path")
}

/// An incomplete example has no valid page.
fn readme_page(markdown: String) -> String {
    let opened = split(markdown, "```jsx\n");
    let closed = split(default(opened[1], ""), "\n```");
    if len(closed) < 2 { "" } else { first(closed) + "\n" }
}

/// Use the caller's pinned release for each check. Every command uses a path to the executable.
#[abstract(true), domain(commands)]
system Toolchain {
    params {
        release: String;
        workspace: String;
    }
}

/// Read the public help from the executable before starting any command that needs the engines.
#[extends(Toolchain), domain(commands)]
system Installed {
    state {
        usage: String;
    }

    observe {
        run: ["build/entaxis-ui", "--help"];
        outputs: {usage: "result.stdout"};
    }
}

/// The source suites have run against their own closures.
#[extends(Toolchain), domain(commands)]
system Checked {}

/// All named commands have produced their output. ui-results checks the contents independently.
#[domain(commands)]
system Captured {
    state {
        complete: Bool;
    }
}

/// Get every authoring fixture, including new ones, from the checkout.
data-input authoring {
    tree: {root: ".", files: ["fixtures/author*.spec"]};
}

/// The reference also ships with the launcher.
data-input usage_text {
    file: "CLI.txt";
    type: "string";
}

/// The reader can compile the first documented JSX example in a fresh directory.
data-input readme {
    file: "README.md";
    type: "string";
}

/// Run each source suite and keep its exit code as separate evidence in the checked plan.
adapter sources {
    from: "Protected";
    to: "Checked";
    effects: ["reads", "spawns", "writes"];
    cost: "1";
    checks: [
        {
            name: "format",
            run: ["${params.release}/bin/entaxis-systems", "fmt", "--check", "${formatted()}"],
        },
        {name: "check-author", run: ["${suites(params.release).author}", "check"]},
        {name: "test-author", run: ["${suites(params.release).author}", "test", "--full"]},
        {name: "check-chapter", run: ["${suites(params.release).chapter}", "check"]},
        {name: "test-chapter", run: ["${suites(params.release).chapter}", "test", "--full"]},
        {
            name: "kit",
            run: ["${suites(params.release).kit}", "test", "--under", "fixtures", "--full"],
        },
        {
            name: "fit",
            run: [
                "${suites(params.release).fit}",
                "test",
                "--system",
                "entaxis-ui-fitting/Fit",
                "--full",
            ],
        },
        {name: "check-site", run: ["${suites(params.release).site}", "check"]},
        {
            name: "target",
            run: [
                "${suites(params.release).site}",
                "test",
                "--under",
                "2-web",
                "--under",
                "targets/web",
                "--full",
            ],
        },
        {
            name: "site",
            run: ["${suites(params.release).site}", "test", "--under", "website", "--full"],
        },
        {name: "profile", run: ["${suites(params.release).form}", "test", "--full"]},
        {
            name: "discovery",
            run: [
                "${params.release}/bin/entaxis-systems",
                "--no-stdlib",
                "-w",
                "studio/analysis/entaxis-ui-discovery.spec",
                "test",
                "--full",
            ],
        },
        {name: "publication", run: ["build/entaxis-ui", "test", "website"]},
        {name: "fields", run: ["${suites(params.release).fields}", "test", "--full"]},
        {name: "navigation", run: ["${suites(params.release).navigation}", "test", "--full"]},
        {
            name: "drawer",
            run: [
                "${suites(params.release).navigation}",
                "check-model",
                "navigation-fixtures/Drawer",
                "--no-reduce",
            ],
        },
        {
            name: "journeys",
            run: ["${suites(params.release).journeys}", "test", "--under", "studio", "--full"],
        },
        {name: "observations", run: ["${suites(params.release).observations}", "test", "--full"]},
        {name: "history", run: ["${suites(params.release).history}", "test", "--full"]},
        {
            name: "evolve",
            run: [
                "${suites(params.release).evolve}",
                "test",
                "--system",
                "entaxis-ui-evolve/Search",
                "--full",
            ],
        },
        {
            name: "studio",
            run: ["${suites(params.release).studio}", "test", "--under", "studio", "--full"],
        },
    ];
}

/// Each successful call creates its own stdout file. Core stops at the first failing command.
adapter examples {
    from: "Checked";
    to: "Captured";
    effects: ["reads", "spawns", "writes"];
    cost: "1";
    when: [
        gallery_complete(),
        len(gallery_projects()) > 0,
        all(gallery_projects(), |p| matches_regex(p.name, "^[a-zA-Z][a-zA-Z0-9_]*$")),
    ];
    action: {
        writes: [
            {
                path: "${params.workspace}/readme/index.spec",
                as: "text",
                value: readme_page(readme()),
            },
            {path: "${params.workspace}/gallery", as: "tree", value: gallery_files()},
            {
                path: "build/commands/gallery.json",
                value: {
                    root: params.workspace + "/gallery",
                    catalog: params.release + "/systems/specs",
                    names: pluck(gallery_projects(), "name"),
                },
            },
        ],
        run: ["build/entaxis-ui", "render", "${params.workspace}/readme"],
        stdout_file: "build/commands/readme.html",
        then: [
            {
                run: [
                    "${suites(params.release).gallery}",
                    "test",
                    "--except",
                    "${params.release}/systems/specs",
                    "--full",
                ],
            },
            {
                run: ["${suites(params.release).gallery}", "gate", "run", "ui-gallery/Examples"],
                stdout_file: "build/commands/gallery.log",
            },
            {
                run: [
                    "${suites(params.release).form}",
                    "check-model",
                    "entaxis-ui-form/ProfileForm",
                ],
                stdout_file: "build/form-model.json",
            },
            {
                run: ["build/entaxis-ui", "simulate", "examples/form", "--scenario", "save"],
                stdout_file: "build/commands/save.json",
            },
            {
                run: ["build/entaxis-ui", "simulate", "examples/form", "--scenario", "refuse"],
                stdout_file: "build/commands/refuse.json",
            },
            {
                run: ["build/entaxis-ui", "simulate", "examples/form", "--scenario", "retry"],
                stdout_file: "build/commands/retry.json",
            },
            {
                run: ["build/entaxis-ui", "derive", "examples/form"],
                stdout_file: "build/commands/derived.yaml",
            },
            {
                run: [
                    "build/entaxis-ui",
                    "random-walk",
                    "examples/form",
                    "--walks",
                    "100",
                    "--depth",
                    "5",
                ],
                stdout_file: "build/commands/walks.json",
            },
            {
                run: ["build/entaxis-ui", "optimize", "--param", "min_card=320"],
                stdout_file: "build/commands/grid-320.json",
            },
            {
                run: ["build/entaxis-ui", "hill-climb", "--param", "min_card=320"],
                stdout_file: "build/commands/path-320.json",
            },
            {
                run: ["build/entaxis-ui", "optimize", "--param", "min_card=360"],
                stdout_file: "build/commands/grid-360.json",
            },
            {
                run: ["build/entaxis-ui", "hill-climb", "--param", "min_card=360"],
                stdout_file: "build/commands/path-360.json",
            },
            {
                run: ["build/entaxis-ui", "optimize", "--param", "min_card=385"],
                stdout_file: "build/commands/grid-385.json",
            },
            {
                run: ["build/entaxis-ui", "hill-climb", "--param", "min_card=385"],
                stdout_file: "build/commands/path-385.json",
            },
        ],
        outputs: {complete: result.exit == 0},
    };
    checks: [{name: "all-reports", expr: next.complete}];
}

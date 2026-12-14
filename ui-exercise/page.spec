part ui-exercise;

/// Keep the first project in a path with spaces. All edits target the temporary project.
fn first_page(home: String, verb: String) -> List<String> {
    ["build/entaxis-ui", verb, home + "/my first project"]
}

/// Rebuild into the original directory so the command must check the previous receipt.
fn publish_page(home: String) -> List<String> {
    first_page(home, "build") + ["--out", home + "/page"]
}

/// Read the same checked sources as the standalone project.
fn welcome() -> String {
    spec_source("app").text
}

/// A project theme can override the default palette.
fn palette() -> String {
    spec_source("app-theme").text
}

/// A project stylesheet containing text that cannot safely be inlined.
fn sample_sheet() -> String {
    "#title::after { content: \"¶ </style>\" }"
}

/// The page is ready to compare with the renderer.
#[extends(Toolchain), domain(commands)]
system Starter {}

/// The page's original file list remains available after introducing a missing import.
#[extends(Toolchain), domain(commands)]
system MissingImport {
    state {
        files: List<String>;
    }
}

/// The project now imports the kit but supplies a rejected palette.
#[extends(Toolchain), domain(commands)]
system InvalidTheme {}

/// The corrected project publishes new colors and escaped text.
#[extends(Toolchain), domain(commands)]
system Repaired {}

/// The user's manual change must survive a rebuild.
#[extends(Toolchain), domain(commands)]
system Edited {}

/// The stylesheet changes only the web representation.
#[extends(Toolchain), domain(commands)]
system Styled {}

/// Keep both independent presentations for the result checks. No browser runtime is needed.
adapter first {
    from: "Installed";
    to: "Starter";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        run: ["${first_page(params.workspace, 'init')}"],
        then: [
            {run: ["${publish_page(params.workspace)}"]},
            {
                run: ["${first_page(params.workspace, 'render')}"],
                stdout_file: "build/commands/page.html",
            },
            {
                run: ["${first_page(params.workspace, 'tree')}"],
                stdout_file: "build/commands/page.json",
            },
        ],
    };
    checks: [
        {name: "help", expr: state.usage == usage_text()},
        {name: "no-overwrite", run: ["${first_page(params.workspace, 'init')}"], expect: 1},
        {
            name: "source",
            run: [
                "/usr/bin/cmp",
                "website/hello/index.spec",
                "${params.workspace}/my first project/index.spec",
            ],
        },
        {name: "jsx", expr: !contains(welcome(), "decl(") && !contains(welcome(), "jsx_project")},
        {
            name: "same-page",
            run: [
                "/usr/bin/cmp",
                "build/commands/page.html",
                "${params.workspace}/page/index.html",
            ],
        },
        {name: "example", run: ["${first_page(params.workspace, 'test')}"]},
        {
            name: "absent",
            run: ["${first_page(params.workspace, 'render')}", "--page", "missing.html"],
            expect: 1,
        },
    ];
}

/// Access to the full installation must not extend the starter's declared closure.
adapter restrict {
    from: "Starter";
    to: "MissingImport";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        via: {
            primitive: "boundary/fs_list",
            input: {path: params.workspace + "/page", recursive: false},
        },
        outputs: {files: sorted(keys(result.entries))},
        writes: [
            {
                path: "${params.workspace}/my first project/index.spec",
                as: "text",
                value: replace(welcome(), "use entaxis-ui-kit;", "use entaxis-ui-kit, storage;"),
            },
        ],
    };
    checks: [
        {name: "two-files", expr: next.files == ["index.html", "theme.css"]},
        {name: "test-import", run: ["${first_page(params.workspace, 'test')}"], expect: 1},
        {name: "render-import", run: ["${first_page(params.workspace, 'render')}"], expect: 1},
        {
            name: "review-import",
            run: [
                "${first_page(params.workspace, 'test')}",
                "--ui",
                "--no-open",
                "--out",
                "${params.workspace}/offline",
            ],
            expect: 1,
        },
    ];
}

/// A theme with white text on a white accent must leave the published page intact.
adapter reject {
    from: "MissingImport";
    to: "InvalidTheme";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {
                path: "${params.workspace}/my first project",
                as: "tree",
                value: {
                    "index.spec": welcome(),
                    "theme.spec": replace(palette(), "[13, 77, 145]", "[255, 255, 255]"),
                },
            },
        ],
    };
    checks: [
        {name: "reject-theme", run: ["${publish_page(params.workspace)}"], expect: 1},
        {
            name: "retain-page",
            run: [
                "/usr/bin/cmp",
                "build/commands/page.html",
                "${params.workspace}/page/index.html",
            ],
        },
    ];
}

/// Read both files back from the replaced directory for the independent assertions.
adapter repair {
    from: "InvalidTheme";
    to: "Repaired";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {
                path: "${params.workspace}/my first project",
                as: "tree",
                value: {
                    "index.spec": replace(welcome(), "world", "<b>A & B</b>"),
                    "theme.spec": palette(),
                },
            },
        ],
        run: ["${publish_page(params.workspace)}"],
        then: [
            {
                run: [
                    "/usr/bin/cp",
                    "${params.workspace}/page/index.html",
                    "${params.workspace}/page/theme.css",
                    "build/commands/",
                ],
            },
        ],
    };
    checks: [{name: "repaired-model", run: ["${first_page(params.workspace, 'test')}"]}];
}

/// Preserve a manual edit. Capture the next project's page and tree before adding its stylesheet.
adapter protect {
    from: "Repaired";
    to: "Edited";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {path: "${params.workspace}/page/index.html", as: "text", value: "'edited'"},
            {path: "${params.workspace}/expected", as: "text", value: "'edited'"},
        ],
        run: ["build/entaxis-ui", "init", "${params.workspace}/style"],
        then: [
            {
                run: ["build/entaxis-ui", "render", "${params.workspace}/style"],
                stdout_file: "build/commands/plain.html",
            },
            {
                run: ["build/entaxis-ui", "tree", "${params.workspace}/style"],
                stdout_file: "build/commands/plain.json",
            },
        ],
    };
    checks: [
        {
            name: "same-starter",
            run: ["/usr/bin/cmp", "build/commands/page.html", "build/commands/plain.html"],
        },
        {name: "refuse-edit", run: ["${publish_page(params.workspace)}"], expect: 1},
        {
            name: "retain-edit",
            run: [
                "/usr/bin/cmp",
                "${params.workspace}/expected",
                "${params.workspace}/page/index.html",
            ],
        },
    ];
}

/// Rebuild before rendering again. The second project links to the same stylesheet.
adapter stylesheet {
    from: "Edited";
    to: "Styled";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {path: "${params.workspace}/style/entaxis.ui.css", as: "text", value: sample_sheet()},
            {path: "${params.workspace}/original.css", as: "text", value: sample_sheet()},
        ],
        run: [
            "build/entaxis-ui",
            "build",
            "${params.workspace}/style",
            "--out",
            "${params.workspace}/styled",
        ],
        then: [
            {
                run: ["build/entaxis-ui", "render", "${params.workspace}/style"],
                stdout_file: "build/commands/styled.html",
            },
            {
                run: ["build/entaxis-ui", "tree", "${params.workspace}/style"],
                stdout_file: "build/commands/styled.json",
            },
            {run: ["build/entaxis-ui", "init", "${params.workspace}/alias"]},
            {run: ["build/entaxis-ui", "render", "${params.workspace}/alias"]},
            {
                run: [
                    "/usr/bin/ln",
                    "-s",
                    "${params.workspace}/style/entaxis.ui.css",
                    "${params.workspace}/alias/entaxis.ui.css",
                ],
            },
        ],
    };
    checks: [
        {
            name: "unmodified-tree",
            run: ["/usr/bin/cmp", "build/commands/plain.json", "build/commands/styled.json"],
        },
        {
            name: "linked-page",
            run: [
                "/usr/bin/cmp",
                "build/commands/styled.html",
                "${params.workspace}/styled/index.html",
            ],
        },
        {
            name: "literal-css",
            run: [
                "/usr/bin/cmp",
                "${params.workspace}/original.css",
                "${params.workspace}/styled/entaxis.ui.css",
            ],
        },
        {
            name: "reject-link",
            run: ["build/entaxis-ui", "render", "${params.workspace}/alias"],
            expect: 1,
        },
    ];
}

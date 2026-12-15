part ui-exercise;

/// A checked project can carry opaque extension settings. The command consumes only its fields.
fn publication_project(source: String, manifest: String) -> Map<String, String> {
    {"site.spec": source, "entaxis.ui.json": manifest, "assets/example": "asset"}
}

/// A fixed project and one argument per case make each refusal independently reproducible.
fn publish_files(home: String, directory: String) -> List<String> {
    ["build/entaxis-ui", "build", home + "/publication", "--out", home + "/" + directory]
}

/// Run the installed offline reviewer with the real publication fixture.
fn review_files(home: String, destination: String) -> List<String> {
    [
        "build/entaxis-ui",
        "test",
        home + "/publication",
        "--ui",
        "--no-open",
        "--out",
        home + "/" + destination,
    ]
}

/// The real command has published the fixture and refused invalid changes to it.
#[extends(Toolchain), domain(commands)]
system Published {}

/// The application and its private review have independent output paths.
#[extends(Toolchain), domain(commands)]
system Separated {}

/// A linked asset must also leave the original page intact.
#[extends(Toolchain), domain(commands)]
system Protected {}

/// A separate model keeps the test publisher independent of the planner and any real application.
#[extends(Toolchain), domain(commands)]
system Publisher {
    state {
        source: String;
    }
}

/// Read the fixture once and keep it identical across the different manifest checks.
adapter publisher {
    from: "Styled";
    to: "Publisher";
    effects: ["reads"];
    cost: "1";
    action: {
        via: {primitive: "boundary/fs_read", input: {path: "'testdata/publication/site.spec'"}},
        outputs: {source: result.content},
    };
    checks: [{name: "fixture", expr: len(next.source) > 0}];
}

/// First publish valid output. Repeat the same call with one changed fact each time. A refusal must
/// preserve the page and any independent sibling receipt.
adapter publish {
    from: "Publisher";
    to: "Published";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {
                path: "${params.workspace}/publication",
                as: "tree",
                value: publication_project(
                    state.source,
                    to_json(
                        {
                            System: "publication/Site",
                            scenario: null,
                            stateful: {screen: "books"},
                            extensions: {playground: true},
                        },
                    ),
                ),
            },
            {
                path: "${params.workspace}/bad-settings",
                as: "tree",
                value: publication_project(
                    state.source,
                    to_json({system: "publication/Site", playground: "false"}),
                ),
            },
            {
                path: "${params.workspace}/bad-json",
                as: "tree",
                value: publication_project(state.source, "system: publication/Site"),
            },
            {path: "${params.workspace}/.reserved.entaxis-ui", as: "text", value: "'mine'"},
            {path: "${params.workspace}/sibling", as: "text", value: "'mine'"},
            {path: "${params.workspace}/original", as: "text", value: "'site'"},
        ],
        run: ["${publish_files(params.workspace, 'published')}"],
    };
    checks: [
        {
            name: "invalid-settings",
            run: ["build/entaxis-ui", "info", "${params.workspace}/bad-settings"],
            expect: 1,
        },
        {
            name: "strict-json",
            run: ["build/entaxis-ui", "info", "${params.workspace}/bad-json"],
            expect: 1,
        },
        {
            name: "occupied-receipt",
            run: ["${publish_files(params.workspace, 'reserved')}"],
            expect: 1,
        },
        {
            name: "recursive-output",
            run: ["${publish_files(params.workspace, 'publication/assets/site')}"],
            expect: 1,
        },
        {
            name: "escape",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "path=../escaped"],
            expect: 1,
        },
        {
            name: "absolute",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "path=/abs"],
            expect: 1,
        },
        {
            name: "dot-prefix",
            run: [
                "${publish_files(params.workspace, 'published')}",
                "--param",
                "path=./index.html",
            ],
            expect: 1,
        },
        {
            name: "double-slash",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "path=a//b"],
            expect: 1,
        },
        {
            name: "parent",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "path=a/../b"],
            expect: 1,
        },
        {
            name: "dot",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "path=."],
            expect: 1,
        },
        {
            name: "null",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "content=null"],
            expect: 1,
        },
        {
            name: "blank",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "content=\" \""],
            expect: 1,
        },
        {
            name: "boolean",
            run: ["${publish_files(params.workspace, 'published')}", "--param", "content=false"],
            expect: 1,
        },
        {
            name: "unchanged-receipt",
            run: [
                "/usr/bin/cmp",
                "${params.workspace}/sibling",
                "${params.workspace}/.reserved.entaxis-ui",
            ],
        },
        {
            name: "no-installation",
            run: ["/usr/bin/test", "!", "-e", "${params.workspace}/reserved"],
        },
        {
            name: "untouched",
            run: [
                "/usr/bin/cmp",
                "${params.workspace}/original",
                "${params.workspace}/published/index.html",
            ],
        },
        {
            name: "extension-isolation",
            run: [
                "/usr/bin/test",
                "!",
                "-e",
                "${params.workspace}/published/playground-runtime.js",
            ],
        },
    ];
}

/// Check the destination through a directory alias as well as directly. Also simulate an old review
/// copied into the assets under a new name without its receipt.
adapter separate {
    from: "Published";
    to: "Separated";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        run: ["${review_files(params.workspace, 'offline')}"],
        then: [
            {
                run: [
                    "/usr/bin/ln",
                    "-s",
                    "${params.workspace}/publication/assets",
                    "${params.workspace}/asset-link",
                ],
            },
            {
                run: [
                    "/usr/bin/cp",
                    "-R",
                    "${params.workspace}/publication",
                    "${params.workspace}/copy",
                ],
            },
            {
                run: [
                    "/usr/bin/cp",
                    "${params.workspace}/offline/project.js",
                    "${params.workspace}/copy/assets/renamed.js",
                ],
            },
        ],
    };
    checks: [
        {
            name: "private-output",
            run: ["${review_files(params.workspace, 'publication/assets/sub/review')}"],
            expect: 1,
        },
        {name: "alias-is-a-link", run: ["/usr/bin/test", "-L", "${params.workspace}/asset-link"]},
        {
            name: "aliased-output",
            run: ["${review_files(params.workspace, 'asset-link/sub/review')}"],
            expect: 1,
        },
        {
            name: "no-new-directory",
            run: ["/usr/bin/test", "!", "-e", "${params.workspace}/publication/assets/sub"],
        },
        {
            name: "private-input",
            run: [
                "build/entaxis-ui",
                "build",
                "${params.workspace}/copy",
                "--out",
                "${params.workspace}/published",
            ],
            expect: 1,
        },
        {
            name: "nothing-copied",
            run: ["/usr/bin/test", "!", "-e", "${params.workspace}/published/renamed.js"],
        },
    ];
}

/// A clean repeat proves the receipt still works before introducing the symlink.
adapter link {
    from: "Separated";
    to: "Protected";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        run: ["${publish_files(params.workspace, 'published')}"],
        then: [
            {
                run: [
                    "/usr/bin/ln",
                    "-s",
                    "${params.workspace}/publication",
                    "${params.workspace}/publication/assets/link",
                ],
            },
        ],
    };
    checks: [
        {
            name: "reject-asset-link",
            run: ["${publish_files(params.workspace, 'published')}"],
            expect: 1,
        },
        {
            name: "preserve-page",
            run: [
                "/usr/bin/cmp",
                "${params.workspace}/original",
                "${params.workspace}/published/index.html",
            ],
        },
    ];
}

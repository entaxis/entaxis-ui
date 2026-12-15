/// Exercise Studio on the public form, starter and counter fixtures. Only the test target needs the
/// Linux utilities, Node and the installed browser. The programs under test see an empty PATH. Keep
/// the plan and run record inside the private workspace. File reads can include source text.
package ui-studio;
layer world;
use boundary;

/// A sequence of checks on the installed CLI and its on-disk output.
domain reviews;

/// Command arguments are individual strings. Reuse the same input and destination for both
/// successful publication and refusal after a manual edit.
fn private_review(base: String, extra: List<String>) -> List<String> {
    ["build/entaxis-ui", "test", base + "/form", "--ui", "--no-open"] + extra
        + ["--out", base + "/private form"]
}

/// Listing a scenario cannot pull the application source into the initial document.
fn lazy_index(html: String) -> Bool {
    all(["entaxis-ui-form/ProfileForm", "save", "refuse", "retry"], |name| contains(html, name))
        && !contains(html, "package entaxis-ui-form")
        && !contains(html, "src=\"project.js\"")
}

/// Only a page under the disposable home can be handed to the browser.
fn local_page(workspace: String, path: String) -> Bool {
    startswith(path, workspace + "/") && endswith(path, "/index.html") && !contains(path, "/../")
        && !contains(path, "\n")
}

/// Use the actual directory containing each printed index.
fn directory(path: String) -> String {
    slice(path, 0, len(path) - len("/index.html"))
}

/// Load the installed catalog and the same trusted starter sources used by the offline publisher.
/// The test reads the finished review as a document. None of its contents enter the checked world.
fn sdk_check(release: String, args: List<String>) -> List<String> {
    let roots = [
        "0-spec",
        "1-kit",
        "2-web",
        "3-web",
        "studio",
        "targets/web",
        "website/hello/index.spec",
        "ui-studio.spec",
        release + "/systems/specs",
    ];
    [release + "/bin/entaxis-systems", "--no-stdlib"] + flatten(map(roots, |path| ["-w", path]))
        + ["--closure", "entaxis-ui-offline", "--closure", "ui-studio"]
        + args
}

/// Check independently selected roots and ordered parts, including the default theme and catalog.
/// Every archive key must stay local. Keep kernel, unrelated models and physical paths out.
fn starter_sources(files: Map<String, String>) -> Bool {
    let author = spec_source("entaxis-ui-author").parts;
    let document = spec_source("entaxis-ui-document").parts;
    let expected = {
        "app.spec": spec_source("app").text,
        "app-theme.spec": spec_source("app-theme").text,
        "entaxis-ui-author/000001.spec": author[0].text,
        "entaxis-ui-document/000001.spec": document[0].text,
        "entaxis-ui-document/000002.spec": document[1].text,
        "html.spec": spec_source("html").text,
    };
    endswith(author[0].file, "project.spec") && endswith(document[0].file, "forms.spec")
        && endswith(document[1].file, "tabs.spec")
        && all(entries(expected), |e| len(e.value) > 0 && files[e.key] == e.value)
        && all(
            keys(files),
            |key| endswith(key, ".spec") && !contains(key, "\\") && !contains(key, ":")
                && !startswith(key, "website/")
                && !contains(["kernel.spec", "entaxis-ui-fitting.spec"], key)
                && !any(split(key, "/"), |s| contains(["", ".", ".."], s)),
        )
}

/// One private working directory per run. Paths to the browser dependencies belong to the test.
#[abstract(true), domain(reviews)]
system Environment {
    params {
        workspace: String;
        release: String;
        node: String;
        modules: String;
        browsers: String;
    }
}

/// A fresh directory under the build root. Core 0.7.2 fs_stat supplies no permission bits.
#[extends(Environment), domain(reviews)]
system Workspace {
    state {
        mode: String;
    }

    observe {
        run: ["/usr/bin/stat", "--format=%a", "--", "${params.workspace}"];
        outputs: {mode: "trim(result.stdout)"};
    }
}

/// The real command produced a private review.
#[extends(Environment), domain(reviews)]
system Published {
    state {
        mode: String;
    }
}

/// The lightweight index and the deferred source have different disclosure rules.
#[abstract(true), extends(Environment), domain(reviews)]
system Inspected {
    state {
        ok: Bool;
    }
}

/// The initial HTML contains the suite but no consumer package.
#[extends(Inspected), domain(reviews)]
system Index {}

/// Only the model was copied into the private payload.
#[extends(Inspected), domain(reviews)]
system Archive {}

/// No private project appeared in a normal build.
#[extends(Inspected), domain(reviews)]
system Separate {}

/// The application and standalone model supply their own output paths. The CLI has to print each
/// path, and the check must read the printed file instead of calculating a cache key.
#[extends(Environment), domain(reviews)]
system Starter {
    state {
        page: String;
    }
}

/// The real website build emitted a checked playground runtime.
#[extends(Inspected), domain(reviews)]
system Playground {
    state {
        page: String;
    }
}

/// The checked starter entry.
#[extends(Inspected), domain(reviews)]
system DefaultPage {
    state {
        page: String;
    }
}

/// Two independent runner documents.
#[extends(Environment), domain(reviews)]
system Counter {
    state {
        page: String;
        failure: String;
    }
}

/// Both pages are ready for browser playback.
#[extends(Inspected), domain(reviews)]
system Ready {
    state {
        page: String;
        failure: String;
    }
}

/// The two published examples passed in Chromium, including the signed form service.
#[extends(Inspected), domain(reviews)]
system Publications {
    state {
        page: String;
        failure: String;
    }
}

/// Offline, interactive and served browser fixtures are separate from discovery.
#[extends(Environment), domain(reviews)]
system Browser {
    state {
        page: String;
        failure: String;
        inline: String;
    }
}

/// A real run exercised the emitted documents and server.
#[extends(Inspected), domain(reviews)]
system Reviewed {}

/// A developer changed the archived project after publication.
#[extends(Environment), domain(reviews)]
system Modified {}

/// Both the refusal and the recorded bytes must agree.
#[extends(Inspected), domain(reviews)]
system Protected {}

/// The archive is a single assignment. Decode its JSON value without running browser code.
query starter {
    input
    | where len(it) == 1
    | select it[0]
    | where startswith(it, "globalThis.entaxisProject = ") && endswith(it, ";")
    | select parse_document(slice(it, len("globalThis.entaxisProject = "), len(it) - 1))
    | where it.live == null && starter_sources(it.files)
    | select "ok"
}

/// Start outside examples so no directory name implies the package layer. Copy the full unmodified
/// fixtures. Ask the platform for the actual mode after the CLI has finished.
adapter publish {
    from: "Workspace";
    to: "Published";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    when: [state.mode == "700"];
    action: {
        run: ["/usr/bin/cp", "-R", "examples/form", "${params.workspace}/form"],
        then: [
            {run: ["/usr/bin/cp", "-R", "testdata/studio", "${params.workspace}/single"]},
            {run: ["${private_review(params.workspace, [])}"]},
            {run: ["/usr/bin/stat", "--format=%a", "--", "${params.workspace}/private form"]},
        ],
        outputs: {mode: trim(result.stdout)},
    };
    checks: [{name: "owner-only", expr: next.mode == "700"}];
}

/// Check the first document from disk.
adapter index {
    from: "Published";
    to: "Index";
    effects: ["reads"];
    cost: "1";
    action: {
        via: {
            primitive: "boundary/fs_read",
            input: {path: params.workspace + "/private form/index.html"},
        },
        outputs: {ok: result.found && lazy_index(result.content)},
    };
    checks: [{name: "deferred", expr: next.ok}];
}

/// The archive contains only the requested model. Both kinds of publication must defend themselves
/// against an attempt to replace one with the other.
adapter archive {
    from: "Index";
    to: "Archive";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        via: {
            primitive: "boundary/fs_read",
            input: {path: params.workspace + "/private form/project.js"},
        },
        outputs: {
            ok: result.found && !contains(result.content, "entaxis-ui-form-site")
                && contains(result.content, "package entaxis-ui-form;"),
        },
    };
    checks: [
        {name: "model-only", expr: next.ok},
        {
            name: "missing-scenario",
            run: ["${private_review(params.workspace, ['--scenario', 'absent'])}"],
            expect: 1,
        },
        {
            name: "extra-parameters",
            run: [
                "build/entaxis-ui",
                "test",
                "${params.workspace}/form",
                "--ui",
                "--param",
                "x=1",
                "--out",
                "${params.workspace}/private form",
            ],
            expect: 1,
        },
        {
            name: "protect-private",
            run: [
                "build/entaxis-ui",
                "build",
                "${params.workspace}/form",
                "--out",
                "${params.workspace}/private form",
            ],
            expect: 1,
        },
        {
            name: "invalid-build",
            run: ["build/entaxis-ui", "build", "${params.workspace}/form", "--ui"],
            expect: 1,
        },
        {
            name: "ordinary",
            run: [
                "build/entaxis-ui",
                "build",
                "${params.workspace}/form",
                "--out",
                "${params.workspace}/ordinary",
            ],
        },
        {
            name: "protect-public",
            run: [
                "build/entaxis-ui",
                "test",
                "${params.workspace}/form",
                "--ui",
                "--no-open",
                "--out",
                "${params.workspace}/ordinary",
            ],
            expect: 1,
        },
    ];
}

/// Confirm absence on disk, independently of the preceding exit statuses.
adapter separate {
    from: "Archive";
    to: "Separate";
    effects: ["reads"];
    cost: "1";
    action: {
        via: {
            primitive: "boundary/fs_stat",
            input: {path: params.workspace + "/ordinary/project.js"},
        },
        outputs: {ok: !result.found},
    };
    checks: [{name: "no-leak", expr: next.ok}];
}

/// Rebuilding an unchanged private review must succeed. Build the starter with the default output
/// location, too. Rebuild all three browser inputs before each review.
adapter starter {
    from: "Separate";
    to: "Starter";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        run: ["${private_review(params.workspace, [])}"],
        then: [
            {run: ["build/entaxis-ui", "init", "${params.workspace}/starter"]},
            {run: ["build/entaxis-ui", "build", "website", "--out", "build/site"]},
            {run: ["build/entaxis-ui", "build", "examples/form", "--out", "build/form"]},
            {
                run: [
                    "build/entaxis-ui",
                    "build",
                    "${params.workspace}/starter",
                    "--out",
                    "build/starter",
                ],
            },
            {
                run: ["build/entaxis-ui", "tree", "${params.workspace}/starter"],
                stdout_file: "build/starter.json",
            },
            {
                run: [
                    "build/entaxis-ui",
                    "test",
                    "${params.workspace}/starter",
                    "--ui",
                    "--no-open",
                ],
            },
        ],
        outputs: {page: trim(result.stdout)},
    };
    checks: [{name: "starter-path", expr: local_page(params.workspace, next.page)}];
}

/// Read what the installed command packaged. A corrupt module at the same entry point must refuse
/// with the integrity code before producing any bytes.
adapter playground {
    from: "Starter";
    to: "Playground";
    effects: ["reads", "spawns"];
    cost: "1";
    preserves: ["page"];
    action: {
        via: {primitive: "boundary/fs_read", input: {path: "'build/site/playground-runtime.js'"}},
        outputs: {
            ok: result.found && contains(result.content, "entaxis-ui-starter.spec")
                && contains(result.content, "entaxis-ui-output.spec")
                && !contains(result.content, "entaxis-ui-fitting")
                && !contains(result.content, "entaxis-ui-form-site"),
        },
    };
    checks: [
        {name: "public-sources", expr: next.ok},
        {
            name: "damaged-module",
            run: [
                "${sdk_check(params.release, ['run', '--system', 'entaxis-ui-offline/Runtime', \
                    '--entry', 'bundle', '--execute', '--arg', 'false', '--arg', 'false'])}",
            ],
            stdin: "YWJj",
            expect: 5,
            stdout: "",
        },
    ];
}

/// Check the identity in the printed file.
adapter read_starter {
    from: "Playground";
    to: "DefaultPage";
    effects: ["reads", "spawns"];
    cost: "1";
    preserves: ["page"];
    action: {
        via: {primitive: "boundary/fs_read", input: {path: state.page}},
        outputs: {ok: result.found && contains(result.content, "entaxis-ui-starter/Site")},
    };
    checks: [
        {name: "starter", expr: next.ok},
        {
            name: "source-archive",
            run: [
                "${sdk_check(params.release, ['query', '@ui-studio/starter', '--raw', '--in', \
                    directory(state.page) + '/project.js', '--lines', '--exit-status'])}",
            ],
            stdout: "ok\n",
        },
    ];
}

/// The standalone model has no UI manifest. Discovery must find its suite automatically.
adapter standalone {
    from: "DefaultPage";
    to: "Counter";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    preserves: ["page"];
    action: {
        run: [
            "build/entaxis-ui",
            "test",
            "${params.workspace}/single",
            "--ui",
            "--no-open",
            "--scenario",
            "needs-two",
        ],
        outputs: {failure: trim(result.stdout)},
    };
    checks: [
        {
            name: "separate-reviews",
            expr: local_page(params.workspace, next.failure) && next.page != next.failure,
        },
    ];
}

/// A failing scenario must still have a reviewable page.
adapter read_counter {
    from: "Counter";
    to: "Ready";
    effects: ["reads"];
    cost: "1";
    preserves: ["page", "failure"];
    action: {
        via: {primitive: "boundary/fs_read", input: {path: state.failure}},
        outputs: {ok: result.found && contains(result.content, "counter/Counter")},
    };
    checks: [{name: "standalone", expr: next.ok}];
}

/// Run the signed form fixture, then compare the playground with the CLI's fresh starter.
adapter website {
    from: "Ready";
    to: "Publications";
    effects: ["reads", "writes", "spawns", "network"];
    cost: "1";
    preserves: ["page", "failure"];
    action: {
        env: {NODE_PATH: "${params.modules}", PLAYWRIGHT_BROWSERS_PATH: "${params.browsers}"},
        run: [
            "${params.node}",
            "examples/form/verify.mjs",
            "${params.release}/bin/entaxis-realize",
            "build",
        ],
        stdout_file: "build/runner-proof/form.log",
        then: [
            {
                run: [
                    "${params.release}/bin/entaxis-realize",
                    "--no-stdlib",
                    "-w",
                    "0-spec",
                    "-w",
                    "1-kit",
                    "-w",
                    "2-web",
                    "-w",
                    "3-web/starter",
                    "-w",
                    "3-web/entaxis-ui-publication.spec",
                    "-w",
                    "3-web/entaxis-ui-browser.spec",
                    "-w",
                    "targets/web",
                    "-w",
                    "studio",
                    "-w",
                    "website",
                    "-w",
                    "${params.release}/systems/specs/std/html.spec",
                    "-w",
                    "${params.release}/systems/specs/pillars/information.spec",
                    "-w",
                    "${params.release}/systems/specs/pillars/logic.spec",
                    "--closure",
                    "entaxis-ui-try",
                    "simulate",
                    "--system",
                    "entaxis-ui-try/Studio",
                    "--scenario",
                    "publish",
                    "--field",
                    "files",
                    "--as",
                    "tree",
                    "--no-mark",
                    "--out",
                    "build/try",
                ],
            },
            {
                run: [
                    "${params.node}",
                    "website/review.mjs",
                    "build/site",
                    "build/site-proof",
                    "${params.release}",
                ],
                stdout_file: "build/runner-proof/site.log",
            },
        ],
        outputs: {ok: result.exit == 0},
    };
    checks: [{name: "website", expr: next.ok}];
}

/// Keep the browser packages out of the installation. Only the existing target tests can use them.
/// The last call returns the location of the isolated inline review.
adapter interact {
    from: "Publications";
    to: "Browser";
    effects: ["reads", "writes", "spawns", "network"];
    cost: "1";
    preserves: ["page", "failure"];
    action: {
        env: {NODE_PATH: "${params.modules}", PLAYWRIGHT_BROWSERS_PATH: "${params.browsers}"},
        run: [
            "${params.node}",
            "runner/interaction-test.mjs",
            "${params.release}",
            "${params.workspace}/interaction",
        ],
        stdout_file: "build/runner-proof/interactions.log",
        then: [
            {
                run: ["${params.node}", "runner/observation-test.mjs"],
                stdout_file: "build/runner-proof/observations.log",
            },
            {
                run: ["${params.node}", "targets/web/navigation-test.mjs", "${params.release}"],
                stdout_file: "build/runner-proof/navigation.log",
            },
            {
                run: ["${params.node}", "runner/proposal-test.mjs", "${params.release}"],
                stdout_file: "build/runner-proof/proposals.log",
            },
            {
                run: [
                    "${params.node}",
                    "runner/replay-test.mjs",
                    "${params.release}",
                    "${params.workspace}/starter",
                ],
                stdout_file: "build/runner-proof/replay.log",
            },
            {
                run: [
                    "${params.node}",
                    "runner/inline-test.mjs",
                    "${params.release}",
                    "${params.workspace}/inline",
                ],
            },
        ],
        outputs: {inline: trim(result.stdout)},
    };
    checks: [
        {
            name: "local-review",
            expr: startswith(next.inline, params.workspace + "/inline/")
                && !contains(next.inline, "/../"),
        },
    ];
}

/// Fail if any of the generated inputs is missing, even if a partial review could render.
adapter review {
    from: "Browser";
    to: "Reviewed";
    effects: ["reads", "writes", "spawns", "network"];
    cost: "1";
    action: {
        env: {NODE_PATH: "${params.modules}", PLAYWRIGHT_BROWSERS_PATH: "${params.browsers}"},
        run: [
            "${params.node}",
            "runner/review.mjs",
            "${params.workspace}/private form",
            "build/runner-proof",
            "${directory(state.failure)}",
            "${directory(state.page)}",
            "build/entaxis-ui",
            "${params.release}",
            "${params.workspace}/starter",
            "${state.inline}",
        ],
        stdout_file: "build/runner-proof/review.log",
        outputs: {ok: result.exit == 0},
    };
    checks: [{name: "browser", expr: next.ok}];
}

/// Try to rebuild a review that the developer has edited.
adapter change {
    from: "Reviewed";
    to: "Modified";
    effects: ["reads", "writes", "spawns"];
    cost: "1";
    action: {
        writes: [
            {path: "${params.workspace}/private form/project.js", as: "text", value: "'edited'"},
        ],
    };
    checks: [
        {name: "refuse-overwrite", run: ["${private_review(params.workspace, [])}"], expect: 1},
    ];
}

/// Independently read the file after the CLI has returned.
adapter protect {
    from: "Modified";
    to: "Protected";
    effects: ["reads"];
    cost: "1";
    action: {
        via: {
            primitive: "boundary/fs_read",
            input: {path: params.workspace + "/private form/project.js"},
        },
        outputs: {ok: result.found && result.content == "edited"},
    };
    checks: [{name: "preserved", expr: next.ok}];
}

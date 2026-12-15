/// Package the offline interpreter, starter sources and Studio policies from a trusted SDK
/// installation. Never add the consumer's source directory to this world.
package entaxis-ui-offline;
layer world;
use entaxis-ui-discovery, entaxis-ui-starter, entaxis-ui-output, entaxis-ui-evolve,
    entaxis-ui-observations, entaxis-ui-history, entaxis-ui-browser;

/// Publish the minimum inputs for each browser tool.
domain offline;

/// Browser delivery names are determined in the same world as the packaged runtime.
struct RuntimeTarget {
    mode: String,
    script: String,
    binding: String,
}

/// The editor supplies app at run time. Do not follow its imports. Reach only the packages that the
/// starter and listing renderer use, even in a larger development world.
fn playground_packages() -> List<String> {
    source_closure(["entaxis-ui-output", "entaxis-ui-starter"], ["app"])
}

/// Preserve package parts in their source order. The editable theme has a conventional file name.
/// Only logical names and actual source text cross into the browser.
fn playground_files() -> Map<String, String> {
    let entries = flatten(
        map(
            playground_packages(),
            |name| {
                let source = spec_source(name);
                let root = if name == "app-theme" { "theme.spec" } else { name + ".spec" };
                [{key: root, value: source.text}] + map(
                    default(source.parts, []),
                    |part| {
                        key: name + "/" + last(split(replace(part.file, "\\", "/"), "/")),
                        value: part.text,
                    },
                )
            },
        ),
    );
    if len(set(pluck(entries, "key"))) != len(entries)
        || any(entries, |entry| trim(default(entry.value, "")) == "") {
        {}
    } else {
        from_entries(entries)
    }
}

/// A live Studio session receives policies, never the application's source snapshot.
fn live_policies() -> Map<String, String> {
    {
        "./entaxis-ui-observations.spec": spec_source("entaxis-ui-observations").text,
        "./entaxis-ui-history.spec": spec_source("entaxis-ui-history").text,
    }
}

/// Only the installed interpreter is eligible for distribution.
fn runtime_digest() -> String {
    "6490dac2b7ebd84e16407b8cdb285b64dd7e65bbcb1654fe3a631ba88d31ece0"
}

/// The public file set must stay independent of the installed application and Studio.
fn public_sources(files: Map<String, String>) -> Bool {
    all(
        [
            "theme.spec",
            "entaxis-ui/page.spec",
            "entaxis-ui/controls.spec",
            "entaxis-ui-starter.spec",
            "entaxis-ui-output.spec",
        ],
        |path| has(files, path),
    )
        && !any(
            [
                "app.spec",
                "entaxis-ui-evolve.spec",
                "boundary.spec",
                "entaxis-ui-surface.spec",
                "entaxis-ui-offline.spec",
                "entaxis-ui-history.spec",
                "entaxis-ui-observations.spec",
                "entaxis-ui-discovery.spec",
                "entaxis-ui-journeys.spec",
                "entaxis-ui-runner.spec",
            ],
            |path| has(files, path),
        )
}

/// Browser output belongs to either a private Studio session or the public playground. The file
/// host adds private fields only after this trusted world has finished.
fn runtime_data(mode: String, files: Map<String, String>) -> json {
    if mode == "playground" {
        {files: files}
    } else if mode == "live" {
        {
            inspection: live_policies(),
            policy: spec_source("entaxis-ui-evolve").text,
            verification: spec_source("entaxis-ui-browser").file,
        }
    } else {
        {}
    }
}

/// A live server reads the current project. An archive carries a snapshot. Neither supplies sources
/// to the public playground.
fn runtime_target(archive: Bool, live: Bool) -> RuntimeTarget {
    if archive || live {
        {
            mode: if live { "live" } else { "offline" },
            script: "project.js",
            binding: "entaxisProject",
        }
    } else {
        {mode: "playground", script: "playground-runtime.js", binding: "entaxisPlayground"}
    }
}

examples runtime_target {
    case(
        false,
        false,
    ) => {mode: "playground", script: "playground-runtime.js", binding: "entaxisPlayground"};
    case(true, false) => {mode: "offline", script: "project.js", binding: "entaxisProject"};
    case(false, true) => {mode: "live", script: "project.js", binding: "entaxisProject"};
}

/// Verify the same encoded interpreter that goes to the browser. The process receives only this
/// public buffer on standard input, keeping it off the command line.
fn module_digest(encoded: String) -> String {
    octets_text(digest("SHA-256", octets(encoded, "base64")), "hex")
}

examples module_digest {
    case("YWJj") => "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
}

/// The manifest operation keeps the checksum API for tools. The launcher asks for a full bundle and
/// supplies the module itself. Consumer sources never enter this world.
#[domain(offline)]
system Runtime {
    #[cli({
        program: "entaxis-web",
        path: ["runtime"],
        args: [{field: "mode", positional: 1}, {field: "checksum", positional: 2}],
        exit: {ok: 0, guard: 2, unsupported: 3, integrity: 5, sources: 6},
    })]
    operation pack(mode: String, checksum: String) {
        let files = if mode == "playground" { playground_files() } else { {} };
        require contains(["playground", "live", "offline"], mode) else unsupported;
        require checksum == runtime_digest() else integrity;
        require mode != "playground" || public_sources(files) else sources;
        returns runtime_data(mode, files);
        update {}
    }

    #[cli({
        program: "entaxis-web",
        path: ["bundle"],
        args: [
            {field: "archive", positional: 1},
            {field: "live", positional: 2},
            {field: "encoded", stdin: true},
        ],
        exit: {ok: 0, guard: 2, unsupported: 3, integrity: 5, sources: 6},
    })]
    operation bundle(archive: Bool, live: Bool, encoded: String) {
        let target = runtime_target(archive, live);
        let files = if target.mode == "playground" { playground_files() } else { {} };
        require !(archive && live) else unsupported;
        require module_digest(encoded) == runtime_digest() else integrity;
        require target.mode != "playground" || public_sources(files) else sources;
        returns {
                    script: target.script,
                    binding: target.binding,
                    data: merge(runtime_data(target.mode, files), {module: encoded}),
                };
        update {}
    }

    scenario public-sources {
        step pack(mode: "playground", checksum: runtime_digest()) expect {
            keys(result) == ["files"];
            public_sources(result.files);
            !public_sources(
                from_entries(
                    filter(entries(result.files), |entry| entry.key != "entaxis-ui/controls.spec"),
                ),
            );
            !public_sources(put(result.files, "entaxis-ui-history.spec", "private"));
            !public_sources(put(result.files, "app.spec", "private"));
        };
    }

    scenario private-sources {
        step pack(mode: "live", checksum: runtime_digest()) expect {
            sorted(keys(result)) == ["inspection", "policy", "verification"];
            last(split(result.verification, "/")) == "entaxis-ui-browser.spec";
            len(keys(result.inspection)) == 2;
            len(result.policy) > 0;
        };
        step pack(mode: "offline", checksum: runtime_digest()) expect { result == {}; };
    }

    scenario invalid-runtime {
        step bundle(archive: false, live: false, encoded: "YWJj") refused(integrity);
        step bundle(archive: true, live: false, encoded: "") refused(integrity);
        step bundle(archive: false, live: true, encoded: "YQ==") refused(integrity);
        step bundle(archive: true, live: true, encoded: "YQ==") refused(unsupported);
        step pack(mode: "playground", checksum: "") refused(integrity);
        step pack(mode: "offline", checksum: "damaged") refused(integrity);
        step pack(mode: "live", checksum: "damaged") refused(integrity);
        step pack(mode: "other", checksum: runtime_digest()) refused(unsupported);
    }

    explore {
        inputs: {
            bundle: {archive: [true, false], live: [true, false], encoded: ["YQ=="]},
            pack: {
                mode: ["live", "offline", "playground", "other"],
                checksum: [
                    "damaged",
                    "6490dac2b7ebd84e16407b8cdb285b64dd7e65bbcb1654fe3a631ba88d31ece0",
                ],
            },
        };
    }
}

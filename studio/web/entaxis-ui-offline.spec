/// Package the offline interpreter, starter sources and Studio policies from a trusted SDK
/// installation. Never add the consumer's source directory to this world.
package entaxis-ui-offline;
layer world;
use entaxis-ui-discovery, entaxis-ui-starter, entaxis-ui-output, entaxis-ui-evolve,
    entaxis-ui-observations, entaxis-ui-history, entaxis-ui-browser;

/// Publish the minimum inputs for each browser tool.
domain offline;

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
    "02b13e36846dbc77b03e163e0349dc6238b90685096424a65ada770dd64d1895"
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

/// Choose the manifest for the bytes the file host measured. The caller must transmit the same
/// buffer it hashed. Neither interpreter bytes nor private application sources enter this world.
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
        returns if mode == "playground" {
                    {files: files}
                } else if mode == "live" {
                    {
                        inspection: live_policies(),
                        policy: spec_source("entaxis-ui-evolve").text,
                        verification: spec_source("entaxis-ui-browser").file,
                    }
                } else {
                    {}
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
        step pack(mode: "playground", checksum: "") refused(integrity);
        step pack(mode: "offline", checksum: "damaged") refused(integrity);
        step pack(mode: "live", checksum: "damaged") refused(integrity);
        step pack(mode: "other", checksum: runtime_digest()) refused(unsupported);
    }

    explore {
        inputs: {
            pack: {
                mode: ["live", "offline", "playground", "other"],
                checksum: [
                    "damaged",
                    "02b13e36846dbc77b03e163e0349dc6238b90685096424a65ada770dd64d1895",
                ],
            },
        };
    }
}

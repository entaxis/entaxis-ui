/// Package the offline interpreter, starter sources and Studio policies from a trusted SDK
/// installation. Never add the consumer's source directory to this world.
package entaxis-ui-offline;
layer world;
use boundary, entaxis-ui-discovery, entaxis-ui-starter, entaxis-ui-output, entaxis-ui-evolve,
    entaxis-ui-observations, entaxis-ui-history;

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
    "5607638626307ccf620a35c3b69196752e76068e3042911221e9f240a8c1bbc1"
}

/// The public file set must stay independent of the installed application and Studio.
fn public_sources(files: Map<String, String>) -> Bool {
    all(
        [
            "theme.spec",
            "entaxis-ui/page.spec",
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

/// The host supplies the chosen mode. The only file read at runtime is the pinned interpreter.
/// Offline project inputs belong to the private runner and never enter the public export.
#[domain(offline)]
system Runtime {
    effects fs;

    #[cli({
        program: "entaxis-web",
        path: ["runtime"],
        args: [{field: "mode", positional: 1}],
        exit: {ok: 0, guard: 2, unsupported: 3, missing: 4, integrity: 5, sources: 6},
    })]
    operation pack(mode: String) answers { data: String, found: Bool }
        via boundary::fs_read_octets {
            path: "runtime/entaxis_systems.wasm.gz",
        }
    {
        let module = octets_text(answer.data, "base64");
        let files = if mode == "playground" { playground_files() } else { {} };
        require contains(["playground", "live", "offline"], mode) else unsupported;
        require answer.found else missing;
        require octets_text(digest("SHA-256", answer.data), "hex")
                    == runtime_digest() else integrity;
        require mode != "playground" || public_sources(files) else sources;
        returns if mode == "playground" {
                    {module: module, files: files}
                } else if mode == "live" {
                    {
                        module: module,
                        inspection: live_policies(),
                        policy: spec_source("entaxis-ui-evolve").text,
                    }
                } else {
                    {module: module}
                };
        update {}
    }

    scenario public-sources {
        expect {
            public_sources(playground_files());
            !public_sources(put(playground_files(), "entaxis-ui-history.spec", "private"));
            !public_sources(put(playground_files(), "app.spec", "private"));
            len(keys(live_policies())) == 2;
        }
    }

    scenario invalid-runtime {
        step pack(mode: "playground") answers { found: false, data: "" } refused(missing);
        step pack(mode: "offline") answers { found: true, data: "YmFk" } refused(integrity);
        step pack(mode: "live") answers { found: true, data: "YmFk" } refused(integrity);
        step pack(mode: "other") answers { found: true, data: "" } refused(unsupported);
    }

    confine {
        roots: ["runtime"];
    }
}

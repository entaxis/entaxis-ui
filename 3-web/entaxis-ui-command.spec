/// Choose the project, entry point and Entaxis invocation before opening a consumer world.
package entaxis-ui-command;
layer world;

/// The command host supplies facts about the project and decoded options.
domain commands;

/// The file host keeps project paths, the preview address and parameter values private.
struct Request {
    configured: Bool,
    index: Bool,
    owner_set: Bool,
    owner: String,
    publication_set: Bool,
    publication: String,
    flow: String,
    journey: String,
    system: String,
    scenario: String,
    ui: Bool,
    no_open: Bool,
    port: Int,
    output: Bool,
    parameters: Bool,
    objective: String,
    depth: Int,
    walks: Int,
}

/// The launcher resolves symbolic source roots and performs the selected effect.
struct Plan {
    source: String,
    sdk: List<String>,
    catalog: List<String>,
    notices: List<String>,
    theme: String,
    starter: Bool,
    system: String,
    scenario: String,
    preview_system: String,
    preview_scenario: String,
    open: Bool,
    effect: String,
    args: List<String>,
    studio: StudioPlan?,
    forward: Bool,
}

/// Choose a renderer output or a model command. Each argument remains a separate value.
fn arguments(action: String, r: Request, system: String, scenario: String,
    studio: Bool) -> List<String> {
    if studio {
        []
    } else if action == "info" {
        ["query", "package | select it.name", "--lines"]
    } else if action == "test" {
        ["test", "--system", system, "--scenario", scenario]
    } else if action == "simulate" {
        ["simulate", system, scenario, "--trace"]
    } else if action == "derive" {
        ["derive-suite", system, "--depth", str(r.depth)]
    } else if action == "random-walk" {
        ["explore", system, "--depth", str(r.depth), "--random", str(r.walks)]
    } else if action == "optimize" {
        ["optimize", system, r.objective]
    } else {
        let field = if action == "tree" {
            "trees"
        } else if action == "hill-climb" {
            "report"
        } else {
            "files"
        };
        ["simulate", "--system", system, "--scenario", scenario, "--field", field, "--as", "json"]
    }
}

/// A flow can own the scenarios while the publication still owns the live preview.
fn project_plan(action: String, r: Request) -> Plan {
    let starter = "entaxis-ui-starter/Site";
    let studio = action == "dev" || r.ui;
    let fitting = contains(["optimize", "hill-climb"], action) && r.system == "";
    let model = studio && r.system != "" && r.system != starter;
    let source = if fitting {
        "none"
    } else if r.configured || model {
        "project"
    } else if studio && r.system == "" && !r.index {
        "discover"
    } else {
        "index"
    };
    let owner = if fitting {
        "entaxis-ui-fitting/Fit"
    } else if !r.owner_set {
        starter
    } else {
        r.owner
    };
    let publication = if fitting {
        "climb"
    } else if !r.publication_set {
        "publish"
    } else {
        r.publication
    };
    let flow = (studio || contains(["simulate", "derive", "random-walk"], action)) && r.flow != "";
    let base = if flow { r.flow } else { owner };
    let system = if source == "discover" { "" } else if r.system != "" { r.system } else { base };
    let scenario = if r.scenario != "" || studio && system != base {
        r.scenario
    } else if flow {
        r.journey
    } else {
        publication
    };
    let standalone = owner == starter && system != starter;
    let preview = if standalone { system } else { owner };
    let assemble = startswith(system, "entaxis-ui-starter/");
    let effect = if studio {
        "studio"
    } else if contains(["build", "render", "tree", "hill-climb"], action) {
        action
    } else {
        "systems"
    };
    {
        source: source,
        sdk: project_sources(assemble),
        catalog: catalog_files(),
        notices: runtime_notices(),
        theme: if assemble { "3-web/defaults/theme.spec" } else { "" },
        starter: assemble,
        system: system,
        scenario: scenario,
        preview_system: preview,
        preview_scenario: if standalone { "" } else { publication },
        open: r.ui && !r.no_open,
        effect: effect,
        args: arguments(action, r, system, scenario, studio),
        studio: if studio { studio_plan(action == "dev", system, preview, r.port) } else { null },
        forward: !studio && !contains(["info", "derive", "random-walk"], action),
    }
}

/// Plan one invocation without evaluating application declarations or touching its files.
#[domain(commands)]
system Commands {
    #[cli({
        program: "entaxis-ui-host",
        path: ["plan"],
        args: [
            {field: "action", positional: 1},
            {field: "configured", positional: 2},
            {field: "index", positional: 3},
            {field: "owner_set", positional: 4},
            {field: "owner", positional: 5},
            {field: "publication_set", positional: 6},
            {field: "publication", positional: 7},
            {field: "flow", positional: 8},
            {field: "journey", positional: 9},
            {field: "system", positional: 10},
            {field: "scenario", positional: 11},
            {field: "ui", positional: 12},
            {field: "no_open", positional: 13},
            {field: "port", positional: 14},
            {field: "output", positional: 15},
            {field: "parameters", positional: 16},
            {field: "objective", positional: 17},
            {field: "depth", positional: 18},
            {field: "walks", positional: 19},
        ],
        exit: {ok: 0, guard: 2},
    })]
    operation plan(action: String, configured: Bool, index: Bool, owner_set: Bool, owner: String,
        publication_set: Bool, publication: String, flow: String, journey: String, system: String,
        scenario: String, ui: Bool, no_open: Bool, port: Int, output: Bool, parameters: Bool,
        objective: String, depth: Int, walks: Int) {
        let r = {
            configured: default(configured, false),
            index: default(index, true),
            owner_set: default(owner_set, default(owner != null, false)),
            owner: default(owner, ""),
            publication_set: default(publication_set, default(publication != null, false)),
            publication: default(publication, ""),
            flow: default(flow, ""),
            journey: default(journey, ""),
            system: default(system, ""),
            scenario: default(scenario, ""),
            ui: default(ui, false),
            no_open: default(no_open, false),
            port: default(port, 0),
            output: default(output, false),
            parameters: default(parameters, false),
            objective: default(objective, "compact"),
            depth: default(depth, 4),
            walks: default(walks, 20),
        };
        require contains(
                    [
                        "build",
                        "render",
                        "tree",
                        "info",
                        "test",
                        "dev",
                        "simulate",
                        "derive",
                        "random-walk",
                        "optimize",
                        "hill-climb",
                    ],
                    action,
                ) else unknown-command;
        require action != "dev"
                    || r.port >= 0 && r.port <= 65535 && !r.output else invalid-dev-options;
        require action == "dev"
                    || r.port == 0 && (!r.ui || action == "test")
                        && (!r.no_open || r.ui) else invalid-studio-options;
        require !(action == "dev" || r.ui) || !r.parameters else studio-uses-scenario-parameters;
        require !contains(["derive", "random-walk"], action)
                    || r.depth >= 1 && r.depth <= 32
                        && r.walks >= 1
                        && r.walks <= 10000 else invalid-exploration-bounds;
        returns to_json(project_plan(action, r));
        update {}
    }

    /// Decide whether the host may install its staged tree. Paths, contents and receipt bytes stay
    /// with the host. A new publication must acquire its receipt exclusively, while a replacement
    /// must have an unmodified directory and the correct regular receipt.
    #[cli({
        program: "entaxis-ui-host",
        path: ["publish"],
        args: [
            {field: "exists", positional: 1},
            {field: "directory", positional: 2},
            {field: "receipt", positional: 3},
            {field: "regular", positional: 4},
            {field: "matches", positional: 5},
        ],
        exit: {ok: 0, guard: 2},
    })]
    operation publish(exists: Bool, directory: Bool, receipt: Bool, regular: Bool, matches: Bool) {
        require exists || !directory else invalid-output;
        require receipt || !regular else invalid-receipt;
        require !matches || directory && regular else invalid-proof;
        require !exists || directory else invalid-output;
        require exists || !receipt else occupied-receipt;
        require !exists || regular else missing-receipt;
        require !exists || matches else modified-output;
        returns if exists { "replace" } else { "create" };
        update {}
    }

    /// Keep publication separate from its optional model, even in a project with an index.
    scenario commands {
        step plan(action: "build") expect {
            parse_document(result).source == "index";
            parse_document(result).studio == null;
            parse_document(result).catalog == [
                "systems/specs/std/html.spec",
                "systems/specs/pillars/information.spec",
                "systems/specs/pillars/logic.spec",
            ];
            parse_document(result).notices == ["LICENSE", "THIRD-PARTY-NOTICES"];
            ["bin/entaxis-systems", "bin/entaxis-realize"] + parse_document(result).catalog
                + parse_document(result).notices
                == distribution().release;
            parse_document(result).sdk == [
                "0-spec",
                "1-kit",
                "2-web",
                "targets/web",
                "3-web/entaxis-ui-publication.spec",
                "3-web/starter",
            ];
            parse_document(result).theme == "3-web/defaults/theme.spec";
            parse_document(result).starter;
            parse_document(result).system == "entaxis-ui-starter/Site";
            parse_document(result).args == [
                "simulate",
                "--system",
                "entaxis-ui-starter/Site",
                "--scenario",
                "publish",
                "--field",
                "files",
                "--as",
                "json",
            ];
        };
        step plan(
            action: "render",
            configured: true,
            owner: "catalog/Site",
            publication: "write",
            flow: "list/Model",
        ) expect {
            parse_document(result).source == "project";
            parse_document(result).effect == "render";
            parse_document(result).system == "catalog/Site";
            parse_document(result).scenario == "write";
        };
        step plan(action: "tree") expect { parse_document(result).args[6] == "trees"; };
        step plan(action: "info") expect {
            parse_document(result).args == ["query", "package | select it.name", "--lines"];
        };
        step plan(
            action: "test",
            configured: true,
            owner: "catalog/Site",
            flow: "list/Model",
            journey: "add",
        ) expect {
            parse_document(result).args == [
                "test",
                "--system",
                "catalog/Site",
                "--scenario",
                "publish",
            ];
        };
    }

    /// The flow runs independently from the publisher. Overrides win for individual commands.
    scenario model {
        step plan(
            action: "simulate",
            configured: true,
            owner: "catalog/Site",
            flow: "list/Model",
            journey: "add",
        ) expect {
            parse_document(result).args == ["simulate", "list/Model", "add", "--trace"];
            parse_document(result).forward;
        };
        step plan(action: "derive", system: "edit/Model", depth: 32) expect {
            parse_document(result).args == ["derive-suite", "edit/Model", "--depth", "32"];
        };
        step plan(
            action: "random-walk",
            configured: true,
            flow: "list/Model",
            walks: 10000,
            depth: 1,
        ) expect {
            parse_document(result).args == [
                "explore",
                "list/Model",
                "--depth",
                "1",
                "--random",
                "10000",
            ];
            !parse_document(result).forward;
        };
        step plan(action: "optimize", objective: "size") expect {
            parse_document(result).source == "none";
            parse_document(result).args == ["optimize", "entaxis-ui-fitting/Fit", "size"];
        };
        step plan(action: "hill-climb") expect {
            parse_document(result).scenario == "climb";
            parse_document(result).args[6] == "report";
        };
        step plan(
            action: "hill-climb",
            configured: true,
            system: "grid/Grid",
            scenario: "search",
        ) expect {
            parse_document(result).source == "project";
            parse_document(result).system == "grid/Grid";
            !contains(parse_document(result).sdk, "3-web/starter");
            parse_document(result).theme == "";
            parse_document(result).scenario == "search";
        };
    }

    /// A preview can publish the site while running a separate suite. Plain models need no
    /// manifest.
    scenario studio {
        step plan(
            action: "dev",
            ui: true,
            configured: true,
            owner: "catalog/Site",
            flow: "list/Model",
            journey: "add",
            port: 65535,
        ) expect {
            parse_document(result).effect == "studio";
            parse_document(result).system == "list/Model";
            parse_document(result).scenario == "add";
            parse_document(result).preview_system == "catalog/Site";
            parse_document(result).preview_scenario == "publish";
            parse_document(result).open;
            parse_document(result).args == [];
            parse_document(result).studio.serve == [
                "--closure",
                "catalog",
                "serve",
                "--addr",
                "127.0.0.1:65535",
                "--site",
            ];
        };
        step plan(
            action: "dev",
            configured: true,
            owner: "catalog/Site",
            flow: "catalog/Model",
        ) expect {
            parse_document(result).studio.serve == ["serve", "--addr", "127.0.0.1:0", "--site"];
        };
        step plan(action: "dev", index: false) expect {
            parse_document(result).source == "discover";
            parse_document(result).studio.serve == ["serve", "--addr", "127.0.0.1:0", "--site"];
            parse_document(result).scenario == "";
            !parse_document(result).open;
        };
        step plan(action: "test", ui: true, no_open: true, index: false, scenario: "one") expect {
            parse_document(result).source == "discover";
            parse_document(result).scenario == "one";
            !parse_document(result).open;
            parse_document(result).studio.serve == [];
            parse_document(result).studio.build == [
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
            ];
        };
        step plan(action: "dev", system: "other/Suite") expect {
            parse_document(result).source == "project";
            parse_document(result).preview_system == "other/Suite";
            parse_document(result).preview_scenario == "";
            parse_document(result).scenario == "";
        };
        step plan(
            action: "test",
            ui: true,
            configured: true,
            owner: "catalog/Site",
            flow: "list/Model",
            journey: "add",
            system: "other/Suite",
        ) expect {
            parse_document(result).scenario == "";
        };
    }

    /// An empty publication makes a model check-only. Empty and absent values differ even when the
    /// default CLI binding supplies the same positional string for both.
    scenario manifest {
        step plan(
            action: "dev",
            configured: true,
            owner: "counter/Counter",
            publication: "",
        ) expect {
            parse_document(result).preview_system == "counter/Counter";
            parse_document(result).preview_scenario == "";
            parse_document(result).scenario == "";
        };
        step plan(
            action: "dev",
            configured: true,
            owner_set: false,
            owner: "",
            publication_set: false,
            publication: "",
        ) expect {
            parse_document(result).preview_system == "entaxis-ui-starter/Site";
            parse_document(result).preview_scenario == "publish";
        };
        step plan(action: "build", configured: true, owner_set: true, owner: "") expect {
            parse_document(result).system == "";
            !parse_document(result).starter;
        };
    }

    /// Refuse invalid combinations before launching a server or touching an output directory.
    scenario refusals {
        step plan(action: "unknown") refused(unknown-command);
        step plan(action: "dev", port: -1) refused(invalid-dev-options);
        step plan(action: "dev", port: 65536) refused(invalid-dev-options);
        step plan(action: "dev", output: true) refused(invalid-dev-options);
        step plan(action: "test", port: 8000) refused(invalid-studio-options);
        step plan(action: "build", ui: true) refused(invalid-studio-options);
        step plan(action: "test", no_open: true) refused(invalid-studio-options);
        step plan(action: "dev", parameters: true) refused(studio-uses-scenario-parameters);
        step plan(
            action: "test",
            ui: true,
            parameters: true,
        ) refused(studio-uses-scenario-parameters);
        step plan(action: "derive", depth: 33) refused(invalid-exploration-bounds);
        step plan(action: "derive", depth: 0) refused(invalid-exploration-bounds);
        step plan(action: "random-walk", walks: 0) refused(invalid-exploration-bounds);
        step plan(action: "random-walk", walks: 10001) refused(invalid-exploration-bounds);
    }

    /// Only a new destination or an unchanged publication may be installed.
    scenario publication {
        step publish(
            exists: false,
            directory: false,
            receipt: false,
            regular: false,
            matches: false,
        ) expect {
            result == "create";
        };
        step publish(
            exists: true,
            directory: true,
            receipt: true,
            regular: true,
            matches: true,
        ) expect {
            result == "replace";
        };
        step publish(
            exists: true,
            directory: false,
            receipt: true,
            regular: true,
            matches: false,
        ) refused(invalid-output);
        step publish(
            exists: false,
            directory: true,
            receipt: false,
            regular: false,
            matches: false,
        ) refused(invalid-output);
        step publish(
            exists: false,
            directory: false,
            receipt: false,
            regular: true,
            matches: false,
        ) refused(invalid-receipt);
        step publish(
            exists: false,
            directory: false,
            receipt: true,
            regular: true,
            matches: true,
        ) refused(invalid-proof);
        step publish(
            exists: false,
            directory: false,
            receipt: true,
            regular: true,
            matches: false,
        ) refused(occupied-receipt);
        step publish(
            exists: true,
            directory: true,
            receipt: false,
            regular: false,
            matches: false,
        ) refused(missing-receipt);
        step publish(
            exists: true,
            directory: true,
            receipt: true,
            regular: false,
            matches: false,
        ) refused(missing-receipt);
        step publish(
            exists: true,
            directory: true,
            receipt: true,
            regular: true,
            matches: false,
        ) refused(modified-output);
    }

    explore {
        inputs: {
            publish: {
                exists: [false, true],
                directory: [false, true],
                receipt: [false, true],
                regular: [false, true],
                matches: [false, true],
            },
            plan: {
                configured: [false],
                index: [true],
                owner_set: [false],
                owner: [""],
                publication_set: [false],
                publication: [""],
                flow: [""],
                journey: [""],
                system: [""],
                scenario: [""],
                no_open: [false],
                port: [0],
                objective: ["compact"],
                walks: [20],
                action: [
                    "build",
                    "render",
                    "tree",
                    "test",
                    "info",
                    "simulate",
                    "dev",
                    "derive",
                    "random-walk",
                    "optimize",
                    "hill-climb",
                    "unknown",
                ],
                ui: [false, true],
                parameters: [false, true],
                output: [false, true],
                depth: [4, 0],
            },
        };
    }
}

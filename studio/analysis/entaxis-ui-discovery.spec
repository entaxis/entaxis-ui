/// Query a checked Core world. Return only the selected suite and its source locations. The host
/// authorizes file access separately before reading consumer sources.
package entaxis-ui-discovery;
layer world;

/// Resolve transitive imports in the checked world. A provided dependency belongs to the caller and
/// ends traversal, such as the editor's replacement for the sample app.
fn source_closure(roots: List<String>, provided: List<String>) -> List<String> {
    fixpoint(
        sorted(set(roots)),
        len(decl("world").packages) + 2,
        |names| {
            let imports = flatten(map(names, |p| default(decl("package:" + p).uses, [])));
            sorted(set(names + filter(imports, |p| p != "kernel" && !contains(provided, p))))
        },
    )
}

/// An explicit request must exist. Without one, prefer the application's journey and then its first
/// declared scenario. Empty catalogs have no selection.
fn initial_scenario(names: List<String>, preferred: String, explicit: Bool) -> String {
    if contains(names, preferred) {
        preferred
    } else if explicit || len(names) == 0 {
        ""
    } else {
        names[0]
    }
}

examples initial_scenario {
    case(["publish", "edit"], "edit", false) => "edit";
    case(["publish", "edit"], "absent", true) => "";
    case(["publish", "edit"], "absent", false) => "publish";
    case([], "", false) => "";
}

/// Resolve a directory with one or more suites without requiring a second manifest.
query suites {
    systems
    | where len(default(it.scenarios, [])) > 0
    | select it._key
}

/// An absent row means an unknown system. A present row with no scenarios is a known system.
/// Inspections own no part of the application and never appear in its browser archive.
#[command(ui-suite)]
query suite(
    /// Qualified package and system to inspect.
    system,
    /// Preferred scenario from the application or command.
    preferred,
    /// The caller explicitly requested this scenario.
    explicit,
) {
    systems
    | where it._key == args.system
    | select {
        selected: initial_scenario(
            pluck(default(it.scenarios, []), "name"),
            default(args.preferred, ""),
            default(args.explicit, false),
        ),
        scenarios: map(
            default(it.scenarios, []),
            |s| {
                name: s.name,
                summary: default(s.summary, ""),
                steps: len(default(s.steps, [])),
                explore: has(it, "explore"),
            },
        ),
        packages: map(
            source_closure([first(split(args.system, "/"))], []),
            |p| {
                let package_info = decl("package:" + p);
                {name: p, file: package_info.file, parts: default(package_info.parts, [])}
            },
        ),
    }
}

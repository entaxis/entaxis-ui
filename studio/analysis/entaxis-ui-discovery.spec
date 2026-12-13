/// Query a checked Core world. Return only the selected suite and its source locations. The host
/// authorizes file access separately before reading consumer sources.
package entaxis-ui-discovery;
layer world;

/// Resolve the transitive imports once per package. A provided dependency belongs to the caller and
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
) {
    systems
    | where it._key == args.system
    | select {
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

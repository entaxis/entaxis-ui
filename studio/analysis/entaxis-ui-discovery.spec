/// Query a checked Core world. Return only the selected suite and its source locations. The host
/// authorizes file access separately before reading consumer sources.
package entaxis-ui-discovery;
layer world;

/// Preserve the logical names of the source archive independently of the host filesystem.
struct SourceFile {
    key: String,
    path: String,
}

/// A bare model directory supplies a default only when it has a single scenario suite. The host can
/// report the problem without giving its working path to the model.
struct SuiteChoice {
    system: String,
    problem: String,
}

/// Metadata needed before the browser loads a simulation.
struct ScenarioEntry {
    name: String,
    summary: String,
    steps: Int,
    explore: Bool,
}

/// A selection taken from one system, independent of how files are delivered.
struct Suite {
    selected: String,
    scenarios: List<ScenarioEntry>,
}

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

/// A root keeps its package name. Each part uses its one-based order in Core's declaration. Do not
/// truncate larger indices or expose host filenames in the logical keys.
fn source_file(name: String, index: Int, path: String) -> SourceFile {
    let digits = str(index);
    let prefix = if len(digits) >= 6 { "" } else { slice("000000", 0, 6 - len(digits)) };
    let stem = if index == 0 { name } else { name + "/" + prefix + digits };
    let invalid = contains(["", ".", ".."], name) || any(
        ["/", "\\", ":"],
        |symbol| contains(name, symbol),
    );
    {key: if invalid { "" } else { stem + ".spec" }, path: path}
}

examples source_file {
    case("other/books", 1, "fields.spec") => {key: "", path: "fields.spec"};
    case("books", 0, "root.spec") => {key: "books.spec", path: "root.spec"};
    case("books", 1, "fields.spec") => {key: "books/000001.spec", path: "fields.spec"};
    case("books", 1000000, "last.spec") => {key: "books/1000000.spec", path: "last.spec"};
}

/// Select either the package inventory or the host's ordered reads. Only the host can authorize
/// each resolved path. The browser receives a logical key and checked text, never the source path.
fn suite_files(system: String, archive: Bool) -> json {
    let packages = map(
        source_closure([first(split(system, "/"))], []),
        |name| {
            let p = decl("package:" + name);
            {name: name, file: p.file, parts: default(p.parts, [])}
        },
    );
    if archive {
        {
            sources: flatten(
                map(
                    packages,
                    |p| {
                        let paths = [p.file] + p.parts;
                        map(range(len(paths)), |i| source_file(p.name, i, paths[i]))
                    },
                ),
            ),
        }
    } else {
        {packages: packages}
    }
}

/// Present ambiguous choices in the same order across search roots.
fn choose_suite(systems: List<String>) -> SuiteChoice {
    if len(systems) == 1 {
        {system: systems[0], problem: ""}
    } else if len(systems) == 0 {
        {system: "", problem: "no scenario suite, select one with --system package/System"}
    } else {
        {
            system: "",
            problem: "multiple scenario suites, use --system with one of "
                + join_with(sorted(systems), ", "),
        }
    }
}

examples choose_suite {
    case([]) => {system: "", problem: "no scenario suite, select one with --system package/System"};
    case(["books/Library"]) => {system: "books/Library", problem: ""};
    case(
        ["books/Shelf", "books/Library"],
    ) => {
             system: "",
             problem: "multiple scenario suites, use --system with one of books/Library, \
                 books/Shelf",
         };
}

/// The picker and the launcher read the same ordered scenario metadata.
fn describe_suite(owner: json, preferred: String, explicit: Bool) -> Suite {
    let scenarios = default(owner.scenarios, []);
    {
        selected: initial_scenario(pluck(scenarios, "name"), preferred, explicit),
        scenarios: map(
            scenarios,
            |s| {
                name: s.name,
                summary: default(s.summary, ""),
                steps: len(default(s.steps, [])),
                explore: has(owner, "explore"),
            },
        ),
    }
}

examples describe_suite {
    case(
        {
            scenarios: [
                {name: "one", steps: [{}], summary: "First"},
                {name: "two", steps: [{}, {}]},
            ],
            explore: {},
        },
        "two",
        true,
    ) => {
             selected: "two",
             scenarios: [
                 {name: "one", steps: 1, summary: "First", explore: true},
                 {name: "two", steps: 2, summary: "", explore: true},
             ],
         };
}

/// Reject an unavailable selection before resolving any source path. A refused answer has no list
/// of files for the launcher to read.
fn checked_suite(rows: List<Suite>, system: String, preferred: String) -> json {
    if len(rows) != 1 {
        {problem: "unknown system " + to_json(system)}
    } else if len(rows[0].scenarios) == 0 {
        {problem: "system " + to_json(system) + " has no scenarios"}
    } else if rows[0].selected == "" {
        {problem: "unknown scenario " + to_json(preferred) + " of " + system}
    } else {
        merge(rows[0], suite_files(system, true))
    }
}

examples checked_suite {
    case([], "books/Shelf", "") => {problem: "unknown system \"books/Shelf\""};
    case(
        [{selected: "", scenarios: []}],
        "books/Shelf",
        "",
    ) => {problem: "system \"books/Shelf\" has no scenarios"};
    case(
        [{selected: "", scenarios: [{name: "open", summary: "", steps: 1, explore: false}]}],
        "books/Shelf",
        "save",
    ) => {problem: "unknown scenario \"save\" of books/Shelf"};
}

/// Preserve the list query for readers that offer a picker.
query suites {
    systems
    | where len(default(it.scenarios, [])) > 0
    | select it._key
}

/// A single answer also covers a source tree without any scenario.
query automatic {
    systems
    | where len(default(it.scenarios, [])) > 0
    | select it._key
    | answer choose_suite(rows)
}

/// Preserve picker semantics. An absent row means an unknown system. A present row with no
/// scenarios is a known system.
#[command(ui-suite)]
query suite(
    /// Qualified package and system to inspect.
    system,
    /// Preferred scenario from the application or command.
    preferred,
    /// The caller explicitly requested this scenario.
    explicit,
    /// Ask for logical browser archive entries in place of package metadata.
    archive,
) {
    systems
    | where it._key == args.system
    | select merge(
        describe_suite(it, default(args.preferred, ""), default(args.explicit, false)),
        suite_files(args.system, default(args.archive, false)),
    )
}

/// The launcher requires a selected scenario before building a review.
#[command(ui-archive)]
query archive(
    /// Qualified package and system to inspect.
    system,
    /// Preferred scenario from the application or command.
    preferred,
    /// Reject a missing explicit selection.
    explicit,
) {
    systems
    | where it._key == args.system
    | select describe_suite(it, default(args.preferred, ""), default(args.explicit, false))
    | answer checked_suite(rows, args.system, default(args.preferred, ""))
}

systems 2

part entaxis-ui-command;

/// Only these settings belong to the launcher. Each extension reads its own data from the project.
struct Manifest {
    system: String,
    scenario: String,
    flow: String,
    journey: String,
    preview: String,
    playground: Bool,
}

/// A missing key or null inherits the default. An explicit empty string stays empty, including the
/// empty publication used by check-only models. Case-insensitive aliases must agree so that key
/// iteration order cannot choose a different journey on another target.
fn manifest_settings(value: Any) -> Manifest? {
    let names = ["system", "scenario", "flow", "journey", "preview", "playground"];
    let fields = filter(
        map(entries(value), |e| {key: lower(e.key), value: e.value}),
        |e| contains(names, e.key),
    );
    let m = from_entries(fields);
    let valid = all(
        fields,
        |e| {
            let expected = if e.key == "playground" { "bool" } else { "string" };
            (e.value == null || type_of(e.value) == expected) && m[e.key] == e.value
        },
    );
    if !valid {
        null
    } else {
        {
            system: default(m.system, starter_system()),
            scenario: default(m.scenario, "publish"),
            flow: default(m.flow, ""),
            journey: default(m.journey, ""),
            preview: default(m.preview, ""),
            playground: default(m.playground, false),
        }
    }
}

/// Empty input is reserved for a missing file. The file host validates JSON syntax before passing
/// its bytes on stdin. A present null document, like an empty object, still selects a project.
fn project_manifest(text: String) -> Manifest? {
    let read = parse_document_result(if text == "" || trim(text) == "null" { "{}" } else { text });
    if read.ok && type_of(read.value) == "map" { manifest_settings(read.value) } else { null }
}

/// The built-in publisher can also accompany a separately selected model.
fn starter_system() -> String {
    "entaxis-ui-starter/Site"
}

// entaxis-ui-compose/playback.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// This profile has no host calls, computed operands or nested action descriptors. The ordinary
/// surface entry point remains available to applications that need those capabilities.
fn finite_screen(view: BoundView, system: String) -> Screen {
    let controls = [
        "Column",
        "Row",
        "Grid",
        "Text",
        "Collection",
        "Dialog",
        "Form",
        "Choice",
        "Option",
        "ActionButton",
        "SubmitButton",
        "AccessNotice",
    ];
    let ops = default(decl("system:" + system).operations, []);
    let target = {profile: {controls: controls, bindings: {}}, operations: pluck(ops, "name")};
    let bindings = values(default(view.nodes, {}));
    if len(default(view.locals, [])) != 0 || any(
        bindings,
        |b| keys(b) != ["props"] || any(keys(b.props), |k| !contains(["intent", "display"], k)),
    ) {
        {code: "unsupported-binding", path: view.name, sites: []}
    } else {
        let screen = ui_screen(view, target);
        if screen.code != "" {
            screen
        } else if !complete_controls(screen) {
            {code: "incomplete-controls", path: view.name, sites: []}
        } else {
            put(screen, "system", system)
        }
    }
}

/// A successful verdict about some other property cannot stand in for the owner's checks.
fn screen_properties(system: String, verdicts: List<json>) -> Bool {
    let properties = default(decl("system:" + system).properties, []);
    len(properties) == len(verdicts) && all(
        properties,
        |p| count(verdicts, |v| v.property == p.name && v.formula == p.formula) == 1,
    )
}

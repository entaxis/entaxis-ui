systems 2

part entaxis-ui-compose;

/// A target must explicitly offer the operations reachable from this screen.
struct ScreenTarget {
    profile: entaxis-ui-surface::Profile,
    operations: List<String>,
}

/// A public value observed on the component. Captions are an explicit projection of a scalar.
struct Display {
    field: String,
    captions: Map<String, String>?,
}

/// An action has constant arguments and at most one argument from the selected option.
struct Intent {
    does: String,
    args: Map<String, String>?,
    selection: String?,
}

/// A path is a sequence of IDs, never a concatenation of untrusted strings or array offsets.
/// Embedded choices keep their literal operand in the owning form, column or row action.
struct Site {
    key: String,
    parent: String,
    path: List<String>,
    control: String,
    definition: String,
    term: Int,
    intent: Intent?,
    display: Display?,
}

/// The tree is shared with document compilation. The program binds the same nodes by ID. Neither a
/// partial program nor a partial observation index is exposed on rejection.
struct Screen {
    code: String,
    path: String,
    system: String?,
    tree: entaxis-ui::PageNode?,
    program: entaxis-ui-surface::Component?,
    sites: List<Site>,
}

/// Only a control-bearing field is a choice. A diagnostic or arbitrary metadata has no authority.
fn choice_sites(owner: Site, props: Map<String, json>) -> List<Site> {
    let groups = if owner.control == "Form" {
        ["fields"]
    } else if owner.control == "Collection" {
        ["columns", "rowActions"]
    } else {
        []
    };
    flatten(
        map(
            groups,
            |group| {
                let items = default(props[group], []);
                if type_of(items) != "list" {
                    []
                } else {
                    map(
                        filter(items, |item| type_of(item) == "map" && has(item, "choice")),
                        |item| {
                            let c = item.choice;
                            let id = default(item.name, default(item.field, ""));
                            let valid = type_of(id) == "string" && trim(id) != ""
                                && default(c.kind, "") == "Choice"
                                && type_of(c.props) == "map"
                                && default(c.children, []) == [];
                            let path = owner.path + [group, if valid { id } else { "" }, "choice"];
                            {
                                key: "@" + to_json(path),
                                parent: owner.key,
                                path: path,
                                term: owner.term,
                                definition: owner.definition,
                                control: "Choice",
                            }
                        },
                    )
                }
            },
        ),
    )
}

/// Read the lowered literal once for both ordinary props and explicit ui_const operands.
fn screen_literals(program: entaxis-ui-surface::Component, index: Int) -> Map<String, json> {
    let t = program.terms[index];
    let direct = filter(range(len(t.keys)), |i| program.terms[t.args[i]].op == "literal");
    from_entries(map(direct, |i| [t.keys[i], program.terms[t.args[i]].value]))
}

/// The single-view profile accepts declared intents. Legacy descriptor actions and computed routing
/// require the full surface profile. Never admit a capability we did not check.
fn unverified_handlers(program: entaxis-ui-surface::Component) -> Bool {
    any(
        program.terms,
        |t| t.op == "control" && any(
            range(len(t.keys)),
            |i| {
                let field = t.keys[i];
                let operand = program.terms[t.args[i]];
                if contains(["intent", "display", "fields", "rowActions", "columns"], field) {
                    operand.op != "literal"
                        || contains(["fields", "rowActions", "columns"], field)
                            && (type_of(operand.value) != "list"
                                || any(
                                    operand.value,
                                    |item| type_of(item) == "map"
                                        && any(
                                            keys(item),
                                            |k| contains(
                                                [
                                                    "does",
                                                    "upload",
                                                    "confirm",
                                                    "opens",
                                                    "sets",
                                                    "action",
                                                    "actions",
                                                    "intent",
                                                ],
                                                k,
                                            ),
                                        ),
                                ))
                } else {
                    contains(
                        [
                            "does",
                            "action",
                            "actions",
                            "bulkActions",
                            "nodeActions",
                            "tabs",
                            "items",
                            "upload",
                            "sets",
                            "opens",
                            "confirm",
                        ],
                        field,
                    )
                }
            },
        ),
    )
}

/// A named child still has its own identity. Each keyed instance retains its original declaration.
fn screen_sites(view: BoundView, built: Build) -> List<Site> {
    let nodes = page_walk(view.page.root).nodes;
    let definitions = default(view.page.definitions, {});
    let paths = fold(
        nodes,
        {root: {}},
        |a, n| {
            let path = default(a.root[n.id], [view.name, n.id]);
            let children = default(n.children, []);
            {root: merge(a.root, from_entries(map(children, |c| [c.id, path + [c.id]])))}
        },
    );
    flatten(
        map(
            nodes,
            |n| {
                let props = screen_literals(built.view, built.sites[n.id]);
                let path = default(paths.root[n.id], [view.name, n.id]);
                let site = {
                    key: n.id,
                    parent: if len(path) == 2 { "" } else { path[len(path) - 2] },
                    path: path,
                    control: built.view.terms[built.sites[n.id]].symbol,
                    definition: default(definitions[n.id], ""),
                    term: built.sites[n.id],
                };
                let attached = merge(
                    site,
                    from_entries(
                        filter(entries(props), |p| contains(["intent", "display"], p.key)),
                    ),
                );
                [attached] + choice_sites(site, props)
            },
        ),
    )
}

/// A selected option has a finite value domain. It cannot overwrite a constant argument.
fn supported_intent(site: Site, operations: List<String>) -> Bool {
    let action = site.intent;
    let key = default(action.selection, "");
    let args = default(action.args, {});
    type_problems(action, entaxis-ui-compose::Intent) == [] && surface_symbol(action.does)
        && contains(operations, action.does)
        && all(keys(args), |k| surface_symbol(k))
        && (if site.control == "Choice" {
            surface_symbol(key) && !has(args, key)
        } else {
            !has(action, "selection") && contains(
                ["ActionButton", "Form", "Dialog"],
                site.control,
            )
        })
}

/// A refusal identifies the offending component, including an unsupported nested capability.
fn site_problem(site: Site, target: ScreenTarget) -> String {
    if contains(site.path, "") {
        "invalid-choice"
    } else if !contains(target.profile.controls, site.control) {
        "unknown-capability"
    } else if has(site, "intent") && !supported_intent(site, target.operations) {
        "unsupported-action"
    } else if has(site, "display")
        && (type_problems(site.display, entaxis-ui-compose::Display) != []
            || !all(split(site.display.field, "."), |k| surface_symbol(k))
            || !contains(["Text", "Choice", "Dialog", "AccessNotice"], site.control)) {
        "unsupported-display"
    } else {
        ""
    }
}

/// Compile the program once. The existing surface validator checks lexical scope, terms and arity.
fn ui_screen(view: BoundView, target: ScreenTarget) -> Screen {
    let built = ui_build_view(view);
    if built.code != "" {
        {code: built.code, path: built.path, sites: []}
    } else if !surface_view(built.view, target.profile) {
        let missing = find(
            built.view.terms,
            |t| t.op == "control" && !contains(target.profile.controls, t.symbol),
        );
        {
            code: if missing == null { "invalid-surface" } else { "unknown-capability" },
            path: view.name,
            sites: [],
        }
    } else if unverified_handlers(built.view) {
        {code: "unsupported-action", path: view.name, sites: []}
    } else {
        let sites = screen_sites(view, built);
        let bad = find(sites, |s| site_problem(s, target) != "");
        if bad != null {
            {code: site_problem(bad, target), path: join_with(bad.path, "/"), sites: []}
        } else if len(set(pluck(sites, "key"))) != len(sites)
            || len(set(pluck(sites, "path"))) != len(sites) {
            {code: "duplicate-site", path: view.name, sites: []}
        } else if !valid_controls(page_walk(view.page.root).nodes) {
            {code: "invalid-surface", path: view.name, sites: []}
        } else {
            {code: "", path: "", tree: view.page.root, program: built.view, sites: sites}
        }
    }
}

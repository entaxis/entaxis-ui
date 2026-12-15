/// Compile interaction obligations from checked pages. No browser, data store or credentials.
package entaxis-ui-edits;
use entaxis-ui-surface;

/// Invalid drafts are separate from accepted state transitions in the Core graph.
struct Boundary {
    reason: String,
    draft: String,
}

/// A whole-number field shares its limits and refusal cases across targets.
struct IntegerChecks {
    range: entaxis-ui-surface::IntegerRange,
    refusals: List<Boundary>,
}

/// One field declared by the component. A bound identity is route data.
struct Control {
    key: String,
    path: String,
    label: String,
    hidden: Bool,
    bound: Bool,
    identity: Bool,
    conditional: Bool,
    required: Bool,
    nested: Bool,
    kind: String,
    component: String?,
    integer: IntegerChecks?,
}

/// A command is identified by its declaring site, even when two pages call the same endpoint.
struct Site {
    area: String,
    page: String,
    component: String,
    term: Int,
    path: String,
    command: String,
    form: Bool,
    loads: String,
    unresolved: Bool,
    autosave: Bool,
    params: Any,
    fields: List<Control>,
}

/// Test values come from the contract owner, independently of the input normalizer. Omit invalid or
/// conflict when no such partition is declared.
struct Example {
    key: String,
    initial: String,
    change: String,
    canonical: String,
    required: Bool,
    invalid: String?,
    conflict: String?,
}

/// A checked row action and its confirmation.
struct Confirmation {
    path: String,
    label: String,
    cancel: String,
}

/// An owner can supply field samples without a second copy of the controls.
struct Entry {
    key: String,
    change: String,
    canonical: String,
}

/// Paths and field names, without routes or browser locators.
struct CollectionPair {
    page: String,
    path: String,
    removal: String,
    opener: String,
    list: String,
    view: String,
    column: String,
    parameter: String,
    key: String,
    dialog: Confirmation,
    fields: List<Entry>,
}

/// Checked source of a direct row editor. Store and endpoint resolution belong to the host. The
/// fixture and wire values stay private, outside the replayable Core model.
struct RowProfile {
    path: String,
    list: String,
    opener: String,
    view: String,
    parameter: String,
    creates: List<String>,
    canonical: Map<String, String>,
    conflicts: Map<String, String>,
    reserved: Map<String, String>,
}

/// Public control paths only. A nonempty reason means this form needs a fixture or navigation step
/// beyond the blank submission profile.
struct RequiredForm {
    page: String,
    path: String,
    opener: String,
    steps: List<Opening>,
    fields: List<String>,
    reason: String,
}

/// A read-only opening action. Paths are declaration identities, never example row IDs.
struct Opening {
    source: String,
    action: String,
    target: String,
    row: Bool,
    conditional: Bool,
    preserve: Bool,
    tab: String,
}

/// A control can supply an action, a literal list, or separate operands in a structural list. A
/// nonempty slot names the member containing an embedded control.
struct ActionOperand {
    term: Int,
    multiple: Bool,
    slot: String,
}

/// Keep the source term and the path of a command inside a literal or structural operand.
struct ActionSite {
    term: Int,
    item: Map<String, json>,
    path: String,
    named: Bool,
    direct: Bool,
    uncertain: Bool,
}

/// A command inherits its declaring path and any unresolved spread. Skip metadata and keys replaced
/// by later arguments. A nested control obeys the same rules as a literal.
struct SiteScope {
    path: String,
    uncertain: Bool,
    ignored: Bool,
    overwritten: List<String>,
}

/// Derive invalid equivalence classes without requiring examples or reading owner data.
fn integer_checks(bounds: entaxis-ui-surface::IntegerRange) -> IntegerChecks {
    let lo = bounds.minimum;
    let hi = bounds.maximum;
    let fraction = if lo >= 0 { str(lo) + ".5" } else if hi < 0 { str(hi) + ".5" } else { "-0.5" };
    {
        range: bounds,
        refusals: [
            {reason: "below", draft: str(lo - 1)},
            {reason: "above", draft: str(hi + 1)},
            {reason: "fraction", draft: fraction},
        ]
            + (if bounds.required { [{reason: "blank", draft: ""}] } else { [] }),
    }
}

/// Read an optional member in a partially static control record.
fn pick(item: Any, k: String) -> Any {
    if contains(["record", "map"], type_of(item)) && has(item, k) { item[k] } else { null }
}

/// A property can be dynamic. Never mistake a missing list for a control.
fn many(item: Any, k: String) -> List<Any> {
    let v = pick(item, k);
    if type_of(v) == "list" { v } else { [] }
}

/// Resolve only literals and structural constructors. Dynamic references stay unknown. Terms have
/// already been checked for backwards references by the surface owner.
fn structure(c: entaxis-ui-surface::Component) -> List<Any> {
    fold(
        c.terms,
        [],
        |seen, t| {
            let v = if t.op == "literal" {
                t.value
            } else if t.op == "list" {
                map(t.args, |i| seen[i])
            } else if t.op == "control" || t.op == "record" {
                fold(
                    range(len(t.keys)),
                    {},
                    |props, i| {
                        let key = t.keys[i];
                        let value = seen[t.args[i]];
                        if key != "" {
                            put(props, key, value)
                        } else if contains(["map", "record"], type_of(value)) {
                            merge(props, value)
                        } else {
                            put(props, "$unknownSpread", true)
                        }
                    },
                )
            } else {
                null
            };
            append(seen, v)
        },
    )
}

/// Resolve named arguments from right to left. A spread supplies only keys that remain after later
/// assignments. A child control never inherits its parent's replaced keys.
fn argument_scopes(t: entaxis-ui-surface::Term, values: List<json>, here: SiteScope,
    paths: Map<String, SiteScope>) -> Map<String, SiteScope> {
    let spread = contains(t.keys, "");
    let start = {assigned: here.overwritten, paths: paths};
    let result = fold(
        reverse(range(len(t.args))),
        start,
        |state, k| {
            let key = default(t.keys[k], null);
            let arg = t.args[k];
            let child = {
                path: here.path,
                uncertain: here.uncertain,
                ignored: here.ignored || key == "metadata" || contains(state.assigned, key),
                overwritten: if key == "" { state.assigned } else { [] },
            };
            let assigned = if !spread || key == null {
                state.assigned
            } else if key != "" {
                append(state.assigned, key)
            } else if contains(["record", "map"], type_of(values[arg])) {
                state.assigned + keys(values[arg])
            } else {
                state.assigned
            };
            {assigned: assigned, paths: put(state.paths, str(arg), child)}
        },
    );
    result.paths
}

/// Walk backwards once so all structural arguments inherit the scope of their parent.
fn scopes(c: entaxis-ui-surface::Component, values: List<json>) -> Map<String, SiteScope> {
    let root = {path: "", uncertain: false, ignored: false, overwritten: []};
    fold(
        reverse(range(len(c.terms))),
        {},
        |paths, i| {
            let outer = default(paths[str(i)], root);
            let here = {
                path: default(pick(values[i], "data-ui-path"), outer.path),
                uncertain: outer.uncertain || pick(values[i], "$unknownSpread") == true,
                ignored: outer.ignored,
                overwritten: outer.overwritten,
            };
            argument_scopes(c.terms[i], values, here, put(paths, str(i), here))
        },
    )
}

/// Collect plain fields, grouped fields, tab fields and tab groups.
fn controls(v: Any) -> List<Control> {
    let tabs = many(v, "tabs");
    let owners = [v] + tabs + flatten(map([v] + tabs, |tab| many(tab, "groups")));
    flatten(
        map(
            owners,
            |owner| map(
                many(owner, "fields"),
                |f| {
                    let visible = pick(f, "visible");
                    let parent = pick(owner, "visible");
                    let name = default(pick(f, "field"), default(pick(f, "name"), ""));
                    let bounds = pick(f, "range");
                    {
                        key: name,
                        path: default(pick(f, "data-ui-path"), ""),
                        label: default(pick(f, "label"), name),
                        hidden: visible == false || visible == "false" || parent == false
                            || parent == "false",
                        bound: startswith(default(pick(f, "binds"), ""), "params."),
                        identity: pick(f, "binds") == "params." + name,
                        required: pick(f, "required") == true,
                        nested: owner != v,
                        component: pick(f, "component"),
                        integer: if pick(f, "as") == "number" && bounds != null {
                            integer_checks(bounds)
                        } else {
                            null
                        },
                        conditional: visible != null && !contains(["false", "true"], str(visible))
                            || parent != null && !contains(["false", "true"], str(parent)),
                        kind: default(
                            pick(f, "as"),
                            if pick(f, "choice") == null { "text" } else { "choice" },
                        ),
                    }
                },
            ),
        ),
    )
}

/// A dynamic list is unknown even if another group supplies some static fields. A field requiring a
/// tab or a visibility transition needs a separate model.
fn fixed_group(v: Any) -> Bool {
    contains(["map", "record"], type_of(v)) && !contains(keys(v), "$unknownSpread")
        && (!contains(keys(v), "visible") || contains([true, "true"], v.visible))
        && (!contains(keys(v), "save") || v.save == "on_change")
        && !contains(keys(v), "tabs")
        && (!contains(keys(v), "fields") || type_of(v.fields) == "list")
        && all(
            many(v, "fields"),
            |f| contains(["map", "record"], type_of(f)) && !contains(keys(f), "$unknownSpread")
                && (!contains(keys(f), "visible") || contains([true, "true"], f.visible))
                && (!contains(keys(f), "binds") || type_of(f.binds) == "string")
                && (!contains(keys(f), "as") || type_of(f.as) == "string"),
        )
}

/// Require a single statically resolved read and flat, immediately saved groups.
fn fixed_autosave(v: Any) -> Bool {
    pick(v, "save") == "on_change" && fixed_group(v)
        && (!contains(keys(v), "groups") || type_of(v.groups) == "list")
        && all(many(v, "groups"), |g| fixed_group(g) && !has(g, "groups"))
        && contains(["record", "map"], type_of(pick(v, "loads")))
        && !contains(keys(v.loads), "$unknownSpread")
        && (!contains(keys(v.loads), "params") || contains(
            ["record", "map"],
            type_of(v.loads.params),
        ))
}

/// Read the result of each action operand once. Record spreads may replace earlier fields.
fn action_operands(c: entaxis-ui-surface::Component) -> List<ActionOperand> {
    let roots = flatten(
        map(
            filter(c.terms, |t| t.op == "control"),
            |t| map(
                filter(
                    range(len(t.keys)),
                    |k| contains(["action", "actions", "rowActions"], t.keys[k])
                        || t.symbol == "Collection"
                            && contains(["bulkActions", "items"], t.keys[k])
                        || t.symbol == "GraphEditorView" && t.keys[k] == "nodeActions"
                        || t.symbol == "Form" && t.keys[k] == "tabs",
                ),
                |k| {
                    term: t.args[k],
                    multiple: t.keys[k] != "action",
                    slot: default({items: "node", tabs: "content"}[t.keys[k]], ""),
                },
            ),
        ),
    );
    let members = flatten(
        map(
            roots,
            |r| {
                let t = c.terms[r.term];
                if r.multiple && t.op == "list" {
                    map(t.args, |i| {term: i, multiple: false, slot: r.slot})
                } else {
                    [r]
                }
            },
        ),
    );
    filter(
        members,
        |r| c.terms[r.term].op == "literal" || !r.multiple && c.terms[r.term].op == "record",
    )
}

/// Structural arguments inside an action contribute to its final value. Counting them separately
/// would include intermediate commands that were overwritten by a spread. When a tab or item
/// spreads another record, follow its control slot without claiming the rest of the record.
fn action_terms(c: entaxis-ui-surface::Component, roots: List<ActionOperand>) -> List<Int> {
    let records = filter(roots, |r| c.terms[r.term].op == "record");
    if len(records) == 0 {
        []
    } else {
        let members = fold(
            reverse(range(len(c.terms))),
            from_entries(map(records, |r| [str(r.term), r.slot])),
            |seen, i| {
                let t = c.terms[i];
                let slot = default(seen[str(i)], null);
                if slot != null && contains(["record", "list"], t.op) {
                    fold(
                        range(len(t.args)),
                        seen,
                        |next, k| {
                            let key = default(t.keys[k], "");
                            let target = str(t.args[k]);
                            if slot == "" || key == slot {
                                put(next, target, "")
                            } else if key == "" {
                                put(next, target, slot)
                            } else {
                                next
                            }
                        },
                    )
                } else {
                    seen
                }
            },
        );
        filter(range(len(c.terms)), |i| default(members[str(i)], null) == "")
    }
}

/// A named action keeps its declared identity. A dynamic spread in any containing record can
/// replace the selected action, so its projected site cannot be used for execution.
fn embedded_action(term: Int, item: json, path: String, named: Bool,
    uncertain: Bool) -> ActionSite {
    let own = pick(item, "data-ui-path");
    {
        term: term,
        item: if contains(["record", "map"], type_of(item)) { item } else { {} },
        path: default(own, path),
        named: named || own != null,
        direct: false,
        uncertain: uncertain || pick(item, "$unknownSpread") == true,
    }
}

/// A collection item exposes its toggle through node.props.action. Other item data is opaque.
fn toggle_actions(term: Int, items: List<json>, path: String, uncertain: Bool) -> List<ActionSite> {
    map(
        filter(items, |item| pick(pick(item, "node"), "kind") == "Toggle"),
        |item| {
            let node = item.node;
            let props = pick(node, "props");
            let parent = default(pick(item, "data-ui-path"), path);
            embedded_action(
                term,
                pick(props, "action"),
                default(pick(props, "data-ui-path"), parent),
                false,
                uncertain || any([item, node, props], |v| pick(v, "$unknownSpread") == true),
            )
        },
    )
}

/// A tab can hold a literal collection. Computed controls have their own terms.
fn tab_actions(term: Int, tabs: List<json>, path: String) -> List<ActionSite> {
    flatten(
        map(
            filter(tabs, |tab| pick(pick(tab, "content"), "kind") == "Collection"),
            |tab| {
                let node = tab.content;
                let props = pick(node, "props");
                let parent = default(pick(tab, "data-ui-path"), path);
                let owner = default(pick(props, "data-ui-path"), parent);
                let uncertain = any([tab, node, props], |v| pick(v, "$unknownSpread") == true);
                let actions = many(props, "rowActions") + many(props, "bulkActions");
                map(actions, |a| embedded_action(term, a, owner, false, uncertain))
                    + toggle_actions(term, many(props, "items"), owner, uncertain)
            },
        ),
    )
}

/// Visit only the declared slot of an item or tab. Ignore commands inside its metadata.
fn operand_actions(source: ActionOperand, value: json, path: String) -> List<ActionSite> {
    let records = if source.multiple {
        if type_of(value) == "list" { value } else { [] }
    } else {
        [value]
    };
    if source.slot == "node" {
        toggle_actions(source.term, records, path, false)
    } else if source.slot == "content" {
        tab_actions(source.term, records, path)
    } else {
        map(records, |a| embedded_action(source.term, a, path, false, false))
    }
}

/// A confirmation is a separate command site under its overlay, even for the same operation.
fn action_confirmations(action: ActionSite) -> List<ActionSite> {
    let dialog = pick(action.item, "confirm");
    if pick(dialog, "kind") == "Overlay" {
        let path = pick(pick(dialog, "props"), "data-ui-path");
        map(
            filter(many(dialog, "children"), |child| pick(child, "kind") == "Confirm"),
            |child| embedded_action(
                action.term,
                pick(child, "props"),
                default(path, action.path),
                path != null,
                action.uncertain || any(
                    [dialog, pick(dialog, "props"), child],
                    |v| pick(v, "$unknownSpread") == true,
                ),
            ),
        )
    } else {
        []
    }
}

/// Ignore dynamic commands and non-command controls. Keep the term of a separate upload operand.
fn action_commands(c: entaxis-ui-surface::Component,
    actions: List<ActionSite>) -> List<ActionSite> {
    let uploads = map(
        actions,
        |a| {
            let upload = pick(a.item, "upload");
            let t = c.terms[a.term];
            let k = index_of(t.keys, "upload");
            embedded_action(
                if k < 0 { a.term } else { t.args[k] },
                upload,
                a.path,
                a.named,
                a.uncertain,
            )
        },
    );
    filter(
        actions + uploads + flatten(map(actions, |a| action_confirmations(a))),
        |a| {
            let command = pick(a.item, "does");
            type_of(command) == "string" && trim(command) != ""
        },
    )
}

/// Include form controls and commands owned directly by a term. Nested operands are resolved from
/// the final action value separately, after applying record spreads.
fn direct_commands(c: entaxis-ui-surface::Component, sources: List<ActionOperand>) -> List<Int> {
    let members = action_terms(c, sources);
    filter(
        range(len(c.terms)),
        |i| c.terms[i].symbol == "Form"
            || contains(c.terms[i].keys, "does")
                && (c.terms[i].op == "control" || !contains(members, i)),
    )
}

/// Include forms without submit bindings. Preserve one site per declaration even when the same
/// command occurs more than once. Unaddressed siblings that share an owner have distinct diagnostic
/// paths under @actions and remain unresolved. Never change an explicit path, including duplicate
/// declarations that the browser must reject.
fn sites_in(area: String, page: String, c: entaxis-ui-surface::Component) -> List<Site> {
    let sources = action_operands(c);
    let selected = direct_commands(c, sources);
    if len(selected) == 0 && len(sources) == 0 {
        []
    } else {
        let values = structure(c);
        let paths = scopes(c, values);
        let direct = map(
            selected,
            |i| {
                term: i,
                item: values[i],
                path: paths[str(i)].path,
                direct: true,
                named: true,
                uncertain: false,
            },
        );
        let actions = flatten(
            map(sources, |r| operand_actions(r, values[r.term], paths[str(r.term)].path)),
        );
        let visible = filter(
            direct + action_commands(c, actions),
            |s| !paths[str(s.term)].ignored,
        );
        let sites = sort_by(visible, |s| s.term);
        resolved_sites(area, page, c, paths, sites)
    }
}

/// Distinguish anonymous siblings and carry unresolved owners through the final site projection.
fn resolved_sites(area: String, page: String, c: entaxis-ui-surface::Component,
    paths: Map<String, SiteScope>, sites: List<ActionSite>) -> List<Site> {
    let shared = pluck(filter(group_by(sites, |s| s.path), |g| len(g.rows) > 1), "key");
    map(
        range(len(sites)),
        |index| {
            let site = sites[index];
            let i = site.term;
            let item = site.item;
            let ambiguous = !site.named && contains(shared, site.path);
            {
                area: area,
                page: page,
                component: c.name,
                term: i,
                path: if ambiguous {
                    site.path + "/@actions/" + c.name + "/" + str(index)
                } else {
                    site.path
                },
                command: default(pick(item, "does"), ""),
                form: c.terms[i].symbol == "Form",
                loads: default(pick(pick(item, "loads"), "view"), ""),
                unresolved: ambiguous || site.uncertain || paths[str(i)].uncertain
                    || site.direct && contains(c.terms[i].keys, "")
                    || has(item, "loads")
                        && type_of(pick(pick(item, "loads"), "view")) != "string",
                autosave: fixed_autosave(item),
                params: pick(pick(item, "loads"), "params"),
                fields: controls(item),
            }
        },
    )
}

/// Derive the inventory from the same declarations that produced the browser files.
fn discover(units: List<entaxis-ui-surface::Surface>) -> List<Site> {
    flatten(map(units, |u| flatten(map(u.views, |c| sites_in(u.area, u.id, c)))))
}

/// Fields that accept input, including conditional fields. Missing prerequisites are reported.
fn editable(site: Site) -> List<Control> {
    filter(site.fields, |f| !f.hidden && !f.bound)
}

/// Keep the component owning a read together with its row actions. A second read or a dynamic
/// binding cannot identify which collection should change.
fn collection_parts(c: entaxis-ui-surface::Component) -> Any {
    let values = structure(c);
    let paths = scopes(c, values);
    let declared = filter(range(len(c.terms)), |i| !paths[str(i)].ignored);
    let indices = filter(declared, |i| !paths[str(i)].uncertain);
    let reads = filter(
        declared,
        |i| c.terms[i].op == "binding" && c.terms[i].symbol == "read" && len(c.terms[i].args) > 0,
    );
    let view = if len(reads) == 1 && !paths[str(reads[0])].uncertain {
        pick(values[c.terms[reads[0]].args[0]], "view")
    } else {
        null
    };
    {
        forms: map(
            filter(
                indices,
                |i| c.terms[i].symbol == "Form" && contains(c.terms[i].keys, "fields")
                    && !contains(c.terms[i].keys, "tabs")
                    && !contains(c.terms[i].keys, "groups"),
            ),
            |i| paths[str(i)].path,
        ),
        openers: map(
            filter(
                indices,
                |i| c.terms[i].symbol == "ActionControl"
                    && pick(pick(values[i], "action"), "$unknownSpread") != true,
            ),
            |i| pick(values[i], "action"),
        ),
        confirmations: map(
            filter(indices, |i| c.terms[i].symbol == "Confirm"),
            |i| {
                path: paths[str(i)].path,
                label: pick(values[i], "confirmLabel"),
                cancel: default(pick(values[i], "cancelLabel"), "Cancel"),
            },
        ),
        lists: map(
            filter(indices, |i| c.terms[i].symbol == "Collection"),
            |i| {
                path: paths[str(i)].path,
                view: view,
                columns: many(values[i], "columns"),
                actions: many(values[i], "rowActions"),
            },
        ),
    }
}

/// Actions on form and collection controls are lists. An action control owns one action. Exclude
/// commands, uploads, navigation, confirmations, unknown spreads and state changes.
fn opening_actions(c: entaxis-ui-surface::Component) -> List<Any> {
    let controls = filter(
        range(len(c.terms)),
        |i| c.terms[i].op == "control" && contains(
            ["ActionControl", "Button", "Form", "Collection"],
            c.terms[i].symbol,
        ),
    );
    if len(controls) == 0 {
        []
    } else {
        let values = structure(c);
        let owners = scopes(c, values);
        flatten(
            map(
                filter(controls, |i| !owners[str(i)].ignored),
                |i| {
                    let v = values[i];
                    let single = contains(["ActionControl", "Button"], c.terms[i].symbol);
                    let direct = if single { [pick(v, "action")] } else { many(v, "actions") };
                    let rows = if c.terms[i].symbol == "Collection" {
                        many(v, "rowActions")
                    } else {
                        []
                    };
                    let scope = {
                        owner: owners[str(i)].path,
                        form: c.terms[i].symbol == "Form",
                        fixed: !owners[str(i)].uncertain && !contains(c.terms[i].keys, ""),
                    };
                    map(direct, |a| merge(scope, {action: a, row: false}))
                        + map(rows, |a| merge(scope, {action: a, row: true}))
                },
            ),
        )
    }
}

/// Check uniqueness before removing unsafe actions. The target must never have to guess which of
/// two controls sharing an identity is allowed to run.
fn opening_edges(root: String, actions: List<Any>) -> List<Opening> {
    let identities = map(actions, |item| pick(item.action, "data-ui-path"));
    let safe = filter(
        actions,
        |item| {
            let a = item.action;
            let path = pick(a, "data-ui-path");
            let opens = pick(a, "opens");
            item.fixed && type_of(opens) == "string" && surface_symbol(opens)
                && type_of(path) == "string"
                && startswith(path, root + "/")
                && len(filter(identities, |p| p == path)) == 1
                && len(split(item.owner, "/tabs/")) <= 2
                && (!item.row || contains(path, "/row_actions/"))
                && !contains(path, "/states/")
                && all(
                    keys(a),
                    |k| contains(["data-ui-path", "name", "label", "as", "opens", "visible"], k),
                )
                && (!has(a, "visible") || a.visible == true
                    || type_of(a.visible) == "string" && !contains(["false", ""], a.visible))
        },
    );
    map(
        safe,
        |item| {
            let a = item.action;
            let path = a["data-ui-path"];
            let base = root + "/overlays/";
            let source = if startswith(path, base) { base + split(path, "/")[3] } else { root };
            let tabs = split(item.owner, "/tabs/");
            {
                source: source,
                action: path,
                target: base + a.opens,
                row: item.row,
                conditional: has(a, "visible") && !contains([true, "true"], a.visible),
                preserve: item.form && source != root,
                tab: if len(tabs) == 2 { tabs[0] + "/tabs/" + split(tabs[1], "/")[0] } else { "" },
            }
        },
    )
}

/// Each round reaches one more level. Prefer the shortest path with the fewest prerequisites across
/// the entire journey. Equal choices stay ambiguous. A cycle cannot make itself reachable or
/// replace an earlier path.
fn opening_paths(root: String, edges: List<Opening>) -> Map<String, List<Opening>> {
    fold(
        range(len(edges)),
        put({}, root, []),
        |seen, depth| {
            let next = filter(
                edges,
                |e| has(seen, e.source) && !has(seen, e.target) && len(seen[e.source]) == depth,
            );
            let groups = group_by(next, |e| e.target);
            merge(
                seen,
                from_entries(
                    map(
                        groups,
                        |g| {
                            let routes = map(
                                g.rows,
                                |e| {
                                    let path = append(seen[e.source], e);
                                    {
                                        steps: path,
                                        cost: len(
                                            filter(path, |step| step.row || step.conditional),
                                        ),
                                    }
                                },
                            );
                            let best = fold(routes, len(edges), |cost, r| min(cost, r.cost));
                            let choices = filter(routes, |r| r.cost == best);
                            let path = if len(choices) == 1 { choices[0].steps } else { [] };
                            [g.key, path]
                        },
                    ),
                ),
            )
        },
    )
}

/// A read-only journey can reach a nested form. A field bound to an identity or a form that starts
/// with existing values still needs its own fixture.
fn required_forms(units: List<entaxis-ui-surface::Surface>,
    sites: List<Site>) -> List<RequiredForm> {
    let forms = filter(sites, |s| s.form && any(s.fields, |f| f.required));
    let relevant = filter(units, |u| any(forms, |s| s.page == u.id && s.area == u.area));
    let paths = from_entries(
        map(
            relevant,
            |u| {
                let root = u.area + "/" + u.id;
                let edges = opening_edges(root, flatten(map(u.views, |v| opening_actions(v))));
                [root, opening_paths(root, edges)]
            },
        ),
    );
    map(
        forms,
        |s| {
            let fields = filter(s.fields, |f| f.required);
            let steps = default(pick(paths[s.area + "/" + s.page], s.path), []);
            let trigger = if len(steps) > 0 { steps[len(steps) - 1].action } else { "" };
            let reason = if s.unresolved {
                "Unresolved form binding"
            } else if s.loads != "" || s.autosave {
                "Needs a starting record"
            } else if trigger == "" {
                "Needs an opening action"
            } else if len(set(pluck(fields, "path"))) != len(fields)
                || any(
                    fields,
                    |f| f.hidden || f.bound || f.conditional || f.nested || f.path == ""
                        || !contains(
                            ["text", "choice", "number", "secret", "search", "duration", "date"],
                            f.kind,
                        ),
                ) {
                "Needs a field adapter or initial state"
            } else {
                ""
            };
            {
                page: s.page,
                path: s.path,
                opener: trigger,
                steps: steps,
                fields: pluck(fields, "path"),
                reason: reason,
            }
        },
    )
}

/// Only flat unbound, unconditionally visible controls can be filled from this profile.
fn simple_creation(form: Site) -> Bool {
    let fields = editable(form);
    form.form && !form.unresolved && form.loads == "" && len(fields) > 0
        && len(fields) == len(form.fields)
        && len(set(pluck(fields, "key"))) == len(fields)
        && all(
            fields,
            |f| f.key != "" && f.path != "" && !f.conditional
                && contains(["text", "tags"], f.kind),
        )
}

/// Reuse the same input rule as a partial update, even without an explicit sample.
fn collection_entry(field: Control, rule: entaxis-ui-surface::InputRule?) -> Entry {
    let example = edit_example(
        field.key,
        default(rule, if field.kind == "tags" { {limit: 2} } else { {} }),
    );
    {key: field.key, change: example.change, canonical: example.canonical}
}

/// Resolve one declared create form, visible key and confirmed removal. The owner selects the
/// command pair. Never infer permission to delete from a label or naming convention.
fn collection_pair(unit: entaxis-ui-surface::Surface, form: Site, removal: Site,
    policies: Any) -> CollectionPair? {
    let base = unit.area + "/" + unit.id + "/overlays/";
    let parts = map(unit.views, |c| collection_parts(c));
    let fields = editable(form);
    let rules = default(pick(pick(policies, form.command), "fields"), {});
    let openers = filter(
        flatten(pluck(parts, "openers")),
        |a| base + default(pick(a, "opens"), "") == form.path,
    );
    let pairs = flatten(
        map(
            flatten(pluck(parts, "lists")),
            |list| map(
                filter(
                    list.actions,
                    |a| pick(a, "data-ui-path") == removal.path
                        && pick(a, "does") == removal.command,
                ),
                |action| {list: list, action: action},
            ),
        ),
    );
    if len(openers) != 1 || len(pairs) != 1 || !simple_creation(form) || removal.form
        || removal.unresolved
        || !contains(flatten(pluck(parts, "forms")), form.path) {
        null
    } else {
        let pair = pairs[0];
        let action = pair.action;
        let bound = default(pick(action, "bind"), {});
        let confirm = base + default(pick(action, "confirmOpens"), "");
        let dialogs = filter(flatten(pluck(parts, "confirmations")), |d| d.path == confirm);
        let columns = map(pair.list.columns, |c| pick(c, "field"));
        let text = filter(fields, |f| f.kind == "text" && contains(columns, f.key));
        if len(text) == 0 || len(dialogs) != 1 || pair.list.view == null || len(keys(bound)) != 1
            || !matches_regex(str(values(bound)[0]), "^row[.][a-zA-Z_][a-zA-Z_0-9]*$")
            || !startswith(removal.path, pair.list.path + "/row_actions/") {
            null
        } else {
            {
                page: unit.id,
                path: form.path,
                removal: removal.path,
                opener: pick(openers[0], "data-ui-path"),
                list: pair.list.path,
                view: pair.list.view,
                column: text[0].key,
                parameter: keys(bound)[0],
                key: split(values(bound)[0], ".")[1],
                dialog: dialogs[0],
                fields: map(fields, |f| collection_entry(f, pick(rules, f.key))),
            }
        }
    }
}

/// Reject ambiguous sites. Keep unselected sites in the full inventory.
fn collection_pairs(units: List<entaxis-ui-surface::Surface>, sites: List<Site>, policies: Any,
    pairs: Map<String, String>) -> List<CollectionPair?> {
    map(
        keys(pairs),
        |command| {
            let forms = filter(sites, |s| s.command == command && s.form);
            let removals = filter(sites, |s| s.command == pairs[command] && !s.form);
            if len(forms) != 1 || len(removals) != 1 || forms[0].page != removals[0].page {
                null
            } else {
                let pages = filter(units, |u| u.id == forms[0].page && u.area == forms[0].area);
                if len(pages) != 1 || forms[0].area != removals[0].area {
                    null
                } else {
                    collection_pair(pages[0], forms[0], removals[0], policies)
                }
            }
        },
    )
}

/// Include only pairs authorized by the disposable owner in addition to the complete inventory.
fn interaction_inventory(units: List<entaxis-ui-surface::Surface>, commands: List<String>,
    policies: Any, pairs: Map<String, String>) -> Any {
    let inventory = edit_inventory(units, commands, policies);
    merge(
        inventory,
        {
            collections: collection_pairs(
                units,
                pluck(inventory.contracts, "site"),
                policies,
                pairs,
            ),
        },
    )
}

/// Common text, tag and email fixtures. A field may supply an explicit example record instead. Keep
/// expected storage separate from the production formatter.
fn edit_example(key: String, rule: Any) -> Example {
    let custom = pick(rule, "samples");
    let login = pick(rule, "mode") == "email";
    let tags = pick(rule, "limit") != null;
    let change = if login {
        "edited@example.invalid"
    } else if tags {
        "sales, support"
    } else {
        "Sam Sample Jr"
    };
    let max = default(pick(rule, "max"), 0);
    let required = default(pick(rule, "required"), false);
    if custom != null {
        {
            key: key,
            required: required,
            initial: custom.initial,
            change: custom.change,
            canonical: custom.canonical,
            invalid: pick(custom, "invalid"),
            conflict: pick(custom, "conflict"),
        }
    } else {
        {
            key: key,
            required: required,
            initial: if login {
                "initial@example.invalid"
            } else if tags {
                "initial"
            } else {
                "Sample"
            },
            change: change,
            canonical: change,
            invalid: if login {
                "missing-address"
            } else if required {
                "  "
            } else if max > 0 {
                join_with(map(range(max + 1), |i| "x"), "")
            } else {
                null
            },
            conflict: if pick(rule, "duplicate") == null {
                null
            } else if login {
                "TAKEN@example.invalid"
            } else {
                "Reserved"
            },
        }
    }
}

/// A checked row action must lead directly from a single list read to the keyed detail form. A
/// command, a second possible action or an unresolved binding cannot authorize a fixture.
fn row_profile(units: List<entaxis-ui-surface::Surface>, sites: List<Site>, site: Site,
    policies: Any) -> RowProfile? {
    let pages = filter(units, |u| u.area == site.area && u.id == site.page);
    let fields = editable(site);
    let hidden = filter(site.fields, |f| f.identity && f.hidden && !f.nested && !f.conditional);
    let root = site.area + "/" + site.page;
    if len(pages) != 1 || site.unresolved || site.autosave || site.loads == "" || len(hidden) != 1
        || len(site.fields) != len(fields) + 1
        || !contains(["record", "map"], type_of(site.params))
        || keys(site.params) != [hidden[0].key]
        || site.params[hidden[0].key] != "params." + hidden[0].key
        || any(fields, |f| f.conditional || f.nested || !contains(["text", "tags"], f.kind)) {
        null
    } else {
        let views = pages[0].views;
        let edges = opening_edges(root, flatten(map(views, |v| opening_actions(v))));
        let actions = filter(
            edges,
            |e| e.source == root && e.target == site.path && e.row && e.tab == "",
        );
        let parts = map(views, |v| collection_parts(v));
        let lists = filter(
            flatten(pluck(parts, "lists")),
            |list| list.view != null && any(
                actions,
                |a| startswith(a.action, list.path + "/row_actions/")
                    && any(list.actions, |r| pick(r, "data-ui-path") == a.action),
            ),
        );
        let rules = policies[site.command].fields;
        let creates = filter(
            sites,
            |s| s.page == site.page && s.area == site.area && simple_creation(s)
                && pluck(s.fields, "key") == pluck(fields, "key")
                && pluck(s.fields, "kind") == pluck(fields, "kind")
                && pick(pick(policies, s.command), "fields") == rules
                && !default(pick(pick(policies, s.command), "partial"), false),
        );
        if len(actions) != 1 || len(lists) != 1 || len(creates) == 0
            || !all(fields, |f| has(rules, f.key)) {
            null
        } else {
            let samples = map(fields, |f| edit_example(f.key, rules[f.key]));
            let duplicates = filter(samples, |s| s.conflict != null);
            let conflicts = from_entries(
                map(
                    duplicates,
                    |s| [
                        s.key,
                        default(
                            pick(pick(rules[s.key], "samples"), "conflictCanonical"),
                            s.conflict,
                        ),
                    ],
                ),
            );
            {
                path: site.path,
                list: lists[0].path,
                opener: actions[0].action,
                view: lists[0].view,
                parameter: hidden[0].key,
                creates: pluck(creates, "command"),
                canonical: from_entries(map(samples, |s| [s.key, s.canonical])),
                conflicts: conflicts,
                reserved: if len(duplicates) == 0 {
                    {}
                } else {
                    from_entries(
                        map(
                            samples,
                            |s| {
                                let value = default(pick(conflicts, s.key), s.initial);
                                let login = pick(rules[s.key], "mode") == "email";
                                [
                                    s.key,
                                    if login && s.conflict != null { lower(value) } else { value },
                                ]
                            },
                        ),
                    )
                },
            }
        }
    }
}

/// Every selected control must have a stable public identity and two observable values. A
/// conditional or dynamic form needs a different model. Do not silently drop fields.
fn autosave_fields(s: Site) -> List<String> {
    let fields = editable(s);
    let names = pluck(fields, "key");
    if s.form && !s.unresolved && s.autosave && s.loads != "" && len(fields) == len(s.fields)
        && len(fields) <= 10
        && len(set(names)) == len(fields)
        && len(set(pluck(fields, "path"))) == len(fields)
        && !contains(names, "new")
        && all(
            fields,
            |f| f.key != "" && f.path != "" && !f.conditional
                && contains(["toggle", "number", "choice", "text", "tags"], f.kind),
        ) {
        names
    } else {
        []
    }
}

/// A session may grant a subset of editors. Keep every command and every field in the denominator.
/// A repeated or unknown grant must not silently narrow a review.
fn authorized_edits(inventory: json, commands: List<String>) -> json {
    let paths = pluck(inventory.profiles, "path");
    let available = filter(pluck(inventory.contracts, "site"), |s| contains(paths, s.path));
    let selected = filter(available, |s| contains(commands, s.command));
    let allowed = pluck(selected, "path");
    if len(set(commands)) != len(commands) || len(selected) != len(commands)
        || len(set(pluck(selected, "command"))) != len(commands)
        || len(available) != len(paths)
        || len(set(paths)) != len(paths) {
        null
    } else {
        merge(
            inventory,
            {
                profiles: filter(inventory.profiles, |p| contains(allowed, p.path)),
                records: filter(inventory.records, |p| contains(allowed, p.path)),
            },
        )
    }
}

/// A missing owner or unavailable field stays visible in the denominator. The kernel explores each
/// selected profile. The inventory needs only the number of possible change sets.
fn edit_inventory(units: List<entaxis-ui-surface::Surface>, commands: List<String>,
    policies: Any) -> Any {
    let sites = discover(units);
    let covered = pluck(sites, "command");
    let selected = filter(
        sites,
        |s| s.form && default(pick(pick(policies, s.command), "partial"), false),
    );
    {
        missing: filter(commands, |command| !contains(covered, command)),
        requirements: required_forms(units, sites),
        records: filter(map(selected, |s| row_profile(units, sites, s, policies)), |r| r != null),
        contracts: map(
            sites,
            |s| {
                site: s,
                count: fold(editable(s), 1, |n, f| n * 2),
                automatic: if s.autosave { autosave_fields(s) } else { [] },
            },
        ),
        profiles: map(
            selected,
            |s| {
                let rules = policies[s.command].fields;
                let fields = editable(s);
                let valid = !s.unresolved && s.loads != "" && len(fields) > 0
                    && len(fields) == len(keys(rules))
                    && len(set(pluck(fields, "key"))) == len(fields)
                    && len(set(pluck(fields, "path"))) == len(fields)
                    && all(fields, |f| f.key != "" && f.path != "" && has(rules, f.key));
                {
                    path: s.path,
                    fields: if valid {
                        map(fields, |f| edit_example(f.key, rules[f.key]))
                    } else {
                        []
                    },
                }
            },
        ),
    }
}

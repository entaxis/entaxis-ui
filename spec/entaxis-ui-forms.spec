/// Bind a checked JSX form to portable control contracts. No target, service or row data.
package entaxis-ui-forms;
use entaxis-ui, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-surface;

/// Refused compositions have no publishable surfaces.
struct FormComposition {
    code: String,
    units: List<entaxis-ui-surface::Surface>,
}

/// The Form's local ID and its expanded controls.
struct FieldProjection {
    id: String,
    layout: entaxis-ui-surface::FormLayout,
}

/// An immediately saved scalar. A toggle has no numeric limits.
struct GroupControl {
    kind: String,
    range: entaxis-ui-surface::IntegerRange?,
}

/// A checked replacement for one privately owned operand.
struct FormOperand {
    index: Int,
    term: entaxis-ui-surface::Term,
}

/// The projected component and its observed commands.
struct FormView {
    valid: Bool,
    used: List<String>,
    view: entaxis-ui-surface::Component,
}

/// Only single-line text and lists of labels have a portable input contract here.
fn supported_control(key: String, kind: String, control: String,
    rule: entaxis-ui-surface::InputRule) -> Bool {
    surface_symbol(key) && surface_symbol(control) && rule.max > 0
        && default(rule.component, control) == control
        && (kind == "text" && default(rule.limit, 0) == 0
            || kind == "tags" && default(rule.limit, 0) > 0)
}

/// Only a registered field slot can stand for a command argument.
fn field_slot(n: entaxis-ui::PageNode, hosts: List<String>) -> Bool {
    n.kind == "Slot" && default(n.role, "") == "field" && contains(hosts, default(n.slot, ""))
        && surface_symbol(n.id)
        && surface_symbol(n.slot)
        && trim(default(n.label, "")) != ""
        && !has(n, "href")
        && !has(n, "text")
}

/// Use the same JSX projection and component identities for record forms and groups.
fn field_layout(owner: String, entry: String, hosts: List<String>) -> FieldProjection {
    let view = jsx_project(
        jsx_catalog(kit_components() + jsx_components(owner), entry),
        entry,
        {},
        {hosts: hosts, layouts: [], includes: {}},
    );
    let root = default(view.root, {});
    let nodes = default(root.children, []);
    let code = if view.code != "" {
        view.code
    } else if default(root.style, "") != "kit-form" || default(root.role, "") != "group"
        || trim(default(root.label, "")) == ""
        || len(nodes) == 0
        || !all(nodes, |n| field_slot(n, hosts))
        || len(set(pluck(nodes, "id"))) != len(nodes) {
        "invalid-form"
    } else {
        ""
    };
    let controls = if code == "" {
        map(
            nodes,
            |n| {key: n.id, label: n.label, kind: default(n.style, "text"), control: n.slot},
        )
    } else {
        []
    };
    {
        id: default(root.id, ""),
        layout: {
            owner: owner,
            name: entry,
            label: default(root.label, ""),
            code: code,
            fields: controls,
        },
    }
}

/// Each occurrence of a registered record input inherits its rule.
fn jsx_fields(owner: String, entry: String,
    rules: Map<String, entaxis-ui-surface::InputRule>) -> entaxis-ui-surface::InputPolicy {
    let layout = field_layout(owner, entry, keys(rules)).layout;
    let valid = all(
        layout.fields,
        |f| supported_control(f.key, f.kind, f.control, rules[f.control]),
    );
    {
        partial: false,
        fields: if valid {
            from_entries(
                map(layout.fields, |f| [f.key, merge(rules[f.control], {component: f.control})]),
            )
        } else {
            {}
        },
        layout: if valid { layout } else { merge(layout, {code: "invalid-form", fields: []}) },
    }
}

/// Validate the projected layout again at publication, including after a caller's merge.
fn valid_group(layout: entaxis-ui-surface::FormLayout) -> Bool {
    layout.code == "" && layout.owner != "" && surface_symbol(layout.name)
        && trim(layout.label) != ""
        && surface_symbol(default(layout.group.id, ""))
        && all(split(layout.group.prefix, "."), |p| surface_symbol(p))
        && len(layout.fields) > 0
        && len(set(pluck(layout.fields, "key"))) == len(layout.fields)
        && all(
            layout.fields,
            |f| surface_symbol(f.key) && surface_symbol(f.control) && trim(f.label) != ""
                && (f.kind == "toggle" && !has(f, "range")
                    || f.kind == "number" && has(f, "range") && f.range.minimum <= f.range.maximum),
        )
}

/// Project a kit Form over a named group of a loaded document.
fn jsx_group(owner: String, entry: String, prefix: String,
    controls: Map<String, GroupControl>) -> entaxis-ui-surface::FormLayout {
    let view = field_layout(owner, entry, keys(controls));
    let layout = merge(
        view.layout,
        {
            group: {id: view.id, prefix: prefix},
            fields: map(view.layout.fields, |f| merge(f, controls[f.control])),
        },
    );
    if layout.code != ""
        || valid_group(layout) && all(view.layout.fields, |f| f.kind == controls[f.control].kind) {
        layout
    } else {
        merge(layout, {code: "invalid-form", fields: []})
    }
}

/// Produce the same field records used by the renderer and interaction inventory. Partial edits
/// validate supplied values without requiring every field in a patch.
fn form_controls(path: String, policy: entaxis-ui-surface::InputPolicy) -> List<Any> {
    map(
        default(policy.layout.fields, []),
        |f| merge(
            {name: f.key, field: f.key, label: f.label, "data-ui-path": path + "/fields/" + f.key},
            merge(
                if f.kind == "text" { {} } else { {as: f.kind} },
                if !policy.partial && default(policy.fields[f.key].required, false) {
                    {required: true}
                } else {
                    {}
                },
            ),
        ),
    )
}

/// Validate the actual rules as well as the projection result. An application can compose policies
/// with merge(), so an earlier successful projection cannot authorize a different shape.
fn valid_layout(policy: entaxis-ui-surface::InputPolicy) -> Bool {
    let layout = policy.layout;
    layout.code == "" && !has(layout, "group") && layout.owner != ""
        && surface_symbol(layout.name)
        && trim(layout.label) != ""
        && len(layout.fields) > 0
        && sorted(pluck(layout.fields, "key")) == sorted(keys(policy.fields))
        && all(
            layout.fields,
            |f| {
                let rule = policy.fields[f.key];
                trim(f.label) != "" && !has(f, "range")
                    && default(rule.component, "") == f.control
                    && supported_control(f.key, f.kind, f.control, rule)
            },
        )
}

/// Record parameters stay out of the editable layout. Accept only the exact owner bindings.
fn identity_input(f: Any, path: String) -> Bool {
    all(keys(f), |k| contains(["field", "name", "binds", "visible", "label", "data-ui-path"], k))
        && contains([false, "false"], default(f.visible, true))
        && default(f.name, "") == f.field
        && default(f.binds, "") == "params." + f.field
        && default(f["data-ui-path"], "") == path + "/fields/" + f.field
}

/// A layout must own its list outright. Never rewrite a shared operand.
fn layout_operand(v: entaxis-ui-surface::Component, t: entaxis-ui-surface::Term,
    key: String) -> Int {
    let index = index_of(t.keys, key);
    let i = if index < 0 { -1 } else { default(t.args[index], -1) };
    if i < 0 || i >= len(v.terms) || v.terms[i].op != "literal"
        || type_of(v.terms[i].value) != "list"
        || len(filter(flatten(pluck(v.terms, "args")), |j| j == i)) != 1
        || any(v.bindings, |b| b.source == i) {
        -1
    } else {
        i
    }
}

/// Check a single group without discarding visibility, options or data-dependent behavior.
fn compatible_group(operand: entaxis-ui-surface::Term,
    layout: entaxis-ui-surface::FormLayout) -> Bool {
    let g = operand.value[0];
    let path = default(g["data-ui-path"], "");
    type_of(g) == "map" && type_of(path) == "string" && path != ""
        && all(
            keys(g),
            |k| contains(["data-ui-path", "fields", "name", "label", "help", "save"], k),
        )
        && default(g.name, "") == layout.group.id
        && default(g.save, "") == "on_change"
        && type_of(default(g.fields, null)) == "list"
        && len(g.fields) == len(layout.fields)
        && all(g.fields, |f| type_of(f) == "map" && type_of(default(f.name, null)) == "string")
        && sorted(pluck(g.fields, "name")) == sorted(pluck(layout.fields, "key"))
        && all(
            g.fields,
            |f| {
                let n = find(layout.fields, |item| item.key == f.name);
                all(
                    keys(f),
                    |k| contains(["data-ui-path", "name", "as", "label", "field", "required"], k),
                )
                    && default(f.as, "") == n.kind
                    && default(f.field, "") == layout.group.prefix + "." + n.key
                    && default(f["data-ui-path"], "") == path + "/fields/" + n.key
                    && (!has(f, "required")
                        || type_of(f.required) == "bool"
                            && (!f.required || default(n.range.required, false)))
            },
        )
}

/// A static read supplies the document. Its view, arguments and write command stay untouched.
fn loaded_group(v: entaxis-ui-surface::Component, t: entaxis-ui-surface::Term) -> Bool {
    let i = index_of(t.keys, "loads");
    let j = index_of(t.keys, "save");
    if i < 0 || j < 0 || len(t.args) != len(t.keys)
        || !all(t.keys, |k| contains(["data-ui-path", "does", "loads", "save", "groups"], k)) {
        false
    } else {
        let load = v.terms[t.args[i]];
        let save = v.terms[t.args[j]];
        let view = if load.op == "literal" {
            default(load.value.view, "")
        } else if load.op == "record" && contains(load.keys, "view")
            && all(load.keys, |k| contains(["view", "params"], k))
            && all(load.args, |index| v.terms[index].op == "literal") {
            v.terms[load.args[index_of(load.keys, "view")]].value
        } else {
            ""
        };
        save.op == "literal" && save.value == "on_change" && type_of(view) == "string"
            && view != ""
    }
}

/// Keep command bindings separate from the record editor's submit-all policy.
fn compose_group(v: entaxis-ui-surface::Component, t: entaxis-ui-surface::Term,
    layout: entaxis-ui-surface::FormLayout) -> FormOperand? {
    let i = layout_operand(v, t, "groups");
    if i < 0 || len(v.terms[i].value) != 1 || !loaded_group(v, t)
        || !compatible_group(v.terms[i], layout) {
        null
    } else {
        let g = v.terms[i].value[0];
        let fields = map(
            layout.fields,
            |n| {
                let original = find(g.fields, |item| item.name == n.key);
                let field = merge(original, {label: n.label, component: n.control});
                if n.kind == "number" { merge(field, {range: n.range}) } else { field }
            },
        );
        let source = {owner: layout.owner, name: layout.name, prefix: layout.group.prefix};
        let group = merge(g, {fields: fields, label: layout.label, composition: source});
        {index: i, term: merge(v.terms[i], {value: [group]})}
    }
}

/// A flat editor can replace only literal fields with explicit paths.
fn plain_fields(operand: entaxis-ui-surface::Term, form: entaxis-ui-surface::Term) -> Bool {
    !any(form.keys, |k| contains(["", "groups", "tabs", "parts", "save"], k))
        && all(
            operand.value,
            |f| type_of(f) == "map" && surface_symbol(default(f.field, ""))
                && type_of(default(f["data-ui-path"], null)) == "string",
        )
}

/// Keep the command and its binding graph. Refuse to discard unknown behavior, change input types,
/// drop an input, alias another term or weaken a required control.
fn compose_controls(v: entaxis-ui-surface::Component, t: entaxis-ui-surface::Term,
    policy: entaxis-ui-surface::InputPolicy,
    binding: entaxis-ui-surface::RecordCheck) -> FormOperand? {
    let i = layout_operand(v, t, "fields");
    if i < 0 || !plain_fields(v.terms[i], t) {
        null
    } else {
        let items = v.terms[i].value;
        let params = filter(
            [binding.parent, if binding.created { "" } else { binding.parameter }],
            |key| key != "",
        );
        let hidden = filter(items, |f| contains(params, f.field));
        let editable = filter(items, |f| !contains(params, f.field));
        let path = split(default(editable[0]["data-ui-path"], ""), "/fields/")[0];
        let fields = form_controls(path, policy);
        let valid = path != "" && (!binding.created || !policy.partial)
            && sorted(pluck(hidden, "field")) == sorted(params)
            && all(hidden, |f| identity_input(f, path))
            && sorted(pluck(editable, "field")) == sorted(pluck(fields, "field"))
            && all(
                editable,
                |f| {
                    let match = find(fields, |n| n.field == f.field);
                    all(
                        keys(f),
                        |k| contains(
                            ["field", "name", "label", "as", "data-ui-path", "required"],
                            k,
                        ),
                    )
                        && default(f.name, "") == match.name
                        && f["data-ui-path"] == match["data-ui-path"]
                        && default(f.as, "text") == default(match.as, "text")
                        && (!default(f.required, false) || default(match.required, false))
                },
            );
        if valid { {index: i, term: merge(v.terms[i], {value: hidden + fields})} } else { null }
    }
}

/// A component can contain unused terms. Follow operands and references from the actual root.
fn form_reachable(v: entaxis-ui-surface::Component) -> Map<String, Bool> {
    fold(
        reverse(range(len(v.terms))),
        put({}, str(v.root), true),
        |seen, i| {
            let t = v.terms[i];
            if !has(seen, str(i)) {
                seen
            } else {
                let sources = if t.op == "reference" {
                    pluck(filter(v.bindings, |b| contains(b.names, t.symbol)), "source")
                } else {
                    []
                };
                fold(t.args + sources, seen, |acc, j| put(acc, str(j), true))
            }
        },
    )
}

/// Unrelated controls, hidden identity bindings and state expressions keep their existing owners.
fn compose_view(v: entaxis-ui-surface::Component,
    policies: Map<String, entaxis-ui-surface::InputPolicy>,
    groups: Map<String, entaxis-ui-surface::FormLayout>,
    records: Map<String, entaxis-ui-surface::RecordCheck>) -> FormView {
    let forms = filter(
        range(len(v.terms)),
        |i| v.terms[i].op == "control" && v.terms[i].symbol == "Form",
    );
    let selected = filter(
        forms,
        |i| {
            let command = surface_command(v, v.terms[i]);
            has(policies, command) || has(groups, command)
        },
    );
    let resolved = all(
        forms,
        |i| {
            let t = v.terms[i];
            !contains(t.keys, "") && (!contains(t.keys, "does") || surface_command(v, t) != "")
        },
    );
    if len(selected) == 0 || !resolved {
        {valid: resolved, used: [], view: v}
    } else {
        let reached = form_reachable(v);
        let used = map(selected, |i| surface_command(v, v.terms[i]));
        let updates = map(
            range(len(selected)),
            |i| if has(groups, used[i]) {
                compose_group(v, v.terms[selected[i]], groups[used[i]])
            } else {
                compose_controls(v, v.terms[selected[i]], policies[used[i]], records[used[i]])
            },
        );
        let changes = from_entries(
            map(filter(updates, |u| u != null), |u| [str(u.index), u.term]),
        );
        let terms = map(
            range(len(v.terms)),
            |i| if has(changes, str(i)) { changes[str(i)] } else { v.terms[i] },
        );
        {
            valid: all(selected, |i| has(reached, str(i))) && len(keys(changes)) == len(selected),
            used: used,
            view: merge(v, {terms: terms}),
        }
    }
}

/// Only a component reachable from the surface's main view can bind a form.
fn form_views_bound(unit: entaxis-ui-surface::Surface, names: List<String>) -> Bool {
    if len(names) == 0 {
        true
    } else {
        let reached = fold(
            range(len(unit.views)),
            {pending: [unit.main], seen: []},
            |a, i| if len(a.pending) == 0 {
                a
            } else {
                let active = filter(unit.views, |v| contains(a.pending, v.name));
                let seen = a.seen + a.pending;
                let next = flatten(
                    map(
                        active,
                        |v| {
                            let live = form_reachable(v);
                            map(
                                filter(
                                    range(len(v.terms)),
                                    |j| has(live, str(j)) && v.terms[j].op == "control",
                                ),
                                |j| v.terms[j].symbol,
                            )
                        },
                    ),
                );
                {seen: seen, pending: filter(set(next), |k| !contains(seen, k))}
            },
        );
        all(names, |k| contains(reached.seen, k))
    }
}

/// Bind by declared command across the entire application. A missing command or an unsupported use
/// invalidates the whole publication, including the scenario inventory.
fn compose_forms(surfaces: List<entaxis-ui-surface::Surface>,
    inputs: Map<String, entaxis-ui-surface::InputPolicy>,
    stores: List<entaxis-ui-surface::RecordStore>) -> FormComposition {
    compose_layouts(surfaces, inputs, stores, {})
}

/// A reusable control has one contract in the component library, independent of its label or site.
fn distinct_group_controls(inputs: Map<String, entaxis-ui-surface::InputPolicy>,
    layouts: Map<String, entaxis-ui-surface::FormLayout>) -> Bool {
    let existing = flatten(
        map(values(inputs), |p| map(values(p.fields), |r| default(r.component, ""))),
    );
    let fields = flatten(pluck(values(layouts), "fields"));
    let controls = from_entries(map(fields, |f| [f.control, f]));
    all(
        fields,
        |f| !contains(existing, f.control) && f.kind == controls[f.control].kind
            && default(f.range, null) == default(controls[f.control].range, null),
    )
}

/// Publish record and immediately saved layouts in one pass. Each command has one write mode.
fn compose_layouts(surfaces: List<entaxis-ui-surface::Surface>,
    inputs: Map<String, entaxis-ui-surface::InputPolicy>,
    stores: List<entaxis-ui-surface::RecordStore>,
    layouts: Map<String, entaxis-ui-surface::FormLayout>) -> FormComposition {
    let policies = from_entries(filter(entries(inputs), |p| has(p.value, "layout")));
    let invalid = find(values(policies), |p| !valid_layout(p));
    let records = record_checks(stores);
    if len(keys(policies)) + len(keys(layouts)) == 0 {
        {code: "", units: surfaces}
    } else if any(keys(layouts), |k| has(inputs, k) || !valid_group(layouts[k]))
        || !distinct_group_controls(inputs, layouts) {
        {code: "invalid-form", units: []}
    } else if invalid != null {
        {
            code: if invalid.layout.code == "" { "invalid-form" } else { invalid.layout.code },
            units: [],
        }
    } else if !records.valid || !all(keys(policies), |k| has(records.bindings, k)) {
        {code: "unbound-form", units: []}
    } else {
        let groups = map(
            surfaces,
            |u| {
                let views = map(u.views, |v| compose_view(v, policies, layouts, records.bindings));
                let bound = map(filter(views, |v| len(v.used) > 0), |v| v.view.name);
                {
                    valid: all(views, |v| v.valid) && form_views_bound(u, bound),
                    used: flatten(pluck(views, "used")),
                    unit: merge(u, {views: pluck(views, "view")}),
                }
            },
        );
        if any(groups, |g| !g.valid) {
            {code: "incompatible-form", units: []}
        } else if len(set(flatten(pluck(groups, "used"))))
            != len(keys(policies)) + len(keys(layouts)) {
            {code: "unbound-form", units: []}
        } else {
            {code: "", units: pluck(groups, "unit")}
        }
    }
}

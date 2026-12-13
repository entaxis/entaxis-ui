/// Bind a checked JSX form to portable control contracts. No target, service or row data.
package entaxis-ui-forms;
use entaxis-ui, entaxis-ui-author, entaxis-ui-kit, entaxis-ui-surface;

/// Refused compositions have no publishable surfaces.
struct FormComposition {
    code: String,
    units: List<entaxis-ui-surface::Surface>,
}

/// Only single-line text and lists of labels have a portable input contract here.
fn supported_control(key: String, kind: String, control: String,
    rule: entaxis-ui-surface::InputRule) -> Bool {
    surface_symbol(key) && surface_symbol(control) && rule.max > 0
        && default(rule.component, control) == control
        && (kind == "text" && default(rule.limit, 0) == 0
            || kind == "tags" && default(rule.limit, 0) > 0)
}

/// Only a registered input control can be a field. Other slots, presentation nodes and nested
/// actions have no implicit mapping to a command argument.
fn field_supported(n: entaxis-ui::PageNode,
    rules: Map<String, entaxis-ui-surface::InputRule>) -> Bool {
    let control = default(n.slot, "");
    let kind = default(n.style, "text");
    n.kind == "Slot" && default(n.role, "") == "field" && has(rules, control)
        && trim(default(n.label, "")) != ""
        && !has(n, "href")
        && !has(n, "text")
        && supported_control(n.id, kind, control, rules[control])
}

/// Expand the kit's Form and the application's JSX using the standard authoring profile. The
/// application registers each control once. Every occurrence inherits its rule.
fn jsx_fields(owner: String, entry: String,
    rules: Map<String, entaxis-ui-surface::InputRule>) -> entaxis-ui-surface::InputPolicy {
    let view = jsx_project(
        jsx_catalog(kit_components() + jsx_components(owner), entry),
        entry,
        {},
        {hosts: keys(rules), layouts: [], includes: {}},
    );
    let root = default(view.root, {});
    let nodes = default(root.children, []);
    let code = if view.code != "" {
        view.code
    } else if default(root.style, "") != "kit-form" || default(root.role, "") != "group"
        || trim(default(root.label, "")) == ""
        || len(nodes) == 0
        || !all(nodes, |n| field_supported(n, rules)) {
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
        partial: false,
        fields: from_entries(
            map(controls, |f| [f.key, merge(rules[f.control], {component: f.control})]),
        ),
        layout: {
            owner: owner,
            name: entry,
            label: default(root.label, ""),
            code: code,
            fields: controls,
        },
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
    layout.code == "" && layout.owner != "" && surface_symbol(layout.name)
        && trim(layout.label) != ""
        && len(layout.fields) > 0
        && sorted(pluck(layout.fields, "key")) == sorted(keys(policy.fields))
        && all(
            layout.fields,
            |f| {
                let rule = policy.fields[f.key];
                trim(f.label) != "" && default(rule.component, "") == f.control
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

/// Keep the command and its binding graph. Refuse to discard unknown behavior, change input types,
/// drop an input, alias another term or weaken a required control.
fn compose_controls(v: entaxis-ui-surface::Component, t: entaxis-ui-surface::Term,
    policy: entaxis-ui-surface::InputPolicy, binding: entaxis-ui-surface::RecordCheck) -> Any {
    let index = index_of(t.keys, "fields");
    let i = if index < 0 { -1 } else { default(t.args[index], -1) };
    let invalid = {valid: false, index: i, fields: []};
    if i < 0 || i >= len(v.terms) || v.terms[i].op != "literal"
        || type_of(v.terms[i].value) != "list"
        || !all(
            v.terms[i].value,
            |f| type_of(f) == "map" && surface_symbol(default(f.field, ""))
                && type_of(default(f["data-ui-path"], null)) == "string",
        )
        || any(t.keys, |k| contains(["", "groups", "tabs", "parts", "save"], k))
        || len(filter(flatten(pluck(v.terms, "args")), |j| j == i)) != 1
        || any(v.bindings, |b| b.source == i) {
        invalid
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
        if valid { {valid: true, index: i, fields: hidden + fields} } else { invalid }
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
    records: Map<String, entaxis-ui-surface::RecordCheck>) -> Any {
    let forms = filter(
        range(len(v.terms)),
        |i| v.terms[i].op == "control" && v.terms[i].symbol == "Form",
    );
    let selected = filter(forms, |i| has(policies, surface_command(v, v.terms[i])));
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
            |i| compose_controls(v, v.terms[selected[i]], policies[used[i]], records[used[i]]),
        );
        let changes = from_entries(map(updates, |u| [str(u.index), u.fields]));
        let terms = map(
            range(len(v.terms)),
            |i| if has(changes, str(i)) {
                merge(v.terms[i], {value: changes[str(i)]})
            } else {
                v.terms[i]
            },
        );
        {
            valid: all(selected, |i| has(reached, str(i))) && all(updates, |u| u.valid),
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
    let policies = from_entries(filter(entries(inputs), |p| has(p.value, "layout")));
    let invalid = find(values(policies), |p| !valid_layout(p));
    let records = record_checks(stores);
    if len(keys(policies)) == 0 {
        {code: "", units: surfaces}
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
                let views = map(u.views, |v| compose_view(v, policies, records.bindings));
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
        } else if len(set(flatten(pluck(groups, "used")))) != len(keys(policies)) {
            {code: "unbound-form", units: []}
        } else {
            {code: "", units: pluck(groups, "unit")}
        }
    }
}

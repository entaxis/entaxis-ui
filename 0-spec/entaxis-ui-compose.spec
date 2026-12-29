systems 2

/// Bind a checked JSX page to the existing interactive Surface. Order and child relationships come
/// from the page. A consumer supplies values and capabilities, never expression offsets. There is
/// no evaluator or target here.
package entaxis-ui-compose;
use entaxis-ui, entaxis-ui-author, entaxis-ui-surface;

/// An independent expression in the existing instruction set, ending in its result. Use the
/// constructors below. A property gets its own operand, including a literal array used by a form,
/// so later checked transformations cannot alias two fields.
struct Operand {
    terms: List<entaxis-ui-surface::Term>,
}

/// Assign the result of an expression once, optionally unpacking a tuple.
struct Assignment {
    names: List<String>,
    source: Operand,
}

/// Bind a node by stable ID. A named child supplies one property of its parent. Unnamed children
/// remain in reading order. An omitted control uses the host capability or the original layout
/// kind.
struct NodeBinding {
    control: String?,
    props: Map<String, Any>?,
    inputs: Map<String, Operand>?,
    into: String?,
}

/// One component of the surface. Bindings are local to this component.
struct BoundView {
    name: String,
    page: entaxis-ui-author::JsxResult,
    locals: List<Assignment>?,
    nodes: Map<String, NodeBinding>?,
}

/// The index points to each control by view name and stable page ID. A refusal yields neither a
/// publishable surface nor a partial index.
struct Projection {
    code: String,
    path: String,
    unit: entaxis-ui-surface::Surface?,
    sites: Map<String, Map<String, Int>>,
}

/// An expression's child results after placement in the enclosing component.
struct Arguments {
    terms: List<entaxis-ui-surface::Term>,
    roots: List<Int>,
}

/// A compiled component before publication.
struct Build {
    code: String,
    path: String,
    view: entaxis-ui-surface::Component?,
    sites: Map<String, Int>,
}

/// A bottom-up pass stores one control per ID, with no subtree copying.
struct Controls {
    terms: List<entaxis-ui-surface::Term>,
    sites: Map<String, Int>,
}

/// Offsets are internal to the SDK. No references are shared across expressions.
fn ui_arguments(inputs: List<Operand>, start: Int) -> Arguments {
    fold(
        inputs,
        {terms: [], roots: []},
        |a, input| {
            let offset = start + len(a.terms);
            let terms = map(
                range(len(input.terms)),
                |k| {
                    let t = input.terms[k];
                    put(t, "args", map(t.args, |i| if i < 0 || i >= k { -1 } else { i + offset }))
                },
            );
            {
                terms: a.terms + terms,
                roots: a.roots + [if len(terms) == 0 { -1 } else { offset + len(terms) - 1 }],
            }
        },
    )
}

/// A single instruction over self-contained expressions.
fn ui_apply(op: String, symbol: String, names: List<String>, inputs: List<Operand>) -> Operand {
    let a = ui_arguments(inputs, 0);
    {terms: a.terms + [{op: op, symbol: symbol, keys: names, args: a.roots, value: null}]}
}

/// Preserve the original value as one literal.
fn ui_const(value: Any) -> Operand {
    {terms: [{op: "literal", symbol: "", keys: [], args: [], value: value}]}
}

/// Read a previously assigned local.
fn ui_ref(name: String) -> Operand {
    ui_apply("reference", name, [], [])
}

/// Read a field without evaluating source text.
fn ui_field(value: Operand, name: String) -> Operand {
    ui_apply("field", name, [], [value])
}

/// Project a dynamic String or yield a missing operand for a guard or fallback. The caller selects
/// the field. No property of a record is guessed.
fn ui_nonempty_text(value: Operand) -> Operand {
    ui_apply("nonempty_text", "", [], [value])
}

/// Keep a static caption when the dynamic label is unavailable.
fn ui_text_or(value: Operand, caption: String) -> Operand {
    ui_apply(
        "fallback",
        "",
        [],
        [ui_nonempty_text(value), ui_const(surface_nonempty_text(caption))],
    )
}

/// Invoke a binding advertised by the target profile.
fn ui_call(name: String, args: List<Operand>) -> Operand {
    ui_apply("binding", name, [], args)
}

/// A record of evaluated operands. Use ui_const for an entirely static record.
fn ui_record(fields: Map<String, Operand>) -> Operand {
    let names = keys(fields);
    ui_apply("record", "", names, map(names, |k| fields[k]))
}

/// Defer a named view, for example a dialog. Surface validation checks that the view exists and
/// that deferred edges do not create a component cycle.
fn ui_defer(view: String) -> Operand {
    ui_apply("slot", "", [], [ui_apply("control", view, [], [])])
}

/// Only attributes with semantic meaning on the projected node become props.
fn ui_attributes(node: entaxis-ui::PageNode) -> Map<String, Any> {
    from_entries(
        filter(
            entries(node),
            |p| contains(["role", "style", "layout", "label", "text", "href", "current"], p.key),
        ),
    )
}

/// Every target addresses the same control. An application may specialize a primitive or host.
fn ui_capability(node: entaxis-ui::PageNode, binding: NodeBinding) -> String {
    default(node.control, default(binding.control, default(node.slot, node.kind)))
}

/// The three namespaces of a control are attribute values, computed properties and named children.
/// They cannot silently shadow each other.
fn ui_node_problem(node: entaxis-ui::PageNode, bindings: Map<String, NodeBinding>) -> String {
    let b = default(bindings[node.id], {});
    let children = default(node.children, []);
    let named = filter(children, |n| has(default(bindings[n.id], {}), "into"));
    let names = keys(ui_attributes(node)) + keys(default(b.props, {}))
        + keys(default(b.inputs, {}))
        + map(named, |n| bindings[n.id].into);
    if has(node, "control") && has(b, "control") && b.control != node.control {
        "conflicting-control"
    } else if !contains(["Column", "Row", "Grid", "Slot", "Text", "Link"], node.kind)
        || node.kind == "Slot" && (default(node.slot, "") == "" || len(children) != 0)
        || contains(["Column", "Row", "Grid"], node.kind) && !has(node, "children") {
        "unsupported-node"
    } else if len(set(names)) != len(names) || any(
        names,
        |n| trim(n) == "" || contains(["__proto__", "prototype", "constructor"], n),
    ) {
        "invalid-property"
    } else if any(values(default(b.inputs, {})), |v| len(v.terms) == 0) {
        "empty-operand"
    } else {
        ""
    }
}

/// Preserve sibling order when binding a mix of named and positional children.
fn ui_emit_control(state: Controls, node: entaxis-ui::PageNode,
    bindings: Map<String, NodeBinding>) -> Controls {
    let b = default(bindings[node.id], {});
    let name = ui_capability(node, b);
    let props = entries(merge(ui_attributes(node), default(b.props, {})));
    let computed = entries(default(b.inputs, {}));
    let args = ui_arguments(
        map(props, |e| ui_const(e.value)) + pluck(computed, "value"),
        len(state.terms),
    );
    let children = default(node.children, []);
    let named = filter(children, |n| has(default(bindings[n.id], {}), "into"));
    let rest = filter(children, |n| !has(default(bindings[n.id], {}), "into"));
    let term = {
        op: "control",
        symbol: name,
        value: null,
        keys: pluck(props, "key") + pluck(computed, "key") + map(named, |n| bindings[n.id].into),
        args: args.roots + map(named + rest, |n| state.sites[n.id]),
    };
    {
        terms: state.terms + args.terms + [term],
        sites: put(state.sites, node.id, len(state.terms) + len(args.terms)),
    }
}

/// Lower an already checked page in one scope. Preserve authoring diagnostics.
fn ui_build_view(source: BoundView) -> Build {
    let page = source.page;
    let bindings = default(source.nodes, {});
    let locals = default(source.locals, []);
    if page.code != "" || default(page.root, null) == null {
        {
            code: if page.code == "" { "missing-root" } else { page.code },
            path: page.path,
            sites: {},
        }
    } else {
        let root = page.root;
        let walk = page_walk(root);
        let ids = pluck(walk.nodes, "id");
        let extra = find(keys(bindings), |k| !contains(ids, k));
        let bad = find(walk.nodes, |n| ui_node_problem(n, bindings) != "");
        if len(walk.frontier) != 0 || len(ids) != len(set(ids))
            || any(ids, |id| contains(["", "constructor", "__proto__", "prototype"], id))
            || has(default(bindings[root.id], {}), "into") {
            {code: "invalid-tree", path: root.id, sites: {}}
        } else if extra != null {
            {code: "unknown-node", path: extra, sites: {}}
        } else if bad != null {
            {code: ui_node_problem(bad, bindings), path: bad.id, sites: {}}
        } else if any(locals, |b| len(b.names) == 0 || len(b.source.terms) == 0) {
            {code: "invalid-local", path: source.name, sites: {}}
        } else {
            ui_lower_view(source, walk.nodes)
        }
    }
}

/// Compute offsets only after the root, binding IDs and lexical scope have been checked.
fn ui_lower_view(source: BoundView, nodes: List<entaxis-ui::PageNode>) -> Build {
    let locals = default(source.locals, []);
    let bindings = default(source.nodes, {});
    let args = ui_arguments(pluck(locals, "source"), 0);
    let names = map(range(len(locals)), |i| {names: locals[i].names, source: args.roots[i]});
    let result = fold(
        reverse(nodes),
        {terms: args.terms, sites: {}},
        |state, node| ui_emit_control(state, node, bindings),
    );
    {
        code: "",
        path: "",
        sites: result.sites,
        view: {
            name: source.name,
            bindings: names,
            terms: result.terms,
            root: result.sites[source.page.root.id],
        },
    }
}

/// Combine authored views and any explicitly supplied existing components. The existing validator
/// owns profile, arity, lexical scope and cycle checks.
fn jsx_surface(base: entaxis-ui-surface::Surface, views: List<BoundView>,
    profile: entaxis-ui-surface::Profile) -> Projection {
    let results = map(views, |v| ui_build_view(v));
    let failure = find(results, |r| r.code != "");
    if failure != null {
        {code: failure.code, path: failure.path, sites: {}}
    } else {
        let unit = put(base, "views", base.views + pluck(results, "view"));
        if len(views) == 0 || !surface_valid(unit, profile) {
            {code: "invalid-surface", path: base.id, sites: {}}
        } else {
            {
                code: "",
                path: "",
                unit: unit,
                sites: from_entries(map(results, |r| [r.view.name, r.sites])),
            }
        }
    }
}

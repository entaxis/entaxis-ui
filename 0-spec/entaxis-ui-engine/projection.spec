systems 2

part entaxis-ui-engine;

/// Values authorized for one collection item. An integer key and a text key are disjoint.
struct UiRow {
    text: Map<String, String>,
    numbers: Map<String, Int>?,
    flags: Map<String, Bool>?,
}

/// An application supplies only public fields and explicit registries.
struct UiSnapshot {
    revision: Int,
    text: Map<String, String>,
    flags: Map<String, Bool>?,
    collections: Map<String, List<UiRow>>?,
    routes: Map<String, String>?,
    assets: Map<String, String>?,
    fallback: String?,
}

/// A frame of the bounded breadth-first evaluation. Order is independent of identity.
struct UiFrame {
    id: String,
    path: List<String>,
    order: String,
    ancestors: List<String>,
    row: UiRow,
}

/// One realized node. Paths encode a list of typed, escaped segments, never an index.
struct UiInstance {
    id: String,
    path: String,
    ancestors: List<String>,
    generation: Int,
    kind: String,
    role: String,
    order: String,
    text: String,
    name: String,
    argument: String,
    destination: String,
    action: String,
    enabled: Bool,
    layout: Map<String, String>,
    draft: String,
}

/// Epoch advances on a successful projection. A recreated key cannot reuse a live handle.
struct UiTree {
    epoch: Int,
    revision: Int,
    focus: String,
    nodes: List<UiInstance>,
}

/// All-or-nothing projection. On failure tree is the exact previous instance.
struct UiUpdate {
    tree: UiTree,
    findings: List<UiFinding>,
}

/// Work remaining at a level and immutable output already visited.
struct UiWalk {
    queue: List<UiFrame>,
    nodes: List<UiInstance>,
    findings: List<UiFinding>,
}

/// No live handles before the first projection.
fn eui_empty() -> UiTree {
    {epoch: 0, revision: 0, focus: "", nodes: []}
}

/// Encode the item's declared key with a type prefix. Empty and ambiguous keys are invalid.
fn eui_key(row: UiRow, field: String) -> String {
    let numeric = has(default(row.numbers, {}), field);
    if numeric && !has(row.text, field) {
        "i:" + str(row.numbers[field])
    } else if !numeric && default(row.text[field], "") != "" {
        "s:" + row.text[field]
    } else {
        ""
    }
}

/// Addressable presentations alone can take focus.
fn eui_focusable(x: UiInstance) -> Bool {
    contains(["Link", "Button"], x.kind) && x.enabled
}

/// Resolve the stored focus, a declared fallback, a surviving ancestor or the entry point.
fn eui_next_focus(prior: UiTree, nodes: List<UiInstance>, fallback: String) -> String {
    let old = find(prior.nodes, |x| x.path == prior.focus);
    let paths = pluck(filter(nodes, |x| eui_focusable(x)), "path");
    let candidates = [prior.focus, fallback] + reverse(default(old.ancestors, []));
    if prior.focus == "" { "" } else { default(find(candidates, |p| contains(paths, p)), "") }
}

/// Resolve only selected fields. Omitted structural branches are never visited.
fn eui_input_error(n: entaxis-ui::UiNode, f: UiFrame, s: UiSnapshot) -> String {
    let t = f.row.text;
    let flags = default(f.row.flags, {});
    let arg = if n.argument == null { "" } else { default(t[n.argument], "") };
    let rows = default(default(s.collections, {})[default(n.source, "")], []);
    if n.kind == "Repeat" {
        if !has(default(s.collections, {}), n.source) {
            "UI004"
        } else if len(rows) > 256 {
            "UI005"
        } else {
            let ids = map(rows, |r| eui_key(r, n.key));
            if contains(ids, "") || len(ids) != len(set(ids)) { "UI012" } else { "" }
        }
    } else if n.test != null && !has(flags, n.test) {
        "UI004"
    } else if n.label != null && trim(default(t[default(n.label, "")], "")) == "" {
        "UI201"
    } else if n.kind == "Link"
        && (arg == "" || !has(default(s.routes, {}), arg)
            || eui_route_problem(arg, s.routes[arg], s.routes) != "") {
        "UI202"
    } else if n.kind == "Image"
        && (arg == ""
            || !matches_regex(
                default(default(s.assets, {})[arg], ""),
                "^[a-zA-Z0-9_-]+[.](png|jpg|webp)$",
            )) {
        "UI202"
    } else if n.kind == "Button" && (arg == "" || !has(flags, n.enabled)) {
        "UI301"
    } else if n.text != null && !has(t, n.text) {
        "UI004"
    } else if any(values(t), |v| len(v) > 16384) || len(default(n.source, "")) > 16384 {
        "UI005"
    } else {
        ""
    }
}

/// Indices are only for sorting the output. They are excluded from handles.
fn eui_order(prefix: String, i: Int) -> String {
    prefix + "." + str(1000 + i)
}

/// Repetition binds the caller's row for this subtree. A choice adds no node or gap.
fn eui_expand(n: entaxis-ui::UiNode, f: UiFrame, s: UiSnapshot) -> List<UiFrame> {
    let path = f.path + [n.id];
    let kids = default(n.children, []);
    if n.kind == "Repeat" {
        let rows = s.collections[default(n.source, "")];
        map(
            range(len(rows)),
            |i| {
                id: kids[0],
                path: path + [eui_key(rows[i], n.key)],
                order: eui_order(f.order, i),
                ancestors: f.ancestors,
                row: {
                    text: merge(f.row.text, rows[i].text),
                    flags: merge(default(f.row.flags, {}), default(if(i < len(rows), rows[i], null).flags, {})),
                },
            },
        )
    } else if n.kind == "Choose" {
        let pick = if f.row.flags[n.test] { 0 } else { 1 };
        if pick < len(kids) { [merge(f, {id: kids[pick]})] } else { [] }
    } else {
        let slot = n.kind == "Slot";
        map(
            range(len(kids)),
            |i| {
                id: kids[i],
                order: eui_order(f.order, i),
                row: f.row,
                path: if slot { f.path } else { path },
                ancestors: if slot { f.ancestors } else { f.ancestors + [to_json(path)] },
            },
        )
    }
}

/// Public fields are copied by dependency. No full input row appears on an instance.
fn eui_resolve(n: entaxis-ui::UiNode, f: UiFrame, s: UiSnapshot, prior: UiTree) -> UiInstance {
    let path = to_json(f.path + [n.id]);
    let t = f.row.text;
    let arg = if n.argument == null { "" } else { default(t[n.argument], "") };
    let dest = if n.kind == "Link" {
        s.routes[arg]
    } else if n.kind == "Image" {
        s.assets[arg]
    } else {
        ""
    };
    let old = find(
        prior.nodes,
        |o| o.path == path && o.kind == n.kind && o.argument == arg
            && o.action == default(n.action, "")
            && o.destination == dest,
    );
    {
        id: n.id,
        path: path,
        ancestors: f.ancestors,
        order: f.order,
        kind: n.kind,
        role: default(n.role, lower(n.kind)),
        generation: default(old.generation, prior.epoch + 1),
        draft: default(old.draft, ""),
        name: if default(n.decorative, false) || n.label == null { "" } else { t[n.label] },
        text: if n.kind == "Run" && n.source != null {
            replace(replace(n.source, "\r\n", "\n"), "\r", "\n")
        } else if n.text == null {
            ""
        } else {
            t[n.text]
        },
        enabled: if n.enabled == null { true } else { f.row.flags[n.enabled] },
        argument: arg,
        destination: dest,
        action: default(n.action, ""),
        layout: default(n.layout, {}),
    }
}

/// Stop immediately on a diagnostic or an expansion budget violation.
fn eui_visit(p: UiProgram, s: UiSnapshot, prior: UiTree, w: UiWalk, f: UiFrame) -> UiWalk {
    let n = eui_node(p.definition, f.id);
    let error = eui_input_error(n, f, s);
    let children = if error == "" { eui_expand(n, f, s) } else { [] };
    let code = if len(w.queue) + len(w.nodes) + len(children) + 1 > 1024 {
        "UI005"
    } else {
        error
    };
    if code != "" {
        {
            nodes: [],
            queue: [],
            findings: [eui_issue(p.definition, n.id, p.profile.target, "project", code, n.kind)],
        }
    } else {
        let skip = contains(["Choose", "Repeat", "Slot"], n.kind);
        {
            queue: w.queue + children,
            nodes: if skip { w.nodes } else { w.nodes + [eui_resolve(n, f, s, prior)] },
            findings: [],
        }
    }
}

/// Consume one level at a time instead of using host recursion.
fn eui_level(p: UiProgram, s: UiSnapshot, prior: UiTree, w: UiWalk) -> UiWalk {
    if len(w.queue) == 0 {
        w
    } else {
        fold(
            w.queue,
            merge(w, {queue: []}),
            |a, f| if len(a.findings) > 0 { a } else { eui_visit(p, s, prior, a, f) },
        )
    }
}

/// Project an immutable, checked program. Stale snapshots cannot replace newer state.
fn eui_project(p: UiProgram, s: UiSnapshot, prior: UiTree) -> UiUpdate {
    let checked = eui_compile(p.definition, p.profile.target);
    if len(checked.findings) > 0 {
        {tree: prior, findings: checked.findings}
    } else if checked.digest != p.digest || checked.profile != p.profile {
        {
            tree: prior,
            findings: [
                eui_issue(
                    checked.definition,
                    checked.definition.root,
                    checked.profile.target,
                    "project",
                    "UI401",
                    "stale or modified program",
                ),
            ],
        }
    } else if len(type_problems(s, entaxis-ui-engine::UiSnapshot)) > 0 || has(s.text, "") {
        {
            tree: prior,
            findings: [
                eui_issue(
                    checked.definition,
                    checked.definition.root,
                    checked.profile.target,
                    "project",
                    "UI004",
                    "snapshot type",
                ),
            ],
        }
    } else {
        eui_commit_tree(checked, s, prior)
    }
}

/// Commit the fully evaluated tree only when all children succeeded.
fn eui_commit_tree(p: UiProgram, s: UiSnapshot, prior: UiTree) -> UiUpdate {
    let start = {
        id: p.definition.root,
        path: [p.definition.symbol],
        order: "",
        ancestors: [],
        row: {text: s.text, flags: default(s.flags, {})},
    };
    let initial = {nodes: [], queue: [start], findings: []};
    if s.revision < prior.revision {
        {
            tree: prior,
            findings: [
                eui_issue(
                    p.definition,
                    p.definition.root,
                    p.profile.target,
                    "project",
                    "UI501",
                    "stale snapshot",
                ),
            ],
        }
    } else {
        let end = fold(
            range(min(33, len(p.definition.nodes))),
            initial,
            |w, i| eui_level(p, s, prior, w),
        );
        let ordered = sort_by(end.nodes, |x| x.order);
        let focus = eui_next_focus(prior, ordered, default(s.fallback, ""));
        if len(end.findings) > 0 {
            {tree: prior, findings: end.findings}
        } else {
            {
                tree: {epoch: prior.epoch + 1, revision: s.revision, nodes: ordered, focus: focus},
                findings: [],
            }
        }
    }
}

/// A platform handle expires when an item disappears, even when the path returns later.
fn eui_accepts(tree: UiTree, path: String, generation: Int) -> Bool {
    any(tree.nodes, |n| n.path == path && n.generation == generation && eui_focusable(n))
}

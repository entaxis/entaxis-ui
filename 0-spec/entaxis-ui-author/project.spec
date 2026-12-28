part entaxis-ui-author;

/// The caller binds each name to a field value, a record or a collection. Both supported compiler
/// versions expose these bindings as a heterogeneous map.
type JsxScope = Map<String, Any>;

/// A layout receives checked children together with the caller's data. Repetition keys already
/// belong to the enclosing work item.
struct JsxBody {
    call: JsxTag,
    owner: String,
    data: JsxScope,
}

/// A work item carries the value environment in effect at its call site.
struct JsxFrame {
    item: Any,
    data: JsxScope,
    prefix: String,
    path: String,
    body: JsxBody?,
    owner: String,
    included: Map<String, String>?,
}

/// A named region, a transparent control or an existing host subtree.
struct JsxStep {
    path: String,
    code: String,
    children: List<JsxFrame>,
    node: entaxis-ui::PageNode?,
    definitions: Map<String, String>?,
}

/// Expansion is bounded independently of data size or a component cycle.
struct JsxWalk {
    path: String,
    code: String,
    done: List<JsxStep>,
    next: List<JsxFrame>,
}

/// Fields of a Core lexical token used by the source index.
struct JsxToken {
    class: String,
    text: String,
    line: Int,
    col: Int,
    start: Int,
    end: Int,
    depth: Int,
    close: Int?,
}

/// Core lines and columns with an exclusive end offset in bytes.
struct JsxSpan {
    line: Int,
    column: Int,
    start: Int,
    end: Int,
}

/// The root has part zero. Later files follow spec_source().parts in declaration order. File names
/// are local. A publisher must project them to its own public source namespace.
struct JsxSource {
    name: String,
    file: String,
    part: Int,
    span: JsxSpan,
}

/// Use Core's byte positions, including in files containing non-ASCII text. The component body
/// itself is one opaque region in the token stream.
fn jsx_component_span(tokens: List<JsxToken>, name: String) -> JsxSpan? {
    let heads = filter(
        range(len(tokens)),
        |i| i > 0 && tokens[i - 1].text == "component" && tokens[i - 1].class == "ident"
            && tokens[i].depth == 0
            && tokens[i].text == name,
    );
    if len(heads) != 1 {
        null
    } else {
        let start = tokens[heads[0] - 1];
        let body = find(tokens, |t| t.start > start.start && t.depth == 0 && t.text == "{");
        if body == null || !has(body, "close") {
            null
        } else {
            {line: start.line, column: start.col, start: start.start, end: body.close + 1}
        }
    }
}

/// Tokenize each relevant file once, including when many sites use the same component.
fn jsx_file_sources(file: String, part: Int, text: String,
    local: List<JsxDeclaration>) -> List<JsxSource> {
    let tokens = spec_tokens(text);
    if has(tokens, "error") {
        []
    } else {
        let spans = map(
            local,
            |c| {
                name: c.qualified,
                file: file,
                part: part,
                span: jsx_component_span(tokens, c.name),
            },
        );
        filter(spans, |s| s.span != null)
    }
}

/// Match qualified declarations to Core's original package and part metadata.
fn jsx_package_sources(package_name: String, names: List<String>) -> List<JsxSource> {
    let root = default(spec_source(package_name), null);
    if root == null {
        []
    } else {
        let files = [root] + default(root.parts, []);
        let components = filter(jsx_components(package_name), |c| contains(names, c.qualified));
        flatten(
            map(
                range(len(files)),
                |part| {
                    let file = files[part];
                    let local = filter(components, |c| default(c.file, root.file) == file.file);
                    if len(local) == 0 {
                        []
                    } else {
                        jsx_file_sources(file.file, part, file.text, local)
                    }
                },
            ),
        )
    }
}

/// Resolve each qualified owner at most once. Unavailable or ambiguous sources have no entry.
fn jsx_sources(names: List<String>) -> List<JsxSource> {
    let packages = group_by(filter(set(names), |n| contains(n, "/")), |n| first(split(n, "/")));
    flatten(map(packages, |group| jsx_package_sources(group.key, group.rows)))
}

/// A structural body must not also be consumed as text. Escaped braces remain literal.
fn jsx_mixed_body(t: JsxTag) -> Bool {
    if t.kind == "If" {
        split(t.attrs.test, ".")[0] == "children"
    } else if t.kind == "Each" {
        split(t.attrs.items, ".")[0] == "children"
    } else {
        let text = if jsx_container(t) {
            []
        } else {
            filter(t.children, |v| type_of(v) == "string")
        };
        any(
            values(t.attrs) + text,
            |v| type_of(v) == "string" && contains(v, "children")
                && any(
                    jsx_pieces(v),
                    |piece| startswith(piece, "{") && piece != "{{"
                        && split(trim(slice(piece, 1, len(piece) - 1)), ".")[0] == "children",
                ),
        )
    }
}

/// Use explicit declarations already held as values. A systems/2 caller supplies the list directly
/// instead of resolving component names through decl().
fn jsx_components_from(decls: List<JsxDeclaration>) -> List<JsxDeclaration> {
    decls
}

/// Check all branches before the first field is read. A final step confirms the stop after at most
/// 32 nonempty levels. Return UI005 if any work remains at that boundary.
fn jsx_check_component(c: JsxDeclaration, components: Map<String, JsxDeclaration>,
    target: JsxTarget) -> String {
    let bad = len(default(c.template, [])) != 1 || !has(c, "args");
    if bad {
        "UI001"
    } else {
        let forwards = jsx_forwards(c);
        let w = fixpoint(
            {code: "", next: c.template, slots: 0, depth: 0},
            33,
            |a| if a.code != "" || len(a.next) == 0 || a.depth == 32 {
                a
            } else if len(a.next) > 512 {
                {code: "UI005", next: []}
            } else {
                let ts = map(a.next, |child| jsx_tag(child));
                let slots = if forwards { len(filter(ts, |t| jsx_container(t))) } else { 0 };
                let issues = map(
                    ts,
                    |t| {
                        let tag = if forwards && jsx_container(t) {
                            put(t, "children", filter(t.children, |child| child != "{children}"))
                        } else {
                            t
                        };
                        jsx_problem(tag, components, target)
                    },
                );
                {
                    depth: a.depth + 1,
                    slots: a.slots + slots,
                    code: if forwards && (a.slots + slots > 1 || any(ts, |t| jsx_mixed_body(t))) {
                        "UI001"
                    } else {
                        default(find(issues, |issue| issue != ""), "")
                    },
                    next: filter(flatten(pluck(ts, "children")), |v| type_of(v) != "string"),
                }
            },
        );
        if w.code != "" || len(w.next) == 0 { w.code } else { "UI005" }
    }
}

/// A refused step never produces children.
fn jsx_bad(f: JsxFrame, code: String) -> JsxStep {
    {path: f.path, code: code, children: []}
}

/// Path records source order. The resolved key prefix records identity.
fn jsx_children(f: JsxFrame, children: List<Any>) -> List<JsxFrame> {
    map(range(len(children)), |i| merge(f, {path: f.path + "/" + str(i), item: children[i]}))
}

/// Splice the caller's elements in order. The insertion path keeps their positions distinct from
/// the layout's own siblings. Only the inserted elements switch to the caller's data.
fn jsx_insert(f: JsxFrame, layout: JsxTag) -> List<JsxFrame> {
    flatten(
        map(
            jsx_children(f, layout.children),
            |child| if child.item == "{children}" {
                let caller = {
                    path: child.path,
                    item: child.item,
                    data: f.body.data,
                    owner: f.body.owner,
                    prefix: f.prefix,
                };
                jsx_children(caller, f.body.call.children)
            } else {
                [child]
            },
        ),
    )
}

/// Length prefixes distinguish nested keys even when an ID contains the separator.
fn jsx_key(prefix: String, key: String) -> String {
    prefix + "_k" + str(len(key)) + "_" + key
}

examples jsx_key {
    case("_k3_a-b", "c") => "_k3_a-b_k1_c";
    case("_k1_a", "b-c") => "_k1_a_k3_b-c";
}

/// An existing inner key extends the new path. Only a local ID needs the node separator.
fn jsx_instance(prefix: String, id: String) -> String {
    if prefix == "" {
        id
    } else if startswith(id, "_k") {
        prefix + id
    } else {
        prefix + "_n" + id
    }
}

/// Each repeats one keyed subtree. The key must be unique before any child is published.
fn jsx_repeat(f: JsxFrame, tag: JsxTag) -> JsxStep {
    let xs = jsx_field(f.data, tag.attrs.items);
    if type_of(xs) != "list" {
        jsx_bad(f, "UI004")
    } else if len(xs) > 256 {
        jsx_bad(f, "UI005")
    } else {
        let child = tag.children[0];
        let key = jsx_tag(child).attrs.key;
        let scopes = map(xs, |x| put(f.data, tag.attrs.alias, x));
        let ids = map(scopes, |scope| jsx_value(scope, key));
        if any(ids, |id| type_of(id) != "string" || !matches_regex(id, "^[a-zA-Z0-9_-]+$"))
            || len(set(ids)) != len(ids) {
            jsx_bad(f, "UI012")
        } else {
            {
                path: f.path,
                code: "",
                children: map(
                    range(len(scopes)),
                    |i| {
                        path: f.path + "/" + str(i),
                        item: child,
                        data: scopes[i],
                        owner: f.owner,
                        prefix: jsx_key(f.prefix, ids[i]),
                    },
                ),
            }
        }
    }
}

/// Roles and style tokens stay separate. Missing fields are omitted from the resulting tree.
fn jsx_element(f: JsxFrame, t: JsxTag, a: Map<String, String>) -> JsxStep {
    let leaf = contains(["Text", "Link", "Host"], t.kind);
    let text = if t.kind == "Text" || t.kind == "Link" {
        jsx_value(f.data, t.children[0])
    } else {
        default(a.text, null)
    };
    if any(entries(a), |e| type_of(e.value) != "string") || startswith(a.id, "_k")
        || t.kind != "Host" && leaf && type_of(text) != "string" {
        jsx_bad(f, "UI004")
    } else {
        let fields = if t.kind == "Host" {
            [
                {key: "slot", value: a.name},
                {key: "role", value: default(a.role, null)},
                {key: "style", value: default(a.variant, null)},
                {key: "layout", value: default(a.layout, null)},
                {key: "label", value: default(a.label, null)},
                {key: "text", value: text},
                {key: "href", value: default(a.href, null)},
            ]
        } else {
            [
                {key: "role", value: default(a.role, null)},
                {key: "style", value: default(a.variant, null)},
                {key: "layout", value: default(a.layout, null)},
                {key: "label", value: default(a.label, null)},
                {key: "href", value: default(a.href, null)},
                {key: "control", value: default(a.control, null)},
                {key: "text", value: text},
            ]
        };
        let id = jsx_instance(f.prefix, a.id);
        {
            code: "",
            path: f.path,
            definitions: from_entries([[id, f.owner]]),
            node: merge(
                {id: id, kind: if t.kind == "Host" { "Slot" } else { t.kind }},
                from_entries(filter(fields, |e| e.value != null)),
            ),
            children: if leaf {
                []
            } else if has(f, "body") && jsx_container(t) {
                jsx_insert(f, t)
            } else {
                jsx_children(f, t.children)
            },
        }
    }
}

/// A container binds its layout attributes locally. Its children keep the original data and key
/// prefix. A denied branch never evaluates their bindings.
fn jsx_forward(f: JsxFrame, t: JsxTag, c: JsxDeclaration, args: JsxScope) -> JsxStep {
    let root = c.template[0];
    let guarded = has(root, "if");
    let owner = default(c.qualified, c.name);
    let show = if guarded { jsx_field(args, root["if"]) } else { true };
    if type_of(show) != "bool" {
        jsx_bad(f, "UI004")
    } else if !show {
        let denied = jsx_children(merge(f, {data: args, owner: owner}), default(root["else"], []));
        {code: "", path: f.path, children: denied}
    } else {
        let group = jsx_tag(if guarded { root.then[0] } else { root });
        let attrs = from_entries(
            map(entries(group.attrs), |e| {key: e.key, value: jsx_value(args, e.value)}),
        );
        let frame = {
            path: f.path,
            item: f.item,
            prefix: f.prefix,
            data: args,
            owner: owner,
            body: {call: t, data: f.data, owner: f.owner},
        };
        jsx_element(frame, group, attrs)
    }
}

/// After static checking, only structural wrappers have a nonempty element body. Bind text once in
/// the caller's scope. Braces and angle brackets in a value remain text.
fn jsx_call(f: JsxFrame, t: JsxTag, c: JsxDeclaration, attrs: JsxScope) -> JsxStep {
    if type_of(default(t.children[0], null)) == "map" {
        jsx_forward(f, t, c, attrs)
    } else {
        let body = if len(t.children) > 0 { jsx_value(f.data, t.children[0]) } else { "" };
        if type_of(body) != "string" {
            jsx_bad(f, "UI004")
        } else {
            let args = if len(t.children) > 0 { put(attrs, "children", body) } else { attrs };
            let sub = {
                path: f.path,
                item: f.item,
                prefix: f.prefix,
                data: args,
                owner: default(c.qualified, c.name),
            };
            {code: "", path: f.path, children: jsx_children(sub, c.template)}
        }
    }
}

/// A checked include can assign owners only to its own nodes. Verify each qualified declaration
/// against the loaded world, including declarations outside the enclosing layout's catalog.
fn jsx_owned(result: JsxResult) -> Bool {
    if result.code != "" || result.path == "" || default(result.root, null) == null
        || default(result.definitions, null) == null {
        false
    } else {
        let walk = page_walk(result.root);
        len(walk.frontier) == 0
            && sorted(keys(result.definitions)) == sorted(pluck(walk.nodes, "id"))
            && all(
                set(values(result.definitions)),
                |name| name != "" && default(decl("component:" + name).qualified, "") == name,
            )
    }
}

/// Expand a checked group within the same work bound as a direct call. Its resolved values stay
/// literal. Only instance IDs change to inherit the enclosing row's key.
fn jsx_repeated_include(f: JsxFrame) -> JsxStep {
    let node = f.item;
    let id = jsx_instance(f.prefix, node.id);
    {
        code: "",
        path: f.path,
        children: jsx_children(f, default(node.children, [])),
        node: put(node, "id", id),
        definitions: from_entries([[id, f.included[node.id]]]),
    }
}

/// A selected name must have exactly one supplier. Explicitly keyed includes retain their own IDs.
fn jsx_include(f: JsxFrame, a: Map<String, String>, target: JsxTarget) -> JsxStep {
    let checked = default(target.checked_includes, {});
    let name = a.name;
    if type_of(name) != "string" || has(checked, name) == has(target.includes, name) {
        jsx_bad(f, "UI401")
    } else if has(checked, name) && !jsx_owned(checked[name]) {
        jsx_bad(f, "UI001")
    } else if has(checked, name) && f.prefix != "" && !has(a, "key") {
        jsx_repeated_include(
            merge(f, {item: checked[name].root, included: checked[name].definitions}),
        )
    } else {
        let owned = has(checked, name);
        let node = if owned { checked[name].root } else { target.includes[name] };
        if (f.prefix != "" || has(a, "key"))
            && (default(a.key, "") != name || node.id != name || f.prefix != jsx_key("", name)) {
            jsx_bad(f, "UI012")
        } else {
            {
                code: "",
                path: f.path,
                children: [],
                node: node,
                definitions: if owned { checked[name].definitions } else { {} },
            }
        }
    }
}

/// Only the chosen conditional branch receives a value environment.
fn jsx_step(f: JsxFrame, defs: Map<String, JsxDeclaration>, target: JsxTarget) -> JsxStep {
    let t = jsx_tag(f.item);
    if t.kind == "If" {
        let active = jsx_field(f.data, t.attrs.test);
        if type_of(active) != "bool" {
            jsx_bad(f, "UI004")
        } else {
            let selected = if active { f.item.then } else { default(f.item["else"], []) };
            {code: "", path: f.path, children: jsx_children(f, selected)}
        }
    } else if t.kind == "Each" {
        jsx_repeat(f, t)
    } else {
        let a = from_entries(
            map(entries(t.attrs), |e| {key: e.key, value: jsx_value(f.data, e.value)}),
        );
        if any(entries(a), |e| e.value == null) {
            jsx_bad(f, "UI004")
        } else if t.kind == "Include" {
            jsx_include(f, a, target)
        } else if has(defs, t.kind) {
            jsx_call(f, t, defs[t.kind], a)
        } else {
            jsx_element(f, t, a)
        }
    }
}

/// Stop allocating work at the first failed step.
fn jsx_level(w: JsxWalk, defs: Map<String, JsxDeclaration>, target: JsxTarget) -> JsxWalk {
    if w.code != "" || len(w.next) == 0 {
        w
    } else if len(w.done) + len(w.next) > 1024 {
        {path: w.next[0].path, code: "UI005", done: [], next: []}
    } else {
        fold(
            w.next,
            {code: "", path: "", done: w.done, next: []},
            |z, f| if z.code != "" {
                z
            } else {
                let step = if has(f, "included") {
                    jsx_repeated_include(f)
                } else {
                    jsx_step(f, defs, target)
                };
                if step.code != "" || len(z.next) + len(step.children) > 1024 {
                    {
                        code: if step.code == "" { "UI005" } else { step.code },
                        path: f.path,
                        next: [],
                        done: [],
                    }
                } else {
                    {code: "", path: "", done: z.done + [step], next: z.next + step.children}
                }
            },
        )
    }
}

/// Assemble bottom up. Calls and control flow contribute their children in source order.
fn jsx_assemble(steps: List<JsxStep>, entry: String) -> List<entaxis-ui::PageNode> {
    let table = fold(
        reverse(steps),
        {},
        |by_path, step| {
            let kids = flatten(map(step.children, |child| by_path[child.path]));
            let nodes = if !has(step, "node") {
                kids
            } else if len(step.children) > 0
                || contains(["Column", "Row", "Grid"], step.node.kind)
                    && !has(step.node, "children") {
                [put(step.node, "children", kids)]
            } else {
                [step.node]
            };
            put(by_path, step.path, nodes)
        },
    );
    table[entry]
}

/// Select a single entry and all of its component calls, including both branches of a guard.
/// Independent entries may have different host capabilities. Use the same depth and width limits as
/// projection. A truncated traversal never returns a partial catalog.
fn jsx_catalog(components: List<JsxDeclaration>, entry: String) -> List<JsxDeclaration> {
    let walk = fold(
        range(32),
        {seen: [], calls: [entry], nodes: []},
        |w, i| if len(w.calls) == 0 && len(w.nodes) == 0 || len(w.nodes) > 512 {
            w
        } else {
            let called = filter(components, |c| contains(w.calls, c.name));
            let seen = w.seen + pluck(called, "name");
            let tags = map(w.nodes + flatten(pluck(called, "template")), |item| jsx_tag(item));
            {
                seen: seen,
                calls: filter(set(pluck(tags, "kind")), |name| !contains(seen, name)),
                nodes: filter(flatten(pluck(tags, "children")), |v| type_of(v) != "string"),
            }
        },
    );
    if len(walk.nodes) > 0 || any(components, |c| contains(walk.calls, c.name)) {
        []
    } else {
        filter(components, |c| contains(walk.seen, c.name))
    }
}

/// Run a checked component catalog on an explicit public snapshot.
fn jsx_project(components: List<JsxDeclaration>, entry: String, data: Any,
    target: JsxTarget) -> JsxResult {
    let names = map(components, |c| default(c.name, ""));
    if !contains(names, entry) || contains(names, "") || len(names) != len(set(names))
        || len(names) > 64
        || any(
            names,
            |k| contains(
                ["Column", "Row", "Text", "Link", "Grid", "Host", "Include", "If", "Each"],
                k,
            ),
        ) {
        {code: "UI002", path: entry}
    } else {
        let defs = from_entries(map(components, |c| {key: c.name, value: c}));
        let checks = map(
            components,
            |c| {name: c.name, code: jsx_check_component(c, defs, target)},
        );
        let problem = find(checks, |r| r.code != "");
        if problem != null {
            {code: problem.code, path: problem.name}
        } else if jsx_forwards(defs[entry]) || type_of(data) != "map"
            || sorted(keys(data)) != sorted(keys(defs[entry].args)) {
            {code: "UI004", path: entry}
        } else {
            jsx_bind(defs, entry, data, target)
        }
    }
}

/// All nodes are validated again after component and host expansion.
fn jsx_bind(defs: Map<String, JsxDeclaration>, entry: String, data: JsxScope,
    target: JsxTarget) -> JsxResult {
    let root = {
        item: defs[entry].template[0],
        data: data,
        path: entry,
        prefix: "",
        owner: default(defs[entry].qualified, entry),
    };
    let w = fold(
        range(32),
        {code: "", path: "", done: [], next: [root]},
        |a, i| jsx_level(a, defs, target),
    );
    if w.code != "" {
        {code: w.code, path: w.path}
    } else if len(w.next) != 0 {
        {code: "UI005", path: entry}
    } else {
        let roots = jsx_assemble(w.done, entry);
        if len(roots) == 1 && valid_page(roots[0], target.layouts, target.hosts) {
            let declared = filter(w.done, |s| has(s, "definitions"));
            {
                code: "",
                path: entry,
                root: roots[0],
                definitions: from_entries(flatten(map(declared, |s| entries(s.definitions)))),
            }
        } else {
            {code: "UI001", path: entry}
        }
    }
}

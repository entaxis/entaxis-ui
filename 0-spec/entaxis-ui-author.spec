/// Authoring profile for entaxis:pages/1. Entaxis has already parsed and checked the JSX. The input
/// to projection is a set of component declarations, never a component's drawing.
package entaxis-ui-author;
use entaxis-ui, entaxis-ui-jsx;

/// The application selects capabilities and supplies prebuilt subtrees by name.
struct JsxTarget {
    layouts: List<String>,
    hosts: List<String>,
    includes: Map<String, entaxis-ui::PageNode>,
    checked_includes: Map<String, JsxResult>?,
}

/// A failed projection has no publishable fragment.
struct JsxResult {
    code: String,
    path: String,
    root: entaxis-ui::PageNode?,
    definitions: Map<String, String>?,
}

/// Components have typed arguments. The template is a heterogeneous sequence of host tokens.
#[open(true)]
struct JsxDeclaration {
    name: String,
    qualified: String?,
    file: String?,
    args: Map<String, String>,
    template: List<Any>,
}

/// The three forms of a host JSX body are scalar, sequence, and attributes with children.
struct JsxTag {
    kind: String,
    attrs: Map<String, String>,
    children: List<Any>,
}

/// Resolve local declarations using the host's package index. No source scanning or registry.
fn jsx_components(package_name: String) -> List<JsxDeclaration> {
    let members = default(default(decl("package:" + package_name), {}).members, []);
    map(filter(members, |m| m.kind == "component"), |m| decl("component:" + m.qualified))
}

/// The host represents literal and expression pieces in a single string. A binding can only walk
/// fields of the supplied arguments. No property ever becomes executable code.
fn jsx_field(scope: Any, path: String) -> Any {
    if !matches_regex(path, "^[a-zA-Z_][a-zA-Z0-9_]*([.][a-zA-Z_][a-zA-Z0-9_]*)*$") {
        null
    } else {
        fold(
            split(path, "."),
            scope,
            |obj, key| if type_of(obj) == "map" && has(obj, key) { obj[key] } else { null },
        )
    }
}

/// Keep literal braces, punctuation and spaces. Invalid interpolations fail closed.
fn jsx_pieces(text: String) -> List<String> {
    map(regex_find_all(text, "[^{}]+|[{][{]|[}][}]|[{][^{}]+[}]"), |m| m[0])
}

/// One piece may supply a structured argument to a component. Mixed runs must be strings.
fn jsx_piece(scope: Any, part: String) -> Any {
    if part == "{{" {
        "{"
    } else if part == "}}" {
        "}"
    } else if startswith(part, "{") {
        let name = trim(slice(part, 1, len(part) - 1));
        if name == "true" || name == "false" { name == "true" } else { jsx_field(scope, name) }
    } else {
        part
    }
}

/// Plain text needs no binding work. Even a lone closing brace still goes through the parser.
fn jsx_literal(text: String) -> Bool {
    !contains(text, "{") && !contains(text, "}")
}

/// Resolve once. Braces that arrived in the value cannot become another binding.
fn jsx_value(scope: Any, text: String) -> Any {
    if jsx_literal(text) {
        text
    } else {
        let parts = jsx_pieces(text);
        let values = map(parts, |p| jsx_piece(scope, p));
        if join_with(parts, "") != text {
            null
        } else if len(values) == 1 {
            values[0]
        } else if all(values, |v| type_of(v) == "string") {
            join_with(values, "")
        } else {
            null
        }
    }
}

examples jsx_value {
    case({c: {title: "A & {data}"}}, "Hello, {c.title}!") => "Hello, A & {data}!";
    case({}, "{true}") => true;
    case({}, "{false}") => false;
    case({}, "{{ok}}") => "{ok}";
    case({item: {id: "a"}}, "{item}") => {id: "a"};
    case({}, "{unavailable}") => null;
    case({}, "{some_call()}") => null;
    case({}, "") => "";
    case({}, "A & B") => "A & B";
    case({}, "x}") => null;
    case({}, "{x") => null;
}

/// Keep control flow in the checked definition. Select it during projection.
fn jsx_tag(node: Any) -> JsxTag {
    let bad = {kind: "", attrs: {}, children: []};
    if type_of(node) != "map" {
        bad
    } else if has(node, "if") {
        if type_of(node["if"]) != "string" || type_of(node.then) != "list"
            || has(node, "else") && type_of(node["else"]) != "list"
            || any(keys(node), |k| !contains(["if", "then", "else"], k)) {
            bad
        } else {
            {
                kind: "If",
                attrs: {test: node["if"]},
                children: node.then + default(node["else"], []),
            }
        }
    } else if has(node, "each") {
        if type_of(node.each) != "string" || type_of(node.as) != "string"
            || type_of(node.children) != "list"
            || len(keys(node)) != 3 {
            bad
        } else {
            {kind: "Each", attrs: {items: node.each, alias: node.as}, children: node.children}
        }
    } else if len(keys(node)) != 1 || contains(["If", "Each"], keys(node)[0]) {
        bad
    } else {
        let name = keys(node)[0];
        let body = node[name];
        let attrs = if type_of(body) == "map" { body } else { {} };
        if has(attrs, "children") && type_of(attrs.children) != "list"
            || body != null && !contains(["map", "list", "string"], type_of(body)) {
            bad
        } else {
            {
                kind: name,
                attrs: from_entries(filter(entries(attrs), |e| e.key != "children")),
                children: if type_of(body) == "list" {
                    body
                } else if type_of(body) == "string" {
                    [body]
                } else {
                    default(attrs.children, [])
                },
            }
        }
    }
}

/// Each element type has a closed set of attributes in the page profile.
fn jsx_allowed(kind: String) -> List<String> {
    let core = ["id", "role", "variant", "layout", "label", "key", "control"];
    if kind == "Link" {
        core + ["href"]
    } else if kind == "Host" {
        core + ["name", "text", "href"]
    } else if kind == "Include" {
        ["name", "key"]
    } else {
        core
    }
}

/// Reject unsupported expression forms even when the branch is currently absent.
fn jsx_path_ok(p: String) -> Bool {
    matches_regex(p, "^[a-zA-Z_][a-zA-Z0-9_]*([.][a-zA-Z_][a-zA-Z0-9_]*)*$")
}

/// Every expression must be a field. Literal braces use the host's doubled encoding.
fn jsx_syntax(text: String) -> Bool {
    if jsx_literal(text) {
        true
    } else {
        let ps = jsx_pieces(text);
        join_with(ps, "") == text && all(
            ps,
            |s| !startswith(s, "{") || s == "{{" || jsx_path_ok(trim(slice(s, 1, len(s) - 1))),
        )
    }
}

/// A container may forward checked elements into one layout, optionally behind a guard. Only the
/// declaration supplies this insertion point. Data cannot introduce markup.
fn jsx_container(t: JsxTag) -> Bool {
    contains(["Column", "Row", "Grid"], t.kind)
        && len(filter(t.children, |child| child == "{children}")) == 1
}

/// A slot may be nested inside layouts, alongside ordinary siblings. Stop at calls, loops and
/// independent control flow. They own their respective bindings. Apply the same expansion limits as
/// the declaration check.
fn jsx_layout_body(group: JsxTag) -> Bool {
    if jsx_container(group) {
        true
    } else if contains(["Column", "Row", "Grid"], group.kind) {
        let w = fixpoint(
            {found: false, next: group.children, depth: 1},
            32,
            |a| if a.found || len(a.next) == 0 || len(a.next) > 512 || a.depth == 32 {
                a
            } else {
                let layouts = filter(
                    map(a.next, |child| jsx_tag(child)),
                    |t| contains(["Column", "Row", "Grid"], t.kind),
                );
                {
                    depth: a.depth + 1,
                    found: any(layouts, |t| jsx_container(t)),
                    next: flatten(pluck(layouts, "children")),
                }
            },
        );
        w.found
    } else {
        false
    }
}

/// A guarded wrapper forwards only on its allowed branch. Other HTML arguments bind text.
fn jsx_forwards(c: JsxDeclaration) -> Bool {
    if default(c.args.children, "") != "html" || len(default(c.template, [])) != 1 {
        false
    } else {
        let root = c.template[0];
        let t = jsx_tag(root);
        if t.kind == "If" {
            len(root.then) == 1 && jsx_layout_body(jsx_tag(root.then[0]))
        } else {
            jsx_layout_body(t)
        }
    }
}

/// Verify the template even on untaken branches. The host checks expression names and types.
fn jsx_problem(t: JsxTag, components: Map<String, JsxDeclaration>, target: JsxTarget) -> String {
    let k = t.kind;
    let a = t.attrs;
    let kids = t.children;
    let child = default(kids[0], null);
    let builtin = contains(["Column", "Row", "Grid", "Link", "Text", "Host", "Include"], k);
    if k == "" {
        "UI001"
    } else if k == "If" {
        if any(kids, |c| type_of(c) != "map") {
            "UI001"
        } else if jsx_path_ok(a.test) {
            ""
        } else {
            "UI004"
        }
    } else if k == "Each" {
        if len(kids) != 1 || !jsx_path_ok(a.items) || !has(jsx_tag(child).attrs, "key")
            || !matches_regex(jsx_tag(child).attrs.key, "^[{][a-zA-Z_][a-zA-Z_0-9.]*[}]$") {
            "UI012"
        } else {
            ""
        }
    } else if !builtin && !has(components, k) {
        "UI401"
    } else if any(entries(a), |e| type_of(e.value) != "string" || !jsx_syntax(e.value)) {
        "UI004"
    } else if !builtin {
        let args = components[k].args;
        let props = filter(keys(args), |name| name != "children");
        let body_ok = if jsx_forwards(components[k]) {
            len(kids) > 0 && all(kids, |v| type_of(v) == "map")
        } else if has(args, "children") {
            args.children == "html" && len(kids) == 1 && type_of(child) == "string"
                && jsx_syntax(child)
        } else {
            len(kids) == 0
        };
        if !body_ok || sorted(keys(a)) != sorted(props) { "UI001" } else { "" }
    } else {
        jsx_primitive(t, target)
    }
}

/// Validate capability names, labels and child cardinality before projecting this element.
fn jsx_primitive(t: JsxTag, target: JsxTarget) -> String {
    let a = t.attrs;
    let k = t.kind;
    let kids = t.children;
    let child = default(kids[0], null);
    let is_text = type_of(child) == "string";
    if any(keys(a), |key| !contains(jsx_allowed(k), key)) {
        "UI401"
    } else if has(a, "control") && !control_kind(a.control, k) {
        "UI401"
    } else if k != "Include" && trim(default(a.id, "")) == "" {
        "UI002"
    } else if has(a, "layout") && !contains(target.layouts, a.layout) {
        "UI401"
    } else if k == "Host" && !contains(target.hosts, a.name) {
        "UI401"
    } else if contains(["Host", "Include"], k) && (!has(a, "name") || len(kids) != 0) {
        "UI001"
    } else if k == "Link" && has(a, "href") && !contains(a.href, "{")
        && !matches_regex(a.href, "^([a-zA-Z0-9_-]+[.]html|#[a-zA-Z0-9_-]+)$") {
        "UI001"
    } else if k == "Text" || k == "Link" {
        if len(kids) != 1 || !is_text || !jsx_syntax(child) || k == "Link" && !has(a, "href") {
            "UI001"
        } else {
            ""
        }
    } else if any(kids, |c| type_of(c) != "map") {
        "UI001"
    } else {
        ""
    }
}

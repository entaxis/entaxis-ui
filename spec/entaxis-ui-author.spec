/// Authoring profile for entaxis:pages/1. Entaxis has already parsed and checked the JSX. The input
/// to projection is a set of component declarations, never a component's drawing.
package entaxis-ui-author;
use entaxis-ui, entaxis-ui-jsx;

/// The application selects capabilities and supplies prebuilt subtrees by name.
struct JsxTarget {
    layouts: List<String>,
    hosts: List<String>,
    includes: Map<String, entaxis-ui::PageNode>,
}

/// A failed projection has no publishable fragment.
struct JsxResult {
    code: String,
    path: String,
    root: entaxis-ui::PageNode?,
}

/// Components have typed arguments. The template is a heterogeneous sequence of host tokens.
struct JsxDeclaration {
    name: String,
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
        jsx_field(scope, trim(slice(part, 1, len(part) - 1)))
    } else {
        part
    }
}

/// Resolve once. Braces that arrived in the value cannot become another binding.
fn jsx_value(scope: Any, text: String) -> Any {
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

examples jsx_value {
    case({c: {title: "A & {data}"}}, "Hello, {c.title}!") => "Hello, A & {data}!";
    case({}, "{{ok}}") => "{ok}";
    case({item: {id: "a"}}, "{item}") => {id: "a"};
    case({}, "{unavailable}") => null;
    case({}, "{some_call()}") => null;
    case({}, "") => "";
}

/// Keep control flow in the checked definition. Select it during projection.
fn jsx_tag(node: Any) -> JsxTag {
    if type_of(node) != "map" || len(keys(node)) == 0 {
        {kind: "invalid", attrs: {}, children: []}
    } else if has(node, "if") {
        {kind: "If", attrs: {test: node["if"]}, children: node.then + default(node["else"], [])}
    } else if has(node, "each") {
        {kind: "Each", attrs: {items: node.each, alias: node.as}, children: node.children}
    } else {
        let name = keys(node)[0];
        let body = node[name];
        let attrs = if type_of(body) == "map" { body } else { {} };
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

/// Each element type has a closed set of attributes in the page profile.
fn jsx_allowed(kind: String) -> List<String> {
    let core = ["id", "role", "variant", "layout", "label", "key"];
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
    let ps = jsx_pieces(text);
    join_with(ps, "") == text && all(
        ps,
        |s| !startswith(s, "{") || s == "{{" || jsx_path_ok(trim(slice(s, 1, len(s) - 1))),
    )
}

/// Verify the template even on untaken branches. The host checks expression names and types.
fn jsx_problem(t: JsxTag, components: Map<String, JsxDeclaration>, target: JsxTarget) -> String {
    let k = t.kind;
    let a = t.attrs;
    let kids = t.children;
    let child = default(kids[0], null);
    let builtin = contains(["Column", "Row", "Grid", "Link", "Text", "Host", "Include"], k);
    if k == "If" {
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
        // The host gives content to the special children argument. The portable text
        // profile admits one run (literal, binding or both), never a rendered fragment.
        let args = components[k].args;
        let props = filter(keys(args), |name| name != "children");
        let body_ok = if has(args, "children") {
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

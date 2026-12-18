//! The page's HTML (records/console-design.md §4.1, D33): the staged tree of
//! [`crate::compile`] written by the one mapping of elements to HTML, here,
//! in Rust. Everything production is HTML the browser shows without script,
//! instance paths included; each live node is a `<template>` in its place
//! with the production-resolved markup of its body; and the live program
//! gets one binding per place the runtime fills.
//!
//! Markers in the HTML, each naming a binding by its index in the live
//! program's `bindings`:
//!
//! - `data-ui="<n>"` on a `<template>`: a live node, `{"if": expr}` (its
//!   content while the test is true), `{"each": expr, "as": var, "key":
//!   expr, "path": parts, "at": var, "pos"?: var}` (its content once per
//!   item, `at` bound to the item's instance path, which `path` gives, and
//!   `pos` to its index from 0, the key of a list keyed by position) or `{"query":
//!   use, "args": {field: expr}, "as": var, "path"?: parts, "messages"?:
//!   messages}` (its content once, in the Query scope; `path` the call's own
//!   path, of a use whose plan takes a whole path, records/console-design.md
//!   D160).
//! - `data-ui="<n>"` on another element: `{"a"?: {attribute: parts}, "b"?:
//!   {attribute: expr}, "scope"?: var, "submit"?: action, "press"?:
//!   action, "ext"?: true, "local"?: var, "present"?: var, "add"?: var,
//!   "remove"?: {"of": var, "key": expr}, "messages"?: messages, "label"?:
//!   parts, "bars"?: true, "marks"?: {"current"?: expr, "enabled"?: expr,
//!   "taken"?: expr, "maybe"?: expr, "failing"?: expr}, "graph"?:
//!   {"value": expr, "messages": messages,
//!   "line": n}, "editor"?: {"markers"?: expr, "lines"?: expr, "file"?:
//!   expr, "tab"?: bool, "view"?: true}, "initial"?: expr}`, its live
//!   attributes, Boolean attributes, form scope and event bindings, `ext`
//!   when its live `href` is an external address
//!   (records/console-design.md D56), the local state of an entry control
//!   and the controls that change it (D77, D78), the IR's messages of
//!   the cases a control, a form or a Query meets with the label they fill
//!   (D83): `{code: [text | {"ph": name}]}`; `"tone"?: {"of": parts,
//!   "cases": {value: tone}, "default": tone}`, its attribute `data-tone`,
//!   the tone the mapping gives the value of `of`, the default for any other
//!   (D101); `bars` on a bar list whose bars the runtime measures once
//!   it fills them (D107); the live marks of a Graph's SVG (D121, D123),
//!   which the runtime sets on its nodes and edges by id; a graph known
//!   at run time alone with its messages and its labels' line height
//!   (D125), which the runtime places with ui-layout's wasm module and
//!   draws; a code editor's or a code view's markers, lines, file and Tab
//!   key (D129 to D135); and a field's first text from the data
//!   (`initial`, D136).
//! - the comment `ui:<n>`: `{"t": parts}`, a live text after it.
//!
//! A staged node `{"raw": text}` is markup written as it is: the SVG of an
//! image, which the writer held to its rules (records/console-design.md
//! D161).
//!
//! Parts are a text or a list of texts, `{"x": expr}` and `{"sx": parts}`,
//! a segment of an instance path (entaxis-ui.md §5): the parts' text with
//! every byte outside `[A-Za-z0-9-]` written `_XX`, or `_` when empty.
//!
//! An element's `src`, its source for the page's source map
//! (records/console-design.md D180), stays out of the HTML: the writer
//! keeps it, in the order of the page, with the element's instance path as
//! a pattern, each segment known only at run time written `*` (a key of a
//! live repetition, a live anchor), and the element's submission and press.

use serde_json::{Map, Value as Json, json};

/// The HTML of a page's body, the bindings of its live program and the
/// sources of its elements.
pub(crate) struct Written {
    pub(crate) html: String,
    pub(crate) bindings: Vec<Json>,
    /// Per element with a source, in the order of the page: `{"id":
    /// pattern, "src": source, "submit"?: action, "press"?: action}`.
    pub(crate) sources: Vec<Json>,
}

/// The instance path of the current place and the paths of the enclosing
/// elements with an ID, the nearest last; each a list of parts. And the
/// segments of the current instance path, `*` for one known only at run
/// time.
#[derive(Clone, Default)]
struct Ctx {
    path: Vec<Json>,
    paths: Vec<Vec<Json>>,
    pattern: Vec<String>,
}

/// The HTML of the staged nodes `root`, their bindings and the sources of
/// their elements.
pub(crate) fn write(root: &[Json]) -> Written {
    let mut w = Writer {
        out: String::new(),
        bindings: Vec::new(),
        sources: Vec::new(),
    };
    w.nodes(root, &Ctx::default());
    Written {
        html: w.out,
        bindings: w.bindings,
        sources: w.sources,
    }
}

struct Writer {
    out: String,
    bindings: Vec<Json>,
    sources: Vec<Json>,
}

impl Writer {
    fn bind(&mut self, binding: Json) -> usize {
        self.bindings.push(binding);
        self.bindings.len() - 1
    }

    fn nodes(&mut self, nodes: &[Json], ctx: &Ctx) {
        for node in nodes {
            self.node(node, ctx);
        }
    }

    fn kids(&mut self, node: &Map<String, Json>, ctx: &Ctx) {
        if let Some(Json::Array(kids)) = node.get("c") {
            self.nodes(kids, ctx);
        }
    }

    fn template(&mut self, binding: Json, node: &Map<String, Json>, ctx: &Ctx) {
        let n = self.bind(binding);
        self.out.push_str(&format!("<template data-ui=\"{n}\">"));
        self.kids(node, ctx);
        self.out.push_str("</template>");
    }

    fn node(&mut self, node: &Json, ctx: &Ctx) {
        let node = node.as_object().expect("a staged node is an object");
        if node.contains_key("el") {
            self.element(node, ctx);
        } else if let Some(parts) = node.get("t") {
            match static_text(parts) {
                Some(text) => self.out.push_str(&escape(&text)),
                None => {
                    let n = self.bind(json!({ "t": parts }));
                    self.out.push_str(&format!("<!--ui:{n}-->"));
                }
            }
        } else if let Some(test) = node.get("if") {
            self.template(json!({ "if": test }), node, ctx);
        } else if let Some(list) = node.get("each") {
            // An item's paths start at the item's own path, which the runtime
            // binds to `at` once per item.
            let key = &node["key"];
            let path = join(&ctx.path, json!({ "sx": [{ "x": key }] }));
            let at = format!("i{}", self.bindings.len());
            let mut pattern = ctx.pattern.clone();
            pattern.push(LIVE.into());
            let item = Ctx {
                path: vec![json!({ "x": { "p": [at] } })],
                paths: ctx.paths.clone(),
                pattern,
            };
            let mut binding = json!({
                "each": list, "as": node["as"], "key": key, "path": normalize(path), "at": at,
            });
            if let Some(pos) = node.get("pos") {
                binding["pos"] = pos.clone();
            }
            self.template(binding, node, &item);
        } else if let Some(seg) = node.get("seg") {
            let mut pattern = ctx.pattern.clone();
            pattern.push(segment_pattern(seg));
            let inner = Ctx {
                path: join(&ctx.path, segment_part(seg)),
                paths: ctx.paths.clone(),
                pattern,
            };
            self.kids(node, &inner);
        } else if let Some(raw) = node.get("raw") {
            // Markup the writer held to its rules, as it is: an image's SVG
            // (records/console-design.md D161).
            self.out
                .push_str(raw.as_str().expect("raw markup is a text"));
        } else if let Some(source) = node.get("query") {
            let mut binding = json!({ "query": source, "args": node["args"], "as": node["as"] });
            if let Some(path) = node.get("path") {
                binding["path"] = path.clone();
            }
            if let Some(messages) = node.get("messages") {
                binding["messages"] = messages.clone();
            }
            self.template(binding, node, ctx);
        } else {
            unreachable!("a staged node of no known form: {node:?}");
        }
    }

    fn element(&mut self, node: &Map<String, Json>, ctx: &Ctx) {
        let tag = node["el"].as_str().expect("a tag");
        let mut ctx = ctx.clone();
        let mut attributes: Vec<(String, Json)> = Vec::new();
        if let Some(id) = node.get("id") {
            let path = join(&ctx.path, segment_part(id));
            ctx.paths.push(path.clone());
            attributes.push(("id".into(), normalize(path.clone())));
            ctx.path = path;
            ctx.pattern.push(segment_pattern(id));
        }
        // The element's source, for the page's source map (D180): kept by
        // the writer, never written into the HTML.
        if let Some(src) = node.get("src") {
            let mut source = json!({ "id": ctx.pattern.join("."), "src": src });
            for key in ["submit", "press"] {
                if let Some(action) = node.get(key) {
                    source[key] = action.clone();
                }
            }
            self.sources.push(source);
        }
        if let Some(Json::Object(a)) = node.get("a") {
            for (name, parts) in a {
                attributes.push((name.clone(), resolve(parts, &ctx.paths)));
            }
        }
        self.out.push('<');
        self.out.push_str(tag);
        let mut live = Map::new();
        let mut live_attributes = Map::new();
        for (name, parts) in attributes {
            match static_text(&parts) {
                Some(text) => self.out.push_str(&format!(" {name}=\"{}\"", escape(&text))),
                None => {
                    live_attributes.insert(name, parts);
                }
            }
        }
        let mut live_booleans = Map::new();
        if let Some(Json::Object(b)) = node.get("b") {
            for (name, value) in b {
                match value {
                    Json::Bool(true) => self.out.push_str(&format!(" {name}")),
                    Json::Bool(false) => {}
                    expr => {
                        live_booleans.insert(name.clone(), expr.clone());
                    }
                }
            }
        }
        if !live_attributes.is_empty() {
            live.insert("a".into(), Json::Object(live_attributes));
        }
        if !live_booleans.is_empty() {
            live.insert("b".into(), Json::Object(live_booleans));
        }
        for key in [
            "scope", "submit", "press", "ext", "local", "present", "add", "remove", "messages",
            "label", "tone", "bars", "marks", "graph", "editor", "initial",
        ] {
            if let Some(v) = node.get(key) {
                live.insert(key.into(), v.clone());
            }
        }
        if !live.is_empty() {
            let n = self.bind(Json::Object(live));
            self.out.push_str(&format!(" data-ui=\"{n}\""));
        }
        self.out.push('>');
        // A void element has no end tag: an input, and the logo of a brand (D118).
        if matches!(tag, "input" | "img") {
            return;
        }
        self.kids(node, &ctx);
        self.out.push_str(&format!("</{tag}>"));
    }
}

/// The text of parts that hold no live part.
fn static_text(parts: &Json) -> Option<String> {
    match parts {
        Json::String(s) => Some(s.clone()),
        Json::Array(items) => items.iter().map(|p| p.as_str()).collect(),
        _ => None,
    }
}

/// The segment of an instance path a pattern of the source map names for a
/// segment known only at run time (D180).
pub(crate) const LIVE: &str = "*";

/// A segment of an instance path's pattern from the parts of a local ID or
/// a key: its text as [`segment`] writes it, or [`LIVE`] for one known only
/// at run time. No segment holds `.` or `*`, which [`segment`] writes
/// `_2E` and `_2A`.
fn segment_pattern(parts: &Json) -> String {
    match static_text(parts) {
        Some(text) => segment(&text),
        None => LIVE.into(),
    }
}

/// A segment of an instance path from the parts of a local ID or a key.
fn segment_part(parts: &Json) -> Json {
    match static_text(parts) {
        Some(text) => json!(segment(&text)),
        None => json!({ "sx": parts }),
    }
}

/// A segment of an instance path: letters, digits and `-` kept, every other
/// byte written `_XX`; `_` for an empty text.
fn segment(text: &str) -> String {
    let mut out = String::new();
    for b in text.bytes() {
        if b.is_ascii_alphanumeric() || b == b'-' {
            out.push(char::from(b));
        } else {
            out.push_str(&format!("_{b:02X}"));
        }
    }
    if out.is_empty() { "_".into() } else { out }
}

/// The path `path` with the segment `seg` below it.
fn join(path: &[Json], seg: Json) -> Vec<Json> {
    let mut out = path.to_vec();
    if !out.is_empty() {
        out.push(json!("."));
    }
    out.push(seg);
    out
}

/// Attribute parts with each instance path (`{"path": k, "s": suffix}`, the
/// k-th enclosing element with an ID, 0 the nearest) written out.
fn resolve(parts: &Json, paths: &[Vec<Json>]) -> Json {
    let Json::Array(items) = parts else {
        return parts.clone();
    };
    let mut out = Vec::new();
    for part in items {
        match part.get("path").and_then(Json::as_u64) {
            Some(k) => {
                let k = usize::try_from(k).unwrap_or(usize::MAX);
                if k < paths.len() {
                    out.extend(paths[paths.len() - 1 - k].iter().cloned());
                }
                if let Some(suffix) = part.get("s") {
                    out.push(suffix.clone());
                }
            }
            None => out.push(part.clone()),
        }
    }
    normalize(out)
}

/// Parts with adjacent texts joined; one text alone is that text.
fn normalize(parts: Vec<Json>) -> Json {
    let mut out: Vec<Json> = Vec::new();
    for p in parts {
        match (out.last_mut(), &p) {
            (Some(Json::String(prev)), Json::String(next)) => prev.push_str(next),
            _ => out.push(p),
        }
    }
    match out.as_slice() {
        [] => json!(""),
        [Json::String(s)] => json!(s),
        _ => Json::Array(out),
    }
}

/// Text as HTML writes it in content and in a quoted attribute value.
pub(crate) fn escape(text: &str) -> String {
    let mut out = String::with_capacity(text.len());
    for c in text.chars() {
        match c {
            '&' => out.push_str("&amp;"),
            '<' => out.push_str("&lt;"),
            '>' => out.push_str("&gt;"),
            '"' => out.push_str("&quot;"),
            '\'' => out.push_str("&#39;"),
            c => out.push(c),
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_segment_escapes_every_byte_but_letters_digits_and_dashes() {
        assert_eq!(segment("read-error"), "read-error");
        assert_eq!(segment("task::milk"), "task_3A_3Amilk");
        assert_eq!(segment("a.b c_d"), "a_2Eb_20c_5Fd");
        assert_eq!(segment("é"), "_C3_A9");
        assert_eq!(segment(""), "_");
    }

    #[test]
    fn a_production_page_is_html_with_its_paths_and_no_binding() {
        let root = vec![json!({
            "el": "div", "id": "console", "a": { "class": "Column" },
            "c": [
                { "seg": "Ticket", "c": [
                    { "el": "p", "id": "name", "c": [{ "t": "a < b" }] },
                    { "el": "label", "a": { "for": [{ "path": 0, "s": "-input" }] }, "c": [{ "t": "x" }] },
                    { "el": "input", "a": { "id": [{ "path": 0, "s": "-input" }], "type": "text" }, "b": { "required": true, "checked": false } },
                ] },
            ],
        })];
        let w = write(&root);
        assert_eq!(
            w.html,
            "<div id=\"console\" class=\"Column\"><p id=\"console.Ticket.name\">a &lt; b</p>\
             <label for=\"console-input\">x</label>\
             <input id=\"console-input\" type=\"text\" required></div>"
        );
        assert!(w.bindings.is_empty());
    }

    #[test]
    fn live_nodes_are_templates_and_live_places_are_marked() {
        let key = json!({ "p": ["v1", "id"] });
        let root = vec![json!({
            "el": "ul", "id": "list",
            "c": [
                { "each": { "p": ["v0"] }, "as": "v1", "key": key, "c": [
                    { "el": "li", "c": [
                        { "el": "p", "id": "item", "a": { "class": "kit" }, "c": [{ "t": ["x = ", { "x": key }] }] },
                    ] },
                ] },
                { "if": { "v": true }, "c": [{ "el": "li", "c": [{ "t": "none" }] }] },
            ],
        })];
        let w = write(&root);
        assert_eq!(
            w.html,
            "<ul id=\"list\"><template data-ui=\"0\"><li><p class=\"kit\" data-ui=\"1\"><!--ui:2--></p></li></template>\
             <template data-ui=\"3\"><li>none</li></template></ul>"
        );
        assert_eq!(
            w.bindings[0],
            json!({
                "each": { "p": ["v0"] }, "as": "v1", "key": key,
                "path": ["list.", { "sx": [{ "x": key }] }], "at": "i0",
            })
        );
        assert_eq!(
            w.bindings[1],
            json!({ "a": { "id": [{ "x": { "p": ["i0"] } }, ".item"] } })
        );
        assert_eq!(w.bindings[2], json!({ "t": ["x = ", { "x": key }] }));
        assert_eq!(w.bindings[3], json!({ "if": { "v": true } }));
    }

    #[test]
    fn a_live_external_address_is_marked_for_the_runtime() {
        let href = json!([{ "x": { "p": ["v1", "url"] } }]);
        let root = vec![json!({
            "el": "a", "a": { "href": href, "rel": "noopener" }, "ext": true, "c": [{ "t": "Site" }],
        })];
        let w = write(&root);
        assert_eq!(w.html, "<a rel=\"noopener\" data-ui=\"0\">Site</a>");
        assert_eq!(w.bindings, [json!({ "a": { "href": href }, "ext": true })]);
    }

    #[test]
    fn a_production_href_is_written_as_it_is() {
        let root = vec![json!({
            "el": "a", "a": { "href": "guide.html#start" }, "c": [{ "t": "Guide" }],
        })];
        let w = write(&root);
        assert_eq!(w.html, "<a href=\"guide.html#start\">Guide</a>");
        assert!(w.bindings.is_empty());
    }
}

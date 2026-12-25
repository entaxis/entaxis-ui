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
//!   D160), or `{"program": run, "as": var, "messages"?: messages}` (its
//!   content once, in the scope of the page's run `run`, an index of the
//!   live program's `runs`, records/run-host-design.md §4.1).
//! - `data-ui="<n>"` on another element: `{"a"?: {attribute: parts}, "b"?:
//!   {attribute: expr}, "scope"?: var, "submit"?: action, "press"?:
//!   action, "ext"?: true, "local"?: var, "present"?: var, "add"?: var,
//!   "remove"?: {"of": var, "key": expr}, "messages"?: messages, "label"?:
//!   parts, "bars"?: true, "ring"?: true, "line"?: {"points": expr,
//!   "past": parts}, "time"?: {"since": expr, "until"?: expr, "asOf"?:
//!   expr} or {"at": expr}, "figure"?: {"number": expr, "unit"?: parts,
//!   "digits"?: n} or {"duration": expr}, each with "unknown": parts,
//!   "total"?: {"duration"?: true, "unit"?: parts, "digits"?: n,
//!   "unknown": parts, "missing": parts, "largest"?: parts}, "table"?:
//!   true (records/console-design.md D222), "marks"?: {"current"?: expr,
//!   "enabled"?: expr, "taken"?: expr, "maybe"?: expr, "failing"?: expr},
//!   "graph"?:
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
//!   it fills them (D107), and `ring` on a ring whose arcs and sum it draws
//!   then (D181), `line` on a line it draws of the points and names by the
//!   message (D219), `time` on a Time it says and counts on (D221), and
//!   `filtered` on rows it shows by their filters (D187);
//!   the live marks of a Graph's SVG (D121, D123),
//!   which the runtime sets on its nodes and edges by id; a graph known
//!   at run time alone with its messages and its labels' line height
//!   (D125), which the runtime places with ui-layout's wasm module and
//!   draws; a code editor's or a code view's markers, lines, file and Tab
//!   key (D129 to D135); and a field's first text from the data
//!   (`initial`, D136); and `stage` on a Stage, `{"entries"?: {key: ID}}`,
//!   the elements of the page its drawing may take a reader to (D236);
//!   and `names`, parts, on a `span` whose text is theirs, each name in it
//!   as code (D237).
//! - the comment `ui:<n>`: `{"t": parts}`, a live text after it.
//!
//! An element with `fragments`, texts, starts with an empty `span` for each,
//! which has it as its ID, unless the text is the element's own ID
//! (records/console-design.md D218).
//!
//! A staged node `{"raw": text}` is markup written as it is: the SVG of an
//! image, which the writer held to its rules (records/console-design.md
//! D161).
//!
//! Parts are a text or a list of texts, `{"x": expr}` and `{"sx": parts}`,
//! a segment of an instance path (entaxis-ui.md §5): the parts' text with
//! every byte outside `[A-Za-z0-9-]` written `_XX`, or `_` when empty.

use std::collections::BTreeMap;

use serde_json::{Map, Value as Json, json};

/// The HTML of a page's body, the bindings of its live program and the first
/// ID that two elements of the page show at the same time, which no page
/// may hold (`.model/ir.spec`, rule validPage).
pub(crate) struct Written {
    pub(crate) html: String,
    pub(crate) bindings: Vec<Json>,
    pub(crate) repeated: Option<String>,
    /// The IDs of the elements the page shows from the start, none of them
    /// in a live node, in the order of the page.
    pub(crate) ids: Vec<String>,
}

/// The instance path of the current place and the paths of the enclosing
/// elements with an ID, the nearest last; each a list of parts. `tests` are
/// the bindings of the choices around the place, the outermost first.
#[derive(Clone, Default)]
struct Ctx {
    path: Vec<Json>,
    paths: Vec<Vec<Json>>,
    tests: Vec<usize>,
}

/// The HTML of the staged nodes `root` and their bindings.
pub(crate) fn write(root: &[Json]) -> Written {
    let mut w = Writer {
        out: String::new(),
        bindings: Vec::new(),
        ids: BTreeMap::new(),
        repeated: None,
        order: Vec::new(),
        templates: 0,
    };
    w.nodes(root, &Ctx::default());
    Written {
        html: w.out,
        bindings: w.bindings,
        repeated: w.repeated,
        ids: w.order,
    }
}

struct Writer {
    out: String,
    bindings: Vec<Json>,
    /// The choices around each element of an ID, by the ID's parts as JSON.
    ids: BTreeMap<String, Vec<Vec<usize>>>,
    repeated: Option<String>,
    /// The IDs outside each live node, in order, and how many live nodes are
    /// around the place.
    order: Vec<String>,
    templates: usize,
}

impl Writer {
    fn bind(&mut self, binding: Json) -> usize {
        self.bindings.push(binding);
        self.bindings.len() - 1
    }

    /// Notes the ID `parts` of an element below the choices `tests`. Two
    /// elements show one ID at the same time when the choices around one of
    /// them are the first choices around the other. Below different choices,
    /// such as the two branches of one, they are taken to exclude each other.
    fn id(&mut self, parts: &Json, tests: &[usize]) {
        let places = self.ids.entry(parts.to_string()).or_default();
        let both = places
            .iter()
            .any(|p| p.starts_with(tests) || tests.starts_with(p));
        places.push(tests.to_vec());
        if both && self.repeated.is_none() {
            self.repeated = Some(shown(parts));
        }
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
        self.templates += 1;
        self.kids(node, ctx);
        self.templates -= 1;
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
            let mut inner = ctx.clone();
            inner.tests.push(self.bindings.len());
            self.template(json!({ "if": test }), node, &inner);
        } else if let Some(list) = node.get("each") {
            // An item's paths start at the item's own path, which the runtime
            // binds to `at` once per item.
            let key = &node["key"];
            let path = join(&ctx.path, json!({ "sx": [{ "x": key }] }));
            let at = format!("i{}", self.bindings.len());
            let item = Ctx {
                path: vec![json!({ "x": { "p": [at] } })],
                paths: ctx.paths.clone(),
                tests: ctx.tests.clone(),
            };
            let mut binding = json!({
                "each": list, "as": node["as"], "key": key, "path": normalize(path), "at": at,
            });
            if let Some(pos) = node.get("pos") {
                binding["pos"] = pos.clone();
            }
            self.template(binding, node, &item);
        } else if let Some(seg) = node.get("seg") {
            let inner = Ctx {
                path: join(&ctx.path, segment_part(seg)),
                paths: ctx.paths.clone(),
                tests: ctx.tests.clone(),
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
        } else if let Some(run) = node.get("program") {
            // The scope of the page's run of a program
            // (records/run-host-design.md §4.1).
            let mut binding = json!({ "program": run, "as": node["as"] });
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
        }
        if let Some(Json::Object(a)) = node.get("a") {
            for (name, parts) in a {
                attributes.push((name.clone(), resolve(parts, &ctx.paths)));
            }
        }
        let own = attributes
            .iter()
            .find(|(name, _)| name == "id")
            .map(|(_, id)| id.clone());
        for (_, parts) in attributes.iter().filter(|(name, _)| name == "id") {
            self.id(parts, &ctx.tests);
            if self.templates == 0
                && let Some(id) = static_text(parts)
            {
                self.order.push(id);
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
            "scope", "submit", "changes", "press", "ext", "local", "present", "add", "remove",
            "messages", "label", "tone", "bars", "ring", "line", "time", "figure", "total",
            "table", "filtered", "marks", "graph", "editor", "initial", "stage", "names", "copy",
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
        for id in node
            .get("fragments")
            .and_then(Json::as_array)
            .into_iter()
            .flatten()
        {
            if own.as_ref() != Some(id) {
                self.id(id, &ctx.tests);
                let id = escape(id.as_str().expect("a fragment is a text"));
                self.out
                    .push_str(&format!("<span id=\"{id}\" class=\"ui-fragment\"></span>"));
            }
        }
        self.kids(node, &ctx);
        self.out.push_str(&format!("</{tag}>"));
    }
}

/// Parts as a refusal names them: their texts, `{…}` for each live part.
fn shown(parts: &Json) -> String {
    match parts {
        Json::String(s) => s.clone(),
        Json::Array(items) => items.iter().map(shown).collect(),
        _ => "{…}".into(),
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

/// A segment of an instance path from the parts of a local ID or a key.
pub(crate) fn segment_part(parts: &Json) -> Json {
    match static_text(parts) {
        Some(text) => json!(segment(&text)),
        None => json!({ "sx": parts }),
    }
}

/// A segment of an instance path: letters, digits and `-` kept, every other
/// byte written `_XX`; `_` for an empty text.
pub(crate) fn segment(text: &str) -> String {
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
    fn one_id_shown_twice_at_a_time_is_found() {
        let p = |id: &str| json!({ "el": "p", "id": id });
        let when = |test: &str, c: Json| json!({ "if": { "p": [test] }, "c": [c] });
        let each = |id: &str| {
            json!({ "each": { "p": ["v0"] }, "as": "v1", "key": { "p": ["v1"] },
                    "c": [p(id), p("b")] })
        };
        let input = json!({ "el": "input", "a": { "id": [{ "path": 0, "s": "-input" }] } });
        let repeated = |c: Json| write(&[json!({ "el": "div", "id": "x", "c": c })]).repeated;

        for (what, c, id) in [
            ("beside each other", json!([p("a"), p("a")]), "x.a"),
            (
                "in a choice and beside it",
                json!([when("t", p("a")), p("a")]),
                "x.a",
            ),
            (
                "in one item of a repetition",
                json!([each("a"), each("b")]),
                "{…}.b",
            ),
            (
                "of a part of an element",
                json!([input.clone(), input.clone()]),
                "x-input",
            ),
        ] {
            assert_eq!(repeated(c).as_deref(), Some(id), "{what}");
        }
        for (what, c) in [
            ("two elements", json!([p("a"), p("b")])),
            (
                "the branches of a choice",
                json!([when("t", p("a")), when("f", p("a"))]),
            ),
            ("two repetitions", json!([each("a"), each("a")])),
            (
                "a segment and an element",
                json!([p("a"), { "seg": "a", "c": [p("a")] }]),
            ),
        ] {
            assert_eq!(repeated(c), None, "{what}");
        }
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

//! The source map of a page (records/console-design.md D180 to D184): a
//! file beside each page, `<stem>.sourcemap.json` for `<stem>.html`, of the
//! schema `ui-web/sourcemap/1` (`runtime/sourcemap.schema.json`). It maps
//! what the page holds back to the model it was written from:
//!
//! - `page`: the page's file, its `ui::Page` and its entry component.
//! - `components`: each component the page reaches, entry first by name
//!   order of the instances, with its symbol and its uses: the page for its
//!   entry, each call the page made for the others, with the component the
//!   call stands in.
//! - `nodes`: each element of the model the page writes, once, by node id:
//!   the component whose body holds it, its control or kind, its span and
//!   the bindings it evaluates, each with its expression and span.
//! - `elements`: each element the page writes from an IR element, in the
//!   order of the page: its stable ID (`id`, D181), the pattern of the
//!   instance path its HTML `id` holds, a segment known only at run time
//!   `*`; its node, and the calls it is written through, the innermost
//!   first, which tie an element of a kit component to the place of the
//!   page's own source that calls it.
//! - `actions`: each submission and press on the page, in the order of the
//!   page (D183): the control's pattern, the event binding, the event, the
//!   action and its name, the use, its method and path, the route and target
//!   of the request's route table the path is, and the arguments known when
//!   the page is built.
//!
//! Every node is a node id of the model's spans (`instance:<name>`, spec
//! docs/contracts.md §1), the key of the reader's provenance of a unit it
//! read (spec docs/plugins.md §6.5, `read.json`), and every span the
//! model's span of that node: `{file, start, end}`, half-open bytes of the
//! unit. A span is written only when its file is a relative path, `/`
//! separated, without an empty, `.` or `..` component, as spec names a file
//! of the project; a file of an installed package, which spec names by its
//! path in the install location, is left out (D184), and so is the node of
//! an instance the writer added when it lowered a document, which is no node
//! of the model. No JSX place is in the map: a writer's request carries the
//! units' model, not the reader's provenance (D184, spec gap S-17); the
//! runtime's `sourceOf` joins the two.

use std::collections::{BTreeMap, BTreeSet};

use serde_json::{Map, Value as Json, json};
use spec_model::Value;
use spec_protocol::routes::RouteTable;

use crate::model::Ir;

/// The schema of a page's source map, its version key `schema`.
pub const SCHEMA: &str = "ui-web/sourcemap/1";

/// The end of a source map's file name, after the page's stem.
pub const SUFFIX: &str = ".sourcemap.json";

/// The file of the source map of the page `file`, beside it:
/// `guide/start.html` gives `guide/start.sourcemap.json`.
pub fn file_of(page: &str) -> String {
    format!("{}{SUFFIX}", page.strip_suffix(".html").unwrap_or(page))
}

/// What the writer knows of a page once it is written, for its source map.
pub(crate) struct Page<'a> {
    /// The page's file.
    pub(crate) file: &'a str,
    /// The `ui::Page` instance.
    pub(crate) page: &'a str,
    /// The entry component's instance.
    pub(crate) entry: &'a str,
    /// Each call the page made: its component and the component it stands
    /// in.
    pub(crate) calls: &'a BTreeMap<String, (String, String)>,
    /// The uses of the live program, by name.
    pub(crate) uses: &'a BTreeMap<String, Json>,
    /// The sources of the page's elements, in the order of the page
    /// ([`crate::html::Written::sources`]).
    pub(crate) sources: &'a [Json],
    /// The route table of the build the page calls.
    pub(crate) routes: Option<&'a RouteTable>,
}

/// The IR types whose instances are parts of an element, through which its
/// bindings are reached; a reference to any other type (a body, an element,
/// a component, an action, a use) leads to no binding of the element.
const PARTS: [&str; 10] = [
    "ui::Appearance",
    "ui::Semantics",
    "ui::TextRuns",
    "ui::Run",
    "ui::EventBinding",
    "ui::Argument",
    "ui::MessageText",
    "ui::Message",
    "ui::Destination",
    "ui::Diagram",
];

/// The source map of `page` over the model of `ir`.
pub(crate) fn map(ir: &Ir, page: &Page) -> Json {
    json!({
        "schema": SCHEMA,
        "page": page_entry(ir, page),
        "components": components(ir, page),
        "nodes": nodes(ir, page),
        "elements": page.sources.iter().map(|s| element(ir, s)).collect::<Vec<_>>(),
        "actions": actions(ir, page),
    })
}

/// The map as its file holds it: the top level one member per line and each
/// item of a list one line, compact; its last line ends with a newline.
pub(crate) fn text(map: &Json) -> String {
    let mut out = String::from("{\n");
    let members: Vec<(&String, &Json)> = map
        .as_object()
        .expect("a source map is an object")
        .iter()
        .collect();
    let order = [
        "schema",
        "page",
        "components",
        "nodes",
        "elements",
        "actions",
    ];
    for (i, key) in order.iter().enumerate() {
        let value = members
            .iter()
            .find(|(k, _)| k == key)
            .map(|(_, v)| *v)
            .expect("a member of the source map");
        out.push_str(&format!("  \"{key}\": "));
        match value {
            Json::Array(items) if !items.is_empty() => {
                out.push_str("[\n");
                for (j, item) in items.iter().enumerate() {
                    out.push_str("    ");
                    out.push_str(&item.to_string());
                    if j + 1 < items.len() {
                        out.push(',');
                    }
                    out.push('\n');
                }
                out.push_str("  ]");
            }
            v => out.push_str(&v.to_string()),
        }
        if i + 1 < order.len() {
            out.push(',');
        }
        out.push('\n');
    }
    out.push_str("}\n");
    out
}

/// The node id of the instance `name` (spec docs/contracts.md §1); none for
/// an instance the writer added when it lowered a document, whose name
/// holds `/` and is no node of the model.
fn node(name: &str) -> Option<String> {
    (!name.is_empty() && !name.contains('/')).then(|| format!("instance:{name}"))
}

/// The model's span of the instance `name`, when its file is a relative
/// path of the project (D184).
fn span(ir: &Ir, name: &str) -> Option<Json> {
    let s = ir.span(name)?;
    spec_protocol::path_problem(&s.file)
        .is_none()
        .then(|| json!({ "file": s.file, "start": s.start, "end": s.end }))
}

/// An object of the members `members` that have a value.
fn object(members: Vec<(&str, Option<Json>)>) -> Json {
    let mut out = Map::new();
    for (k, v) in members {
        if let Some(v) = v {
            out.insert(k.into(), v);
        }
    }
    Json::Object(out)
}

/// The text field `field` of the instance `name`.
fn text_field(ir: &Ir, name: &str, field: &str) -> Option<String> {
    ir.instance(name)?
        .values
        .iter()
        .find(|a| a.field == field)
        .and_then(|a| match &a.value {
            Value::Text { value } => Some(value.clone()),
            _ => None,
        })
}

fn page_entry(ir: &Ir, page: &Page) -> Json {
    object(vec![
        ("file", Some(json!(page.file))),
        ("node", node(page.page).map(Json::from)),
        ("entry", node(page.entry).map(Json::from)),
        ("span", span(ir, page.page)),
    ])
}

/// Each component the page reaches, in the order of the instances' names,
/// with its uses: the page for the entry, each call the page made for the
/// others, in the order of the calls' names (D182).
fn components(ir: &Ir, page: &Page) -> Vec<Json> {
    let mut uses: BTreeMap<&str, Vec<Json>> = BTreeMap::new();
    uses.entry(page.entry).or_default().push(object(vec![
        ("node", node(page.page).map(Json::from)),
        ("span", span(ir, page.page)),
    ]));
    for (call, (component, caller)) in page.calls {
        uses.entry(component).or_default().push(object(vec![
            ("node", node(call).map(Json::from)),
            ("in", node(caller).map(Json::from)),
            ("span", span(ir, call)),
        ]));
    }
    uses.into_iter()
        .map(|(component, uses)| {
            object(vec![
                ("node", node(component).map(Json::from)),
                (
                    "symbol",
                    text_field(ir, component, "symbol").map(Json::from),
                ),
                ("span", span(ir, component)),
                ("uses", Some(Json::Array(uses))),
            ])
        })
        .collect()
}

/// Each element of the model the page writes, once, in the order of the
/// node ids (D180): the component whose body holds it, its control or kind,
/// its span and the bindings it evaluates, each with its expression and its
/// span. An element of a page stands for one of these as often as the page
/// writes it, through its calls and repetitions.
fn nodes(ir: &Ir, page: &Page) -> Vec<Json> {
    let mut out: BTreeMap<String, Json> = BTreeMap::new();
    for s in page.sources {
        let src = &s["src"];
        let name = src["node"].as_str().unwrap_or_default();
        let Some(id) = node(name) else {
            continue;
        };
        if out.contains_key(&id) {
            continue;
        }
        let bindings: Vec<Json> = bindings(ir, name)
            .into_iter()
            .map(|b| {
                object(vec![
                    ("node", node(&b).map(Json::from)),
                    (
                        "expression",
                        text_field(ir, &b, "expression").map(Json::from),
                    ),
                    ("span", span(ir, &b)),
                ])
            })
            .collect();
        let entry = object(vec![
            ("node", Some(json!(id))),
            (
                "component",
                src["component"].as_str().and_then(node).map(Json::from),
            ),
            ("control", Some(src["control"].clone())),
            ("span", span(ir, name)),
            ("bindings", Some(Json::Array(bindings))),
        ]);
        out.insert(id, entry);
    }
    out.into_values().collect()
}

/// The entry of an element's source `s` (D180, D181): its stable ID, its
/// node, whose entry of `nodes` says the rest, and the calls it is written
/// through, the innermost first. An element the writer added when it
/// lowered a document has no node: its entry holds its control and its
/// span.
fn element(ir: &Ir, s: &Json) -> Json {
    let src = &s["src"];
    let name = src["node"].as_str().unwrap_or_default();
    let calls: Vec<Json> = src["calls"]
        .as_array()
        .into_iter()
        .flatten()
        .filter_map(|c| c.as_str().and_then(node).map(Json::from))
        .collect();
    let id = node(name);
    let lowered = id.is_none();
    object(vec![
        ("id", Some(s["id"].clone())),
        ("node", id.map(Json::from)),
        ("calls", Some(Json::Array(calls))),
        ("control", lowered.then(|| src["control"].clone())),
        ("span", if lowered { span(ir, name) } else { None }),
    ])
}

/// The bindings the element `name` evaluates: the `ui::Binding` instances
/// its own fields reach through the parts of an element ([`PARTS`]), not
/// through its children, in the order of its fields.
fn bindings(ir: &Ir, name: &str) -> Vec<String> {
    fn value(ir: &Ir, v: &Value, seen: &mut BTreeSet<String>, out: &mut Vec<String>) {
        match v {
            Value::Ref { name } => visit(ir, name, seen, out),
            Value::List { items } => {
                for item in items {
                    value(ir, item, seen, out);
                }
            }
            _ => {}
        }
    }
    fn visit(ir: &Ir, name: &str, seen: &mut BTreeSet<String>, out: &mut Vec<String>) {
        let Some(inst) = ir.instance(name) else {
            return;
        };
        if !seen.insert(name.to_string()) {
            return;
        }
        if inst.ty == "ui::Binding" {
            out.push(name.to_string());
        } else if PARTS.contains(&inst.ty.as_str()) {
            for a in &inst.values {
                value(ir, &a.value, seen, out);
            }
        }
    }
    let mut out = Vec::new();
    let mut seen = BTreeSet::new();
    if let Some(el) = ir.instance(name) {
        for a in el.values.iter().filter(|a| a.field != "children") {
            value(ir, &a.value, &mut seen, &mut out);
        }
    }
    out
}

/// The path parts of a use or a call (`[text | {"f": field}]`, or a text)
/// as a path template: each placeholder `{field}`.
fn template(parts: &Json) -> Option<String> {
    match parts {
        Json::String(s) => Some(s.clone()),
        Json::Array(items) => items
            .iter()
            .map(|p| match p {
                Json::String(s) => Some(s.clone()),
                p => p
                    .get("f")
                    .and_then(Json::as_str)
                    .map(|f| format!("{{{f}}}")),
            })
            .collect(),
        _ => None,
    }
}

/// The arguments of an action known when the page is built, each by its
/// parameter as its text: a text, a Boolean or a natural.
fn literals(args: &Json) -> Json {
    let mut out = Map::new();
    for (name, e) in args.as_object().into_iter().flatten() {
        let text = match (e.get("v"), e.get("n")) {
            (Some(Json::String(s)), _) => Some(s.clone()),
            (Some(Json::Bool(b)), _) => Some(b.to_string()),
            (_, Some(Json::String(n))) => Some(n.clone()),
            _ => None,
        };
        if let Some(text) = text {
            out.insert(name.clone(), json!(text));
        }
    }
    Json::Object(out)
}

/// Each submission and press on the page, in the order of the page (D183).
fn actions(ir: &Ir, page: &Page) -> Vec<Json> {
    let mut out = Vec::new();
    for s in page.sources {
        let src = &s["src"];
        for on in src["on"].as_array().into_iter().flatten() {
            let event = on["event"].as_str().unwrap_or_default();
            let call = match event {
                "Submit" => &s["submit"],
                _ => &s["press"],
            };
            let use_name = call["use"].as_str().unwrap_or_default();
            let used = page.uses.get(use_name);
            let method = used.and_then(|u| u["method"].as_str()).unwrap_or_default();
            let path = call
                .get("path")
                .or_else(|| used.and_then(|u| u.get("path")))
                .and_then(template);
            let route = path.as_ref().and_then(|p| {
                page.routes?
                    .routes
                    .iter()
                    .find(|r| r.method.name() == method && r.path == format!("/{p}"))
            });
            let binding = on["binding"].as_str().unwrap_or_default();
            let action = on["action"].as_str().unwrap_or_default();
            out.push(object(vec![
                ("id", Some(s["id"].clone())),
                (
                    "element",
                    src["node"].as_str().and_then(node).map(Json::from),
                ),
                ("node", node(binding).map(Json::from)),
                ("event", Some(json!(event))),
                ("control", Some(src["control"].clone())),
                ("action", node(action).map(Json::from)),
                ("name", text_field(ir, action, "name").map(Json::from)),
                ("use", Some(json!(use_name))),
                ("method", Some(json!(method))),
                ("path", path.map(Json::from)),
                ("route", route.map(|r| json!(r.route))),
                ("target", route.map(|r| json!(r.target))),
                ("literals", Some(literals(&call["args"]))),
                ("span", span(ir, binding)),
            ]));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_map_of_a_page_lies_beside_it() {
        assert_eq!(file_of("index.html"), "index.sourcemap.json");
        assert_eq!(file_of("guide/start.html"), "guide/start.sourcemap.json");
    }

    #[test]
    fn a_path_template_names_its_placeholders() {
        assert_eq!(
            template(&json!(["api/todos/", { "f": "id" }, "/", { "f": "event" }])),
            Some("api/todos/{id}/{event}".into())
        );
        assert_eq!(template(&json!("api/undo")), Some("api/undo".into()));
        assert_eq!(template(&json!(null)), None);
    }

    #[test]
    fn literals_are_the_arguments_known_when_the_page_is_built() {
        let args = json!({
            "event": { "v": "add" }, "id": { "p": ["v2", "name"] }, "n": { "n": "3" },
            "on": { "v": true },
        });
        assert_eq!(
            literals(&args),
            json!({ "event": "add", "n": "3", "on": "true" })
        );
    }

    #[test]
    fn a_node_of_a_lowered_document_is_no_node_of_the_model() {
        assert_eq!(
            node("ui::console::console"),
            Some("instance:ui::console::console".into())
        );
        assert_eq!(node("doc/element3"), None);
        assert_eq!(node(""), None);
    }

    #[test]
    fn the_text_holds_one_item_per_line() {
        let m = json!({
            "schema": SCHEMA, "page": { "file": "index.html" }, "components": [], "nodes": [],
            "elements": [{ "id": "a" }, { "id": "a.b" }], "actions": [],
        });
        assert_eq!(
            text(&m),
            "{\n  \"schema\": \"ui-web/sourcemap/1\",\n  \"page\": {\"file\":\"index.html\"},\n  \
             \"components\": [],\n  \"nodes\": [],\n  \"elements\": [\n    {\"id\":\"a\"},\n    \
             {\"id\":\"a.b\"}\n  ],\n  \"actions\": []\n}\n"
        );
    }
}

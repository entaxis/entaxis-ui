//! The graph of a state machine (records/console-design.md D121 to D123): an
//! element of kind Graph drawn as SVG from the positions the layout library
//! gives (`ui_layout::diagram::graph_place`).
//!
//! - The graph is a `ui::StateGraph` known when the page is built
//!   ([`graph_of`]); a live one waits for the runtime path (D123).
//! - Measurement is the writer's (records/migration.md, adr-0040): every
//!   label is set in a monospace face of `FONT_SIZE` units whose advance is
//!   `ADVANCE_TENTHS` tenths of a unit, a line `LINE` units high, and its box
//!   is its widest line by its lines, rounded up ([`text_box`]). The node
//!   label box is the largest node id's; an edge's is its labels', one per
//!   line. The face is the theme's: the style sheet sets the drawing's labels
//!   in the token `font-code` (records/console-design.md D85, D123), and the
//!   SVG holds geometry alone.
//! - The positions are `ui_layout::diagram::GraphPositions` serialised as
//!   they are, each field by its Rust name, an Int a JSON integer, a Number
//!   a JSON number ([`positions_json`]); the schema of that JSON is
//!   `runtime/positions.schema.json`, the contract a live graph's positions
//!   keep when the runtime places them (D123). The drawing reads them from
//!   that JSON alone ([`draw`]).
//! - The drawing: the SVG's view box is the positions' bounds; the nodes
//!   (circles of the layout's radius with their ids) and then the edges
//!   (quadratic arcs with an arrowhead of `marker` strokes, and their labels,
//!   one line each) in the graph's order. A node is marked by its id
//!   (`data-node`), an edge by the indices of its transitions
//!   (`data-transitions`); the marks are classes and ARIA states: the
//!   current node `ui-current` and `aria-current="step"`, an enabled edge
//!   `ui-enabled` (an edge not enabled `aria-disabled="true"` once the
//!   enabled transitions are known), the taken edge `ui-taken` and
//!   `aria-current="true"`. Marks known when the page is built are written;
//!   live ones are the runtime's, which sets them by those ids without
//!   moving anything.

use std::collections::{BTreeMap, BTreeSet};

use serde_json::{Value as Json, json};
use ui_layout::diagram::{GraphLink, GraphPlaceRequest, GraphPositions};
use ui_layout::graph::{GraphArrow, GraphFit, GraphLabel, GraphLayout, GraphPoint, some_label};

use crate::expr::PVal;
use crate::messages;

/// The size of the labels' face, in the drawing's units.
pub(crate) const FONT_SIZE: i64 = 12;

/// The advance of a character of the labels' monospace face, in tenths of
/// a unit: 0.6 of `FONT_SIZE`.
pub(crate) const ADVANCE_TENTHS: i64 = 72;

/// The height of a label's line.
pub(crate) const LINE: i64 = 14;

/// The codes of a Graph's messages and the placeholders each takes (D121;
/// `layout` of a graph known at run time alone, D125).
pub(crate) const MESSAGES: &[messages::Code] = &[
    ("node", &["id"]),
    ("initial", &["id"]),
    ("edge", &["from", "to", "labels"]),
    ("layout", &["detail"]),
];

/// A state graph known when the page is built.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Graph {
    pub(crate) nodes: Vec<Node>,
    pub(crate) edges: Vec<Edge>,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Node {
    pub(crate) id: String,
    pub(crate) initial: bool,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Edge {
    pub(crate) from: String,
    pub(crate) to: String,
    pub(crate) labels: Vec<String>,
    pub(crate) transitions: Vec<u64>,
}

fn field<'v>(
    record: &'v BTreeMap<String, PVal>,
    name: &str,
    what: &str,
) -> Result<&'v PVal, String> {
    record
        .get(name)
        .ok_or_else(|| format!("{what} has no field `{name}`"))
}

fn text_of(v: &PVal, what: &str) -> Result<String, String> {
    match v {
        PVal::Text(t) if !t.is_empty() => Ok(t.clone()),
        PVal::Text(_) => Err(format!("{what} is empty")),
        _ => Err(format!("{what} is no Text")),
    }
}

fn list_of<'v>(v: &'v PVal, what: &str) -> Result<&'v [PVal], String> {
    match v {
        PVal::List(items) => Ok(items),
        _ => Err(format!("{what} is no list")),
    }
}

fn record_of<'v>(v: &'v PVal, what: &str) -> Result<&'v BTreeMap<String, PVal>, String> {
    match v {
        PVal::Record(r) => Ok(r),
        _ => Err(format!("{what} is no record")),
    }
}

/// The graph a `ui::StateGraph` value holds, or why it is none: a node
/// without an id or with the id of another, more than one initial node, an
/// edge that names no node, two edges of one pair of states, or an edge
/// without a transition.
pub(crate) fn graph_of(v: &PVal) -> Result<Graph, String> {
    let g = record_of(v, "the graph")?;
    let mut nodes = Vec::new();
    let mut ids = BTreeSet::new();
    for (i, n) in list_of(field(g, "nodes", "the graph")?, "the graph's nodes")?
        .iter()
        .enumerate()
    {
        let what = format!("node {}", i + 1);
        let n = record_of(n, &what)?;
        let id = text_of(field(n, "id", &what)?, &format!("the id of {what}"))?;
        let initial = match n.get("initial") {
            None | Some(PVal::Bool(false)) => false,
            Some(PVal::Bool(true)) => true,
            Some(_) => return Err(format!("`initial` of {what} is no Bool")),
        };
        if !ids.insert(id.clone()) {
            return Err(format!(
                "the id `{id}` of {what} is the id of an earlier node"
            ));
        }
        nodes.push(Node { id, initial });
    }
    if nodes.iter().filter(|n| n.initial).count() > 1 {
        return Err("the graph has more than one initial node".into());
    }
    let mut edges = Vec::new();
    let mut pairs = BTreeSet::new();
    for (i, e) in list_of(field(g, "edges", "the graph")?, "the graph's edges")?
        .iter()
        .enumerate()
    {
        let what = format!("edge {}", i + 1);
        let e = record_of(e, &what)?;
        let from = text_of(field(e, "from", &what)?, &format!("`from` of {what}"))?;
        let to = text_of(field(e, "to", &what)?, &format!("`to` of {what}"))?;
        for end in [&from, &to] {
            if !ids.contains(end) {
                return Err(format!(
                    "{what} names `{end}`, which is no node of the graph"
                ));
            }
        }
        if !pairs.insert((from.clone(), to.clone())) {
            return Err(format!(
                "{what} joins `{from}` to `{to}`, as an earlier edge does: a graph has one edge \
                 per pair of states"
            ));
        }
        let mut labels = Vec::new();
        for l in list_of(field(e, "labels", &what)?, &format!("the labels of {what}"))? {
            labels.push(text_of(l, &format!("a label of {what}"))?);
        }
        let mut transitions = Vec::new();
        for t in list_of(
            field(e, "transitions", &what)?,
            &format!("the transitions of {what}"),
        )? {
            match t {
                PVal::Nat(n) => transitions.push(*n),
                _ => return Err(format!("a transition of {what} is no Natural")),
            }
        }
        if transitions.is_empty() {
            return Err(format!("{what} stands for no transition"));
        }
        edges.push(Edge {
            from,
            to,
            labels,
            transitions,
        });
    }
    Ok(Graph { nodes, edges })
}

/// The box of `lines` set in the labels' face: the widest line's advance by
/// the lines' height, each rounded up; zero by zero for no line.
pub(crate) fn text_box(lines: &[&str]) -> GraphLabel {
    let widest = lines.iter().map(|l| l.chars().count()).max().unwrap_or(0) as i64;
    let width = (widest * ADVANCE_TENTHS + 9) / 10;
    let height = if widest == 0 {
        0
    } else {
        lines.len() as i64 * LINE
    };
    GraphLabel {
        width: if height == 0 { 0 } else { width },
        height,
    }
}

/// The request of `graph` for a static page, which offers no width: its
/// nodes in order, the box of the largest node id, and each edge's nodes and
/// label box.
pub(crate) fn request(graph: &Graph) -> GraphPlaceRequest {
    let index = |id: &str| graph.nodes.iter().position(|n| n.id == id).unwrap_or(0) as i64;
    let ids: Vec<&str> = graph.nodes.iter().map(|n| n.id.as_str()).collect();
    let mut node = GraphLabel {
        width: 0,
        height: 0,
    };
    for id in &ids {
        let b = text_box(&[*id]);
        node.width = node.width.max(b.width);
        node.height = node.height.max(b.height);
    }
    let links = graph
        .edges
        .iter()
        .map(|e| {
            let lines: Vec<&str> = e.labels.iter().map(String::as_str).collect();
            GraphLink {
                from: index(&e.from),
                to: index(&e.to),
                label: text_box(&lines),
            }
        })
        .collect();
    GraphPlaceRequest {
        width: 0,
        nodes: graph.nodes.len() as i64,
        node: some_label(node.width, node.height),
        links,
    }
}

fn point(p: &GraphPoint) -> Json {
    json!({ "x": p.x, "y": p.y })
}

fn layout(g: &GraphLayout) -> Json {
    json!({
        "columns": g.columns, "rows": g.rows, "width": g.width, "height": g.height,
        "inset": g.inset, "left": g.left, "right": g.right, "top": g.top, "bottom": g.bottom,
        "across": g.across, "down": g.down, "radius": g.radius, "column_y": g.column_y,
        "row_x": g.row_x,
    })
}

fn fit(f: &GraphFit) -> Json {
    json!({
        "status": f.status,
        "layout": { "present": f.layout.present, "value": layout(&f.layout.value) },
        "room": f.room,
        "clearance": f.clearance,
        "reason": f.reason,
    })
}

fn arrow(a: &GraphArrow) -> Json {
    json!({
        "start": point(&a.start), "control": point(&a.control), "end": point(&a.end),
        "clearance": a.clearance, "marker": a.marker, "stroke": a.stroke,
    })
}

/// `GraphPositions` as it is: each record an object of its fields by their
/// Rust names, each list an array, an Int a JSON integer and a Number a
/// JSON number (runtime/positions.schema.json).
pub(crate) fn positions_json(p: &GraphPositions) -> Json {
    json!({
        "fit": fit(&p.fit),
        "layout": layout(&p.layout),
        "nodes": p.nodes.iter().map(|n| json!({
            "cell": { "column": n.cell.column, "row": n.cell.row },
            "center": point(&n.center),
        })).collect::<Vec<_>>(),
        "edges": p.edges.iter().map(|e| json!({
            "arrow": arrow(&e.arrow),
            "label": point(&e.label),
        })).collect::<Vec<_>>(),
        "bounds": {
            "x": p.bounds.x, "y": p.bounds.y, "width": p.bounds.width, "height": p.bounds.height,
        },
        "unplaced": p.unplaced,
    })
}

/// The texts of a Graph's messages, by code, each with its placeholders.
pub(crate) struct Texts {
    pub(crate) node: String,
    pub(crate) initial: String,
    pub(crate) edge: String,
}

/// The marks known when the page is built; a mark whose binding is live,
/// or that has none, is `None`.
#[derive(Default)]
pub(crate) struct Marks {
    /// The current node's id; `Some(None)` when it is absent.
    pub(crate) current: Option<Option<String>>,
    pub(crate) enabled: Option<BTreeSet<u64>>,
    /// The taken transition; `Some(None)` when it is absent.
    pub(crate) taken: Option<Option<u64>>,
}

impl Marks {
    /// The mark `mark` (`current`, `enabled` or `taken`) as a literal of the
    /// live program, which the runtime applies to a graph known at run time
    /// alone once it is drawn, as it applies a live mark
    /// (records/console-design.md D166): the current node's id `{"v": id}`,
    /// the enabled transitions' indices `{"v": [i, ...]}`, a List<Natural>
    /// as the runtime holds one, and the taken transition's index
    /// `{"n": digits}`. None for a mark left out or known absent, which
    /// marks nothing, as on a graph drawn when the page is built.
    pub(crate) fn literal(&self, mark: &str) -> Option<Json> {
        match mark {
            "current" => self.current.clone().flatten().map(|id| json!({ "v": id })),
            "enabled" => self.enabled.as_ref().map(|set| json!({ "v": set })),
            "taken" => self.taken.flatten().map(|t| json!({ "n": t.to_string() })),
            _ => None,
        }
    }
}

/// A number as an attribute writes it: its shortest decimal, zero without
/// a sign.
fn num(x: f64) -> String {
    if x == 0.0 { "0".into() } else { format!("{x}") }
}

fn number(j: &Json, path: &[&str]) -> Result<f64, String> {
    let mut at = j;
    for p in path {
        at = at
            .get(p)
            .ok_or_else(|| format!("the positions have no `{}`", path.join(".")))?;
    }
    at.as_f64()
        .ok_or_else(|| format!("the positions' `{}` is no number", path.join(".")))
}

fn fill(text: &str, values: &[(&'static str, String)]) -> Result<String, String> {
    let values: BTreeMap<&str, String> = values.iter().map(|(k, v)| (*k, v.clone())).collect();
    messages::fill(text, &values)
}

/// The attributes of a diagram's SVG: its view box, size, face and role are
/// the drawing's; the runtime sets the view box and size of a live one.
fn svg_attributes() -> Json {
    json!({
        "font-size": FONT_SIZE.to_string(),
        "text-anchor": "middle", "dominant-baseline": "central",
        "role": "graphics-document",
    })
}

/// An arrowhead's marker without its id and size.
fn marker_attributes() -> Json {
    json!({
        "viewBox": "0 0 10 10", "refX": "10", "refY": "5",
        "markerUnits": "strokeWidth", "orient": "auto",
    })
}

/// The arrowhead's path in its marker's view box.
const HEAD: &str = "M 0 0 L 10 5 L 0 10 z";

/// The children of the region of a graph known at run time alone (D125): an
/// empty SVG of the drawing's face, its groups of markers, nodes and edges,
/// which the runtime fills; a template of the parts it clones, an
/// arrowhead's marker, a node (its circle and id), an edge (its arc and its
/// label) and a label's line, each as [`draw`] writes it but for the
/// geometry, the ids, the names and the texts; and the hidden paragraph that
/// shows why the graph is not drawn when the runtime cannot place it.
pub(crate) fn live_parts() -> Vec<Json> {
    vec![
        json!({
            "el": "svg",
            "a": svg_attributes(),
            "c": [
                { "el": "defs" },
                { "el": "g", "a": { "class": "ui-nodes" } },
                { "el": "g", "a": { "class": "ui-edges" } },
            ],
        }),
        json!({
            "el": "template",
            "a": { "class": "ui-graph-parts" },
            "c": [{
                "el": "svg",
                "c": [
                    { "el": "marker", "a": marker_attributes(), "c": [{ "el": "path", "a": { "d": HEAD } }] },
                    { "el": "g", "a": { "class": "ui-node", "role": "graphics-symbol" },
                      "c": [{ "el": "circle" }, { "el": "text" }] },
                    { "el": "g", "a": { "class": "ui-edge", "role": "graphics-symbol" },
                      "c": [{ "el": "path" }, { "el": "text" }] },
                    { "el": "tspan" },
                ],
            }],
        }),
        json!({
            "el": "p",
            "a": { "class": "ui-graph-fault", "role": "alert" },
            "b": { "hidden": true },
        }),
    ]
}

/// The SVG of `graph` drawn from `positions` (the JSON of
/// [`positions_json`]) with the texts `texts` and the marks known when the
/// page is built; the marker ids are the instance path of the enclosing
/// element with `-m<marker>` after it.
pub(crate) fn draw(
    positions: &Json,
    graph: &Graph,
    texts: &Texts,
    marks: &Marks,
) -> Result<Json, String> {
    let nodes = positions["nodes"].as_array().cloned().unwrap_or_default();
    let edges = positions["edges"].as_array().cloned().unwrap_or_default();
    if nodes.len() != graph.nodes.len() || edges.len() != graph.edges.len() {
        return Err(format!(
            "the positions place {} nodes and {} edges of a graph of {} and {}",
            nodes.len(),
            edges.len(),
            graph.nodes.len(),
            graph.edges.len()
        ));
    }
    let radius = number(positions, &["layout", "radius"])?;
    let (x, y) = (
        number(positions, &["bounds", "x"])?,
        number(positions, &["bounds", "y"])?,
    );
    let (w, h) = (
        number(positions, &["bounds", "width"])?,
        number(positions, &["bounds", "height"])?,
    );

    let mut node_els = Vec::new();
    for (n, p) in graph.nodes.iter().zip(&nodes) {
        let (cx, cy) = (number(p, &["center", "x"])?, number(p, &["center", "y"])?);
        let current = matches!(&marks.current, Some(Some(c)) if *c == n.id);
        let mut class = String::from("ui-node");
        if n.initial {
            class.push_str(" ui-initial");
        }
        if current {
            class.push_str(" ui-current");
        }
        let name = fill(
            if n.initial {
                &texts.initial
            } else {
                &texts.node
            },
            &[("id", n.id.clone())],
        )?;
        let mut a = json!({
            "class": class, "data-node": n.id, "role": "graphics-symbol", "aria-label": name,
        });
        if current {
            a["aria-current"] = json!("step");
        }
        node_els.push(json!({
            "el": "g", "a": a,
            "c": [
                { "el": "circle", "a": { "cx": num(cx), "cy": num(cy), "r": num(radius) } },
                { "el": "text", "a": { "x": num(cx), "y": num(cy) }, "c": [{ "t": n.id }] },
            ],
        }));
    }

    let mut markers = BTreeSet::new();
    let mut edge_els = Vec::new();
    for (e, p) in graph.edges.iter().zip(&edges) {
        let pt = |name: &str| -> Result<String, String> {
            Ok(format!(
                "{} {}",
                num(number(p, &["arrow", name, "x"])?),
                num(number(p, &["arrow", name, "y"])?)
            ))
        };
        let d = format!("M {} Q {} {}", pt("start")?, pt("control")?, pt("end")?);
        let marker = number(p, &["arrow", "marker"])? as i64;
        let stroke = number(p, &["arrow", "stroke"])?;
        markers.insert(marker);
        let enabled = marks
            .enabled
            .as_ref()
            .map(|set| e.transitions.iter().any(|t| set.contains(t)));
        let taken = matches!(marks.taken, Some(Some(t)) if e.transitions.contains(&t));
        let mut class = String::from("ui-edge");
        if enabled == Some(true) {
            class.push_str(" ui-enabled");
        }
        if taken {
            class.push_str(" ui-taken");
        }
        let transitions: Vec<String> = e.transitions.iter().map(u64::to_string).collect();
        let name = fill(
            &texts.edge,
            &[
                ("from", e.from.clone()),
                ("to", e.to.clone()),
                ("labels", e.labels.join(", ")),
            ],
        )?;
        let mut a = json!({
            "class": class, "data-transitions": transitions.join(" "),
            "role": "graphics-symbol", "aria-label": name,
        });
        if enabled == Some(false) {
            a["aria-disabled"] = json!("true");
        }
        if taken {
            a["aria-current"] = json!("true");
        }
        let (lx, ly) = (number(p, &["label", "x"])?, number(p, &["label", "y"])?);
        let top = ly - (e.labels.len() as i64 * LINE) as f64 / 2.0;
        let lines: Vec<Json> = e
            .labels
            .iter()
            .enumerate()
            .map(|(i, l)| {
                let line_y = top + (i as i64 * LINE) as f64 + LINE as f64 / 2.0;
                json!({ "el": "tspan", "a": { "x": num(lx), "y": num(line_y) }, "c": [{ "t": l }] })
            })
            .collect();
        let mut kids = vec![json!({
            "el": "path",
            "a": {
                "d": d,
                "stroke-width": num(stroke),
                "marker-end": ["url(#", { "path": 0, "s": format!("-m{marker}") }, ")"],
            },
        })];
        if !lines.is_empty() {
            kids.push(json!({ "el": "text", "a": { "x": num(lx), "y": num(ly) }, "c": lines }));
        }
        edge_els.push(json!({ "el": "g", "a": a, "c": kids }));
    }

    let defs: Vec<Json> = markers
        .iter()
        .map(|m| {
            let mut a = marker_attributes();
            a["id"] = json!([{ "path": 0, "s": format!("-m{m}") }]);
            a["markerWidth"] = json!(m.to_string());
            a["markerHeight"] = json!(m.to_string());
            json!({ "el": "marker", "a": a, "c": [{ "el": "path", "a": { "d": HEAD } }] })
        })
        .collect();
    let mut a = svg_attributes();
    a["viewBox"] = json!(format!("{} {} {} {}", num(x), num(y), num(w), num(h)));
    a["width"] = json!(num(w));
    a["height"] = json!(num(h));
    Ok(json!({
        "el": "svg",
        "a": a,
        "c": [
            { "el": "defs", "c": defs },
            { "el": "g", "a": { "class": "ui-nodes" }, "c": node_els },
            { "el": "g", "a": { "class": "ui-edges" }, "c": edge_els },
        ],
    }))
}

#[cfg(test)]
mod tests {
    use super::*;
    use ui_layout::diagram::graph_place;
    use ui_layout::graph::{
        GraphParams, graph_search_measures, graph_search_params, graph_search_readable,
    };

    fn node(id: &str, initial: bool) -> Node {
        Node {
            id: id.into(),
            initial,
        }
    }

    fn edge(from: &str, to: &str, labels: &[&str], transitions: &[u64]) -> Edge {
        Edge {
            from: from.into(),
            to: to.into(),
            labels: labels.iter().map(|l| l.to_string()).collect(),
            transitions: transitions.to_vec(),
        }
    }

    /// The graph of the fixture's Article (writers/fixtures/jsx/machine), as
    /// the service view derives it.
    fn article() -> Graph {
        Graph {
            nodes: vec![
                node("Draft", true),
                node("Review", false),
                node("Approved", false),
                node("Published", false),
                node("Archived", false),
            ],
            edges: vec![
                edge("Draft", "Review", &["submit"], &[0]),
                edge("Review", "Draft", &["revise"], &[1]),
                edge("Review", "Review", &["comment"], &[2]),
                edge("Review", "Approved", &["approve"], &[3]),
                edge("Approved", "Published", &["publish"], &[4]),
                edge("Published", "Archived", &["archive", "retire"], &[5, 6]),
            ],
        }
    }

    #[test]
    fn a_label_box_is_its_widest_line_by_its_lines() {
        assert_eq!(
            text_box(&["Published"]),
            GraphLabel {
                width: 65,
                height: 14
            }
        );
        assert_eq!(
            text_box(&["archive", "retire"]),
            GraphLabel {
                width: 51,
                height: 28
            }
        );
        assert_eq!(
            text_box(&["über"]),
            GraphLabel {
                width: 29,
                height: 14
            }
        );
        assert_eq!(
            text_box(&[]),
            GraphLabel {
                width: 0,
                height: 0
            }
        );
    }

    #[test]
    fn the_request_measures_the_ids_and_the_labels() {
        let q = request(&article());
        assert_eq!((q.width, q.nodes), (0, 5));
        assert_eq!(q.node, some_label(65, 14));
        let links: Vec<(i64, i64, i64, i64)> = q
            .links
            .iter()
            .map(|l| (l.from, l.to, l.label.width, l.label.height))
            .collect();
        assert_eq!(
            links,
            [
                (0, 1, 44, 14),
                (1, 0, 44, 14),
                (1, 1, 51, 14),
                (1, 2, 51, 14),
                (2, 3, 51, 14),
                (3, 4, 51, 28)
            ]
        );
    }

    /// The fixture's grid keeps the readable choice of 0.6.x `GraphSearch`
    /// at the widths the portable check queries (records/parity.md
    /// P-portable-10 to 14): where a candidate is feasible the best is the
    /// one `graph_fit` selects, else it selects none (-1).
    #[test]
    fn the_fixture_grid_keeps_the_readable_choice() {
        let q = request(&article());
        let p = graph_place(&q).value;
        let g = &p.fit.layout.value;
        for width in [278, 333, 348, 428, 496] {
            let params = GraphParams {
                width,
                columns: g.columns,
                rows: g.rows,
                node: q.node.value.clone(),
                column: GraphLabel {
                    width: 0,
                    height: 0,
                },
                row: GraphLabel {
                    width: 0,
                    height: 0,
                },
                ..graph_search_params()
            };
            let o = graph_search_readable(&params).value;
            assert_eq!(o.candidates, 348);
            let selected = graph_search_measures(&params, width).value.selected;
            match &o.best {
                b if b.present => assert_eq!(b.value.value, selected, "at {width}"),
                _ => assert_eq!(selected, -1, "at {width}"),
            }
        }
    }

    /// The positions' JSON is the schema's (runtime/positions.schema.json),
    /// field by field, and holds what `graph_place` answers.
    #[test]
    fn the_positions_keep_their_schema() {
        let schema: Json = serde_json::from_str(include_str!("../runtime/positions.schema.json"))
            .expect("the schema is JSON");
        let validator = jsonschema::draft202012::new(&schema).expect("a valid JSON Schema");
        let p = graph_place(&request(&article())).value;
        let j = positions_json(&p);
        let errors: Vec<String> = validator
            .iter_errors(&j)
            .map(|e| format!("{e} at {}", e.instance_path()))
            .collect();
        assert_eq!(errors, Vec::<String>::new());
        println!(
            "positions of the fixture's Article: {} bytes of JSON: {j}",
            j.to_string().len()
        );
        assert_eq!(j["layout"]["radius"], json!(p.layout.radius));
        assert_eq!(
            j["edges"][2]["arrow"]["end"]["y"],
            json!(p.edges[2].arrow.end.y)
        );
        assert_eq!(j["bounds"]["width"], json!(p.bounds.width));
        // An unsupported grid is the schema's too.
        let none = graph_place(&GraphPlaceRequest {
            width: 0,
            nodes: 0,
            node: some_label(26, 14),
            links: vec![],
        })
        .value;
        assert!(validator.is_valid(&positions_json(&none)));
    }

    /// The positions of the fixture's Article with the writer's metric, as
    /// tests/golden/machine-page/article.positions.json holds them: the
    /// browser test holds the positions the runtime has ui-layout's wasm
    /// module give for the same graph and metric to them (D125).
    /// `UI_WEB_BLESS=1` writes the file anew.
    #[test]
    fn the_article_positions_are_the_golden_ones() {
        let j = positions_json(&graph_place(&request(&article())).value);
        let text = format!("{}\n", serde_json::to_string_pretty(&j).expect("JSON"));
        let golden = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("tests/golden/machine-page/article.positions.json");
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::write(&golden, &text).expect("a golden file");
        }
        let expected = std::fs::read_to_string(&golden)
            .unwrap_or_else(|e| panic!("golden article.positions.json: {e}"));
        assert!(
            text == expected,
            "the Article's positions differ from {}",
            golden.display()
        );
    }

    fn texts() -> Texts {
        Texts {
            node: "{id}".into(),
            initial: "{id}, initial".into(),
            edge: "{from} to {to}: {labels}".into(),
        }
    }

    #[test]
    fn known_marks_are_written() {
        let g = article();
        let positions = positions_json(&graph_place(&request(&g)).value);
        let marks = Marks {
            current: Some(Some("Review".into())),
            enabled: Some(BTreeSet::from([1, 2, 3])),
            taken: Some(Some(0)),
        };
        let svg = draw(&positions, &g, &texts(), &marks).expect("a drawing");
        let nodes = svg["c"][1]["c"].as_array().expect("the nodes").clone();
        let edges = svg["c"][2]["c"].as_array().expect("the edges").clone();
        assert_eq!(nodes[1]["a"]["class"], "ui-node ui-current");
        assert_eq!(nodes[1]["a"]["aria-current"], "step");
        assert_eq!(nodes[0]["a"]["class"], "ui-node ui-initial");
        assert_eq!(nodes[0]["a"]["aria-label"], "Draft, initial");
        assert_eq!(edges[0]["a"]["class"], "ui-edge ui-taken");
        assert_eq!(edges[0]["a"]["aria-disabled"], "true");
        assert_eq!(edges[0]["a"]["aria-current"], "true");
        assert_eq!(edges[1]["a"]["class"], "ui-edge ui-enabled");
        assert!(edges[1]["a"].get("aria-disabled").is_none());
        assert_eq!(edges[5]["a"]["data-transitions"], "5 6");
        assert_eq!(
            edges[5]["a"]["aria-label"],
            "Published to Archived: archive, retire"
        );
        // Unknown marks write none.
        let svg = draw(&positions, &g, &texts(), &Marks::default()).expect("a drawing");
        let edges = svg["c"][2]["c"].as_array().expect("the edges").clone();
        assert_eq!(edges[0]["a"]["class"], "ui-edge");
        assert!(edges[0]["a"].get("aria-disabled").is_none());
    }

    /// A mark known when the page is built, of a graph known at run time
    /// alone, is the literal the runtime applies (D166): the enabled
    /// transitions as the List<Natural> the runtime holds, an empty one too,
    /// which disables every edge; a mark left out or known absent is none.
    #[test]
    fn a_known_mark_is_a_literal_of_the_live_program() {
        let marks = Marks {
            current: Some(Some("Review".into())),
            enabled: Some([3, 1, 9_223_372_036_854_775_807].into_iter().collect()),
            taken: Some(Some(0)),
        };
        assert_eq!(marks.literal("current"), Some(json!({ "v": "Review" })));
        assert_eq!(
            marks.literal("enabled"),
            Some(json!({ "v": [1, 3, 9_223_372_036_854_775_807_u64] }))
        );
        assert_eq!(marks.literal("taken"), Some(json!({ "n": "0" })));
        let none = Marks {
            current: Some(None),
            enabled: Some(BTreeSet::new()),
            taken: Some(None),
        };
        assert_eq!(none.literal("current"), None);
        assert_eq!(none.literal("enabled"), Some(json!({ "v": [] })));
        assert_eq!(none.literal("taken"), None);
        for mark in ["current", "enabled", "taken"] {
            assert_eq!(Marks::default().literal(mark), None, "{mark}");
        }
    }

    #[test]
    fn a_graph_value_is_refused_by_name() {
        let n =
            |id: &str| PVal::record(vec![("id", PVal::text(id)), ("initial", PVal::Bool(false))]);
        let e = |from: &str, to: &str| {
            PVal::record(vec![
                ("from", PVal::text(from)),
                ("to", PVal::text(to)),
                ("labels", PVal::list(vec![PVal::text("go")])),
                ("transitions", PVal::list(vec![PVal::Nat(0)])),
            ])
        };
        let g = |nodes: Vec<PVal>, edges: Vec<PVal>| {
            PVal::record(vec![
                ("nodes", PVal::list(nodes)),
                ("edges", PVal::list(edges)),
            ])
        };
        assert_eq!(
            graph_of(&g(vec![n("A"), n("A")], vec![])).unwrap_err(),
            "the id `A` of node 2 is the id of an earlier node"
        );
        assert_eq!(
            graph_of(&g(vec![n("A")], vec![e("A", "B")])).unwrap_err(),
            "edge 1 names `B`, which is no node of the graph"
        );
        assert!(
            graph_of(&g(vec![n("A"), n("B")], vec![e("A", "B"), e("A", "B")]))
                .unwrap_err()
                .contains("one edge per pair of states")
        );
        assert_eq!(
            graph_of(&PVal::Absent).unwrap_err(),
            "the graph is no record"
        );
        assert!(
            graph_of(&g(
                vec![n("A"), n("B")],
                vec![e("A", "B"), e("B", "A"), e("A", "A")]
            ))
            .is_ok()
        );
    }
}

//! A diagram of nodes and directed edges on the grid of `graph`: the layout
//! of a state machine's graph (entaxis-ui records/console-design.md D121 to
//! D123). It goes beyond 0.6.x, whose `entaxis-ui-graph` leaves cell
//! assignments to the application and has no arc for a self-loop and no
//! place for an edge's label ("Loops, routing around intervening nodes and
//! separation of parallel edges require another routing policy",
//! records/graph-layout.md).
//!
//! - `graph_loop`: the arc of an edge from a node to itself, a quadratic
//!   curve above the node's circle, `LOOP` units high.
//! - `graph_loop_nested`: the arc of a later self-loop of a node with
//!   several, wider and higher than the one before, so a node's loops nest
//!   (entaxis-ui records/console-design.md D169).
//! - `graph_label_at`: the centre of an edge's label box beside a point of
//!   its arc, on the side the arc bends to, so the labels of the two edges
//!   between two nodes lie on opposite sides; above the arc of a self-loop.
//!   `graph_label` is its place at the middle of the arc, `graph_label_on`
//!   its place beside a given arc.
//! - `graph_clear_arc`: the arc of an edge between two nodes, `graph_arrow`'s
//!   bent around the circles of the nodes between its ends that it would
//!   cross (entaxis-ui records/console-design.md D127).
//! - `graph_place`: the positions of a whole diagram: the nodes in their
//!   order, row by row in at most `COLUMNS` columns, each row in the direction
//!   opposite to the one before; `graph_fit` of the grid
//!   at the offered width, or at the width of its full frame when none is
//!   offered (a static page); the pitch and the row distance widened so the
//!   widest edge label fits between two neighbours and a self-loop with its
//!   label fits between two rows; every node's centre and every edge's arc,
//!   around the circles it passes;
//!   every label clear of the node boxes, the arrowheads, the other labels
//!   and the paths of the self-loops, moved along its arc or, when no place
//!   along it is clear, the grid widened by `STEP` at most `ROUNDS` times,
//!   else refused by name (`label-limit`); the labels of a node's several
//!   self-loops in a column right of them, each level with its loop's
//!   middle (D169); and the bounds of everything drawn.
//!
//! The functions keep the rules of `graph`: every Int is an `i64` whose
//! steps are checked (`int`, org decision P-L2), and a step that would leave
//! 64 bits is refused with an error naming the function. Lists that run in
//! parallel are refused by name when they differ (P-L3): a link that names
//! no node, or a label box that is no box.

use crate::graph::{
    CheckedGraphArrow, CheckedGraphLayout, CheckedGraphPoint, GraphArrow, GraphCell, GraphFit,
    GraphLabel, GraphLayout, GraphPoint, GraphRequest, OptGraphLabel, graph_arrow, graph_center,
    graph_fit, graph_grid, graph_limits, some_label,
};
use crate::int;
use crate::num;

/// The height of a self-loop's arc above its node's circle.
pub const LOOP: i64 = 20;

/// The distance between a label box and the arc or the circle beside it.
pub const GAP: i64 = 4;

/// The least distance between the middles of two nested self-loops of one
/// node (entaxis-ui records/console-design.md D169).
pub const NEST: i64 = 12;

/// The most columns a diagram's grid has (the default grid of 0.6.x
/// `GraphSearch` has four).
pub const COLUMNS: i64 = 4;

/// What one widening adds to the pitch and the row distance while a label
/// finds no clear place.
pub const STEP: i64 = 8;

/// The most widenings: beyond them a label without a clear place is
/// refused (`label-limit`).
pub const ROUNDS: i64 = 32;

/// An edge from the node `from` to the node `to`, each the node's position
/// in the request's list, and the measured box of its label (zero by zero
/// for none).
#[derive(Clone, Debug, PartialEq)]
pub struct GraphLink {
    pub from: i64,
    pub to: i64,
    pub label: GraphLabel,
}

/// A diagram to place: the inner width offered (zero or less: none, as a
/// static page has), the number of nodes, the measured box of the node
/// labels (the largest), and the edges.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPlaceRequest {
    pub width: i64,
    pub nodes: i64,
    pub node: OptGraphLabel,
    pub links: Vec<GraphLink>,
}

/// A node placed: its cell and the centre of its circle, whose radius is
/// the layout's.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPlacedNode {
    pub cell: GraphCell,
    pub center: GraphPoint,
}

/// An edge placed: its arc (`graph_arrow`'s between two nodes, `graph_loop`'s
/// around one) and the centre of its label box.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPlacedEdge {
    pub arrow: GraphArrow,
    pub label: GraphPoint,
}

/// The rectangle that holds everything drawn: the grid with its inset on
/// each side, the circles, the arcs and the label boxes.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphBounds {
    pub x: i64,
    pub y: i64,
    pub width: i64,
    pub height: i64,
}

/// The positions of a diagram: `graph_fit`'s answer for its grid, the grid
/// drawn (the fit's layout with the pitch and row distance its labels and
/// loops need), every node and edge in the request's order, the bounds, and
/// the first link whose label finds no clear place (`label-limit`), -1 when
/// every label has one. An unsupported fit, and a label without a place,
/// leave no layout, no node, no edge and empty bounds.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPositions {
    pub fit: GraphFit,
    pub layout: GraphLayout,
    pub nodes: Vec<GraphPlacedNode>,
    pub edges: Vec<GraphPlacedEdge>,
    pub bounds: GraphBounds,
    pub unplaced: i64,
}

/// Positions or the error they are refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphPositions {
    pub error: String,
    pub value: GraphPositions,
}

/// The root of a sum of squares, which is never negative.
fn root(x: f64) -> f64 {
    let r = num::sqrt(x);
    if !r.error.is_empty() {
        panic!("diagram: a sum of squares is never negative");
    }
    r.value
}

fn origin() -> GraphPoint {
    GraphPoint { x: 0.0, y: 0.0 }
}

fn no_point(error: &str) -> CheckedGraphPoint {
    CheckedGraphPoint {
        error: error.to_string(),
        present: false,
        value: origin(),
    }
}

fn some_point(x: f64, y: f64) -> CheckedGraphPoint {
    CheckedGraphPoint {
        error: String::new(),
        present: true,
        value: GraphPoint { x, y },
    }
}

fn no_arc(error: &str) -> CheckedGraphArrow {
    CheckedGraphArrow {
        error: error.to_string(),
        present: false,
        value: GraphArrow {
            start: origin(),
            control: origin(),
            end: origin(),
            clearance: 0.0,
            marker: 0,
            stroke: 0.0,
        },
    }
}

/// A layout of zeros.
fn zero_layout() -> GraphLayout {
    GraphLayout {
        columns: 0,
        rows: 0,
        width: 0,
        height: 0,
        inset: 0,
        left: 0,
        right: 0,
        top: 0,
        bottom: 0,
        across: 0,
        down: 0,
        radius: 0,
        column_y: 0,
        row_x: 0,
    }
}

fn zero_bounds() -> GraphBounds {
    GraphBounds {
        x: 0,
        y: 0,
        width: 0,
        height: 0,
    }
}

fn refused(error: String) -> CheckedGraphPositions {
    CheckedGraphPositions {
        error,
        value: GraphPositions {
            fit: GraphFit {
                status: String::new(),
                layout: crate::graph::OptGraphLayout {
                    present: false,
                    value: zero_layout(),
                },
                room: 0,
                clearance: 0,
                reason: String::new(),
            },
            layout: zero_layout(),
            nodes: Vec::new(),
            edges: Vec::new(),
            bounds: zero_bounds(),
            unplaced: -1,
        },
    }
}

/// The arc of an edge from the node in `cell` to itself: a quadratic curve
/// that leaves the circle up and to the left, along the direction (-3/5,
/// -4/5), rises `LOOP` units above the circle at its middle, and ends three
/// units outside the circle up and to the right, as `graph_arrow` leaves an
/// end gap for the arrowhead. It is drawn as a short shaft is: marker 5,
/// stroke 2.2; its `clearance` is its height above the circle. A cell
/// outside the axes has no arc.
pub fn graph_loop(g: &GraphLayout, cell: &GraphCell) -> CheckedGraphArrow {
    let f = "graph_loop";
    let c = graph_center(g, cell.column, cell.row);
    if !c.error.is_empty() {
        return no_arc(&format!("{}(): {}", f, c.error));
    }
    if !c.present {
        return no_arc("");
    }
    let mut err = String::new();
    let gap = int::add(&mut err, f, g.radius, 3);
    let twice = int::mul(&mut err, f, 2, LOOP);
    if !err.is_empty() {
        return no_arc(&err);
    }
    let r = g.radius as f64;
    let cx = c.value.x;
    let cy = c.value.y;
    // The middle of the curve, a quarter of each end and half the control
    // point, lies r + LOOP above the centre.
    let k = 1.2 * r + twice as f64 - 1.2;
    CheckedGraphArrow {
        error: String::new(),
        present: true,
        value: GraphArrow {
            start: GraphPoint {
                x: cx - 0.6 * r,
                y: cy - 0.8 * r,
            },
            control: GraphPoint { x: cx, y: cy - k },
            end: GraphPoint {
                x: cx + 0.6 * gap as f64,
                y: cy - 0.8 * gap as f64,
            },
            clearance: LOOP as f64,
            marker: 5,
            stroke: 2.2,
        },
    }
}

/// The arc of the self-loop `nth` (from 1) of the several of the node in
/// `cell` (entaxis-ui records/console-design.md D169): the loops of a node
/// nest, the first `graph_loop`'s, each later one wider and higher. Loop
/// `nth` leaves the circle along the direction (-(3 + nth), -4), normalised,
/// so further down its left side than the one before, rises `rise` units
/// above the circle at its middle, and ends three units outside the circle
/// along (3 + nth, -4), as `graph_loop` and `graph_arrow` leave an end gap
/// for the arrowhead; the ends of the loops lie apart and above the centre.
/// It is drawn as `graph_loop`'s: marker 5, stroke 2.2; its `clearance` is
/// `rise`. A cell outside the axes has no arc.
pub fn graph_loop_nested(
    g: &GraphLayout,
    cell: &GraphCell,
    nth: i64,
    rise: i64,
) -> CheckedGraphArrow {
    let f = "graph_loop_nested";
    let c = graph_center(g, cell.column, cell.row);
    if !c.error.is_empty() {
        return no_arc(&format!("{}(): {}", f, c.error));
    }
    if !c.present {
        return no_arc("");
    }
    let mut err = String::new();
    let gap = int::add(&mut err, f, g.radius, 3);
    let across = int::add(&mut err, f, 3, nth);
    let squares = int::mul(&mut err, f, across, across);
    let squares = int::add(&mut err, f, squares, 16);
    if !err.is_empty() {
        return no_arc(&err);
    }
    let length = root(squares as f64);
    let dx = across as f64 / length;
    let dy = 4.0 / length;
    let r = g.radius as f64;
    let cx = c.value.x;
    let cy = c.value.y;
    let start = GraphPoint {
        x: cx - dx * r,
        y: cy - dy * r,
    };
    let end = GraphPoint {
        x: cx + dx * gap as f64,
        y: cy - dy * gap as f64,
    };
    // The middle of the curve, a quarter of each end and half the control
    // point, lies `rise` above the circle.
    let middle = cy - r - rise as f64;
    CheckedGraphArrow {
        error: String::new(),
        present: true,
        value: GraphArrow {
            start: start.clone(),
            control: GraphPoint {
                x: cx,
                y: 2.0 * middle - (start.y + end.y) / 2.0,
            },
            end,
            clearance: rise as f64,
            marker: 5,
            stroke: 2.2,
        },
    }
}

/// The arc of the edge from the node in `from` to another node in `to`
/// among the placed `nodes`, of which those whose flag in `loops` holds
/// have a self-loop: `graph_arrow`'s, rerouted when it crosses the circle of
/// a node it does not join (entaxis-ui records/console-design.md D127). The
/// curve's distance from the line between the two centres, at the share `t`
/// of the way from its start to its end, is `side + 2t(1 - t)(bend - side)`,
/// its ends `side` (6) units off that line, as `graph_arrow` puts them. When
/// that distance lies nearer than the radius to the distance of a node's
/// centre between the ends, the arc passes such nodes on one side: the side
/// it bends to, or the other one when it would bend up across a node with a
/// self-loop, whose arc and label lie above its circle. On that side the
/// bend grows until the curve keeps the radius and `GAP` past each node it
/// comes within the radius of. The ends, the marker, the stroke and the
/// clearance stay `graph_arrow`'s, so the arrowhead follows the curve's
/// end. A cell outside the axes has no arc.
pub fn graph_clear_arc(
    g: &GraphLayout,
    from: &GraphCell,
    to: &GraphCell,
    nodes: &[GraphPlacedNode],
    loops: &[bool],
) -> CheckedGraphArrow {
    let f = "graph_clear_arc";
    let arc = graph_arrow(g, from, to);
    if !arc.error.is_empty() {
        return no_arc(&format!("{}(): {}", f, arc.error));
    }
    if !arc.present {
        return arc;
    }
    let a = graph_center(g, from.column, from.row);
    let b = graph_center(g, to.column, to.row);
    if !a.error.is_empty() || !b.error.is_empty() {
        return no_arc(&format!("{}(): {}{}", f, a.error, b.error));
    }
    let a = a.value;
    let b = b.value;
    let dx = b.x - a.x;
    let dy = b.y - a.y;
    let d = root(dx * dx + dy * dy);
    if d == 0.0 {
        return arc;
    }
    let ux = dx / d;
    let uy = dy / d;
    let nx = -uy;
    let ny = ux;
    let r = g.radius as f64;
    let mut out = arc.value;
    let mx = (a.x + b.x) / 2.0;
    let my = (a.y + b.y) / 2.0;
    let bend = (out.control.x - mx) * nx + (out.control.y - my) * ny;
    // The curve runs from its start, the radius along the line, to its end,
    // the end gap short of the other centre.
    let first = (out.start.x - a.x) * ux + (out.start.y - a.y) * uy;
    let last = (out.end.x - a.x) * ux + (out.end.y - a.y) * uy;
    let span = last - first;
    let side = (out.start.x - a.x) * nx + (out.start.y - a.y) * ny;
    if span <= 0.0 {
        return CheckedGraphArrow {
            error: String::new(),
            present: true,
            value: out,
        };
    }
    // The share along the curve and the distance off the line of each node
    // between the ends that the arc does not join; whether the arc crosses
    // a circle, and one with a self-loop.
    let mut shares = Vec::new();
    let mut offs = Vec::new();
    let mut crossed = false;
    let mut looped = false;
    let mut k = 0;
    while k < nodes.len() {
        let n = &nodes[k];
        let joined = (n.cell.column == from.column && n.cell.row == from.row)
            || (n.cell.column == to.column && n.cell.row == to.row);
        let vx = n.center.x - a.x;
        let vy = n.center.y - a.y;
        let t = ((vx * ux + vy * uy) - first) / span;
        if !joined && t > 0.0 && t < 1.0 {
            let h = vx * nx + vy * ny;
            let off = side + 2.0 * t * (1.0 - t) * (bend - side);
            if num::abs(off - h) < r {
                crossed = true;
                if k < loops.len() && loops[k] {
                    looped = true;
                }
            }
            shares.push(t);
            offs.push(h);
        }
        k += 1;
    }
    if !crossed {
        return CheckedGraphArrow {
            error: String::new(),
            present: true,
            value: out,
        };
    }
    // The side passed: along the normal (`way` 1) or against it (-1).
    let way = if looped && ny < 0.0 { -1.0 } else { 1.0 };
    let side_w = way * side;
    let mut bend_w = way * bend;
    let clear = r + GAP as f64;
    let mut i = 0;
    while i < shares.len() {
        let t = shares[i];
        let h = way * offs[i];
        let weight = 2.0 * t * (1.0 - t);
        let off = side_w + weight * (bend_w - side_w);
        let past = off - h;
        if past < clear && past > -r {
            let need = side_w + (h + clear - side_w) / weight;
            bend_w = num::max(bend_w, need);
        }
        i += 1;
    }
    out.control = GraphPoint {
        x: mx + way * nx * bend_w,
        y: my + way * ny * bend_w,
    };
    CheckedGraphArrow {
        error: String::new(),
        present: true,
        value: out,
    }
}

/// A rectangle: its left, top, right and bottom edges.
#[derive(Clone, Debug, PartialEq)]
struct GraphBox {
    left: f64,
    top: f64,
    right: f64,
    bottom: f64,
}

/// Whether two rectangles share an area; touching ones do not.
fn overlap(a: &GraphBox, b: &GraphBox) -> bool {
    a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom
}

/// The label box `label` centred on `c`.
fn label_box(c: &GraphPoint, label: &GraphLabel) -> GraphBox {
    let half_w = label.width as f64 / 2.0;
    let half_h = label.height as f64 / 2.0;
    GraphBox {
        left: c.x - half_w,
        top: c.y - half_h,
        right: c.x + half_w,
        bottom: c.y + half_h,
    }
}

/// The box of a node: the square around its circle.
fn node_box(c: &GraphPoint, radius: f64) -> GraphBox {
    GraphBox {
        left: c.x - radius,
        top: c.y - radius,
        right: c.x + radius,
        bottom: c.y + radius,
    }
}

/// The box of the arrowhead at the end of `a`: a triangle `marker` strokes
/// long and as wide, whose tip is the arc's end and whose axis is the arc's
/// direction there, from the control point to the end.
fn head_box(a: &GraphArrow) -> GraphBox {
    let dx = a.end.x - a.control.x;
    let dy = a.end.y - a.control.y;
    let length = root(dx * dx + dy * dy);
    let ux = if length > 0.0 { dx / length } else { 1.0 };
    let uy = if length > 0.0 { dy / length } else { 0.0 };
    let size = a.marker as f64 * a.stroke;
    let bx = a.end.x - ux * size;
    let by = a.end.y - uy * size;
    let px = -uy * size / 2.0;
    let py = ux * size / 2.0;
    let xs = vec![a.end.x, bx + px, bx - px];
    let ys = vec![a.end.y, by + py, by - py];
    let mut b = GraphBox {
        left: a.end.x,
        top: a.end.y,
        right: a.end.x,
        bottom: a.end.y,
    };
    for x in &xs {
        b.left = num::min(b.left, *x);
        b.right = num::max(b.right, *x);
    }
    for y in &ys {
        b.top = num::min(b.top, *y);
        b.bottom = num::max(b.bottom, *y);
    }
    b
}

/// Whether the point `p` lies inside the box `b`, not on its edges.
fn inside(p: &GraphPoint, b: &GraphBox) -> bool {
    p.x > b.left && p.x < b.right && p.y > b.top && p.y < b.bottom
}

/// The shares t of 0 to 1 at which `a t² + b t + c` is zero.
fn shares_at_zero(a: f64, b: f64, c: f64) -> Vec<f64> {
    let mut out = Vec::new();
    let mut found = Vec::new();
    if num::abs(a) < 1e-12 {
        if num::abs(b) >= 1e-12 {
            found.push(-c / b);
        }
    } else {
        let d = b * b - 4.0 * a * c;
        if d >= 0.0 {
            let s = root(d);
            found.push((-b - s) / (2.0 * a));
            found.push((-b + s) / (2.0 * a));
        }
    }
    for t in &found {
        if *t >= 0.0 && *t <= 1.0 {
            out.push(*t);
        }
    }
    out
}

/// Whether the path of the arc `a`, its quadratic curve as wide as its
/// stroke, meets the box `b`: a point of the curve lies inside `b` grown by
/// half the stroke on each side. The curve meets the grown box when an end
/// lies inside it or the curve crosses one of its edges between the other
/// two (entaxis-ui records/console-design.md D169).
fn arc_meets(a: &GraphArrow, b: &GraphBox) -> bool {
    let half = a.stroke / 2.0;
    let g = GraphBox {
        left: b.left - half,
        top: b.top - half,
        right: b.right + half,
        bottom: b.bottom + half,
    };
    if inside(&a.start, &g) || inside(&a.end, &g) {
        return true;
    }
    // x(t) = ax t² + bx t + start.x, and y(t) the same way.
    let ax = a.start.x - 2.0 * a.control.x + a.end.x;
    let bx = 2.0 * (a.control.x - a.start.x);
    let ay = a.start.y - 2.0 * a.control.y + a.end.y;
    let by = 2.0 * (a.control.y - a.start.y);
    let sides = vec![g.left, g.right];
    for x in &sides {
        let shares = shares_at_zero(ax, bx, a.start.x - *x);
        for t in &shares {
            let y = ay * *t * *t + by * *t + a.start.y;
            if y > g.top && y < g.bottom {
                return true;
            }
        }
    }
    let rims = vec![g.top, g.bottom];
    for y in &rims {
        let shares = shares_at_zero(ay, by, a.start.y - *y);
        for t in &shares {
            let x = ax * *t * *t + bx * *t + a.start.x;
            if x > g.left && x < g.right {
                return true;
            }
        }
    }
    false
}

/// The places a label tries along its arc, in order: its middle, then
/// further out on either side (`graph_label_at`).
fn alongs() -> Vec<f64> {
    vec![0.5, 0.375, 0.625, 0.25, 0.75, 0.125, 0.875]
}

/// The centre of the label box `label` of the edge from the node in `from`
/// to the node in `to`, at the middle of its arc (`graph_label_at` at 1/2).
pub fn graph_label(
    g: &GraphLayout,
    from: &GraphCell,
    to: &GraphCell,
    label: &GraphLabel,
) -> CheckedGraphPoint {
    graph_label_at(g, from, to, label, 0.5)
}

/// The centre of the label box `label` of the edge from the node in `from`
/// to the node in `to`, beside the point of its arc at `along` (0 its start,
/// 1 its end). Between two nodes the box lies beside that point of the arc
/// `graph_arrow` gives, on the side the arc bends to (the arc's normal, which
/// is opposite for the opposite edge), `GAP` units and half the arrowhead
/// from it; around one node it lies `GAP` units above that point of the arc
/// `graph_loop` gives. A cell outside the axes has no label.
/// `graph_place` places a label beside the arc it draws, which
/// `graph_clear_arc` may bend further (`graph_label_on`).
pub fn graph_label_at(
    g: &GraphLayout,
    from: &GraphCell,
    to: &GraphCell,
    label: &GraphLabel,
    along: f64,
) -> CheckedGraphPoint {
    let f = "graph_label";
    let half_h = label.height as f64 / 2.0;
    let rest = 1.0 - along;
    let w0 = rest * rest;
    let w1 = 2.0 * rest * along;
    let w2 = along * along;
    if from.column == to.column && from.row == to.row {
        let arc = graph_loop(g, from);
        if !arc.error.is_empty() {
            return no_point(&format!("{}(): {}", f, arc.error));
        }
        if !arc.present {
            return no_point("");
        }
        let a = arc.value;
        let mx = w0 * a.start.x + w1 * a.control.x + w2 * a.end.x;
        let my = w0 * a.start.y + w1 * a.control.y + w2 * a.end.y;
        return some_point(mx, my - GAP as f64 - half_h);
    }
    let arc = graph_arrow(g, from, to);
    if !arc.error.is_empty() {
        return no_point(&format!("{}(): {}", f, arc.error));
    }
    if !arc.present {
        return no_point("");
    }
    graph_label_on(g, from, to, &arc.value, label, along)
}

/// The centre of the label box `label` beside the point at `along` of the
/// arc `a` of the edge from the node in `from` to another node in `to`, as
/// `graph_label_at` puts it beside `graph_arrow`'s arc: on the side the arc
/// bends to, along the normal of the line between the two centres, `GAP`
/// units and half the arrowhead from it.
pub fn graph_label_on(
    g: &GraphLayout,
    from: &GraphCell,
    to: &GraphCell,
    a: &GraphArrow,
    label: &GraphLabel,
    along: f64,
) -> CheckedGraphPoint {
    let f = "graph_label";
    let half_w = label.width as f64 / 2.0;
    let half_h = label.height as f64 / 2.0;
    let rest = 1.0 - along;
    let w0 = rest * rest;
    let w1 = 2.0 * rest * along;
    let w2 = along * along;
    let mut err = String::new();
    let ax = int::mul(&mut err, f, from.column, g.across);
    let ax = int::add(&mut err, f, g.left, ax);
    let ay = int::mul(&mut err, f, from.row, g.down);
    let ay = int::add(&mut err, f, g.top, ay);
    let bx = int::mul(&mut err, f, to.column, g.across);
    let bx = int::add(&mut err, f, g.left, bx);
    let by = int::mul(&mut err, f, to.row, g.down);
    let by = int::add(&mut err, f, g.top, by);
    let dx = int::sub(&mut err, f, bx, ax);
    let dy = int::sub(&mut err, f, by, ay);
    let dx2 = int::mul(&mut err, f, dx, dx);
    let dy2 = int::mul(&mut err, f, dy, dy);
    let squares = int::add(&mut err, f, dx2, dy2);
    if !err.is_empty() {
        return no_point(&err);
    }
    let d = root(squares as f64);
    // The normal the arc bends along: (-y, x) of its unit direction (x, y).
    if d == 0.0 {
        return no_point("");
    }
    let nx = -(dy as f64) / d;
    let ny = dx as f64 / d;
    let mx = w0 * a.start.x + w1 * a.control.x + w2 * a.end.x;
    let my = w0 * a.start.y + w1 * a.control.y + w2 * a.end.y;
    // Half the arrowhead, `marker` strokes wide, keeps the box off the head too.
    let head = a.marker as f64 * a.stroke / 2.0;
    let reach = half_w * num::abs(nx) + half_h * num::abs(ny) + GAP as f64 + head;
    some_point(mx + nx * reach, my + ny * reach)
}

/// A label box with a negative extent, or with exactly one zero extent.
fn bad_box(b: &GraphLabel) -> bool {
    b.width < 0 || b.height < 0 || (b.width == 0) != (b.height == 0)
}

/// The cell of the node at `index` in a grid of `columns` columns, row by
/// row, each row in the direction opposite to the one before (boustrophedon):
/// the last node of a row and the first of the next are neighbours, so a
/// chain of states stays a chain of neighbouring cells. Both are small, as
/// `graph_place` checks them against the node count.
fn cell_of(err: &mut String, index: i64, columns: i64) -> GraphCell {
    let f = "graph_place";
    let row = int::floor_div(err, f, index, columns);
    let before = int::mul(err, f, row, columns);
    let along = int::sub(err, f, index, before);
    let pairs = int::floor_div(err, f, row, 2);
    let even = int::mul(err, f, pairs, 2) == row;
    let last = int::sub(err, f, columns, 1);
    GraphCell {
        column: if even {
            along
        } else {
            int::sub(err, f, last, along)
        },
        row,
    }
}

/// The nodes and edges of a diagram on one grid, and the first link whose
/// label finds no place there (-1 when every label has one).
#[derive(Clone, Debug, PartialEq)]
struct Placement {
    nodes: Vec<GraphPlacedNode>,
    edges: Vec<GraphPlacedEdge>,
    unplaced: i64,
}

/// A placement or the error it is refused with.
#[derive(Clone, Debug, PartialEq)]
struct CheckedPlacement {
    error: String,
    value: Placement,
}

fn failed_placement(error: String) -> CheckedPlacement {
    CheckedPlacement {
        error,
        value: Placement {
            nodes: Vec::new(),
            edges: Vec::new(),
            unplaced: -1,
        },
    }
}

/// The self-loops of a request (entaxis-ui records/console-design.md D169):
/// for each link, its place among the loops of its node, from 0, and how far
/// its middle rises above the circle, -1 and 0 for an edge between two
/// nodes; and for each node, how many loops it has. A node's first loop
/// rises `LOOP`; each later one rises above the one before by `GAP` and half
/// the heights of their two labels, and by `NEST` at least, so their labels,
/// each level with the middle of its loop, lie apart.
#[derive(Clone, Debug, PartialEq)]
struct LoopPlan {
    error: String,
    nth: Vec<i64>,
    rise: Vec<i64>,
    count: Vec<i64>,
}

fn loop_plan(q: &GraphPlaceRequest) -> LoopPlan {
    let f = "graph_place";
    let mut err = String::new();
    let mut nth = Vec::new();
    let mut rise = Vec::new();
    let mut i = 0;
    while i < q.links.len() {
        let l = &q.links[i];
        let mut place = -1;
        let mut up = 0;
        if l.from == l.to {
            place = 0;
            up = LOOP;
            let mut height = 0;
            let mut j = 0;
            while j < i {
                let o = &q.links[j];
                if o.from == l.from && o.to == l.from {
                    place += 1;
                    up = rise[j];
                    height = o.label.height;
                }
                j += 1;
            }
            if place > 0 {
                let heights = int::add(&mut err, f, height, l.label.height);
                let half = int::ceil_div(&mut err, f, heights, 2);
                let apart = int::add(&mut err, f, half, GAP);
                let apart = if apart < NEST { NEST } else { apart };
                up = int::add(&mut err, f, up, apart);
            }
        }
        nth.push(place);
        rise.push(up);
        i += 1;
    }
    let mut count = Vec::new();
    let mut k = 0;
    while k < q.nodes {
        let mut loops = 0;
        for l in &q.links {
            if l.from == k && l.to == k {
                loops += 1;
            }
        }
        count.push(loops);
        k += 1;
    }
    LoopPlan {
        error: err,
        nth,
        rise,
        count,
    }
}

/// The nodes, arcs and labels of `q` on the grid `g` of `columns` columns.
/// Every node box (the square around its circle) and every arrowhead is
/// reserved first; then each label, in the links' order, takes the first of
/// its places whose box overlaps no node box, no arrowhead, no label placed
/// before it and no self-loop's path (`arc_meets`). An edge's label tries the
/// places along its arc (`alongs`), as does the label of a node's one
/// self-loop; the label of one of a node's several self-loops has one place,
/// right of all the node's loops, its circle and their arrowheads by `GAP`,
/// level with the middle of its loop (D169). A link without a label has none
/// to place. An arc between two nodes is `graph_clear_arc`'s, around the
/// circles it would cross; a node's first self-loop is `graph_loop`'s, a later
/// one `graph_loop_nested`'s.
fn place_on(q: &GraphPlaceRequest, g: &GraphLayout, columns: i64) -> CheckedPlacement {
    let f = "graph_place";
    let mut err = String::new();
    let r = g.radius as f64;
    let mut nodes = Vec::new();
    let mut reserved = Vec::new();
    let mut n = 0;
    while n < q.nodes {
        let cell = cell_of(&mut err, n, columns);
        if !err.is_empty() {
            return failed_placement(err);
        }
        let c = graph_center(g, cell.column, cell.row);
        if !c.error.is_empty() {
            return failed_placement(format!("{}(): {}", f, c.error));
        }
        reserved.push(node_box(&c.value, r));
        nodes.push(GraphPlacedNode {
            cell,
            center: c.value,
        });
        n += 1;
    }
    // Which nodes have a self-loop.
    let mut loops = Vec::new();
    let mut k = 0;
    while k < q.nodes {
        let mut looped = false;
        for l in &q.links {
            if l.from == k && l.to == k {
                looped = true;
            }
        }
        loops.push(looped);
        k += 1;
    }
    let plan = loop_plan(q);
    if !plan.error.is_empty() {
        return failed_placement(plan.error);
    }
    let mut arcs = Vec::new();
    let mut cells = Vec::new();
    // The paths of the self-loops, which no label may lie on.
    let mut loop_arcs = Vec::new();
    let mut m = 0;
    while m < q.links.len() {
        let l = &q.links[m];
        let from = cell_of(&mut err, l.from, columns);
        let to = cell_of(&mut err, l.to, columns);
        if !err.is_empty() {
            return failed_placement(err);
        }
        let arc = if l.from != l.to {
            graph_clear_arc(g, &from, &to, &nodes, &loops)
        } else if plan.nth[m] > 0 {
            graph_loop_nested(g, &from, plan.nth[m], plan.rise[m])
        } else {
            graph_loop(g, &from)
        };
        if !arc.error.is_empty() {
            return failed_placement(format!("{}(): {}", f, arc.error));
        }
        reserved.push(head_box(&arc.value));
        if l.from == l.to {
            loop_arcs.push(arc.value.clone());
        }
        arcs.push(arc.value);
        cells.push(from);
        cells.push(to);
        m += 1;
    }
    let mut edges = Vec::new();
    let mut i = 0;
    while i < q.links.len() {
        let l = &q.links[i];
        let from = &cells[2 * i];
        let to = &cells[2 * i + 1];
        let mut placed = false;
        let mut at = origin();
        let mut spots = Vec::new();
        if l.from == l.to && plan.count[l.from as usize] > 1 {
            // One of a node's several loops: right of all its loops, level
            // with the middle of this one.
            let c = &nodes[l.from as usize].center;
            let mut right = c.x + r;
            let mut j = 0;
            while j < q.links.len() {
                let o = &q.links[j];
                if o.from == l.from && o.to == l.from {
                    let h = head_box(&arcs[j]);
                    right = num::max(right, num::max(arcs[j].end.x, h.right));
                }
                j += 1;
            }
            spots.push(GraphPoint {
                x: right + GAP as f64 + l.label.width as f64 / 2.0,
                y: c.y - r - plan.rise[i] as f64,
            });
        } else {
            let candidates = alongs();
            for along in &candidates {
                let c = if l.from == l.to {
                    graph_label_at(g, from, to, &l.label, *along)
                } else {
                    graph_label_on(g, from, to, &arcs[i], &l.label, *along)
                };
                if !c.error.is_empty() {
                    return failed_placement(format!("{}(): {}", f, c.error));
                }
                spots.push(c.value);
            }
        }
        for spot in &spots {
            if l.label.width == 0 {
                at = spot.clone();
                placed = true;
                break;
            }
            let b = label_box(spot, &l.label);
            let mut clear = true;
            for other in &reserved {
                if overlap(&b, other) {
                    clear = false;
                    break;
                }
            }
            if clear {
                for a in &loop_arcs {
                    if arc_meets(a, &b) {
                        clear = false;
                        break;
                    }
                }
            }
            if clear {
                reserved.push(b);
                at = spot.clone();
                placed = true;
                break;
            }
        }
        if !placed {
            return CheckedPlacement {
                error: String::new(),
                value: Placement {
                    nodes,
                    edges,
                    unplaced: i as i64,
                },
            };
        }
        edges.push(GraphPlacedEdge {
            arrow: arcs[i].clone(),
            label: at,
        });
        i += 1;
    }
    CheckedPlacement {
        error: String::new(),
        value: Placement {
            nodes,
            edges,
            unplaced: -1,
        },
    }
}

/// The grid `g` with the pitch `across` and the row distance `down`, its
/// width and height made of them.
fn sized(g: &GraphLayout, across: i64, down: i64) -> CheckedGraphLayout {
    let f = "graph_place";
    let mut err = String::new();
    let mut out = g.clone();
    out.across = across;
    out.down = down;
    let column_gaps = int::sub(&mut err, f, g.columns, 1);
    let spans = int::mul(&mut err, f, column_gaps, across);
    let width = int::add(&mut err, f, g.left, spans);
    out.width = int::add(&mut err, f, width, g.right);
    let row_gaps = int::sub(&mut err, f, g.rows, 1);
    let spans = int::mul(&mut err, f, row_gaps, down);
    let height = int::add(&mut err, f, g.top, spans);
    out.height = int::add(&mut err, f, height, g.bottom);
    CheckedGraphLayout {
        error: err,
        value: out,
    }
}

/// The positions of the diagram `q` (see the module's summary). A link that
/// names no node or whose label is no box is refused by name; an
/// unsupported grid (`graph_fit`'s status `unsupported`, its reason
/// `invalid-extent`, `invalid-label` or `pitch-limit`) has no layout; and a
/// label that finds no place within `ROUNDS` widenings (the reason
/// `label-limit`) leaves no layout either, naming its link in `unplaced`.
pub fn graph_place(q: &GraphPlaceRequest) -> CheckedGraphPositions {
    let f = "graph_place";
    let mut err = String::new();
    let mut i = 0;
    while i < q.links.len() {
        let l = &q.links[i];
        if l.from < 0 || l.from >= q.nodes || l.to < 0 || l.to >= q.nodes {
            return refused(format!(
                "{}(): link {} joins node {} and node {}, of {} nodes",
                f, i, l.from, l.to, q.nodes
            ));
        }
        if bad_box(&l.label) {
            return refused(format!(
                "{}(): link {} has the label box {} by {}: a box is positive, or zero by zero",
                f, i, l.label.width, l.label.height
            ));
        }
        i += 1;
    }
    let columns = if q.nodes < COLUMNS { q.nodes } else { COLUMNS };
    let rows = if columns > 0 {
        int::ceil_div(&mut err, f, q.nodes, columns)
    } else {
        0
    };
    if !err.is_empty() {
        return refused(err);
    }
    let mut request = GraphRequest {
        width: q.width,
        columns,
        rows,
        node: q.node.clone(),
        column: some_label(0, 0),
        row: some_label(0, 0),
    };
    // A static page offers no width: it takes the full frame, the readable
    // optimum, whose outer width `graph_fit` then reports as `default`.
    if q.width <= 0 {
        request.width = 1;
        let limits = graph_limits(&request);
        if !limits.error.is_empty() {
            return refused(format!("{}(): {}", f, limits.error));
        }
        if limits.value.reason.is_empty() {
            let full = graph_grid(&request, &limits.value, 112, 16, 64);
            if !full.error.is_empty() {
                return refused(format!("{}(): {}", f, full.error));
            }
            let outer = int::mul(&mut err, f, 2, full.value.inset);
            request.width = int::add(&mut err, f, full.value.width, outer);
            if !err.is_empty() {
                return refused(err);
            }
        }
    }
    let fit = graph_fit(&request);
    if !fit.error.is_empty() {
        return refused(format!("{}(): {}", f, fit.error));
    }
    let fit = fit.value;
    if !fit.layout.present {
        return unplaced(fit, -1);
    }
    let g = fit.layout.value.clone();

    // The widest label of an edge between two nodes, the tallest label of
    // any edge, and how far above its circle a node's self-loops and their
    // labels reach: a node's one loop with its label above it, or its
    // several loops, whose labels lie level with their middles (D169).
    let plan = loop_plan(q);
    if !plan.error.is_empty() {
        return refused(plan.error);
    }
    let mut widest = 0;
    let mut tallest = 0;
    let mut loop_reach = 0;
    let mut loops = false;
    i = 0;
    while i < q.links.len() {
        let l = &q.links[i];
        if l.from == l.to {
            loops = true;
            let reach = if plan.count[l.from as usize] > 1 {
                let half = int::ceil_div(&mut err, f, l.label.height, 2);
                int::add(&mut err, f, plan.rise[i], half)
            } else {
                let up = int::add(&mut err, f, LOOP, GAP);
                int::add(&mut err, f, up, l.label.height)
            };
            loop_reach = loop_reach.max(reach);
        } else {
            widest = widest.max(l.label.width);
        }
        tallest = tallest.max(l.label.height);
        i += 1;
    }
    // Two neighbours in a row hold the widest label between their circles.
    let mut across = g.across;
    let mut down = g.down;
    let twice_r = int::mul(&mut err, f, 2, g.radius);
    let gaps = int::mul(&mut err, f, 2, GAP);
    if g.columns > 1 && widest > 0 {
        let need = int::add(&mut err, f, twice_r, widest);
        let need = int::add(&mut err, f, need, gaps);
        across = across.max(need);
    }
    // Two rows hold the self-loops with their labels above the lower circle,
    // and the labels the arcs of each row push towards the other.
    if g.rows > 1 {
        if loops {
            let need = int::add(&mut err, f, twice_r, loop_reach);
            let gaps = int::mul(&mut err, f, 2, GAP);
            let need = int::add(&mut err, f, need, gaps);
            down = down.max(need);
        }
        if tallest > 0 {
            // The larger bend, the gap and half the larger arrowhead (7
            // strokes of 3, rounded up) before the label.
            let reach = int::add(&mut err, f, 16 + GAP + 11, tallest);
            down = down.max(int::mul(&mut err, f, 2, reach));
        }
    }
    if !err.is_empty() {
        return refused(err);
    }

    // Place every label clear of the node boxes, the arrowheads and the
    // labels before it; while one finds no place, widen the pitch and the
    // row distance by `STEP`, at most `ROUNDS` times.
    let widens = g.columns > 1 || g.rows > 1;
    let first = sized(&g, across, down);
    if !first.error.is_empty() {
        return refused(first.error);
    }
    let mut grid = first.value;
    let p = place_on(q, &grid, columns);
    if !p.error.is_empty() {
        return refused(p.error);
    }
    let mut placement = p.value;
    let mut round = 0;
    while placement.unplaced >= 0 {
        if !widens || round >= ROUNDS {
            return unplaced(fit, placement.unplaced);
        }
        round += 1;
        let extra = int::mul(&mut err, f, round, STEP);
        let a = if g.columns > 1 {
            int::add(&mut err, f, across, extra)
        } else {
            across
        };
        let d = if g.rows > 1 {
            int::add(&mut err, f, down, extra)
        } else {
            down
        };
        if !err.is_empty() {
            return refused(err);
        }
        let trial = sized(&g, a, d);
        if !trial.error.is_empty() {
            return refused(trial.error);
        }
        let p = place_on(q, &trial.value, columns);
        if !p.error.is_empty() {
            return refused(p.error);
        }
        grid = trial.value;
        placement = p.value;
    }

    let r = grid.radius as f64;
    let mut min_x = -(grid.inset as f64);
    let mut min_y = 0.0;
    let mut max_x = (grid.width + grid.inset) as f64;
    let mut max_y = grid.height as f64;
    for n in &placement.nodes {
        min_x = num::min(min_x, n.center.x - r);
        min_y = num::min(min_y, n.center.y - r);
        max_x = num::max(max_x, n.center.x + r);
        max_y = num::max(max_y, n.center.y + r);
    }
    let mut k = 0;
    while k < placement.edges.len() {
        let e = &placement.edges[k];
        let l = &q.links[k];
        let points = vec![
            e.arrow.start.clone(),
            e.arrow.control.clone(),
            e.arrow.end.clone(),
        ];
        for p in &points {
            min_x = num::min(min_x, p.x);
            min_y = num::min(min_y, p.y);
            max_x = num::max(max_x, p.x);
            max_y = num::max(max_y, p.y);
        }
        let h = head_box(&e.arrow);
        min_x = num::min(min_x, h.left);
        min_y = num::min(min_y, h.top);
        max_x = num::max(max_x, h.right);
        max_y = num::max(max_y, h.bottom);
        if l.label.width > 0 {
            let b = label_box(&e.label, &l.label);
            min_x = num::min(min_x, b.left);
            min_y = num::min(min_y, b.top);
            max_x = num::max(max_x, b.right);
            max_y = num::max(max_y, b.bottom);
        }
        k += 1;
    }
    let x = int::ceil_of(&mut err, f, -min_x, "-min_x");
    let y = int::ceil_of(&mut err, f, -min_y, "-min_y");
    let right = int::ceil_of(&mut err, f, max_x, "max_x");
    let bottom = int::ceil_of(&mut err, f, max_y, "max_y");
    let bounds_width = int::add(&mut err, f, right, x);
    let bounds_height = int::add(&mut err, f, bottom, y);
    if !err.is_empty() {
        return refused(err);
    }
    CheckedGraphPositions {
        error: String::new(),
        value: GraphPositions {
            fit,
            layout: grid,
            nodes: placement.nodes,
            edges: placement.edges,
            bounds: GraphBounds {
                x: -x,
                y: -y,
                width: bounds_width,
                height: bounds_height,
            },
            unplaced: -1,
        },
    }
}

/// Positions without a layout: an unsupported fit (`unplaced` -1), or a
/// label without a place, the link `unplaced`.
fn unplaced(fit: GraphFit, link: i64) -> CheckedGraphPositions {
    CheckedGraphPositions {
        error: String::new(),
        value: GraphPositions {
            fit,
            layout: zero_layout(),
            nodes: Vec::new(),
            edges: Vec::new(),
            bounds: zero_bounds(),
            unplaced: link,
        },
    }
}

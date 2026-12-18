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
//! - `graph_label`: the centre of an edge's label box: beside the middle of
//!   its arc, on the side the arc bends to, so the labels of the two edges
//!   between two nodes lie on opposite sides; above the arc of a self-loop.
//! - `graph_place`: the positions of a whole diagram: the nodes in their
//!   order, row by row in at most `COLUMNS` columns, each row in the direction
//!   opposite to the one before; `graph_fit` of the grid
//!   at the offered width, or at the width of its full frame when none is
//!   offered (a static page); the pitch and the row distance widened so the
//!   widest edge label fits between two neighbours and a self-loop with its
//!   label fits between two rows; every node's centre, every edge's arc and
//!   label; and the bounds of everything drawn.
//!
//! The functions keep the rules of `graph`: every Int is an `i64` whose
//! steps are checked (`int`, org decision P-L2), and a step that would leave
//! 64 bits is refused with an error naming the function. Lists that run in
//! parallel are refused by name when they differ (P-L3): a link that names
//! no node, or a label box that is no box.

use crate::graph::{
    CheckedGraphArrow, CheckedGraphPoint, GraphArrow, GraphCell, GraphFit, GraphLabel, GraphLayout,
    GraphPoint, GraphRequest, OptGraphLabel, graph_arrow, graph_center, graph_fit, graph_grid,
    graph_limits, some_label,
};
use crate::int;
use crate::num;

/// The height of a self-loop's arc above its node's circle.
pub const LOOP: i64 = 20;

/// The distance between a label box and the arc or the circle beside it.
pub const GAP: i64 = 4;

/// The most columns a diagram's grid has (the default grid of 0.6.x
/// `GraphSearch` has four).
pub const COLUMNS: i64 = 4;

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
/// loops need), every node and edge in the request's order, and the bounds.
/// An unsupported fit has no layout, no node, no edge and empty bounds.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPositions {
    pub fit: GraphFit,
    pub layout: GraphLayout,
    pub nodes: Vec<GraphPlacedNode>,
    pub edges: Vec<GraphPlacedEdge>,
    pub bounds: GraphBounds,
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

/// The centre of the label box `label` of the edge from the node in `from`
/// to the node in `to`. Between two nodes it lies beside the middle of the
/// arc `graph_arrow` gives, on the side the arc bends to (the arc's normal,
/// which is opposite for the opposite edge), `GAP` units and half the
/// arrowhead from the middle;
/// around one node it lies `GAP` units above the middle of the arc
/// `graph_loop` gives. A cell outside the axes has no label.
pub fn graph_label(
    g: &GraphLayout,
    from: &GraphCell,
    to: &GraphCell,
    label: &GraphLabel,
) -> CheckedGraphPoint {
    let f = "graph_label";
    let half_w = label.width as f64 / 2.0;
    let half_h = label.height as f64 / 2.0;
    if from.column == to.column && from.row == to.row {
        let arc = graph_loop(g, from);
        if !arc.error.is_empty() {
            return no_point(&format!("{}(): {}", f, arc.error));
        }
        if !arc.present {
            return no_point("");
        }
        let a = arc.value;
        let mx = 0.25 * a.start.x + 0.5 * a.control.x + 0.25 * a.end.x;
        let my = 0.25 * a.start.y + 0.5 * a.control.y + 0.25 * a.end.y;
        return some_point(mx, my - GAP as f64 - half_h);
    }
    let arc = graph_arrow(g, from, to);
    if !arc.error.is_empty() {
        return no_point(&format!("{}(): {}", f, arc.error));
    }
    if !arc.present {
        return no_point("");
    }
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
    let nx = -(dy as f64) / d;
    let ny = dx as f64 / d;
    let a = arc.value;
    let mx = 0.25 * a.start.x + 0.5 * a.control.x + 0.25 * a.end.x;
    let my = 0.25 * a.start.y + 0.5 * a.control.y + 0.25 * a.end.y;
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

/// The positions of the diagram `q` (see the module's summary). A link that
/// names no node or whose label is no box is refused by name; an
/// unsupported grid (`graph_fit`'s status `unsupported`, its reason
/// `invalid-extent`, `invalid-label` or `pitch-limit`) has no layout.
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
        return CheckedGraphPositions {
            error: String::new(),
            value: GraphPositions {
                fit,
                layout: zero_layout(),
                nodes: Vec::new(),
                edges: Vec::new(),
                bounds: zero_bounds(),
            },
        };
    }
    let mut g = fit.layout.value.clone();

    // The widest label of an edge between two nodes, and the tallest label
    // of a self-loop and of any edge.
    let mut widest = 0;
    let mut tallest = 0;
    let mut tallest_loop = 0;
    let mut loops = false;
    for l in &q.links {
        if l.from == l.to {
            loops = true;
            tallest_loop = tallest_loop.max(l.label.height);
        } else {
            widest = widest.max(l.label.width);
        }
        tallest = tallest.max(l.label.height);
    }
    // Two neighbours in a row hold the widest label between their circles.
    let twice_r = int::mul(&mut err, f, 2, g.radius);
    let gaps = int::mul(&mut err, f, 2, GAP);
    if g.columns > 1 && widest > 0 {
        let need = int::add(&mut err, f, twice_r, widest);
        let need = int::add(&mut err, f, need, gaps);
        g.across = g.across.max(need);
    }
    // Two rows hold a self-loop with its label above the lower circle, and
    // the labels the arcs of each row push towards the other.
    if g.rows > 1 {
        if loops {
            let need = int::add(&mut err, f, twice_r, LOOP);
            let need = int::add(&mut err, f, need, tallest_loop);
            let gaps = int::mul(&mut err, f, 3, GAP);
            let need = int::add(&mut err, f, need, gaps);
            g.down = g.down.max(need);
        }
        if tallest > 0 {
            // The larger bend, the gap and half the larger arrowhead (7
            // strokes of 3, rounded up) before the label.
            let reach = int::add(&mut err, f, 16 + GAP + 11, tallest);
            g.down = g.down.max(int::mul(&mut err, f, 2, reach));
        }
    }
    let column_gaps = int::sub(&mut err, f, columns, 1);
    let spans = int::mul(&mut err, f, column_gaps, g.across);
    let width = int::add(&mut err, f, g.left, spans);
    g.width = int::add(&mut err, f, width, g.right);
    let row_gaps = int::sub(&mut err, f, rows, 1);
    let spans = int::mul(&mut err, f, row_gaps, g.down);
    let height = int::add(&mut err, f, g.top, spans);
    g.height = int::add(&mut err, f, height, g.bottom);
    if !err.is_empty() {
        return refused(err);
    }

    let r = g.radius as f64;
    let mut min_x = -(g.inset as f64);
    let mut min_y = 0.0;
    let mut max_x = (g.width + g.inset) as f64;
    let mut max_y = g.height as f64;
    let mut nodes = Vec::new();
    let mut n = 0;
    while n < q.nodes {
        let cell = cell_of(&mut err, n, columns);
        if !err.is_empty() {
            return refused(err);
        }
        let c = graph_center(&g, cell.column, cell.row);
        if !c.error.is_empty() {
            return refused(format!("{}(): {}", f, c.error));
        }
        min_x = num::min(min_x, c.value.x - r);
        min_y = num::min(min_y, c.value.y - r);
        max_x = num::max(max_x, c.value.x + r);
        max_y = num::max(max_y, c.value.y + r);
        nodes.push(GraphPlacedNode {
            cell,
            center: c.value,
        });
        n += 1;
    }
    let mut edges = Vec::new();
    for l in &q.links {
        let from = cell_of(&mut err, l.from, columns);
        let to = cell_of(&mut err, l.to, columns);
        if !err.is_empty() {
            return refused(err);
        }
        let arc = if l.from == l.to {
            graph_loop(&g, &from)
        } else {
            graph_arrow(&g, &from, &to)
        };
        if !arc.error.is_empty() {
            return refused(format!("{}(): {}", f, arc.error));
        }
        let label = graph_label(&g, &from, &to, &l.label);
        if !label.error.is_empty() {
            return refused(format!("{}(): {}", f, label.error));
        }
        let a = arc.value;
        let points = vec![a.start.clone(), a.control.clone(), a.end.clone()];
        for p in &points {
            min_x = num::min(min_x, p.x);
            min_y = num::min(min_y, p.y);
            max_x = num::max(max_x, p.x);
            max_y = num::max(max_y, p.y);
        }
        let half_w = l.label.width as f64 / 2.0;
        let half_h = l.label.height as f64 / 2.0;
        if l.label.width > 0 {
            min_x = num::min(min_x, label.value.x - half_w);
            min_y = num::min(min_y, label.value.y - half_h);
            max_x = num::max(max_x, label.value.x + half_w);
            max_y = num::max(max_y, label.value.y + half_h);
        }
        edges.push(GraphPlacedEdge {
            arrow: a,
            label: label.value,
        });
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
            layout: g,
            nodes,
            edges,
            bounds: GraphBounds {
                x: -x,
                y: -y,
                width: bounds_width,
                height: bounds_height,
            },
        },
    }
}

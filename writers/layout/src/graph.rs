//! `entaxis-ui-graph`: fit a labelled rectangular graph to an inline extent
//! without scaling the text or the nodes (0.6.x `0-spec/entaxis-ui-graph.spec`),
//! and its system `GraphSearch`: the bounded search over the same geometry
//! (objective `readable`) and the invariants of repeated width changes.
//!
//! Every Int stays an `i64`; a division, `1.12 * radius` and `sqrt` are float
//! operations, as in 0.6.x, before `floor` or `ceil` makes them integers. A
//! step that would leave 64 bits is refused (`int`, org decision P-L2): the
//! function returns a `Checked` record whose `error` names the function, the
//! operation and its operands, prefixed by each caller's name.

use crate::int;
use crate::num;
use crate::opt::{CheckedBool, CheckedInt, checked_int, failed_int};

/// A target's maximum measured ink box in logical units. Use zero by zero for
/// absent labels.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphLabel {
    pub width: i64,
    pub height: i64,
}

/// `GraphLabel?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptGraphLabel {
    pub present: bool,
    pub value: GraphLabel,
}

/// Width is the frame's inner offer before padding. Count all cells, including
/// labelled empty ones.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphRequest {
    pub width: i64,
    pub columns: i64,
    pub rows: i64,
    pub node: OptGraphLabel,
    pub column: OptGraphLabel,
    pub row: OptGraphLabel,
}

/// The minimum frame and separation required by the supplied labels and the
/// arrow profile.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphLimits {
    pub left: i64,
    pub right: i64,
    pub top: i64,
    pub bottom: i64,
    pub down: i64,
    pub radius: i64,
    pub column_y: i64,
    pub row_x: i64,
    pub min_pitch: i64,
    pub reason: String,
}

/// Geometry inside the drawing. The symmetric outer inset is additional to its
/// width.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphLayout {
    pub columns: i64,
    pub rows: i64,
    pub width: i64,
    pub height: i64,
    pub inset: i64,
    pub left: i64,
    pub right: i64,
    pub top: i64,
    pub bottom: i64,
    pub across: i64,
    pub down: i64,
    pub radius: i64,
    pub column_y: i64,
    pub row_x: i64,
}

/// `GraphLayout?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptGraphLayout {
    pub present: bool,
    pub value: GraphLayout,
}

/// A scroll result preserves the readable grid and reports its signed deficit
/// in room.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphFit {
    pub status: String,
    pub layout: OptGraphLayout,
    pub room: i64,
    pub clearance: i64,
    pub reason: String,
}

/// A cell index is independent of the width and survives a resize.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphCell {
    pub column: i64,
    pub row: i64,
}

/// Coordinates are relative to the upper left corner of the drawing.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphPoint {
    pub x: f64,
    pub y: f64,
}

/// A point, an absent one (`present` false), or the error it is refused
/// with (`error` empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphPoint {
    pub error: String,
    pub present: bool,
    pub value: GraphPoint,
}

/// A quadratic curve. The marker size is a multiple of the stroke at the
/// arrowhead.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphArrow {
    pub start: GraphPoint,
    pub control: GraphPoint,
    pub end: GraphPoint,
    pub clearance: f64,
    pub marker: i64,
    pub stroke: f64,
}

/// An arrow, an absent one (`present` false), or the error it is refused
/// with (`error` empty otherwise).
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphArrow {
    pub error: String,
    pub present: bool,
    pub value: GraphArrow,
}

/// The params of the system `GraphSearch`.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphParams {
    pub width: i64,
    pub columns: i64,
    pub rows: i64,
    pub node: GraphLabel,
    pub column: GraphLabel,
    pub row: GraphLabel,
    pub across: i64,
    pub inset: i64,
    pub margin: i64,
}

/// The measures of the system `GraphSearch`.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphMeasures {
    pub room: i64,
    pub clearance: i64,
    pub pitch: i64,
    pub rank: i64,
    pub selected: i64,
    pub feasible: i64,
}

/// One candidate of the objective `readable`: its varied params, its value
/// (`measures.rank`), whether it is feasible, and its measures.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphCandidate {
    pub across: i64,
    pub inset: i64,
    pub margin: i64,
    pub value: i64,
    pub feasible: bool,
    pub measures: GraphMeasures,
}

/// `GraphCandidate?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptGraphCandidate {
    pub present: bool,
    pub value: GraphCandidate,
}

/// The grid search of the objective `readable`: the number of candidates and
/// of feasible ones, the best feasible candidate (absent when none is), and
/// every candidate in grid order.
#[derive(Clone, Debug, PartialEq)]
pub struct GraphOptimum {
    pub candidates: i64,
    pub feasible: i64,
    pub best: OptGraphCandidate,
    pub rows: Vec<GraphCandidate>,
}

/// Limits or the error they are refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphLimits {
    pub error: String,
    pub value: GraphLimits,
}

/// A layout or the error it is refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphLayout {
    pub error: String,
    pub value: GraphLayout,
}

/// A fit or the error it is refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphFit {
    pub error: String,
    pub value: GraphFit,
}

/// Measures or the error they are refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphMeasures {
    pub error: String,
    pub value: GraphMeasures,
}

/// A search or the error a run is refused with.
#[derive(Clone, Debug, PartialEq)]
pub struct CheckedGraphOptimum {
    pub error: String,
    pub value: GraphOptimum,
}

/// A present label.
pub fn some_label(width: i64, height: i64) -> OptGraphLabel {
    OptGraphLabel {
        present: true,
        value: GraphLabel { width, height },
    }
}

/// An absent label.
pub fn no_label() -> OptGraphLabel {
    OptGraphLabel {
        present: false,
        value: GraphLabel {
            width: 0,
            height: 0,
        },
    }
}

/// `default(label, {width, height})`.
fn label_or(label: &OptGraphLabel, width: i64, height: i64) -> GraphLabel {
    if label.present {
        label.value.clone()
    } else {
        GraphLabel { width, height }
    }
}

/// The root of an exact square sum, which is never negative.
fn root(x: f64) -> f64 {
    let r = num::sqrt(x);
    if !r.error.is_empty() {
        panic!("graph: a square sum is never negative");
    }
    r.value
}

/// A label with a negative extent, or with exactly one zero extent.
fn bad_label(b: &GraphLabel) -> bool {
    b.width < 0 || b.height < 0 || (b.width == 0) != (b.height == 0)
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

/// An absent layout.
fn no_layout() -> OptGraphLayout {
    OptGraphLayout {
        present: false,
        value: zero_layout(),
    }
}

/// Limits of zeros.
fn zero_limits() -> GraphLimits {
    GraphLimits {
        left: 0,
        right: 0,
        top: 0,
        bottom: 0,
        down: 0,
        radius: 0,
        column_y: 0,
        row_x: 0,
        min_pitch: 0,
        reason: String::new(),
    }
}

/// A fit refused with `error`.
fn refused_fit(error: &str) -> CheckedGraphFit {
    CheckedGraphFit {
        error: error.to_string(),
        value: GraphFit {
            status: String::new(),
            layout: no_layout(),
            room: 0,
            clearance: 0,
            reason: String::new(),
        },
    }
}

/// A point of zeros.
fn origin() -> GraphPoint {
    GraphPoint { x: 0.0, y: 0.0 }
}

/// An absent arrow, or one refused with `error`.
fn no_arrow(error: &str) -> CheckedGraphArrow {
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

/// A known answer.
fn verdict(value: bool) -> CheckedBool {
    CheckedBool {
        error: String::new(),
        value,
    }
}

/// An answer refused with `error`.
fn refused_bool(error: String) -> CheckedBool {
    CheckedBool {
        error,
        value: false,
    }
}

/// Measures refused with `error`.
fn refused_measures(error: String) -> CheckedGraphMeasures {
    CheckedGraphMeasures {
        error,
        value: zero_measures(),
    }
}

/// Measures of zeros.
fn zero_measures() -> GraphMeasures {
    GraphMeasures {
        room: 0,
        clearance: 0,
        pitch: 0,
        rank: 0,
        selected: 0,
        feasible: 0,
    }
}

/// Reserve three units around each node label, a focus ring and four units
/// between ticks. The short arrow needs a shaft of 17 units after its
/// three-unit end gap.
pub fn graph_limits(q: &GraphRequest) -> CheckedGraphLimits {
    let f = "graph_limits";
    let mut err = String::new();
    let node = label_or(&q.node, 26, 14);
    let col = label_or(&q.column, 14, 14);
    let row = label_or(&q.row, 14, 14);
    let w2 = int::mul(&mut err, f, node.width, node.width);
    let h2 = int::mul(&mut err, f, node.height, node.height);
    let squares = int::add(&mut err, f, w2, h2);
    if !err.is_empty() {
        return CheckedGraphLimits {
            error: err,
            value: zero_limits(),
        };
    }
    let half = int::ceil_of(&mut err, f, root(squares as f64) / 2.0, "sqrt(...) / 2");
    let radius = int::add(&mut err, f, half, 3).max(21);
    let ring = int::ceil_of(&mut err, f, 1.12 * radius as f64, "1.12 * radius");
    let ring = int::add(&mut err, f, ring, 2);
    let x = int::ceil_div(&mut err, f, row.width, 2);
    let x = int::add(&mut err, f, x, 4).max(18);
    let y = int::ceil_div(&mut err, f, col.height, 2);
    let y = int::add(&mut err, f, y, 4).max(17);
    let half_width = int::ceil_div(&mut err, f, col.width, 2);
    let horizontal = ring.max(half_width);
    let half_height = int::ceil_div(&mut err, f, row.height, 2);
    let vertical = ring.max(half_height);
    let pitch = if q.columns == 1 {
        56
    } else {
        let d = int::mul(&mut err, f, 2, radius);
        let d = int::add(&mut err, f, d, 20);
        let label = int::add(&mut err, f, col.width, 4);
        d.max(label)
    };
    let reason = if q.width <= 0 || q.columns <= 0 || q.rows <= 0 {
        "invalid-extent"
    } else if bad_label(&node) || bad_label(&col) || bad_label(&row) {
        "invalid-label"
    } else if pitch > 112 {
        "pitch-limit"
    } else {
        ""
    };
    let half_row = int::ceil_div(&mut err, f, row.width, 2);
    let left = int::add(&mut err, f, x, half_row);
    let left = int::add(&mut err, f, left, horizontal);
    let left = int::add(&mut err, f, left, 4).max(56);
    let right = int::add(&mut err, f, horizontal, 2).max(28);
    let half_column = int::ceil_div(&mut err, f, col.height, 2);
    let top = int::add(&mut err, f, y, half_column);
    let top = int::add(&mut err, f, top, vertical);
    let top = int::add(&mut err, f, top, 4).max(56);
    let bottom = int::add(&mut err, f, vertical, 2).max(44);
    let down = int::mul(&mut err, f, 2, radius);
    let down = int::add(&mut err, f, down, 20);
    let label = int::add(&mut err, f, row.height, 4);
    let down = down.max(label).max(92);
    let min_pitch = int::ceil_div(&mut err, f, pitch, 2);
    let min_pitch = int::mul(&mut err, f, 2, min_pitch);
    if !err.is_empty() {
        return CheckedGraphLimits {
            error: err,
            value: zero_limits(),
        };
    }
    CheckedGraphLimits {
        error: String::new(),
        value: GraphLimits {
            left,
            right,
            top,
            bottom,
            down,
            radius,
            column_y: y,
            row_x: x,
            min_pitch,
            reason: reason.to_string(),
        },
    }
}

/// The full frame has balanced margins. Compact trials may spend the extra
/// space on pitch.
pub fn graph_grid(
    q: &GraphRequest,
    m: &GraphLimits,
    across: i64,
    inset: i64,
    margin: i64,
) -> CheckedGraphLayout {
    let f = "graph_grid";
    let mut err = String::new();
    let left = int::add(&mut err, f, m.left, margin);
    let left = int::sub(&mut err, f, left, 56);
    let right = if across == 112 && inset == 16 && margin == 64 {
        m.right.max(64)
    } else {
        m.right
    };
    let gaps = int::sub(&mut err, f, q.columns, 1);
    let gaps = int::mul(&mut err, f, gaps, across);
    let width = int::add(&mut err, f, left, gaps);
    let width = int::add(&mut err, f, width, right);
    let downs = int::sub(&mut err, f, q.rows, 1);
    let downs = int::mul(&mut err, f, downs, m.down);
    let height = int::add(&mut err, f, m.top, downs);
    let height = int::add(&mut err, f, height, m.bottom);
    if !err.is_empty() {
        return CheckedGraphLayout {
            error: err,
            value: zero_layout(),
        };
    }
    CheckedGraphLayout {
        error: String::new(),
        value: GraphLayout {
            columns: q.columns,
            rows: q.rows,
            width,
            height,
            inset,
            left,
            right,
            top: m.top,
            bottom: m.bottom,
            across,
            down: m.down,
            radius: m.radius,
            column_y: m.column_y,
            row_x: m.row_x,
        },
    }
}

/// Shortest axial shaft available to a neighbour. A solitary cell has no
/// shaft.
pub fn graph_clearance(g: &GraphLayout) -> CheckedInt {
    if g.columns == 1 && g.rows == 1 {
        return checked_int(0);
    }
    let f = "graph_clearance";
    let mut err = String::new();
    let distance = if g.columns == 1 {
        g.down
    } else if g.rows == 1 {
        g.across
    } else {
        g.across.min(g.down)
    };
    let twice = int::mul(&mut err, f, 2, g.radius);
    let shaft = int::sub(&mut err, f, distance, twice);
    let shaft = int::sub(&mut err, f, shaft, 3);
    if !err.is_empty() {
        return failed_int(&err);
    }
    checked_int(shaft)
}

/// The full frame wins whenever it fits. Otherwise maximize pitch, then inset,
/// then spare room. For fixed pitch the smallest margins admit every feasible
/// inset. Each pitch step consumes two units per column gap. Each inset step
/// consumes eight units across the pair. Solve those bounds directly so a
/// resize costs the same for any grid. GraphSearch enumerates the independent
/// grid.
pub fn graph_fit(q: &GraphRequest) -> CheckedGraphFit {
    let f = "graph_fit";
    let mut err = String::new();
    let limits = graph_limits(q);
    if !limits.error.is_empty() {
        return refused_fit(&format!("graph_fit(): {}", limits.error));
    }
    let m = limits.value;
    if !m.reason.is_empty() {
        return CheckedGraphFit {
            error: String::new(),
            value: GraphFit {
                status: "unsupported".to_string(),
                layout: no_layout(),
                room: 0,
                clearance: 0,
                reason: m.reason,
            },
        };
    }
    let full = graph_grid(q, &m, 112, 16, 64);
    if !full.error.is_empty() {
        return refused_fit(&format!("graph_fit(): {}", full.error));
    }
    let full = full.value;
    let outer = int::mul(&mut err, f, 2, full.inset);
    let outer = int::add(&mut err, f, full.width, outer);
    let wide = outer <= q.width;
    let span = int::sub(&mut err, f, q.width, m.left);
    let span = int::sub(&mut err, f, span, m.right);
    let pitch = if q.columns == 1 {
        112
    } else {
        let free = int::sub(&mut err, f, span, 8);
        let gaps = int::sub(&mut err, f, q.columns, 1);
        let gaps = int::mul(&mut err, f, 2, gaps);
        let step = int::floor_div(&mut err, f, free, gaps);
        int::mul(&mut err, f, 2, step)
    };
    let across = m.min_pitch.max(pitch.min(112));
    let gaps = int::sub(&mut err, f, q.columns, 1);
    let used = int::mul(&mut err, f, gaps, across);
    let spare = int::sub(&mut err, f, span, used);
    let quarter = int::floor_div(&mut err, f, spare, 8);
    let inset = int::mul(&mut err, f, 4, quarter).min(16).max(4);
    if !err.is_empty() {
        return refused_fit(&err);
    }
    let g = if wide {
        full
    } else {
        let compact = graph_grid(q, &m, across, inset, 56);
        if !compact.error.is_empty() {
            return refused_fit(&format!("graph_fit(): {}", compact.error));
        }
        compact.value
    };
    let room = int::sub(&mut err, f, q.width, g.width);
    let twice = int::mul(&mut err, f, 2, g.inset);
    let room = int::sub(&mut err, f, room, twice);
    if !err.is_empty() {
        return refused_fit(&err);
    }
    let status = if wide {
        "default"
    } else if room >= 0 {
        "fit"
    } else {
        "scroll"
    };
    let clearance = graph_clearance(&g);
    if !clearance.error.is_empty() {
        return refused_fit(&format!("graph_fit(): {}", clearance.error));
    }
    CheckedGraphFit {
        error: String::new(),
        value: GraphFit {
            status: status.to_string(),
            layout: OptGraphLayout {
                present: true,
                value: g,
            },
            room,
            clearance: clearance.value,
            reason: if room < 0 {
                "insufficient-width".to_string()
            } else {
                String::new()
            },
        },
    }
}

/// Do not project a cell outside the declared axes.
pub fn graph_center(g: &GraphLayout, column: i64, row: i64) -> CheckedGraphPoint {
    if column < 0 || column >= g.columns || row < 0 || row >= g.rows {
        return CheckedGraphPoint {
            error: String::new(),
            present: false,
            value: origin(),
        };
    }
    let f = "graph_center";
    let mut err = String::new();
    let x = int::mul(&mut err, f, column, g.across);
    let x = int::add(&mut err, f, g.left, x);
    let y = int::mul(&mut err, f, row, g.down);
    let y = int::add(&mut err, f, g.top, y);
    if !err.is_empty() {
        return CheckedGraphPoint {
            error: err,
            present: false,
            value: origin(),
        };
    }
    CheckedGraphPoint {
        error: String::new(),
        present: true,
        value: GraphPoint {
            x: x as f64,
            y: y as f64,
        },
    }
}

/// Opposite directions use opposite normals. Invalid endpoints and self-loops
/// have no such arc. The centers are integers, as in 0.6.x, until the
/// arithmetic turns to floats.
pub fn graph_arrow(g: &GraphLayout, from: &GraphCell, to: &GraphCell) -> CheckedGraphArrow {
    let f = "graph_arrow";
    let a = graph_center(g, from.column, from.row);
    if !a.error.is_empty() {
        return no_arrow(&format!("graph_arrow(): {}", a.error));
    }
    let b = graph_center(g, to.column, to.row);
    if !b.error.is_empty() {
        return no_arrow(&format!("graph_arrow(): {}", b.error));
    }
    if !a.present || !b.present {
        return no_arrow("");
    }
    let ax = g.left + from.column * g.across;
    let ay = g.top + from.row * g.down;
    let bx = g.left + to.column * g.across;
    let by = g.top + to.row * g.down;
    if ax == bx && ay == by {
        return no_arrow("");
    }
    let mut err = String::new();
    let dx = int::sub(&mut err, f, bx, ax);
    let dy = int::sub(&mut err, f, by, ay);
    let dx2 = int::mul(&mut err, f, dx, dx);
    let dy2 = int::mul(&mut err, f, dy, dy);
    let squares = int::add(&mut err, f, dx2, dy2);
    let twice = int::mul(&mut err, f, 2, g.radius);
    let sum_x = int::add(&mut err, f, ax, bx);
    let sum_y = int::add(&mut err, f, ay, by);
    let end_gap = int::add(&mut err, f, g.radius, 3);
    if !err.is_empty() {
        return no_arrow(&err);
    }
    let d = root(squares as f64);
    let x = dx as f64 / d;
    let y = dy as f64 / d;
    let radius = g.radius as f64;
    let shaft = d - twice as f64 - 3.0;
    let bend = if shaft < 27.0 { 8.0 } else { 16.0 };
    let end_gap = end_gap as f64;
    CheckedGraphArrow {
        error: String::new(),
        present: true,
        value: GraphArrow {
            start: GraphPoint {
                x: ax as f64 + x * radius - y * 6.0,
                y: ay as f64 + y * radius + x * 6.0,
            },
            control: GraphPoint {
                x: sum_x as f64 / 2.0 - y * bend,
                y: sum_y as f64 / 2.0 + x * bend,
            },
            end: GraphPoint {
                x: bx as f64 - x * end_gap - y * 6.0,
                y: by as f64 - y * end_gap + x * 6.0,
            },
            clearance: shaft,
            marker: if shaft < 27.0 { 5 } else { 7 },
            stroke: if shaft < 27.0 { 2.2 } else { 3.0 },
        },
    }
}

/// One pitch unit outranks every tie breaker. The full frame wins the
/// remaining tie at 112.
pub fn graph_rank(across: i64, inset: i64, margin: i64) -> CheckedInt {
    let f = "graph_rank";
    let mut err = String::new();
    let preference = if across == 112 && inset == 16 && margin == 64 {
        15
    } else {
        let i = int::floor_div(&mut err, f, inset, 4);
        let i = int::mul(&mut err, f, 3, i);
        let m = int::sub(&mut err, f, 64, margin);
        let m = int::floor_div(&mut err, f, m, 4);
        int::add(&mut err, f, i, m)
    };
    let rank = int::mul(&mut err, f, 16, across);
    let rank = int::add(&mut err, f, rank, preference);
    if !err.is_empty() {
        return failed_int(&err);
    }
    checked_int(rank)
}

/// The default params of `GraphSearch`.
pub fn graph_search_params() -> GraphParams {
    GraphParams {
        width: 278,
        columns: 4,
        rows: 3,
        node: GraphLabel {
            width: 26,
            height: 14,
        },
        column: GraphLabel {
            width: 14,
            height: 14,
        },
        row: GraphLabel {
            width: 14,
            height: 14,
        },
        across: 112,
        inset: 16,
        margin: 64,
    }
}

/// `let request` of `GraphSearch` in the state `offer`.
pub fn graph_search_request(p: &GraphParams, offer: i64) -> GraphRequest {
    GraphRequest {
        width: offer,
        columns: p.columns,
        rows: p.rows,
        node: some_label(p.node.width, p.node.height),
        column: some_label(p.column.width, p.column.height),
        row: some_label(p.row.width, p.row.height),
    }
}

/// The five invariants of `GraphSearch` in the state `offer`.
pub fn graph_search_invariants(p: &GraphParams, offer: i64) -> CheckedBool {
    let f = "graph_search_invariants";
    let request = graph_search_request(p, offer);
    let bounds = graph_limits(&request);
    if !bounds.error.is_empty() {
        return refused_bool(format!("{}(): {}", f, bounds.error));
    }
    let bounds = bounds.value;
    let result = graph_fit(&request);
    if !result.error.is_empty() {
        return refused_bool(format!("{}(): {}", f, result.error));
    }
    let result = result.value;
    let present = result.layout.present;
    if (result.status == "unsupported") != !present {
        return verdict(false);
    }
    if !present {
        return verdict(true);
    }
    let g = &result.layout.value;
    let mut err = String::new();
    let twice = int::mul(&mut err, f, 2, g.inset);
    let total = int::add(&mut err, f, g.width, twice);
    let total = int::add(&mut err, f, total, result.room);
    if !err.is_empty() {
        return refused_bool(err);
    }
    verdict(
        (result.status == "scroll") == (result.room < 0)
            && offer == total
            && ((g.columns == 1 && g.rows == 1) || result.clearance >= 17)
            && g.left >= bounds.left
            && g.right >= bounds.right
            && g.across >= bounds.min_pitch
            && g.down >= bounds.down,
    )
}

/// The measures of `GraphSearch` in the state `offer`.
pub fn graph_search_measures(p: &GraphParams, offer: i64) -> CheckedGraphMeasures {
    let f = "graph_search_measures";
    let request = graph_search_request(p, offer);
    let bounds = graph_limits(&request);
    if !bounds.error.is_empty() {
        return refused_measures(format!("{}(): {}", f, bounds.error));
    }
    let bounds = bounds.value;
    let trial = graph_grid(&request, &bounds, p.across, p.inset, p.margin);
    if !trial.error.is_empty() {
        return refused_measures(format!("{}(): {}", f, trial.error));
    }
    let trial = trial.value;
    let result = graph_fit(&request);
    if !result.error.is_empty() {
        return refused_measures(format!("{}(): {}", f, result.error));
    }
    let result = result.value;
    let mut err = String::new();
    let twice = int::mul(&mut err, f, 2, trial.inset);
    let room = int::sub(&mut err, f, offer, trial.width);
    let room = int::sub(&mut err, f, room, twice);
    if !err.is_empty() {
        return refused_measures(err);
    }
    let clearance = graph_clearance(&trial);
    if !clearance.error.is_empty() {
        return refused_measures(format!("{}(): {}", f, clearance.error));
    }
    let rank = graph_rank(p.across, p.inset, p.margin);
    if !rank.error.is_empty() {
        return refused_measures(format!("{}(): {}", f, rank.error));
    }
    let g = &result.layout.value;
    let selected = if !result.layout.present || result.room < 0 {
        -1
    } else {
        let margin = int::sub(&mut err, f, g.left, bounds.left);
        let margin = int::add(&mut err, f, margin, 56);
        if !err.is_empty() {
            return refused_measures(err);
        }
        let r = graph_rank(g.across, g.inset, margin);
        if !r.error.is_empty() {
            return refused_measures(format!("{}(): {}", f, r.error));
        }
        r.value
    };
    let outer = int::add(&mut err, f, trial.width, twice);
    if !err.is_empty() {
        return refused_measures(err);
    }
    let feasible = bounds.reason.is_empty() && trial.across >= bounds.min_pitch && outer <= offer;
    CheckedGraphMeasures {
        error: String::new(),
        value: GraphMeasures {
            room,
            clearance: clearance.value,
            pitch: trial.across,
            rank: rank.value,
            selected,
            feasible: if feasible { 1 } else { 0 },
        },
    }
}

/// The objective `readable` of `GraphSearch`: run the scenario `projection`
/// (the state `offer` is `params.width`) for every `across` from 56 to 112 by
/// 2, `inset` from 4 to 16 by 4 and `margin` from 56 to 64 by 4, the first key
/// changing slowest, and maximize `measures.rank` subject to
/// `measures.feasible == 1` and the invariants. The best is the first feasible
/// candidate of greatest value in that order. A run that is refused refuses
/// the search.
pub fn graph_search_readable(p: &GraphParams) -> CheckedGraphOptimum {
    let f = "graph_search_readable";
    let empty = GraphOptimum {
        candidates: 0,
        feasible: 0,
        best: no_candidate(),
        rows: Vec::new(),
    };
    let invariants = graph_search_invariants(p, p.width);
    if !invariants.error.is_empty() {
        return CheckedGraphOptimum {
            error: format!("{}(): {}", f, invariants.error),
            value: empty,
        };
    }
    let mut rows = Vec::new();
    let mut feasible = 0;
    let mut found = false;
    let mut best = 0;
    let mut best_value = 0;
    let mut across = 56;
    while across <= 112 {
        let mut inset = 4;
        while inset <= 16 {
            let mut margin = 56;
            while margin <= 64 {
                let mut trial = p.clone();
                trial.across = across;
                trial.inset = inset;
                trial.margin = margin;
                let measured = graph_search_measures(&trial, trial.width);
                if !measured.error.is_empty() {
                    return CheckedGraphOptimum {
                        error: format!("{}(): {}", f, measured.error),
                        value: empty,
                    };
                }
                let measures = measured.value;
                let candidate = GraphCandidate {
                    across,
                    inset,
                    margin,
                    value: measures.rank,
                    feasible: invariants.value && measures.feasible == 1,
                    measures,
                };
                if candidate.feasible {
                    feasible += 1;
                    if !found || candidate.value > best_value {
                        best = rows.len() as i64;
                        best_value = candidate.value;
                        found = true;
                    }
                }
                rows.push(candidate);
                margin += 4;
            }
            inset += 4;
        }
        across += 2;
    }
    let best = if found {
        OptGraphCandidate {
            present: true,
            value: rows[best as usize].clone(),
        }
    } else {
        no_candidate()
    };
    CheckedGraphOptimum {
        error: String::new(),
        value: GraphOptimum {
            candidates: rows.len() as i64,
            feasible,
            best,
            rows,
        },
    }
}

/// No candidate.
fn no_candidate() -> OptGraphCandidate {
    OptGraphCandidate {
        present: false,
        value: GraphCandidate {
            across: 0,
            inset: 0,
            margin: 0,
            value: 0,
            feasible: false,
            measures: zero_measures(),
        },
    }
}

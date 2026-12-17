//! `entaxis-ui-graph`: fit a labelled rectangular graph to an inline extent
//! without scaling the text or the nodes (0.6.x `0-spec/entaxis-ui-graph.spec`),
//! and its system `GraphSearch`: the bounded search over the same geometry
//! (objective `readable`) and the invariants of repeated width changes.
//!
//! Every Int stays an `i64`; a division, `1.12 * radius` and `sqrt` are float
//! operations, as in 0.6.x, before `floor` or `ceil` makes them integers.

use crate::num;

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

/// `GraphPoint?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptGraphPoint {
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

/// `GraphArrow?`.
#[derive(Clone, Debug, PartialEq)]
pub struct OptGraphArrow {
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

/// `ceil(a / b)` with a float division.
fn ceil_quotient(a: i64, b: i64) -> i64 {
    if b == 0 {
        panic!("division by zero");
    }
    num::ceil(a as f64 / b as f64) as i64
}

/// `floor(a / b)` with a float division.
fn floor_quotient(a: i64, b: i64) -> i64 {
    if b == 0 {
        panic!("division by zero");
    }
    num::floor(a as f64 / b as f64) as i64
}

/// `a * a + b * b` as 0.6.x computes it before `sqrt` reads it as a float:
/// its integers are exact up to 2^64 - 1, and a square or a sum beyond that is
/// computed in floats instead.
fn square_sum(a: i64, b: i64) -> f64 {
    let small_a = a >= -4294967295 && a <= 4294967295;
    let small_b = b >= -4294967295 && b <= 4294967295;
    let ua = if !small_a {
        0
    } else if a < 0 {
        (-a) as u64
    } else {
        a as u64
    };
    let ub = if !small_b {
        0
    } else if b < 0 {
        (-b) as u64
    } else {
        b as u64
    };
    let sa = ua * ua;
    let sb = ub * ub;
    if small_a && small_b && sa <= 18446744073709551615 - sb {
        return (sa + sb) as f64;
    }
    let fa = if small_a {
        sa as f64
    } else {
        (a as f64) * (a as f64)
    };
    let fb = if small_b {
        sb as f64
    } else {
        (b as f64) * (b as f64)
    };
    fa + fb
}

/// The root of a square sum, which is never negative.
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

/// An absent layout.
fn no_layout() -> OptGraphLayout {
    OptGraphLayout {
        present: false,
        value: GraphLayout {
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
        },
    }
}

/// Reserve three units around each node label, a focus ring and four units
/// between ticks. The short arrow needs a shaft of 17 units after its
/// three-unit end gap.
pub fn graph_limits(q: &GraphRequest) -> GraphLimits {
    let node = label_or(&q.node, 26, 14);
    let col = label_or(&q.column, 14, 14);
    let row = label_or(&q.row, 14, 14);
    let diagonal = root(square_sum(node.width, node.height));
    let radius = (num::ceil(diagonal / 2.0) as i64 + 3).max(21);
    let ring = num::ceil(1.12 * radius as f64) as i64 + 2;
    let x = (ceil_quotient(row.width, 2) + 4).max(18);
    let y = (ceil_quotient(col.height, 2) + 4).max(17);
    let horizontal = ring.max(ceil_quotient(col.width, 2));
    let vertical = ring.max(ceil_quotient(row.height, 2));
    let pitch = if q.columns == 1 {
        56
    } else {
        (2 * radius + 20).max(col.width + 4)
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
    GraphLimits {
        left: (x + ceil_quotient(row.width, 2) + horizontal + 4).max(56),
        right: (horizontal + 2).max(28),
        top: (y + ceil_quotient(col.height, 2) + vertical + 4).max(56),
        bottom: (vertical + 2).max(44),
        down: (2 * radius + 20).max(row.height + 4).max(92),
        radius,
        column_y: y,
        row_x: x,
        min_pitch: 2 * ceil_quotient(pitch, 2),
        reason: reason.to_string(),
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
) -> GraphLayout {
    let left = m.left + margin - 56;
    let right = if across == 112 && inset == 16 && margin == 64 {
        m.right.max(64)
    } else {
        m.right
    };
    GraphLayout {
        columns: q.columns,
        rows: q.rows,
        width: left + (q.columns - 1) * across + right,
        height: m.top + (q.rows - 1) * m.down + m.bottom,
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
    }
}

/// Shortest axial shaft available to a neighbour. A solitary cell has no
/// shaft.
pub fn graph_clearance(g: &GraphLayout) -> i64 {
    if g.columns == 1 && g.rows == 1 {
        return 0;
    }
    let distance = if g.columns == 1 {
        g.down
    } else if g.rows == 1 {
        g.across
    } else {
        g.across.min(g.down)
    };
    distance - 2 * g.radius - 3
}

/// The full frame wins whenever it fits. Otherwise maximize pitch, then inset,
/// then spare room. For fixed pitch the smallest margins admit every feasible
/// inset. Each pitch step consumes two units per column gap. Each inset step
/// consumes eight units across the pair. Solve those bounds directly so a
/// resize costs the same for any grid. GraphSearch enumerates the independent
/// grid.
pub fn graph_fit(q: &GraphRequest) -> GraphFit {
    let m = graph_limits(q);
    if !m.reason.is_empty() {
        return GraphFit {
            status: "unsupported".to_string(),
            layout: no_layout(),
            room: 0,
            clearance: 0,
            reason: m.reason,
        };
    }
    let full = graph_grid(q, &m, 112, 16, 64);
    let wide = full.width + 2 * full.inset <= q.width;
    let span = q.width - m.left - m.right;
    let pitch = if q.columns == 1 {
        112
    } else {
        2 * floor_quotient(span - 8, 2 * (q.columns - 1))
    };
    let across = m.min_pitch.max(pitch.min(112));
    let inset = (4 * floor_quotient(span - (q.columns - 1) * across, 8))
        .min(16)
        .max(4);
    let g = if wide {
        full
    } else {
        graph_grid(q, &m, across, inset, 56)
    };
    let room = q.width - g.width - 2 * g.inset;
    let status = if wide {
        "default"
    } else if room >= 0 {
        "fit"
    } else {
        "scroll"
    };
    let clearance = graph_clearance(&g);
    GraphFit {
        status: status.to_string(),
        layout: OptGraphLayout {
            present: true,
            value: g,
        },
        room,
        clearance,
        reason: if room < 0 {
            "insufficient-width".to_string()
        } else {
            String::new()
        },
    }
}

/// Do not project a cell outside the declared axes.
pub fn graph_center(g: &GraphLayout, column: i64, row: i64) -> OptGraphPoint {
    if column < 0 || column >= g.columns || row < 0 || row >= g.rows {
        return OptGraphPoint {
            present: false,
            value: GraphPoint { x: 0.0, y: 0.0 },
        };
    }
    OptGraphPoint {
        present: true,
        value: GraphPoint {
            x: (g.left + column * g.across) as f64,
            y: (g.top + row * g.down) as f64,
        },
    }
}

/// Opposite directions use opposite normals. Invalid endpoints and self-loops
/// have no such arc. The centers are integers, as in 0.6.x, until the
/// arithmetic turns to floats.
pub fn graph_arrow(g: &GraphLayout, from: &GraphCell, to: &GraphCell) -> OptGraphArrow {
    let a = graph_center(g, from.column, from.row);
    let b = graph_center(g, to.column, to.row);
    let inside = a.present && b.present;
    let ax = if inside {
        g.left + from.column * g.across
    } else {
        0
    };
    let ay = if inside { g.top + from.row * g.down } else { 0 };
    let bx = if inside {
        g.left + to.column * g.across
    } else {
        0
    };
    let by = if inside { g.top + to.row * g.down } else { 0 };
    if !inside || (ax == bx && ay == by) {
        let origin = GraphPoint { x: 0.0, y: 0.0 };
        return OptGraphArrow {
            present: false,
            value: GraphArrow {
                start: origin.clone(),
                control: origin.clone(),
                end: origin,
                clearance: 0.0,
                marker: 0,
                stroke: 0.0,
            },
        };
    }
    let dx = bx - ax;
    let dy = by - ay;
    let d = root(square_sum(dx, dy));
    let x = dx as f64 / d;
    let y = dy as f64 / d;
    let radius = g.radius as f64;
    let shaft = d - (2 * g.radius) as f64 - 3.0;
    let bend = if shaft < 27.0 { 8.0 } else { 16.0 };
    let end_gap = (g.radius + 3) as f64;
    OptGraphArrow {
        present: true,
        value: GraphArrow {
            start: GraphPoint {
                x: ax as f64 + x * radius - y * 6.0,
                y: ay as f64 + y * radius + x * 6.0,
            },
            control: GraphPoint {
                x: (ax + bx) as f64 / 2.0 - y * bend,
                y: (ay + by) as f64 / 2.0 + x * bend,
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
pub fn graph_rank(across: i64, inset: i64, margin: i64) -> i64 {
    let preference = if across == 112 && inset == 16 && margin == 64 {
        15
    } else {
        3 * floor_quotient(inset, 4) + floor_quotient(64 - margin, 4)
    };
    16 * across + preference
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
pub fn graph_search_invariants(p: &GraphParams, offer: i64) -> bool {
    let request = graph_search_request(p, offer);
    let bounds = graph_limits(&request);
    let result = graph_fit(&request);
    let present = result.layout.present;
    if (result.status == "unsupported") != !present {
        return false;
    }
    if !present {
        return true;
    }
    let g = &result.layout.value;
    (result.status == "scroll") == (result.room < 0)
        && offer == g.width + 2 * g.inset + result.room
        && ((g.columns == 1 && g.rows == 1) || result.clearance >= 17)
        && g.left >= bounds.left
        && g.right >= bounds.right
        && g.across >= bounds.min_pitch
        && g.down >= bounds.down
}

/// The measures of `GraphSearch` in the state `offer`.
pub fn graph_search_measures(p: &GraphParams, offer: i64) -> GraphMeasures {
    let request = graph_search_request(p, offer);
    let bounds = graph_limits(&request);
    let trial = graph_grid(&request, &bounds, p.across, p.inset, p.margin);
    let result = graph_fit(&request);
    let g = &result.layout.value;
    let selected = if !result.layout.present || result.room < 0 {
        -1
    } else {
        graph_rank(g.across, g.inset, g.left - bounds.left + 56)
    };
    let feasible = bounds.reason.is_empty()
        && trial.across >= bounds.min_pitch
        && trial.width + 2 * trial.inset <= offer;
    GraphMeasures {
        room: offer - trial.width - 2 * trial.inset,
        clearance: graph_clearance(&trial),
        pitch: trial.across,
        rank: graph_rank(p.across, p.inset, p.margin),
        selected,
        feasible: if feasible { 1 } else { 0 },
    }
}

/// The objective `readable` of `GraphSearch`: run the scenario `projection`
/// (the state `offer` is `params.width`) for every `across` from 56 to 112 by
/// 2, `inset` from 4 to 16 by 4 and `margin` from 56 to 64 by 4, the first key
/// changing slowest, and maximize `measures.rank` subject to
/// `measures.feasible == 1` and the invariants. The best is the first feasible
/// candidate of greatest value in that order.
pub fn graph_search_readable(p: &GraphParams) -> GraphOptimum {
    let invariants = graph_search_invariants(p, p.width);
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
                let measures = graph_search_measures(&trial, trial.width);
                let candidate = GraphCandidate {
                    across,
                    inset,
                    margin,
                    value: measures.rank,
                    feasible: invariants && measures.feasible == 1,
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
    let best = OptGraphCandidate {
        present: found,
        value: if found {
            rows[best as usize].clone()
        } else {
            GraphCandidate {
                across: 0,
                inset: 0,
                margin: 0,
                value: 0,
                feasible: false,
                measures: GraphMeasures {
                    room: 0,
                    clearance: 0,
                    pitch: 0,
                    rank: 0,
                    selected: 0,
                    feasible: 0,
                },
            }
        },
    };
    GraphOptimum {
        candidates: rows.len() as i64,
        feasible,
        best,
        rows,
    }
}

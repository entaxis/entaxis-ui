/// Fit a labelled rectangular graph to an inline extent without scaling the text or the nodes.
package entaxis-ui-graph;

/// Spatial layout of directed graphs whose cells are supplied by the application.
domain graph-layout;

/// A target's maximum measured ink box in logical units. Use zero by zero for absent labels.
struct GraphLabel {
    width: Int,
    height: Int,
}

/// Width is the frame's inner offer before padding. Count all cells, including labelled empty ones.
struct GraphRequest {
    width: Int,
    columns: Int,
    rows: Int,
    node: GraphLabel?,
    column: GraphLabel?,
    row: GraphLabel?,
}

/// The minimum frame and separation required by the supplied labels and the arrow profile.
struct GraphLimits {
    left: Int,
    right: Int,
    top: Int,
    bottom: Int,
    down: Int,
    radius: Int,
    column_y: Int,
    row_x: Int,
    min_pitch: Int,
    reason: String,
}

/// Geometry inside the drawing. The symmetric outer inset is additional to its width.
struct GraphLayout {
    columns: Int,
    rows: Int,
    width: Int,
    height: Int,
    inset: Int,
    left: Int,
    right: Int,
    top: Int,
    bottom: Int,
    across: Int,
    down: Int,
    radius: Int,
    column_y: Int,
    row_x: Int,
}

/// A scroll result preserves the readable grid and reports its signed deficit in room.
struct GraphFit {
    status: String,
    layout: GraphLayout?,
    room: Int,
    clearance: Int,
    reason: String,
}

/// A cell index is independent of the width and survives a resize.
struct GraphCell {
    column: Int,
    row: Int,
}

/// Coordinates are relative to the upper left corner of the drawing.
struct GraphPoint {
    x: Number,
    y: Number,
}

/// A quadratic curve. The marker size is a multiple of the stroke at the arrowhead.
struct GraphArrow {
    start: GraphPoint,
    control: GraphPoint,
    end: GraphPoint,
    clearance: Number,
    marker: Int,
    stroke: Number,
}

/// Reserve three units around each node label, a focus ring and four units between ticks. The short
/// arrow needs a shaft of 17 units after its three-unit end gap.
fn graph_limits(q: GraphRequest) -> GraphLimits {
    let node = default(q.node, {width: 26, height: 14});
    let col = default(q.column, {width: 14, height: 14});
    let row = default(q.row, {width: 14, height: 14});
    let radius = max(21, ceil(sqrt(node.width * node.width + node.height * node.height) / 2) + 3);
    let ring = ceil(1.12 * radius) + 2;
    let x = max(18, ceil(row.width / 2) + 4);
    let y = max(17, ceil(col.height / 2) + 4);
    let horizontal = max(ring, ceil(col.width / 2));
    let vertical = max(ring, ceil(row.height / 2));
    let pitch = if q.columns == 1 { 56 } else { max(2 * radius + 20, col.width + 4) };
    let reason = if q.width <= 0 || q.columns <= 0 || q.rows <= 0 {
        "invalid-extent"
    } else if any(
        [node, col, row],
        |b| b.width < 0 || b.height < 0 || (b.width == 0) != (b.height == 0),
    ) {
        "invalid-label"
    } else if pitch > 112 {
        "pitch-limit"
    } else {
        ""
    };
    {
        left: max(56, x + ceil(row.width / 2) + horizontal + 4),
        right: max(28, horizontal + 2),
        top: max(56, y + ceil(col.height / 2) + vertical + 4),
        bottom: max(44, vertical + 2),
        down: max(92, max(2 * radius + 20, row.height + 4)),
        radius: radius,
        column_y: y,
        row_x: x,
        min_pitch: 2 * ceil(pitch / 2),
        reason: reason,
    }
}

/// The full frame has balanced margins. Compact trials may spend the extra space on pitch.
fn graph_grid(q: GraphRequest, m: GraphLimits, across: Int, inset: Int,
    margin: Int) -> GraphLayout {
    let left = m.left + margin - 56;
    let right = if across == 112 && inset == 16 && margin == 64 {
        max(64, m.right)
    } else {
        m.right
    };
    {
        columns: q.columns,
        rows: q.rows,
        width: left + (q.columns - 1) * across + right,
        height: m.top + (q.rows - 1) * m.down + m.bottom,
        inset: inset,
        left: left,
        right: right,
        top: m.top,
        bottom: m.bottom,
        across: across,
        down: m.down,
        radius: m.radius,
        column_y: m.column_y,
        row_x: m.row_x,
    }
}

/// Shortest axial shaft available to a neighbour. A solitary cell has no shaft.
fn graph_clearance(g: GraphLayout) -> Int {
    if g.columns == 1 && g.rows == 1 {
        0
    } else {
        let distance = if g.columns == 1 {
            g.down
        } else if g.rows == 1 {
            g.across
        } else {
            min(g.across, g.down)
        };
        distance - 2 * g.radius - 3
    }
}

/// The full frame wins whenever it fits. Otherwise maximize pitch, then inset, then spare room. For
/// fixed pitch the smallest margins admit every feasible inset. Each pitch step consumes two units
/// per column gap. Each inset step consumes eight units across the pair. Solve those bounds
/// directly so a resize costs the same for any grid. GraphSearch enumerates the independent grid.
fn graph_fit(q: GraphRequest) -> GraphFit {
    let m = graph_limits(q);
    if m.reason != "" {
        {status: "unsupported", layout: null, room: 0, clearance: 0, reason: m.reason}
    } else {
        let full = graph_grid(q, m, 112, 16, 64);
        let wide = full.width + 2 * full.inset <= q.width;
        let span = q.width - m.left - m.right;
        let pitch = if q.columns == 1 {
            112
        } else {
            2 * floor((span - 8) / (2 * (q.columns - 1)))
        };
        let across = max(m.min_pitch, min(112, pitch));
        let inset = max(4, min(16, 4 * floor((span - (q.columns - 1) * across) / 8)));
        let g = if wide { full } else { graph_grid(q, m, across, inset, 56) };
        let room = q.width - g.width - 2 * g.inset;
        {
            status: if wide { "default" } else if room >= 0 { "fit" } else { "scroll" },
            layout: g,
            room: room,
            clearance: graph_clearance(g),
            reason: if room < 0 { "insufficient-width" } else { "" },
        }
    }
}

/// Do not project a cell outside the declared axes.
fn graph_center(g: GraphLayout, column: Int, row: Int) -> GraphPoint? {
    if column < 0 || column >= g.columns || row < 0 || row >= g.rows {
        null
    } else {
        {x: g.left + column * g.across, y: g.top + row * g.down}
    }
}

/// Opposite directions use opposite normals. Invalid endpoints and self-loops have no such arc.
fn graph_arrow(g: GraphLayout, from: GraphCell, to: GraphCell) -> GraphArrow? {
    let a = graph_center(g, from.column, from.row);
    let b = graph_center(g, to.column, to.row);
    if a == null || b == null || a == b {
        null
    } else {
        let dx = b.x - a.x;
        let dy = b.y - a.y;
        let d = sqrt(dx * dx + dy * dy);
        let x = dx / d;
        let y = dy / d;
        let shaft = d - 2 * g.radius - 3;
        let bend = if shaft < 27 { 8 } else { 16 };
        {
            start: {x: a.x + x * g.radius - y * 6, y: a.y + y * g.radius + x * 6},
            control: {x: (a.x + b.x) / 2 - y * bend, y: (a.y + b.y) / 2 + x * bend},
            end: {x: b.x - x * (g.radius + 3) - y * 6, y: b.y - y * (g.radius + 3) + x * 6},
            clearance: shaft,
            marker: if shaft < 27 { 5 } else { 7 },
            stroke: if shaft < 27 { 2.2 } else { 3 },
        }
    }
}

/// One pitch unit outranks every tie breaker. The full frame wins the remaining tie at 112.
fn graph_rank(across: Int, inset: Int, margin: Int) -> Int {
    let preference = if across == 112 && inset == 16 && margin == 64 {
        15
    } else {
        3 * floor(inset / 4) + floor((64 - margin) / 4)
    };
    16 * across + preference
}

/// An independent bounded search over the same geometry, and a model of repeated width changes.
#[domain(graph-layout)]
system GraphSearch {
    params {
        width: Int = 278;
        columns: Int = 4;
        rows: Int = 3;
        node: GraphLabel = {width: 26, height: 14};
        column: GraphLabel = {width: 14, height: 14};
        row: GraphLabel = {width: 14, height: 14};
        across: Int = 112;
        inset: Int = 16;
        margin: Int = 64;
    }

    state {
        offer: Int = params.width;
    }

    let request = {
        width: state.offer,
        columns: params.columns,
        rows: params.rows,
        node: params.node,
        column: params.column,
        row: params.row,
    };
    let bounds = graph_limits(let.request);
    let trial = graph_grid(let.request, let.bounds, params.across, params.inset, params.margin);
    let result = graph_fit(let.request);
    let g = let.result.layout;

    invariant (let.result.status == "unsupported") == (let.g == null);
    invariant let.g == null || (let.result.status == "scroll") == (let.result.room < 0);
    invariant let.g == null || state.offer == let.g.width + 2 * let.g.inset + let.result.room;
    invariant let.g == null || let.g.columns == 1 && let.g.rows == 1 || let.result.clearance >= 17;
    invariant let.g == null
        || let.g.left >= let.bounds.left && let.g.right >= let.bounds.right
            && let.g.across >= let.bounds.min_pitch
            && let.g.down >= let.bounds.down;

    measure room = state.offer - let.trial.width - 2 * let.trial.inset;

    measure clearance = graph_clearance(let.trial);

    measure pitch = let.trial.across;

    measure rank = graph_rank(params.across, params.inset, params.margin);

    measure selected = if let.g == null || let.result.room < 0 {
            -1
        } else {
            graph_rank(let.g.across, let.g.inset, let.g.left - let.bounds.left + 56)
        };

    measure feasible = if let.bounds.reason == "" && let.trial.across >= let.bounds.min_pitch
            && let.trial.width + 2 * let.trial.inset <= state.offer {
            1
        } else {
            0
        };

    operation resize(width: Int) {
        update {
            offer: width,
        }
    }

    scenario projection {
        expect {
            measures.feasible == 0
                || measures.room >= 0
                    && (measures.clearance >= 17 || params.columns == 1 && params.rows == 1);
        }
    }

    scenario resize {
        step resize(width: 278) expect {
            let.result.status == "fit" && let.result.room == 0 && let.result.clearance == 17;
            let.g.width == 270 && let.g.height == 284 && let.g.across == 62 && let.g.inset == 4;
            graph_center(let.g, 3, 2) == {x: 242, y: 240};
        };
        step resize(width: 277) expect {
            let.result.status == "scroll" && let.result.room == -1;
            let.result.reason == "insufficient-width" && let.g.across == 62;
        };
        step resize(width: 333) expect {
            let.g.across == 80 && let.result.room == 1 && let.result.clearance == 35;
        };
        step resize(width: 348) expect {
            let.g.across == 84 && let.result.room == 4 && let.result.clearance == 39;
        };
        step resize(width: 495) expect {
            let.result.status == "fit" && let.g.across == 112 && let.g.inset == 16;
        };
        step resize(width: 496) expect {
            let.result.status == "default" && let.result.room == 0;
            let.g.width == 464 && let.g.left == 64 && let.g.right == 64 && let.g.inset == 16;
            graph_center(let.g, 3, 2) == {x: 400, y: 240};
        };
        step resize(width: 0) expect {
            let.result.layout == null && let.result.reason == "invalid-extent";
        };
        step resize(width: 278);
        expect {
            let.result == graph_fit({width: 278, columns: 4, rows: 3});
        }
    }

    scenario geometry {
        expect {
            graph_center(let.g, 4, 0) == null && graph_center(let.g, 0, -1) == null;
            graph_arrow(let.g, {column: 0, row: 0}, {column: 0, row: 0}) == null;
            graph_arrow(let.g, {column: 0, row: 0}, {column: 0, row: 3}) == null;
            graph_arrow(let.g, {column: 0, row: 0}, {column: 1, row: 0})
                == {
                    start: {x: 77, y: 62},
                    control: {x: 87, y: 64},
                    end: {x: 94, y: 62},
                    clearance: 17,
                    marker: 5,
                    stroke: 2.2,
                };
            graph_arrow(let.g, {column: 1, row: 0}, {column: 0, row: 0}).control == {x: 87, y: 48};
            graph_arrow(let.g, {column: 0, row: 0}, {column: 0, row: 1}).control
                == {x: 40, y: 102};
            graph_arrow(let.g, {column: 0, row: 0}, {column: 0, row: 1}).marker == 7;
            graph_arrow(let.g, {column: 0, row: 0}, {column: 1, row: 1}).clearance > 65;
        }
    }

    scenario one-column {
        given { params: {columns: 1, rows: 9, width: 92} }
        expect {
            let.g.width == 84 && let.g.height == 836 && let.result.room == 0;
            let.result.clearance == 47 && let.g.across == 112;
            graph_fit({width: 160, columns: 1, rows: 1}).clearance == 0;
        }
    }

    scenario many-columns {
        given { params: {columns: 17, rows: 1, width: 1084} }
        expect {
            let.g.width == 1076 && let.g.height == 100 && let.result.room == 0;
            graph_center(let.g, 16, 0) == {x: 1048, y: 56};
        }
    }

    scenario measured-labels {
        given {
            params: {
                columns: 3,
                rows: 5,
                width: 400,
                node: {width: 44, height: 18},
                column: {width: 85, height: 36},
                row: {width: 46, height: 96},
            },
        }
        step resize(width: 400) expect {
            let.g.radius == 27 && let.g.across >= 90 && let.g.down == 100;
            let.g.row_x == 27 && let.g.column_y == 22;
            let.g.left >= 97 && let.g.right >= 45 && let.g.top >= 92 && let.g.bottom >= 50;
            let.result.room >= 0;
        };
        step resize(width: 329);
        expect {
            let.result.status == "scroll" && let.g.across == 90 && let.result.room == -1;
        }
    }

    scenario unsupported {
        expect {
            graph_fit({width: 400, columns: 0, rows: 2}).reason == "invalid-extent";
            graph_fit({width: 400, columns: 2, rows: -1}).layout == null;
            graph_fit({width: 400, columns: 2, rows: 2, row: {width: -1, height: 4}}).reason
                == "invalid-label";
            graph_fit({width: 400, columns: 2, rows: 2, node: {width: 90, height: 14}}).reason
                == "pitch-limit";
            graph_fit({width: 400, columns: 2, rows: 2, column: {width: 109, height: 12}}).layout
                == null;
        }
    }

    objective readable {
        scenario: "projection";
        maximize: measures.rank;
        subject_to: measures.feasible == 1;
        vary: {
            across: {min: 56, max: 112, step: 2},
            inset: {min: 4, max: 16, step: 4},
            margin: {min: 56, max: 64, step: 4},
        };
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 2;
        inputs: {resize: {width: [0, 277, 278, 333, 348, 495, 496]}};
    }
}

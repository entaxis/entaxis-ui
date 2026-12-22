//! The diagram of a state machine's graph (module `diagram`, beyond 0.6.x;
//! entaxis-ui records/console-design.md D121 to D123): a self-loop's arc, an
//! edge's label, and the positions of a whole diagram, whose grid keeps the
//! rules of 0.6.x `GraphSearch`: the fit the readable search selects at the
//! widths the portable check queries, cells that survive a resize, one and
//! many columns, measured labels and unsupported input refused by name.
//!
//! The diagram of the tests is the fixture's machine of entaxis-ui
//! (writers/fixtures/jsx/machine): five states, a self-loop, two parallel
//! edges between the same two states, each edge with its labels.

use ui_layout::diagram::{
    GAP, GraphLink, GraphPlaceRequest, GraphPositions, LOOP, graph_label, graph_loop, graph_place,
};
use ui_layout::graph::{
    GraphCell, GraphLabel, GraphLayout, GraphParams, GraphPoint, graph_arrow, graph_center,
    graph_fit, graph_search_measures, graph_search_params, graph_search_readable,
};

fn cell(column: i64, row: i64) -> GraphCell {
    GraphCell { column, row }
}

fn label(width: i64, height: i64) -> GraphLabel {
    GraphLabel { width, height }
}

fn link(from: i64, to: i64, width: i64, height: i64) -> GraphLink {
    GraphLink {
        from,
        to,
        label: label(width, height),
    }
}

/// The fixture's machine: Draft, Review, Approved, Published, Archived; the
/// label boxes ui-web measures for it (writers/ui-web/src/diagram.rs, 7.2
/// units a character, 14 a line): the node label box of `Published`, and the
/// label boxes of its six edges: submit (Draft to Review), revise (Review to
/// Draft, the parallel edge), comment (Review to itself), approve, publish,
/// and archive and retire (Published to Archived, two lines).
fn machine(width: i64) -> GraphPlaceRequest {
    GraphPlaceRequest {
        width,
        nodes: 5,
        node: Some(label(65, 14)),
        links: vec![
            link(0, 1, 44, 14),
            link(1, 0, 44, 14),
            link(1, 1, 51, 14),
            link(1, 2, 51, 14),
            link(2, 3, 51, 14),
            link(3, 4, 51, 28),
        ],
    }
}

fn placed(q: &GraphPlaceRequest) -> GraphPositions {
    let r = graph_place(q);
    assert_eq!(r.error, "");
    r.value
}

/// The default layout of 0.6.x `GraphSearch` at its width.
fn default_layout() -> GraphLayout {
    let p = graph_search_params();
    let r = graph_fit(&ui_layout::graph::graph_search_request(&p, p.width));
    assert_eq!(r.error, "");
    r.value.layout.expect("the default layout fits")
}

fn distance(a: &GraphPoint, b: &GraphPoint) -> f64 {
    let dx = a.x - b.x;
    let dy = a.y - b.y;
    (dx * dx + dy * dy).sqrt()
}

/// Whether a difference of numbers is zero up to rounding.
fn near(difference: f64) -> bool {
    difference.abs() < 1e-9
}

/// The middle of a quadratic arc: a quarter of each end and half the control.
fn middle(start: &GraphPoint, control: &GraphPoint, end: &GraphPoint) -> GraphPoint {
    GraphPoint {
        x: 0.25 * start.x + 0.5 * control.x + 0.25 * end.x,
        y: 0.25 * start.y + 0.5 * control.y + 0.25 * end.y,
    }
}

#[test]
fn a_loop_rises_above_its_circle_and_ends_at_the_end_gap() {
    let g = default_layout();
    let c = graph_center(&g, 1, 0).value;
    let a = graph_loop(&g, &cell(1, 0));
    assert!(a.present && a.error.is_empty());
    let a = a.value;
    let r = g.radius as f64;
    assert!(near(distance(&a.start, &c) - r));
    assert!(near(distance(&a.end, &c) - (r + 3.0)));
    let m = middle(&a.start, &a.control, &a.end);
    assert!(near(m.y - (c.y - r - LOOP as f64)));
    assert!(a.start.x < c.x && a.end.x > c.x);
    assert_eq!((a.marker, a.stroke, a.clearance), (5, 2.2, LOOP as f64));
    assert!(!graph_loop(&g, &cell(4, 0)).present);
    assert!(!graph_loop(&g, &cell(0, -1)).present);
}

#[test]
fn the_labels_of_opposite_edges_lie_on_opposite_sides() {
    let g = default_layout();
    let b = label(44, 14);
    let a = graph_center(&g, 0, 0).value;
    let there = graph_label(&g, &cell(0, 0), &cell(1, 0), &b).value;
    let back = graph_label(&g, &cell(1, 0), &cell(0, 0), &b).value;
    // A row: the edge to the right bends down, the edge back bends up.
    assert!(there.y > a.y && back.y < a.y);
    // Each box clears the middle of its arc by GAP and half the arrowhead
    // (`marker` strokes wide) along the normal.
    let arc = graph_arrow(&g, &cell(0, 0), &cell(1, 0)).value;
    let m = middle(&arc.start, &arc.control, &arc.end);
    let head = arc.marker as f64 * arc.stroke / 2.0;
    assert!(near(there.y - 7.0 - GAP as f64 - head - m.y));
    assert!(near(there.x - m.x));
    // A column: the box lies beside the arc, half its width, GAP and half the
    // arrowhead away.
    let down = graph_label(&g, &cell(0, 0), &cell(0, 1), &b).value;
    let arc = graph_arrow(&g, &cell(0, 0), &cell(0, 1)).value;
    let m = middle(&arc.start, &arc.control, &arc.end);
    let head = arc.marker as f64 * arc.stroke / 2.0;
    assert!(near(m.x - down.x - 22.0 - GAP as f64 - head));
    // A loop: the box lies GAP above the middle of the loop.
    let up = graph_label(&g, &cell(1, 1), &cell(1, 1), &b).value;
    let arc = graph_loop(&g, &cell(1, 1)).value;
    let m = middle(&arc.start, &arc.control, &arc.end);
    assert!(near(m.y - up.y - 7.0 - GAP as f64));
    assert!(!graph_label(&g, &cell(0, 0), &cell(9, 0), &b).present);
}

/// The nodes in their order, row by row in four columns, the second row
/// backwards; the full frame of a
/// static page; the pitch widened for the widest label between two nodes and
/// the rows apart for the loop and the tallest labels.
#[test]
fn the_machine_is_placed_row_by_row_in_its_full_frame() {
    let p = placed(&machine(0));
    assert_eq!(p.fit.status, "default");
    assert_eq!(p.fit.room, 0);
    let fit = p.fit.layout.as_ref().expect("the full frame fits");
    assert_eq!(
        (fit.columns, fit.rows, fit.across, fit.inset),
        (4, 2, 112, 16)
    );
    assert_eq!(p.layout.radius, 37);
    assert_eq!(p.layout.across, 2 * 37 + 51 + 2 * GAP);
    assert!(p.layout.down >= 2 * 37 + LOOP + 14 + 3 * GAP);
    assert!(p.layout.down >= 2 * (16 + GAP + 11 + 28));
    assert_eq!(p.nodes.len(), 5);
    let cells: Vec<(i64, i64)> = vec![(0, 0), (1, 0), (2, 0), (3, 0), (3, 1)];
    for i in 0..5 {
        let n = &p.nodes[i];
        assert_eq!((n.cell.column, n.cell.row), cells[i]);
        assert_eq!(
            n.center,
            graph_center(&p.layout, cells[i].0, cells[i].1).value
        );
    }
    assert_eq!(p.edges.len(), 6);
    assert_eq!(p.edges[2].arrow, graph_loop(&p.layout, &cell(1, 0)).value);
    assert_eq!(
        p.edges[0].arrow,
        graph_arrow(&p.layout, &cell(0, 0), &cell(1, 0)).value
    );
    assert_eq!(
        p.edges[1].arrow,
        graph_arrow(&p.layout, &cell(1, 0), &cell(0, 0)).value
    );
    // The last edge joins the last node of the first row and the one below it.
    assert_eq!(
        p.edges[5].arrow,
        graph_arrow(&p.layout, &cell(3, 0), &cell(3, 1)).value
    );
}

/// The bounds hold the grid with its inset, every circle, every arc's points
/// and every label box.
#[test]
fn the_bounds_hold_everything_drawn() {
    let q = machine(0);
    let p = placed(&q);
    let b = &p.bounds;
    let (x0, y0) = (b.x as f64, b.y as f64);
    let (x1, y1) = ((b.x + b.width) as f64, (b.y + b.height) as f64);
    let inside = |x: f64, y: f64| x >= x0 && x <= x1 && y >= y0 && y <= y1;
    assert!(x0 <= -(p.layout.inset as f64) && x1 >= (p.layout.width + p.layout.inset) as f64);
    assert!(y0 <= 0.0 && y1 >= p.layout.height as f64);
    let r = p.layout.radius as f64;
    for n in &p.nodes {
        assert!(inside(n.center.x - r, n.center.y - r) && inside(n.center.x + r, n.center.y + r));
    }
    for i in 0..p.edges.len() {
        let (e, l) = (&p.edges[i], &q.links[i]);
        for pt in [&e.arrow.start, &e.arrow.control, &e.arrow.end] {
            assert!(inside(pt.x, pt.y));
        }
        let (w, h) = (l.label.width as f64 / 2.0, l.label.height as f64 / 2.0);
        assert!(inside(e.label.x - w, e.label.y - h) && inside(e.label.x + w, e.label.y + h));
    }
    // The loop of the first row rises above the grid's top.
    assert!(b.y < 0);
}

/// A resize keeps every node's cell (a cell index is independent of the
/// width); the grid's fit is `graph_fit`'s at the offer.
#[test]
fn a_resize_keeps_the_cells() {
    let full = placed(&machine(0));
    for width in [278, 333, 348, 428, 496, 900] {
        let p = placed(&machine(width));
        let q = machine(width);
        let request = ui_layout::graph::GraphRequest {
            width,
            columns: 4,
            rows: 2,
            node: q.node.clone(),
            column: Some(label(0, 0)),
            row: Some(label(0, 0)),
        };
        assert_eq!(p.fit, graph_fit(&request).value, "fit at {width}");
        for i in 0..5 {
            assert_eq!(p.nodes[i].cell, full.nodes[i].cell, "cell {i} at {width}");
        }
    }
}

/// The readable search of 0.6.x `GraphSearch` over the machine's grid at the
/// widths the portable check queries: where a candidate is feasible, the best
/// is the one `graph_fit` selects; where none is, `graph_fit` selects none
/// (-1) and scrolls.
#[test]
fn the_machine_grid_keeps_the_readable_choice() {
    for width in [278, 333, 348, 428, 496] {
        let p = GraphParams {
            width,
            columns: 4,
            rows: 2,
            node: label(65, 14),
            column: label(0, 0),
            row: label(0, 0),
            ..graph_search_params()
        };
        let o = graph_search_readable(&p).value;
        assert_eq!(o.candidates, 348);
        let selected = graph_search_measures(&p, width).value.selected;
        if let Some(best) = o.best {
            assert_eq!(best.value, selected, "at {width}");
        } else {
            assert_eq!(selected, -1, "at {width}");
            assert_eq!(placed(&machine(width)).fit.status, "scroll", "at {width}");
        }
    }
}

#[test]
fn one_node_and_many_nodes() {
    let p = placed(&GraphPlaceRequest {
        width: 0,
        nodes: 1,
        node: Some(label(26, 14)),
        links: vec![link(0, 0, 30, 14)],
    });
    assert_eq!((p.layout.columns, p.layout.rows), (1, 1));
    assert_eq!(p.fit.clearance, 0);
    assert_eq!(p.edges[0].arrow, graph_loop(&p.layout, &cell(0, 0)).value);
    let p = placed(&GraphPlaceRequest {
        width: 0,
        nodes: 17,
        node: Some(label(26, 14)),
        links: vec![],
    });
    assert_eq!((p.layout.columns, p.layout.rows), (4, 5));
    let nodes = [3, 4, 7, 8, 16];
    let cells = [(3, 0), (3, 1), (0, 1), (0, 2), (0, 4)];
    for k in 0..5 {
        let (i, cell) = (nodes[k], cells[k]);
        assert_eq!(
            (p.nodes[i].cell.column, p.nodes[i].cell.row),
            cell,
            "node {i}"
        );
    }
}

/// Larger node labels make larger circles and a wider pitch.
#[test]
fn measured_labels_enlarge_the_circles() {
    let small = placed(&GraphPlaceRequest {
        node: Some(label(26, 14)),
        ..machine(0)
    });
    let large = placed(&machine(0));
    assert!(small.layout.radius == 21 && large.layout.radius == 37);
    assert!(large.bounds.width > small.bounds.width);
}

#[test]
fn unsupported_input_is_refused_by_name() {
    let none = placed(&GraphPlaceRequest {
        width: 0,
        nodes: 0,
        node: Some(label(26, 14)),
        links: vec![],
    });
    assert_eq!(
        (none.fit.status.as_str(), none.fit.reason.as_str()),
        ("unsupported", "invalid-extent")
    );
    assert!(none.nodes.is_empty() && none.edges.is_empty());
    let long = placed(&GraphPlaceRequest {
        node: Some(label(90, 14)),
        ..machine(0)
    });
    assert_eq!(long.fit.reason, "pitch-limit");
    assert!(long.fit.layout.is_none());
    let bad = placed(&GraphPlaceRequest {
        node: Some(label(0, 14)),
        ..machine(0)
    });
    assert_eq!(bad.fit.reason, "invalid-label");
    let mut q = machine(0);
    q.links.push(link(1, 5, 10, 14));
    assert_eq!(
        graph_place(&q).error,
        "graph_place(): link 6 joins node 1 and node 5, of 5 nodes"
    );
    let mut q = machine(0);
    q.links[0].label = label(10, 0);
    assert_eq!(
        graph_place(&q).error,
        "graph_place(): link 0 has the label box 10 by 0: a box is positive, or zero by zero"
    );
}

#[test]
fn an_overflowing_label_is_refused() {
    let mut q = machine(0);
    q.links[0].label = label(9223372036854775000, 14);
    let r = graph_place(&q);
    assert!(
        r.error.starts_with("graph_place(): Int overflow in "),
        "{}",
        r.error
    );
}

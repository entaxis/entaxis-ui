//! The system `GraphSearch` of `entaxis-ui-graph` (0.6.x
//! `0-spec/entaxis-ui-graph.spec`): its seven scenarios, each test named after
//! one, its property `safe` over the states `explore` reaches, and its
//! objective `readable` as the portable check runs it at five widths
//! (`optimize entaxis-ui-graph/GraphSearch readable --param width=<w>`, then
//! `it.candidates == 348 && it.best.feasible && it.best.value ==
//! it.best.measures.selected`). The best candidates and feasible counts are
//! those of that command with the pinned Entaxis 0.7.3 release.

use std::collections::BTreeSet;

use ui_layout::graph::{
    GraphCell, GraphFit, GraphLabel, GraphLayout, GraphMeasures, GraphOptimum, GraphParams,
    GraphPoint, GraphRequest, graph_arrow, graph_center, graph_search_params, graph_search_request,
};

/// The values below, each checked to come without an error.
fn graph_fit(q: &GraphRequest) -> GraphFit {
    let r = ui_layout::graph::graph_fit(q);
    assert_eq!(r.error, "");
    r.value
}

fn graph_search_invariants(p: &GraphParams, offer: i64) -> bool {
    let r = ui_layout::graph::graph_search_invariants(p, offer);
    assert_eq!(r.error, "");
    r.value
}

fn graph_search_measures(p: &GraphParams, offer: i64) -> GraphMeasures {
    let r = ui_layout::graph::graph_search_measures(p, offer);
    assert_eq!(r.error, "");
    r.value
}

fn graph_search_readable(p: &GraphParams) -> GraphOptimum {
    let r = ui_layout::graph::graph_search_readable(p);
    assert_eq!(r.error, "");
    r.value
}

/// `let.result` of `GraphSearch` in the state `offer`.
fn result(p: &GraphParams, offer: i64) -> GraphFit {
    let fit = graph_fit(&graph_search_request(p, offer));
    assert!(graph_search_invariants(p, offer), "invariants at {offer}");
    fit
}

fn point(x: f64, y: f64) -> GraphPoint {
    GraphPoint { x, y }
}

fn cell(column: i64, row: i64) -> GraphCell {
    GraphCell { column, row }
}

fn label(width: i64, height: i64) -> Option<GraphLabel> {
    Some(GraphLabel { width, height })
}

/// The layout of a fit that has one.
fn layout(r: &GraphFit) -> &GraphLayout {
    r.layout.as_ref().expect("a layout")
}

/// A request with the default labels, as `{width, columns, rows}`.
fn request(width: i64, columns: i64, rows: i64) -> GraphRequest {
    GraphRequest {
        width,
        columns,
        rows,
        node: None,
        column: None,
        row: None,
    }
}

#[test]
fn graph_search_projection() {
    let p = graph_search_params();
    let m = graph_search_measures(&p, p.width);
    assert!(m.feasible == 0 || m.room >= 0 && (m.clearance >= 17 || p.columns == 1 && p.rows == 1));
    assert!(graph_search_invariants(&p, p.width));
}

#[test]
fn graph_search_resize() {
    let p = graph_search_params();

    let r = result(&p, 278);
    let g = layout(&r);
    assert!(r.status == "fit" && r.room == 0 && r.clearance == 17);
    assert!(g.width == 270 && g.height == 284 && g.across == 62 && g.inset == 4);
    assert_eq!(graph_center(g, 3, 2).value, point(242.0, 240.0));
    assert!(graph_center(g, 3, 2).present);

    let r = result(&p, 277);
    assert!(r.status == "scroll" && r.room == -1);
    assert!(r.reason == "insufficient-width" && layout(&r).across == 62);

    let r = result(&p, 333);
    assert!(layout(&r).across == 80 && r.room == 1 && r.clearance == 35);

    let r = result(&p, 348);
    assert!(layout(&r).across == 84 && r.room == 4 && r.clearance == 39);

    let r = result(&p, 495);
    assert!(r.status == "fit" && layout(&r).across == 112 && layout(&r).inset == 16);

    let r = result(&p, 496);
    let g = layout(&r);
    assert!(r.status == "default" && r.room == 0);
    assert!(g.width == 464 && g.left == 64 && g.right == 64 && g.inset == 16);
    assert_eq!(graph_center(g, 3, 2).value, point(400.0, 240.0));

    let r = result(&p, 0);
    assert!(r.layout.is_none() && r.reason == "invalid-extent");

    let r = result(&p, 278);
    assert_eq!(r, graph_fit(&request(278, 4, 3)));
}

#[test]
fn graph_search_geometry() {
    let p = graph_search_params();
    let g = result(&p, p.width).layout.expect("a layout");
    assert!(!graph_center(&g, 4, 0).present && !graph_center(&g, 0, -1).present);
    assert!(!graph_arrow(&g, &cell(0, 0), &cell(0, 0)).present);
    assert!(!graph_arrow(&g, &cell(0, 0), &cell(0, 3)).present);
    let a = graph_arrow(&g, &cell(0, 0), &cell(1, 0));
    assert!(a.present);
    assert_eq!(a.value.start, point(77.0, 62.0));
    assert_eq!(a.value.control, point(87.0, 64.0));
    assert_eq!(a.value.end, point(94.0, 62.0));
    assert_eq!(a.value.clearance, 17.0);
    assert_eq!(a.value.marker, 5);
    assert_eq!(a.value.stroke, 2.2);
    assert_eq!(
        graph_arrow(&g, &cell(1, 0), &cell(0, 0)).value.control,
        point(87.0, 48.0)
    );
    assert_eq!(
        graph_arrow(&g, &cell(0, 0), &cell(0, 1)).value.control,
        point(40.0, 102.0)
    );
    assert_eq!(graph_arrow(&g, &cell(0, 0), &cell(0, 1)).value.marker, 7);
    assert!(graph_arrow(&g, &cell(0, 0), &cell(1, 1)).value.clearance > 65.0);
}

#[test]
fn graph_search_one_column() {
    let p = GraphParams {
        columns: 1,
        rows: 9,
        width: 92,
        ..graph_search_params()
    };
    let r = result(&p, p.width);
    let g = layout(&r);
    assert!(g.width == 84 && g.height == 836 && r.room == 0);
    assert!(r.clearance == 47 && g.across == 112);
    assert_eq!(graph_fit(&request(160, 1, 1)).clearance, 0);
}

#[test]
fn graph_search_many_columns() {
    let p = GraphParams {
        columns: 17,
        rows: 1,
        width: 1084,
        ..graph_search_params()
    };
    let r = result(&p, p.width);
    let g = layout(&r);
    assert!(g.width == 1076 && g.height == 100 && r.room == 0);
    assert_eq!(graph_center(g, 16, 0).value, point(1048.0, 56.0));
}

#[test]
fn graph_search_measured_labels() {
    let p = GraphParams {
        columns: 3,
        rows: 5,
        width: 400,
        node: GraphLabel {
            width: 44,
            height: 18,
        },
        column: GraphLabel {
            width: 85,
            height: 36,
        },
        row: GraphLabel {
            width: 46,
            height: 96,
        },
        ..graph_search_params()
    };
    let r = result(&p, 400);
    let g = layout(&r);
    assert!(g.radius == 27 && g.across >= 90 && g.down == 100);
    assert!(g.row_x == 27 && g.column_y == 22);
    assert!(g.left >= 97 && g.right >= 45 && g.top >= 92 && g.bottom >= 50);
    assert!(r.room >= 0);

    let r = result(&p, 329);
    assert!(r.status == "scroll" && layout(&r).across == 90 && r.room == -1);
}

#[test]
fn graph_search_unsupported() {
    assert_eq!(graph_fit(&request(400, 0, 2)).reason, "invalid-extent");
    assert!(graph_fit(&request(400, 2, -1)).layout.is_none());
    let mut q = request(400, 2, 2);
    q.row = label(-1, 4);
    assert_eq!(graph_fit(&q).reason, "invalid-label");
    let mut q = request(400, 2, 2);
    q.node = label(90, 14);
    assert_eq!(graph_fit(&q).reason, "pitch-limit");
    let mut q = request(400, 2, 2);
    q.column = label(109, 12);
    assert!(graph_fit(&q).layout.is_none());
}

/// `property safe` (`AG invariants`) over `explore` (depth 2, `resize` with
/// the widths 0, 277, 278, 333, 348, 495 and 496): 7 states, every one safe.
#[test]
fn graph_search_safe() {
    let p = graph_search_params();
    let widths = [0, 277, 278, 333, 348, 495, 496];
    let mut states = BTreeSet::from([p.width]);
    let mut frontier = vec![p.width];
    for _ in 0..2 {
        let mut next = vec![];
        for _ in &frontier {
            for w in widths {
                if states.insert(w) {
                    next.push(w);
                }
            }
        }
        frontier = next;
    }
    assert_eq!(states.len(), 7);
    for offer in states {
        assert!(graph_search_invariants(&p, offer), "invariants at {offer}");
    }
}

/// The objective `readable` at one width: all 348 candidates, a feasible best
/// whose rank is the one `graph_fit` selects, and the best and the feasible
/// count of the pinned release's run.
fn readable(width: i64, feasible: i64, best: (i64, i64, i64), value: i64) {
    let p = GraphParams {
        width,
        ..graph_search_params()
    };
    let o = graph_search_readable(&p);
    assert_eq!(o.candidates, 348);
    assert_eq!(o.feasible, feasible);
    let b = o.best.expect("a feasible candidate");
    assert!(b.feasible);
    assert_eq!(b.value, b.measures.selected);
    assert_eq!((b.across, b.inset, b.margin), best);
    assert_eq!(b.value, value);
}

#[test]
fn graph_search_readable_278() {
    readable(278, 1, (62, 4, 56), 997);
}

#[test]
fn graph_search_readable_333() {
    readable(333, 84, (80, 4, 56), 1285);
}

#[test]
fn graph_search_readable_348() {
    readable(348, 116, (84, 4, 56), 1349);
}

#[test]
fn graph_search_readable_428() {
    readable(428, 276, (112, 4, 56), 1797);
}

#[test]
fn graph_search_readable_496() {
    readable(496, 312, (112, 16, 64), 1807);
}

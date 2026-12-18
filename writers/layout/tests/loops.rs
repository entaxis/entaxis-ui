//! The self-loops of a node keep their labels clear (module `diagram`, beyond
//! 0.6.x; entaxis-ui records/console-design.md D169): a node's loops nest
//! above its circle, each rising above the one before, and their labels lie
//! in a column right of the loops, each level with the top of its loop; no
//! label box overlaps another, and none overlaps the path of a loop. A
//! node's one loop keeps its label above its top, as D122 put it, and that
//! label, as every label, keeps off every loop's path.
//!
//! The boxes and the paths are computed here from the positions alone: a
//! label box is its measured box around its centre; a loop's path is its
//! quadratic curve sampled at 256 points, each point the stroke's half-width
//! around it. Label widths are those of ui-web's build-time estimate, 7.2
//! units a character, rounded up, 14 a line.

use ui_layout::diagram::{
    GraphLink, GraphPlaceRequest, GraphPositions, LOOP, graph_loop, graph_place,
};
use ui_layout::graph::{GraphArrow, GraphCell, GraphLabel, GraphPoint, some_label};

/// A rectangle: left, top, right, bottom.
struct Rect {
    left: f64,
    top: f64,
    right: f64,
    bottom: f64,
}

fn overlap(a: &Rect, b: &Rect) -> bool {
    a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom
}

/// The width of a label of `chars` characters: 7.2 units each, rounded up.
fn width(chars: i64) -> i64 {
    (chars * 72 + 9) / 10
}

/// A link whose label is one line of `chars` characters.
fn link(from: i64, to: i64, chars: i64) -> GraphLink {
    lines(from, to, chars, 1)
}

/// A link whose label is `lines` lines, the widest of `chars` characters.
fn lines(from: i64, to: i64, chars: i64, lines: i64) -> GraphLink {
    GraphLink {
        from,
        to,
        label: GraphLabel {
            width: width(chars),
            height: 14 * lines,
        },
    }
}

fn request(nodes: i64, links: Vec<GraphLink>) -> GraphPlaceRequest {
    GraphPlaceRequest {
        width: 0,
        nodes,
        node: some_label(width(7), 14),
        links,
    }
}

fn placed(q: &GraphPlaceRequest) -> GraphPositions {
    let r = graph_place(q);
    assert_eq!(r.error, "");
    assert_eq!(r.value.unplaced, -1, "every label has a place");
    r.value
}

/// The label box of edge `i`.
fn label_box(q: &GraphPlaceRequest, p: &GraphPositions, i: usize) -> Rect {
    let c = &p.edges[i].label;
    let b = &q.links[i].label;
    Rect {
        left: c.x - b.width as f64 / 2.0,
        top: c.y - b.height as f64 / 2.0,
        right: c.x + b.width as f64 / 2.0,
        bottom: c.y + b.height as f64 / 2.0,
    }
}

/// The point of the arc `a` at `t`.
fn at(a: &GraphArrow, t: f64) -> GraphPoint {
    let rest = 1.0 - t;
    GraphPoint {
        x: rest * rest * a.start.x + 2.0 * rest * t * a.control.x + t * t * a.end.x,
        y: rest * rest * a.start.y + 2.0 * rest * t * a.control.y + t * t * a.end.y,
    }
}

/// Whether the path of the arc `a`, a point every 1/256 of its curve, each
/// half its stroke wide around it, meets the box `b`.
fn path_meets(a: &GraphArrow, b: &Rect) -> bool {
    let half = a.stroke / 2.0;
    let mut k = 0;
    while k <= 256 {
        let c = at(a, k as f64 / 256.0);
        let dot = Rect {
            left: c.x - half,
            top: c.y - half,
            right: c.x + half,
            bottom: c.y + half,
        };
        if overlap(&dot, b) {
            return true;
        }
        k += 1;
    }
    false
}

/// The indices of the self-loops of `q`.
fn loops_of(q: &GraphPlaceRequest) -> Vec<usize> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < q.links.len() {
        if q.links[i].from == q.links[i].to {
            out.push(i);
        }
        i += 1;
    }
    out
}

/// Asserts that no two label boxes of `p` overlap, that no label box
/// overlaps a node box or the path of a self-loop, and that the bounds hold
/// every label box.
fn assert_clear_of_loops(q: &GraphPlaceRequest, p: &GraphPositions) {
    let r = p.layout.radius as f64;
    let loops = loops_of(q);
    let mut i = 0;
    while i < p.edges.len() {
        let l = label_box(q, p, i);
        if q.links[i].label.width > 0 {
            let mut j = 0;
            while j < p.edges.len() {
                if j != i && q.links[j].label.width > 0 {
                    assert!(
                        !overlap(&l, &label_box(q, p, j)),
                        "labels {i} and {j} overlap"
                    );
                }
                j += 1;
            }
            for k in &loops {
                assert!(
                    !path_meets(&p.edges[*k].arrow, &l),
                    "label {i} overlaps the path of the loop {k}"
                );
            }
            for n in &p.nodes {
                let node = Rect {
                    left: n.center.x - r,
                    top: n.center.y - r,
                    right: n.center.x + r,
                    bottom: n.center.y + r,
                };
                assert!(!overlap(&l, &node), "label {i} overlaps a node");
            }
            let b = &p.bounds;
            assert!(
                l.left >= b.x as f64
                    && l.top >= b.y as f64
                    && l.right <= (b.x + b.width) as f64
                    && l.bottom <= (b.y + b.height) as f64,
                "label {i} lies inside the bounds"
            );
        }
        i += 1;
    }
}

/// A node with seven self-loops between two neighbours, an edge to it and
/// one back: the loops nest, each rising above the one before, no two of
/// their label boxes overlap, and none overlaps a loop's path.
#[test]
fn seven_self_loops_of_one_node_keep_their_labels_clear() {
    let q = request(
        3,
        vec![
            link(0, 1, 6),
            link(1, 1, 4),
            link(1, 1, 22),
            link(1, 1, 18),
            link(1, 1, 8),
            link(1, 1, 24),
            link(1, 1, 6),
            link(1, 1, 26),
            link(1, 2, 6),
            link(2, 1, 7),
        ],
    );
    let p = placed(&q);
    assert_eq!((p.layout.columns, p.layout.rows), (3, 1));
    assert_clear_of_loops(&q, &p);
    // Each loop rises above the one before at its middle, and its arrowhead
    // ends at its own point.
    let mut k = 2;
    while k < 8 {
        let below = at(&p.edges[k - 1].arrow, 0.5);
        let above = at(&p.edges[k].arrow, 0.5);
        assert!(above.y < below.y, "loop {k} rises above loop {}", k - 1);
        assert!(
            p.edges[k].arrow.end != p.edges[k - 1].arrow.end,
            "loop {k} ends apart"
        );
        k += 1;
    }
    // The first loop is a node's one loop: `graph_loop`'s arc.
    assert_eq!(
        p.edges[1].arrow,
        graph_loop(&p.layout, &GraphCell { column: 1, row: 0 }).value
    );
}

/// Three self-loops of one node alone, a grid of one cell that cannot
/// widen, shared one arc and were refused until D169: they nest, and every
/// label has its place right of them.
#[test]
fn three_self_loops_of_a_lone_node_nest() {
    let q = request(1, vec![link(0, 0, 6), link(0, 0, 6), link(0, 0, 6)]);
    let p = placed(&q);
    assert_eq!((p.layout.columns, p.layout.rows), (1, 1));
    assert_clear_of_loops(&q, &p);
    let r = p.layout.radius as f64;
    let c = &p.nodes[0].center;
    let mut k = 0;
    while k < 3 {
        let l = label_box(&q, &p, k);
        assert!(
            l.left >= c.x + r + 4.0,
            "label {k} lies right of the circle"
        );
        let middle = at(&p.edges[k].arrow, 0.5);
        assert!(
            ui_layout::num::abs(p.edges[k].label.y - middle.y) < 1e-9,
            "label {k} level with its loop"
        );
        k += 1;
    }
}

/// Seven self-loops of one node in a grid of two rows, the node in the
/// second row below another: the rows stand apart for the loops and their
/// labels, which keep clear of each other, of the loops and of the node
/// above.
#[test]
fn seven_self_loops_below_another_row_keep_their_labels_clear() {
    let mut links = vec![link(0, 1, 5), link(1, 2, 5), link(2, 3, 5), link(3, 4, 5)];
    let mut k = 0;
    while k < 7 {
        links.push(link(4, 4, 6 + 3 * k));
        k += 1;
    }
    links.push(link(4, 0, 5));
    let q = request(5, links);
    let p = placed(&q);
    assert_eq!((p.layout.columns, p.layout.rows), (4, 2));
    assert_clear_of_loops(&q, &p);
}

/// One self-loop whose label holds seven lines, as a machine's graph gives
/// a state with seven transitions to itself, beside the labels of the edges
/// to and from its neighbours: the label stays above the loop's top or the
/// grid widens; it never lies on the loop.
#[test]
fn a_loop_of_seven_labels_keeps_them_off_its_path() {
    let q = request(
        3,
        vec![
            link(0, 1, 6),
            lines(0, 0, 26, 2),
            lines(1, 1, 26, 7),
            link(1, 2, 6),
        ],
    );
    let p = placed(&q);
    assert_clear_of_loops(&q, &p);
    // The label of the one loop of a node lies above its top.
    let a = &p.edges[2].arrow;
    let mut highest = at(a, 0.0).y;
    let mut k = 1;
    while k <= 256 {
        highest = ui_layout::num::min(highest, at(a, k as f64 / 256.0).y);
        k += 1;
    }
    let top = at(a, 0.5);
    let l = label_box(&q, &p, 2);
    assert!(
        l.bottom <= highest - a.stroke / 2.0,
        "the label lies above the loop: {} and {highest}",
        l.bottom
    );
    assert!(l.left < top.x && top.x < l.right);
    let rise = p.nodes[1].center.y - p.layout.radius as f64 - LOOP as f64 - top.y;
    assert!(
        ui_layout::num::abs(rise) < 1e-9,
        "the loop rises LOOP above its circle"
    );
}

//! The labels of a diagram keep clear (module `diagram`, beyond 0.6.x;
//! entaxis-ui records/console-design.md D124): no edge label overlaps another
//! label, a node box (the square around a circle) or an arrowhead, also where
//! diagonals cross, where three edges share one pair of nodes and in a dense
//! machine of nine states; a label moves along its arc or the grid widens,
//! and a label that finds no place within the limits is refused by name.
//!
//! The boxes are computed here from the positions alone: a label box is its
//! measured box around its centre, a node box the square of the layout's
//! radius around its centre, an arrowhead the bounding box of a triangle
//! `marker` strokes long and as wide, its tip at the arc's end, its axis from
//! the control point to the end. Label widths are those of ui-web's
//! build-time estimate, 7.2 units a character, rounded up, 14 a line.

use ui_layout::diagram::{
    GraphLink, GraphPlaceRequest, GraphPositions, STEP, graph_label_at, graph_place,
};
use ui_layout::graph::{GraphArrow, GraphCell, GraphLabel, some_label};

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

fn link(from: i64, to: i64, chars: i64) -> GraphLink {
    GraphLink {
        from,
        to,
        label: GraphLabel {
            width: width(chars),
            height: 14,
        },
    }
}

fn request(nodes: i64, links: Vec<GraphLink>) -> GraphPlaceRequest {
    GraphPlaceRequest {
        width: 0,
        nodes,
        node: some_label(width(9), 14),
        links,
    }
}

fn placed(q: &GraphPlaceRequest) -> GraphPositions {
    let r = graph_place(q);
    assert_eq!(r.error, "");
    assert_eq!(r.value.unplaced, -1, "every label has a place");
    r.value
}

fn head(a: &GraphArrow) -> Rect {
    let dx = a.end.x - a.control.x;
    let dy = a.end.y - a.control.y;
    let length = ui_layout::num::sqrt(dx * dx + dy * dy).value;
    let ux = dx / length;
    let uy = dy / length;
    let size = a.marker as f64 * a.stroke;
    let bx = a.end.x - ux * size;
    let by = a.end.y - uy * size;
    let px = -uy * size / 2.0;
    let py = ux * size / 2.0;
    let xs = vec![a.end.x, bx + px, bx - px];
    let ys = vec![a.end.y, by + py, by - py];
    let mut r = Rect {
        left: a.end.x,
        top: a.end.y,
        right: a.end.x,
        bottom: a.end.y,
    };
    for x in &xs {
        r.left = ui_layout::num::min(r.left, *x);
        r.right = ui_layout::num::max(r.right, *x);
    }
    for y in &ys {
        r.top = ui_layout::num::min(r.top, *y);
        r.bottom = ui_layout::num::max(r.bottom, *y);
    }
    r
}

/// Asserts that no label of `p` overlaps another label, a node box or an
/// arrowhead, and that the bounds hold every label box.
fn assert_clear(q: &GraphPlaceRequest, p: &GraphPositions) {
    let r = p.layout.radius as f64;
    let mut labels = Vec::new();
    for i in 0..p.edges.len() {
        let c = &p.edges[i].label;
        let b = &q.links[i].label;
        labels.push(Rect {
            left: c.x - b.width as f64 / 2.0,
            top: c.y - b.height as f64 / 2.0,
            right: c.x + b.width as f64 / 2.0,
            bottom: c.y + b.height as f64 / 2.0,
        });
    }
    let mut i = 0;
    while i < labels.len() {
        let l = &labels[i];
        let mut j = 0;
        while j < labels.len() {
            assert!(
                i == j || !overlap(l, &labels[j]),
                "labels {i} and {j} overlap"
            );
            j += 1;
        }
        let mut n = 0;
        while n < p.nodes.len() {
            let c = &p.nodes[n].center;
            let node = Rect {
                left: c.x - r,
                top: c.y - r,
                right: c.x + r,
                bottom: c.y + r,
            };
            assert!(!overlap(l, &node), "label {i} overlaps node {n}");
            n += 1;
        }
        let mut e = 0;
        while e < p.edges.len() {
            assert!(
                !overlap(l, &head(&p.edges[e].arrow)),
                "label {i} overlaps the arrowhead of edge {e}"
            );
            e += 1;
        }
        let b = &p.bounds;
        assert!(
            l.left >= b.x as f64
                && l.top >= b.y as f64
                && l.right <= (b.x + b.width) as f64
                && l.bottom <= (b.y + b.height) as f64,
            "label {i} lies inside the bounds"
        );
        i += 1;
    }
}

/// Two diagonals cross between two rows (the cells (0, 0) to (1, 1) and
/// (1, 0) to (0, 1)), and a long diagonal runs from the last column of the
/// first row to the first of the second: their labels keep clear, the
/// crossing ones moved along their arcs.
#[test]
fn labels_keep_clear_where_diagonals_cross() {
    // Eight nodes: the first row 0 to 3, the second 4 to 7 backwards, so 6
    // is in (1, 1) and 7 in (0, 1).
    let q = request(
        8,
        vec![
            link(0, 6, 7),
            link(1, 7, 7),
            link(3, 7, 8),
            link(7, 3, 6),
            link(0, 1, 6),
            link(4, 5, 6),
        ],
    );
    let p = placed(&q);
    assert_eq!((p.nodes[6].cell.column, p.nodes[6].cell.row), (1, 1));
    assert_clear(&q, &p);
    // At their middles the crossing labels would meet: one of them moved.
    let middle0 = graph_label_at(&p.layout, &cell(0, 0), &cell(1, 1), &q.links[0].label, 0.5);
    let middle1 = graph_label_at(&p.layout, &cell(1, 0), &cell(0, 1), &q.links[1].label, 0.5);
    assert!(p.edges[0].label != middle0.value || p.edges[1].label != middle1.value);
}

/// Three edges between one pair of nodes share one arc: their labels take
/// places along it, the grid widened until three fit.
#[test]
fn three_parallel_edges_keep_their_labels_apart() {
    let q = request(2, vec![link(0, 1, 6), link(0, 1, 7), link(0, 1, 5)]);
    let p = placed(&q);
    assert_clear(&q, &p);
    let one = placed(&request(2, vec![link(0, 1, 7)]));
    assert!(p.layout.across > one.layout.across, "the pitch widened");
    assert_eq!(
        p.layout.across,
        one.layout.across + 16 * STEP,
        "sixteen widenings"
    );
    assert!(p.edges[0].label.x != p.edges[1].label.x && p.edges[1].label.x != p.edges[2].label.x);
}

/// A dense machine of nine states in three rows: a chain with edges back,
/// two self-loops, edges between non-neighbours through other nodes, a long
/// diagonal and a vertical edge over two rows; every label keeps clear.
#[test]
fn a_dense_nine_state_machine_keeps_its_labels_clear() {
    let q = request(
        9,
        vec![
            link(0, 1, 6),
            link(1, 0, 8),
            link(1, 2, 6),
            link(2, 2, 7),
            link(2, 1, 6),
            link(2, 3, 7),
            link(3, 4, 8),
            link(4, 5, 7),
            link(5, 6, 5),
            link(6, 5, 6),
            link(5, 7, 7),
            link(7, 8, 6),
            link(0, 8, 7),
            link(3, 7, 6),
            link(2, 5, 10),
            link(6, 6, 4),
        ],
    );
    let p = placed(&q);
    assert_eq!((p.layout.columns, p.layout.rows), (4, 3));
    assert_eq!(p.edges.len(), 16);
    assert_clear(&q, &p);
}

/// Eight edges between one pair of nodes share one arc and its seven places:
/// however far the grid widens, the eighth label finds none, and the
/// positions name its link and hold no layout. (Three self-loops of one node
/// shared one arc until D169 and were refused so; they nest now, and
/// tests/loops.rs places them.)
#[test]
fn a_label_without_a_place_is_refused_by_name() {
    let mut links = Vec::new();
    let mut k = 0;
    while k < 8 {
        links.push(link(0, 1, 1));
        k += 1;
    }
    let q = request(2, links);
    let r = graph_place(&q);
    assert_eq!(r.error, "");
    assert_eq!(r.value.unplaced, 7);
    assert!(r.value.nodes.is_empty() && r.value.edges.is_empty());
    assert_eq!(r.value.fit.status, "default");
}

fn cell(column: i64, row: i64) -> GraphCell {
    GraphCell { column, row }
}

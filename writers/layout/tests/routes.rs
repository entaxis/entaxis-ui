//! An arc keeps off the circles it does not join (module `diagram`, beyond
//! 0.6.x; entaxis-ui records/console-design.md D127): an edge between two
//! nodes with another between them bends around that node's circle, on the
//! side it bends to, or below a node with a self-loop, and its label keeps
//! clear as every label does (D124).
//!
//! A crossing is found from the positions alone: each arc between two nodes
//! is sampled at 256 points of its quadratic curve, and none may lie nearer
//! than the layout's radius to the centre of a node it does not join. Label
//! widths are those of ui-web's build-time estimate, 7.2 units a character,
//! rounded up, 14 a line.

use ui_layout::diagram::{GraphLink, GraphPlaceRequest, GraphPositions, graph_place};
use ui_layout::graph::GraphLabel;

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

fn request(nodes: i64, chars: i64, links: Vec<GraphLink>) -> GraphPlaceRequest {
    GraphPlaceRequest {
        width: 0,
        nodes,
        node: Some(GraphLabel {
            width: width(chars),
            height: 14,
        }),
        links,
    }
}

fn placed(q: &GraphPlaceRequest) -> GraphPositions {
    let r = graph_place(q);
    assert_eq!(r.error, "");
    assert_eq!(r.value.unplaced, -1, "every label has a place");
    r.value
}

/// The nearest distance of the arc of edge `e` to the centre of node `n`,
/// over 256 points of its curve.
fn nearest(p: &GraphPositions, e: usize, n: usize) -> f64 {
    let a = &p.edges[e].arrow;
    let c = &p.nodes[n].center;
    let mut best = -1.0;
    let mut k = 0;
    while k <= 256 {
        let t = k as f64 / 256.0;
        let rest = 1.0 - t;
        let x = rest * rest * a.start.x + 2.0 * rest * t * a.control.x + t * t * a.end.x;
        let y = rest * rest * a.start.y + 2.0 * rest * t * a.control.y + t * t * a.end.y;
        let dx = x - c.x;
        let dy = y - c.y;
        let d = (dx * dx + dy * dy).sqrt();
        if best < 0.0 || d < best {
            best = d;
        }
        k += 1;
    }
    best
}

/// Asserts that no arc between two nodes of `q` comes nearer than the
/// radius to a node it does not join.
fn assert_no_crossing(q: &GraphPlaceRequest, p: &GraphPositions) {
    let r = p.layout.radius as f64;
    let mut e = 0;
    while e < q.links.len() {
        let l = &q.links[e];
        if l.from != l.to {
            let mut n = 0;
            while n < p.nodes.len() {
                if n as i64 != l.from && n as i64 != l.to {
                    let d = nearest(p, e, n);
                    assert!(
                        d >= r,
                        "the arc of edge {e} crosses node {n}: {d} from its centre"
                    );
                }
                n += 1;
            }
        }
        e += 1;
    }
}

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

/// Asserts that no label of `p` overlaps another label or a node box.
fn assert_labels_clear(q: &GraphPlaceRequest, p: &GraphPositions) {
    let r = p.layout.radius as f64;
    let mut boxes = Vec::new();
    let mut i = 0;
    while i < p.edges.len() {
        let c = &p.edges[i].label;
        let b = &q.links[i].label;
        boxes.push(Rect {
            left: c.x - b.width as f64 / 2.0,
            top: c.y - b.height as f64 / 2.0,
            right: c.x + b.width as f64 / 2.0,
            bottom: c.y + b.height as f64 / 2.0,
        });
        i += 1;
    }
    let mut i = 0;
    while i < boxes.len() {
        let mut j = i + 1;
        while j < boxes.len() {
            assert!(!overlap(&boxes[i], &boxes[j]), "labels {i} and {j} overlap");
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
            assert!(!overlap(&boxes[i], &node), "label {i} overlaps node {n}");
            n += 1;
        }
        i += 1;
    }
}

/// The moves of a todo task, four states in one row: add (Absent to Open),
/// rename (Open to itself), complete and reopen (Open and Done both ways),
/// and delete from Open and from Done to Deleted. Open to Deleted has Done
/// between its ends; it bends below Done, the side an edge to the right
/// bends to, and keeps the radius and the gap off its circle.
#[test]
fn an_edge_over_a_node_bends_around_its_circle() {
    let q = request(
        4,
        7,
        vec![
            link(0, 1, 3),
            link(1, 1, 6),
            link(1, 2, 8),
            link(2, 1, 6),
            link(1, 3, 6),
            link(2, 3, 6),
        ],
    );
    let p = placed(&q);
    assert_eq!((p.layout.columns, p.layout.rows), (4, 1));
    assert_no_crossing(&q, &p);
    assert_labels_clear(&q, &p);
    let r = p.layout.radius as f64;
    let done = &p.nodes[2].center;
    let over = &p.edges[4].arrow;
    assert!(over.control.y > done.y, "Open to Deleted bends below Done");
    assert!(
        nearest(&p, 4, 2) >= r + 3.5,
        "it keeps about the gap off Done's circle"
    );
    // Done to Deleted, between neighbours, keeps graph_arrow's arc.
    let next = &p.edges[5].arrow;
    assert!(next.control.y - done.y < 20.0);
}

/// An edge to the left over a node with a self-loop would bend up, across
/// the loop and its label: it passes below the node instead.
#[test]
fn an_edge_passes_below_a_node_with_a_self_loop() {
    let q = request(3, 5, vec![link(0, 1, 4), link(1, 1, 5), link(2, 0, 6)]);
    let p = placed(&q);
    assert_no_crossing(&q, &p);
    assert_labels_clear(&q, &p);
    let middle = &p.nodes[1].center;
    let back = &p.edges[2].arrow;
    assert!(
        back.control.y > middle.y,
        "the edge passes below the looped node"
    );
}

/// The dense machine of nine states of tests/labels.rs: a vertical edge
/// over two rows, an edge in the second row over a node with a self-loop
/// and a long diagonal; no arc crosses a circle and every label keeps clear.
#[test]
fn no_arc_of_a_dense_machine_crosses_a_circle() {
    let q = request(
        9,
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
    assert_no_crossing(&q, &p);
    assert_labels_clear(&q, &p);
}

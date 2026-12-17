//! The fixture `entaxis-layout-cases` (0.6.x
//! `fixtures/layout/entaxis-layout-cases.spec`): independent input and
//! geometry contracts from Entaxis UI sections 6 and 11. Its functions are
//! ported here as they are; each test is one example case of the fixture,
//! numbered in source order.

mod common;

use common::{B, C, fill, fixed, fraction, size};
use ui_layout::layout::{Child, Layout, eui_layout};

/// Four edges relative to the parent, in CSS pixels.
struct ExpectedBox {
    id: &'static str,
    edges: [f64; 4],
}

/// A named case couples authored requests with hand-specified geometry.
struct LayoutCase {
    b: Layout,
    children: Vec<Child>,
    expected: Vec<ExpectedBox>,
}

/// Each layout function accepts arbitrary sibling counts. This fixture has two
/// Fill children.
fn eui_weighted(id: &str, width: Option<f64>, cap: Option<f64>) -> LayoutCase {
    let first = match cap {
        Some(c) => size("fill", None, None, Some(c)),
        None => fill(),
    };
    LayoutCase {
        b: B::new(id, "row")
            .width_opt(width)
            .height(56.0)
            .gap(20.0)
            .build(),
        children: vec![
            C::new("fixed").w(fixed(200.0)).h(fill()).build(),
            C::new("first").w(first).h(fill()).build(),
            C::new("second")
                .w(size("fill", Some(2.0), None, None))
                .h(fill())
                .build(),
        ],
        expected: if width == Some(1000.0) {
            vec![
                ExpectedBox {
                    id: "fixed",
                    edges: [0.0, 0.0, 200.0, 56.0],
                },
                ExpectedBox {
                    id: "first",
                    edges: [
                        220.0,
                        0.0,
                        if cap.is_none() { 473.3333333333 } else { 420.0 },
                        56.0,
                    ],
                },
                ExpectedBox {
                    id: "second",
                    edges: [
                        if cap.is_none() { 493.3333333333 } else { 440.0 },
                        0.0,
                        1000.0,
                        56.0,
                    ],
                },
            ]
        } else if width == Some(220.0) {
            vec![
                ExpectedBox {
                    id: "fixed",
                    edges: [0.0, 0.0, 200.0, 56.0],
                },
                ExpectedBox {
                    id: "first",
                    edges: [220.0, 0.0, 220.0, 56.0],
                },
                ExpectedBox {
                    id: "second",
                    edges: [240.0, 0.0, 240.0, 56.0],
                },
            ]
        } else {
            vec![]
        },
    }
}

/// A centered float above the substrate, then a constrained column and an RTL
/// row.
fn eui_layout_cases() -> Vec<LayoutCase> {
    vec![
        eui_weighted("L01", Some(1000.0), None),
        eui_weighted("L02", Some(1000.0), Some(200.0)),
        eui_weighted("L03", Some(220.0), None),
        LayoutCase {
            b: B::new("stack", "stack")
                .width(296.0)
                .height(88.0)
                .padding(8.0)
                .align("center")
                .build(),
            children: vec![
                C::new("base").w(fill()).h(fill()).build(),
                C::new("above").w(fixed(120.0)).h(fixed(40.0)).build(),
            ],
            expected: vec![
                ExpectedBox {
                    id: "base",
                    edges: [8.0, 8.0, 288.0, 80.0],
                },
                ExpectedBox {
                    id: "above",
                    edges: [88.0, 24.0, 208.0, 64.0],
                },
            ],
        },
        LayoutCase {
            b: B::new("column", "column")
                .width(296.0)
                .height(112.0)
                .border(2.0)
                .padding(6.0)
                .gap(8.0)
                .align("end")
                .build(),
            children: vec![
                C::new("first").w(fraction(0.5)).h(fixed(48.0)).build(),
                C::new("second").w(fill()).h(fill()).build(),
            ],
            expected: vec![
                ExpectedBox {
                    id: "first",
                    edges: [148.0, 8.0, 288.0, 56.0],
                },
                ExpectedBox {
                    id: "second",
                    edges: [8.0, 64.0, 288.0, 104.0],
                },
            ],
        },
        LayoutCase {
            b: B::new("rtl", "row")
                .width(296.0)
                .height(56.0)
                .direction("rtl")
                .gap(8.0)
                .distribution("space-between")
                .build(),
            children: vec![
                C::new("first").pw(96.0).ph(56.0).build(),
                C::new("second").pw(120.0).ph(56.0).build(),
            ],
            expected: vec![
                ExpectedBox {
                    id: "first",
                    edges: [200.0, 0.0, 296.0, 56.0],
                },
                ExpectedBox {
                    id: "second",
                    edges: [0.0, 0.0, 120.0, 56.0],
                },
            ],
        },
    ]
}

/// Compare numeric edges in logical units, or in physical pixels at a declared
/// scale.
fn eui_edges_match(actual: &[f64], expected: &[f64], tolerance: f64) -> bool {
    actual.len() == 4
        && expected.len() == 4
        && (0..4).all(|i| (actual[i] - expected[i]).abs() <= tolerance)
}

/// Compare logical edges without depending on the target's pixel rounding.
fn eui_geometry_matches(sample: &LayoutCase) -> bool {
    let r = eui_layout(&sample.b, &sample.children);
    let fs = &r.frames;
    fs.len() == sample.expected.len()
        && (0..fs.len()).all(|i| {
            let f = &fs[i];
            let e = &sample.expected[i];
            f.id == e.id
                && f.z == i as i64
                && eui_edges_match(
                    &[f.x, f.y, f.x + f.width, f.y + f.height],
                    &e.edges,
                    0.000001,
                )
        })
        && if sample.b.id == "L03" {
            r.findings.len() == 1
                && r.findings[0].code == "UI102"
                && r.findings[0].parent == "L03"
                && r.findings[0].deficit.present
                && r.findings[0].deficit.value == 20.0
                && r.findings[0].reservations.present
                && r.findings[0].reservations.value == vec![200.0, 0.0, 0.0]
                && r.findings[0].gap_space.present
                && r.findings[0].gap_space.value == 40.0
        } else {
            r.findings.is_empty()
        }
}

/// Cases with independent geometry checks, plus an unbounded allocation
/// refusal.
fn eui_layout_evidence() -> Vec<String> {
    let hug = eui_weighted("L04", None, None);
    let rejection = eui_layout(&hug.b, &hug.children);
    let mut ids: Vec<String> = eui_layout_cases()
        .iter()
        .filter(|s| eui_geometry_matches(s))
        .map(|s| s.b.id.clone())
        .collect();
    let codes: Vec<&str> = rejection.findings.iter().map(|f| f.code.as_str()).collect();
    if rejection.frames.is_empty()
        && codes == ["UI101", "UI101"]
        && rejection.findings[0].path == ["L04.width", "first.fill", "L04.width"]
    {
        ids.push("L04".to_string());
    }
    ids
}

#[test]
fn eui_layout_evidence_1() {
    assert_eq!(
        eui_layout_evidence(),
        ["L01", "L02", "L03", "stack", "column", "rtl", "L04"]
    );
}

/// Verify additional constraint families independently of paint.
fn eui_sizes(b: &Layout, cs: &[Child]) -> Vec<f64> {
    let r = eui_layout(b, cs);
    let mut out = vec![r.width, r.height];
    out.extend(r.frames.iter().map(|f| f.width));
    out.extend(r.frames.iter().map(|f| f.height));
    out
}

#[test]
fn eui_sizes_1() {
    let b = B::new("row", "row").width(100.0).build();
    let cs = [
        C::new("a")
            .w(size("fill", None, Some(10.0), Some(20.0)))
            .build(),
        C::new("b")
            .w(size("fill", Some(2.0), Some(10.0), Some(40.0)))
            .build(),
        C::new("c").w(fill()).build(),
    ];
    assert_eq!(
        eui_sizes(&b, &cs),
        [100.0, 0.0, 20.0, 40.0, 40.0, 0.0, 0.0, 0.0]
    );
}

#[test]
fn eui_sizes_2() {
    let b = B::new("line", "row").width(100.0).gap(10.0).build();
    let cs = [
        C::new("a").w(fraction(0.25)).build(),
        C::new("b").w(fill()).build(),
    ];
    assert_eq!(eui_sizes(&b, &cs), [100.0, 0.0, 25.0, 65.0, 0.0, 0.0]);
}

#[test]
fn eui_sizes_3() {
    let b = B::new("hug", "column").gap(5.0).build();
    let cs = [
        C::new("a").pw(70.0).ph(40.0).build(),
        C::new("b").w(fill()).ph(10.0).build(),
    ];
    assert_eq!(eui_sizes(&b, &cs), [70.0, 55.0, 70.0, 70.0, 40.0, 10.0]);
}

#[test]
fn eui_sizes_4() {
    let b = B::new("wrap", "row").width(60.0).build();
    let cs = [C::new("text")
        .w(fill())
        .ph(12.0)
        .ms(&[(60.0, 24.0), (120.0, 12.0)])
        .build()];
    assert_eq!(eui_sizes(&b, &cs), [60.0, 24.0, 60.0, 24.0]);
}

#[test]
fn eui_sizes_5() {
    let b = B::new("scroller", "scroll")
        .height(40.0)
        .width(100.0)
        .scroll_axis("height")
        .build();
    let cs = [
        C::new("a").pw(40.0).ph(50.0).build(),
        C::new("b").pw(40.0).ph(50.0).build(),
    ];
    assert_eq!(eui_sizes(&b, &cs), [100.0, 40.0, 40.0, 40.0, 50.0, 50.0]);
}

#[test]
fn eui_sizes_6() {
    let b = B::new("empty", "row").gap(4.0).padding(5.0).build();
    assert_eq!(eui_sizes(&b, &[]), [10.0, 10.0]);
}

/// The codes are stable even if the suggested correction changes.
fn eui_layout_codes(b: &Layout, cs: &[Child]) -> Vec<String> {
    eui_layout(b, cs)
        .findings
        .iter()
        .map(|f| f.code.clone())
        .collect()
}

#[test]
fn eui_layout_codes_1() {
    let b = B::new("viewport", "scroll")
        .height(60.0)
        .width(50.0)
        .scroll_axis("height")
        .build();
    let cs = [C::new("submit").pw(100.0).ph(50.0).required(true).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI102", "UI104"]);
}

#[test]
fn eui_layout_codes_2() {
    let b = B::new("viewport", "scroll")
        .height(60.0)
        .width(50.0)
        .scroll_axis("height")
        .build();
    let cs = [C::new("submit").pw(50.0).ph(100.0).required(true).build()];
    assert_eq!(eui_layout_codes(&b, &cs), Vec::<String>::new());
}

#[test]
fn eui_layout_codes_3() {
    let b = B::new("viewport", "scroll")
        .width(50.0)
        .scroll_axis("height")
        .build();
    assert_eq!(eui_layout_codes(&b, &[]), ["UI100"]);
}

#[test]
fn eui_layout_codes_4() {
    let b = B::new("p", "row").gap(-1.0).build();
    assert_eq!(eui_layout_codes(&b, &[]), ["UI100"]);
}

#[test]
fn eui_layout_codes_5() {
    let b = B::new("p", "row").width(100.0).build();
    let cs = [C::new("a")
        .w(size("fixed", Some(10.0), None, Some(9.0)))
        .build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI100"]);
}

#[test]
fn eui_layout_codes_6() {
    let b = B::new("p", "row").build();
    let cs = [C::new("a").w(size("fill", Some(0.0), None, None)).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI100"]);
}

#[test]
fn eui_layout_codes_7() {
    let b = B::new("p", "row").build();
    let cs = [C::new("a").w(fraction(1.2)).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI100"]);
}

#[test]
fn eui_layout_codes_8() {
    let b = B::new("p", "row").build();
    let cs = [C::new("a")
        .w(size("hug", None, Some(12.0), Some(6.0)))
        .build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI100"]);
}

#[test]
fn eui_layout_codes_9() {
    let b = B::new("p", "scroll")
        .height(100.0)
        .scroll_axis("height")
        .build();
    let cs = [C::new("a").h(fraction(0.5)).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI101"]);
}

#[test]
fn eui_layout_codes_10() {
    let b = B::new("p", "column").build();
    let cs = [C::new("a").w(fill()).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI101"]);
}

#[test]
fn eui_layout_codes_11() {
    let b = B::new("p", "column").writing("vertical-rl").build();
    assert_eq!(eui_layout_codes(&b, &[]), ["UI401"]);
}

#[test]
fn eui_layout_codes_12() {
    let b = B::new("p", "row").width(80.0).overflow("clip").build();
    let cs = [C::new("action").required(true).pw(100.0).ph(32.0).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI102", "UI104"]);
}

#[test]
fn eui_layout_codes_13() {
    let b = B::new("p", "row").width(80.0).build();
    let cs = [C::new("text").w(fill()).ms(&[(100.0, 32.0)]).build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI105"]);
}

#[test]
fn eui_layout_codes_14() {
    let b = B::new("p", "row").build();
    let cs = [C::new("a").build(), C::new("a").build()];
    assert_eq!(eui_layout_codes(&b, &cs), ["UI012"]);
}

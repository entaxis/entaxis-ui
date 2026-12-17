//! What the 0.6.x functions give for inputs outside the fixtures, each
//! expectation as the pinned Entaxis 0.7.3 release answers the same call
//! (`query ... | select to_json(<call>)`): an unknown result (null), the error
//! it stops with, or a value.

mod common;

use common::{B, C, fixed, nums, size, variant};
use ui_layout::fitting::{
    FitInput, FitParams, FitPoint, eui_fit_climb, eui_fit_grid, eui_fit_point, eui_fit_rows,
    eui_fit_start, eui_fit_step, eui_fit_trial, eui_fit_width, fit_compact, fit_measures,
    fit_params, fit_search,
};
use ui_layout::graph::{
    GraphCell, GraphLabel, GraphLayout, GraphParams, GraphPoint, GraphRequest, graph_arrow,
    graph_center, graph_clearance, graph_fit, graph_grid, graph_limits, graph_rank,
    graph_search_invariants, graph_search_measures, graph_search_params, graph_search_readable,
    no_label, some_label,
};
use ui_layout::layout::{
    Axis, Demand, Frame, Layout, Shares, eui_axis, eui_frame, eui_intrinsic, eui_linear,
    eui_place_layout, eui_redistribute, eui_reserve, eui_shared, eui_snap, eui_unresolved,
    eui_variant,
};
use ui_layout::num::sqrt;
use ui_layout::opt::{no_num, some_num};
use ui_layout::page::{PageLayout, frame, valid_layout};
use ui_layout::placement::{eui_place_measured, no_placement};

fn demand(id: &str, s: ui_layout::layout::Size) -> Demand {
    Demand {
        id: id.to_string(),
        size: s,
        preferred: no_num(),
    }
}

fn row() -> Layout {
    B::new("p", "row").build()
}

fn axis(inner: f64, sizes: &[f64], offsets: &[f64]) -> Axis {
    Axis {
        inner,
        sizes: sizes.to_vec(),
        offsets: offsets.to_vec(),
        findings: vec![],
    }
}

// Item: a choice no valid variant matches is unknown.

#[test]
fn eui_variant_negative_viewport() {
    let r = eui_variant(
        &nums(&[("viewport", -5.0)]),
        &[variant("base", None, None, None)],
    );
    assert!(!r.present);
    let r = eui_variant(
        &nums(&[("pane", 500.0), ("viewport", -5.0)]),
        &[
            variant("rail", Some("pane"), None, Some(360.0)),
            variant("base", None, None, None),
        ],
    );
    assert!(!r.present);
}

#[test]
fn eui_place_group_negative_viewport() {
    use ui_layout::placement::{OptListOfResponsive, Responsive, eui_place_group};
    let body = r#"["ChapterLink","open","body"]"#;
    let tree = common::tree(vec![common::instance(
        "body",
        body,
        &[r#"["ChapterLink","open"]"#],
        "Column",
        "column",
        ".1000",
        "",
        &[
            ("gap", "space.sm"),
            ("padding", "space.lg"),
            ("width", "fill"),
        ],
    )]);
    let mut env = no_placement();
    env.width = some_num(320.0);
    env.offers = ui_layout::opt::some_num_map(&nums(&[("viewport", -5.0)]));
    env.variants = OptListOfResponsive {
        present: true,
        value: vec![Responsive {
            when: variant("plain", None, None, None),
            layout: Default::default(),
        }],
    };
    assert!(!eui_place_group(&tree, body, &env).present);
}

// Item: errors.

#[test]
fn eui_snap_zero_scale() {
    let f = Frame {
        id: "a".to_string(),
        x: 1.0,
        y: 1.0,
        width: 1.0,
        height: 1.0,
        z: 0,
    };
    assert_eq!(eui_snap(&f, 0.0).error, "eui_snap(): division by zero");
    assert_eq!(eui_snap(&f, -0.0).error, "eui_snap(): division by zero");
    assert_eq!(eui_snap(&f, 1.0).error, "");
}

#[test]
fn eui_fit_rows_zero_columns() {
    let r = eui_fit_rows(&[2, 3], 0);
    assert_eq!(r.error, "eui_fit_rows(): division by zero");
    let r = eui_fit_rows(&[], 0);
    assert!(r.error.is_empty() && r.present && r.value == 0);
    assert_eq!(eui_fit_rows(&[2, 3], -1).value, -5);
}

#[test]
fn eui_fit_width_without_tracks_or_variant() {
    let empty = PageLayout {
        name: "g".to_string(),
        variants: vec![frame(0, vec![], 0, 0, 0)],
    };
    assert_eq!(
        eui_fit_width(&empty, 500).error,
        "eui_fit_width(): division by zero"
    );
    let narrow = PageLayout {
        name: "g".to_string(),
        variants: vec![frame(100, vec![0], 0, 0, 0)],
    };
    let r = eui_fit_width(&narrow, 500);
    assert!(r.error.is_empty() && !r.present);
}

#[test]
fn eui_fit_step_empty_trace() {
    let cfg = FitInput {
        min_card: 320,
        gap: 16,
        groups: vec![2],
    };
    assert!(!eui_fit_step(&[], &cfg).present);
}

#[test]
fn sqrt_negative() {
    assert_eq!(sqrt(-1.0).error, "sqrt(): argument must not be negative");
    let z = sqrt(-0.0);
    assert!(z.error.is_empty() && z.value == 0.0 && z.value.is_sign_positive());
}

// Item: requests without their values, absent measurements.

#[test]
fn eui_reserve_without_value() {
    assert!(!eui_reserve(&demand("a", size("fraction", None, None, None)), 100.0).present);
    assert!(!eui_reserve(&demand("a", size("fixed", None, None, None)), 100.0).present);
    assert!(!eui_reserve(&demand("a", size("fixed", None, Some(5.0), None)), 100.0).present);
    assert!(!eui_reserve(&demand("a", size("fraction", None, None, Some(5.0))), 100.0).present);
    assert_eq!(eui_reserve(&demand("a", fixed(5.0)), 100.0), some_num(5.0));
}

#[test]
fn eui_axes_without_value() {
    let no_fixed = demand("a", size("fixed", None, None, None));
    let no_fraction = demand("b", size("fraction", None, None, None));
    assert!(!eui_intrinsic(&no_fixed).present);
    assert!(
        !eui_linear(
            &row(),
            "width",
            &some_num(100.0),
            std::slice::from_ref(&no_fixed)
        )
        .present
    );
    assert!(
        !eui_linear(
            &row(),
            "width",
            &some_num(100.0),
            &[demand("a", fixed(5.0)), no_fraction.clone()]
        )
        .present
    );
    assert!(!eui_linear(&row(), "width", &no_num(), std::slice::from_ref(&no_fixed)).present);
    assert!(
        !eui_shared(
            &row(),
            "height",
            &some_num(100.0),
            std::slice::from_ref(&no_fraction)
        )
        .present
    );
    assert!(
        !eui_shared(
            &row(),
            "height",
            &some_num(100.0),
            &[
                demand("a", common::fill()),
                demand("b", size("fixed", None, None, None))
            ]
        )
        .present
    );
    let wide = B::new("p", "row").width(100.0).build();
    assert!(!eui_axis(&wide, "width", 0.0, std::slice::from_ref(&no_fixed)).present);
    assert!(eui_unresolved(&row(), "width", &[no_fixed], false).is_empty());
}

#[test]
fn eui_place_layout_without_value() {
    let b = B::new("p", "row").width(100.0).build();
    let unknown = [C::new("a")
        .w(fixed(10.0))
        .h(size("fixed", None, None, None))
        .build()];
    assert!(!eui_place_layout(&b, &unknown, 0.0, &axis(100.0, &[10.0], &[0.0])).present);
    let missing = [C::new("a")
        .w(fixed(10.0))
        .h(size("fixed", None, None, None))
        .ms(&[(30.0, 4.0)])
        .build()];
    let r = eui_place_layout(&b, &missing, 0.0, &axis(100.0, &[10.0], &[0.0]));
    assert!(r.present);
    assert_eq!((r.value.width, r.value.height), (100.0, 0.0));
    assert!(r.value.frames.is_empty());
    assert_eq!(r.value.findings.len(), 1);
    assert_eq!(r.value.findings[0].code, "UI105");
    assert_eq!(r.value.findings[0].reservations.value, vec![10.0]);
}

/// The outcome of `eui_place_measured`: its error, else `None` for unknown,
/// else the codes and frame widths.
type Outcome = Result<Option<(Vec<String>, Vec<f64>)>, String>;

fn measured(b: &Layout, cs: &[ui_layout::layout::Child]) -> Outcome {
    let r = eui_place_measured(b, cs);
    if !r.error.is_empty() {
        return Err(r.error);
    }
    if !r.present {
        return Ok(None);
    }
    Ok(Some((
        r.value.findings.iter().map(|f| f.code.clone()).collect(),
        r.value.frames.iter().map(|f| f.width).collect(),
    )))
}

const LEN_OF_NULL: &str = "eui_place_measured(): let.missing: len() of null";

#[test]
fn eui_place_measured_absent_measurements() {
    let b = B::new("p", "row").width(100.0).build();
    let hug = || size("hug", None, None, None);
    let err = |cs: &[ui_layout::layout::Child]| measured(&b, cs);
    assert_eq!(
        err(&[C::new("a").pw(10.0).build()]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(
        err(&[C::new("a").w(hug()).pw(10.0).build()]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(
        err(&[C::new("a").w(hug()).build()]),
        Ok(Some((vec!["UI105".to_string()], vec![])))
    );
    assert_eq!(
        err(&[C::new("a").h(hug()).build()]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(err(&[C::new("a").build()]), Err(LEN_OF_NULL.to_string()));
    assert_eq!(
        err(&[C::new("a").w(fixed(5.0)).h(hug()).build()]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(
        err(&[C::new("a").w(fixed(5.0)).h(hug()).ms(&[]).build()]),
        Ok(Some((vec!["UI105".to_string()], vec![])))
    );
    assert_eq!(
        err(&[
            C::new("a").w(fixed(5.0)).h(fixed(3.0)).build(),
            C::new("b").h(hug()).build()
        ]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(
        err(&[
            C::new("a").w(hug()).build(),
            C::new("b").w(fixed(5.0)).h(hug()).build()
        ]),
        Err(LEN_OF_NULL.to_string())
    );
    let invalid = B::new("p", "row").gap(-1.0).build();
    assert_eq!(
        measured(&invalid, &[C::new("a").w(fixed(5.0)).h(hug()).build()]),
        Err(LEN_OF_NULL.to_string())
    );
    assert_eq!(
        err(&[C::new("a").w(hug()).pw(10.0).ph(4.0).build()]),
        Ok(Some((vec![], vec![10.0])))
    );
    assert_eq!(
        err(&[C::new("a").pw(10.0).ph(4.0).build()]),
        Ok(Some((vec![], vec![10.0])))
    );
}

#[test]
fn eui_place_measured_unknown_test() {
    let b = B::new("p", "row").width(100.0).build();
    let hug = || size("hug", None, None, None);
    assert_eq!(
        measured(&b, &[C::new("a").pw(10.0).ms(&[]).build()]),
        Ok(None)
    );
    assert_eq!(measured(&b, &[C::new("a").ms(&[]).build()]), Ok(None));
    assert_eq!(
        measured(&b, &[C::new("a").w(hug()).pw(10.0).ms(&[]).build()]),
        Ok(None)
    );
    assert_eq!(
        measured(
            &b,
            &[C::new("a").w(hug()).pw(10.0).ms(&[(10.0, 3.0)]).build()]
        ),
        Ok(Some((vec![], vec![10.0])))
    );
    assert_eq!(
        measured(
            &b,
            &[
                C::new("a").pw(10.0).ms(&[]).build(),
                C::new("b").w(hug()).build()
            ]
        ),
        Ok(None)
    );
    let invalid = B::new("p", "row").gap(-1.0).build();
    assert_eq!(
        measured(&invalid, &[C::new("a").pw(10.0).ms(&[]).build()]),
        Ok(Some((vec!["UI100".to_string()], vec![])))
    );
}

// Org decision P-L2: Int arithmetic is exact within 64 bits, and a step that
// would leave them is refused with an error naming the function, the
// operation and its operands, prefixed by each caller. 0.6.x continues in the
// unsigned range and then in floats instead: a deliberate difference.

const MAX: i64 = i64::MAX;
const MIN: i64 = i64::MIN;

fn grid(columns: i64, rows: i64, across: i64, down: i64, radius: i64) -> GraphLayout {
    GraphLayout {
        columns,
        rows,
        width: 0,
        height: 0,
        inset: 0,
        left: 7,
        right: 0,
        top: 11,
        bottom: 0,
        across,
        down,
        radius,
        column_y: 0,
        row_x: 0,
    }
}

fn point(x: f64, y: f64) -> GraphPoint {
    GraphPoint { x, y }
}

fn cell(column: i64, row: i64) -> GraphCell {
    GraphCell { column, row }
}

fn cfg(gap: i64) -> FitInput {
    FitInput {
        min_card: 320,
        gap,
        groups: vec![2, 3, 2, 7],
    }
}

fn request(width: i64, columns: i64, rows: i64) -> GraphRequest {
    GraphRequest {
        width,
        columns,
        rows,
        node: no_label(),
        column: no_label(),
        row: no_label(),
    }
}

const WIDTH_GAPS: &str = "eui_fit_width(): Int overflow in 2 * 9223372036854775807";
const SQUARE: &str = "graph_limits(): Int overflow in 3037000500 * 3037000500";

/// 0.6.x keeps 3037000500^2 as an unsigned integer; P-L2 refuses it.
#[test]
fn overflow_graph_limits() {
    let q = GraphRequest {
        width: 100,
        columns: 2,
        rows: 2,
        node: some_label(3037000500, 1),
        column: no_label(),
        row: no_label(),
    };
    assert_eq!(graph_limits(&q).error, SQUARE);
}

/// 0.6.x squares these in floats or in the unsigned range; P-L2 refuses them.
/// The centers themselves stay within 64 bits.
#[test]
fn overflow_graph_arrow() {
    let g = grid(3, 2, 5000000000, 3, 1);
    assert_eq!(
        graph_arrow(&g, &cell(0, 0), &cell(2, 1)).error,
        "graph_arrow(): Int overflow in 10000000000 * 10000000000"
    );
    assert_eq!(graph_center(&g, 2, 1).value, point(10000000007.0, 14.0));
    let g = grid(2, 2, 4000000000, 3000000000, 1);
    assert_eq!(
        graph_arrow(&g, &cell(0, 0), &cell(1, 1)).error,
        "graph_arrow(): Int overflow in 4000000000 * 4000000000"
    );
    let g = grid(2, 2, 3037000500, 1, 2);
    assert_eq!(
        graph_arrow(&g, &cell(1, 1), &cell(0, 0)).error,
        "graph_arrow(): Int overflow in -3037000500 * -3037000500"
    );
    let g = grid(3, 1, MAX, 1, 1);
    assert_eq!(
        graph_arrow(&g, &cell(0, 0), &cell(2, 0)).error,
        "graph_arrow(): graph_center(): Int overflow in 2 * 9223372036854775807"
    );
}

#[test]
fn overflow_graph_center() {
    let r = graph_center(&grid(3, 1, MAX, 1, 1), 2, 0);
    assert_eq!(
        r.error,
        "graph_center(): Int overflow in 2 * 9223372036854775807"
    );
    assert!(!r.present);
}

#[test]
fn overflow_graph_grid() {
    let m = graph_limits(&request(278, 4, 3)).value;
    assert_eq!(
        graph_grid(&request(278, MAX, 3), &m, 2, 4, 56).error,
        "graph_grid(): Int overflow in 9223372036854775806 * 2"
    );
}

#[test]
fn overflow_graph_clearance() {
    assert_eq!(
        graph_clearance(&grid(2, 2, 5, 5, MAX)).error,
        "graph_clearance(): Int overflow in 2 * 9223372036854775807"
    );
}

#[test]
fn overflow_graph_fit() {
    assert_eq!(
        graph_fit(&request(278, 1 << 62, 3)).error,
        "graph_fit(): graph_grid(): Int overflow in 4611686018427387903 * 112"
    );
}

#[test]
fn overflow_graph_rank() {
    assert_eq!(
        graph_rank(MAX, 4, 56).error,
        "graph_rank(): Int overflow in 16 * 9223372036854775807"
    );
}

fn labelled(width: i64) -> GraphParams {
    GraphParams {
        node: GraphLabel { width, height: 1 },
        ..graph_search_params()
    }
}

#[test]
fn overflow_graph_search_invariants() {
    let p = labelled(3037000500);
    assert_eq!(
        graph_search_invariants(&p, p.width).error,
        format!("graph_search_invariants(): {SQUARE}")
    );
}

#[test]
fn overflow_graph_search_measures() {
    let p = GraphParams {
        across: MAX,
        ..graph_search_params()
    };
    assert_eq!(
        graph_search_measures(&p, p.width).error,
        "graph_search_measures(): graph_grid(): Int overflow in 3 * 9223372036854775807"
    );
}

#[test]
fn overflow_graph_search_readable() {
    assert_eq!(
        graph_search_readable(&labelled(3037000500)).error,
        format!("graph_search_readable(): graph_search_invariants(): {SQUARE}")
    );
}

#[test]
fn overflow_eui_fit_width() {
    assert_eq!(
        eui_fit_width(&eui_fit_grid(864, 1216, MAX), 1300).error,
        WIDTH_GAPS
    );
}

#[test]
fn overflow_eui_fit_rows() {
    assert_eq!(
        eui_fit_rows(&[1 << 62, 1 << 62], 1).error,
        "eui_fit_rows(): Int overflow in 4611686018427387904 + 4611686018427387904"
    );
    assert_eq!(
        eui_fit_rows(&[MIN], -1).error,
        "eui_fit_rows(): Int overflow in ceil(-9223372036854775808 / -1)"
    );
}

#[test]
fn overflow_eui_fit_point() {
    assert_eq!(
        eui_fit_point(MAX, 1216, &cfg(16)).error,
        "eui_fit_point(): Int overflow in 9223372036854775807 + 1"
    );
    assert_eq!(
        eui_fit_point(864, 1216, &cfg(MAX)).error,
        format!("eui_fit_point(): {WIDTH_GAPS}")
    );
}

#[test]
fn overflow_eui_fit_start() {
    assert_eq!(
        eui_fit_start(&cfg(MAX)).error,
        format!("eui_fit_start(): eui_fit_point(): {WIDTH_GAPS}")
    );
}

fn low_point() -> FitPoint {
    FitPoint {
        one_until: MIN,
        two_until: 1216,
        score: 0,
        min_width: 0,
        feasible: true,
    }
}

#[test]
fn overflow_eui_fit_trial() {
    assert_eq!(
        eui_fit_trial(&low_point(), true, &cfg(16)).error,
        "eui_fit_trial(): Int overflow in -9223372036854775808 - 64"
    );
}

#[test]
fn overflow_eui_fit_step() {
    assert_eq!(
        eui_fit_step(&[low_point()], &cfg(16)).error,
        "eui_fit_step(): eui_fit_trial(): Int overflow in -9223372036854775808 - 64"
    );
}

#[test]
fn overflow_eui_fit_climb() {
    assert_eq!(
        eui_fit_climb(&cfg(MAX)).error,
        format!("eui_fit_climb(): eui_fit_start(): eui_fit_point(): {WIDTH_GAPS}")
    );
}

fn gapped(gap: i64) -> FitParams {
    FitParams {
        gap,
        ..fit_params()
    }
}

#[test]
fn overflow_fit_measures() {
    let p = FitParams {
        one_until: MAX,
        ..fit_params()
    };
    assert_eq!(
        fit_measures(&p).error,
        "fit_measures(): eui_fit_point(): Int overflow in 9223372036854775807 + 1"
    );
}

#[test]
fn overflow_fit_search() {
    assert_eq!(
        fit_search(&gapped(MAX)).error,
        format!("fit_search(): eui_fit_climb(): eui_fit_start(): eui_fit_point(): {WIDTH_GAPS}")
    );
}

#[test]
fn overflow_fit_compact() {
    assert_eq!(
        fit_compact(&gapped(MAX)).error,
        format!("fit_compact(): fit_measures(): eui_fit_point(): {WIDTH_GAPS}")
    );
}

#[test]
fn overflow_valid_layout() {
    let rule = PageLayout {
        name: "x".to_string(),
        variants: vec![frame(0, vec![0], 0, 1, 1 << 62)],
    };
    assert_eq!(
        valid_layout(&rule).error,
        "valid_layout(): Int overflow in 2 * 4611686018427387904"
    );
}

/// A score near 2^62, inside 64 bits: as 0.6.x answers.
#[test]
fn eui_fit_point_large_breakpoints() {
    let cfg = FitInput {
        min_card: 1,
        gap: 16,
        groups: vec![2],
    };
    let p = eui_fit_point(4611686018427387904, 4611686018427387904, &cfg);
    assert_eq!(p.error, "");
    assert_eq!(p.value.score, 4611686018427388706);
    assert_eq!(p.value.min_width, 384);
    assert!(!p.value.feasible);
}

/// Every Int input within 2^30 in magnitude (and the groups' total too): no
/// step is refused, except the square of an arrow's span beyond 3037000499
/// units, which leaves 64 bits. The tests also run with overflow checks, which
/// stop at any unchecked overflow.
#[test]
fn int_within_2_30() {
    let big: i64 = 1 << 30;
    for a in [big, -big, 0] {
        for b in [big, -big, 0] {
            for gap in [big, -big] {
                for min_card in [big, -big] {
                    let c = FitInput {
                        min_card,
                        gap,
                        groups: vec![big / 2, -(big / 2)],
                    };
                    assert_eq!(eui_fit_point(a, b, &c).error, "");
                    assert_eq!(eui_fit_climb(&c).error, "");
                    let p = FitParams {
                        min_card,
                        gap,
                        groups: vec![big],
                        one_until: a,
                        two_until: b,
                    };
                    assert_eq!(fit_compact(&p).error, "");
                    assert_eq!(fit_search(&p).error, "");
                }
            }
        }
    }
    let label = GraphLabel {
        width: big,
        height: big,
    };
    for width in [big, -big] {
        for count in [big, -big, 1] {
            for x in [big, -big] {
                let p = GraphParams {
                    width,
                    columns: count,
                    rows: count,
                    node: label.clone(),
                    column: label.clone(),
                    row: label.clone(),
                    across: x,
                    inset: x,
                    margin: x,
                };
                assert_eq!(graph_search_measures(&p, width).error, "");
                assert_eq!(graph_search_invariants(&p, width).error, "");
                assert_eq!(graph_search_readable(&p).error, "");
                let f = graph_fit(&request(width, count, count));
                assert_eq!(f.error, "");
                if f.value.layout.present {
                    let g = &f.value.layout.value;
                    let last = cell(g.columns - 1, g.rows - 1);
                    assert_eq!(graph_center(g, last.column, last.row).error, "");
                    let span = (g.columns - 1) * g.across;
                    let over = |sign: i64| {
                        let d = sign * span;
                        if span > 3037000499 {
                            format!("graph_arrow(): Int overflow in {d} * {d}")
                        } else {
                            String::new()
                        }
                    };
                    assert_eq!(graph_arrow(g, &cell(0, 0), &last).error, over(1));
                    assert_eq!(graph_arrow(g, &last, &cell(0, 0)).error, over(-1));
                }
            }
        }
    }
}

// Org decision P-L3: lists that run in parallel (one entry per child or
// demand) and differ in length are refused with an error naming the function
// and the two lengths. 0.6.x reads a missing entry as null, which leaves a
// field null, has no effect, or stops with its own error: a deliberate
// difference. Validated layouts never reach it.

fn shares(widths: &[f64]) -> Shares {
    Shares {
        widths: widths.to_vec(),
        remaining: 10.0,
    }
}

#[test]
fn lengths_eui_redistribute() {
    let fill = demand("a", common::fill());
    let r = eui_redistribute(&[fill.clone(), fill.clone()], &shares(&[0.0]));
    assert_eq!(r.error, "eui_redistribute(): 2 demands, 1 widths");
    let r = eui_redistribute(std::slice::from_ref(&fill), &shares(&[0.0, 0.0]));
    assert_eq!(r.error, "eui_redistribute(): 1 demands, 2 widths");
    let r = eui_redistribute(&[demand("a", fixed(3.0))], &shares(&[]));
    assert_eq!(r.error, "eui_redistribute(): 1 demands, 0 widths");
    let r = eui_redistribute(std::slice::from_ref(&fill), &shares(&[0.0]));
    assert_eq!(r.error, "");
    assert_eq!(r.value.widths, vec![10.0]);
}

#[test]
fn lengths_eui_frame() {
    let child = C::new("a").build();
    let full = axis(10.0, &[4.0], &[2.0]);
    let r = eui_frame(&row(), &child, 0.0, &axis(10.0, &[], &[1.0]), &full, 0);
    assert_eq!(r.error, "eui_frame(): child index 0, 0 axis entries");
    let rtl = B::new("p", "row").direction("rtl").build();
    let r = eui_frame(&rtl, &child, 2.5, &axis(10.0, &[4.0], &[]), &full, 0);
    assert_eq!(r.error, "eui_frame(): child index 0, 0 axis entries");
    let r = eui_frame(&row(), &child, 0.0, &full, &full, 1);
    assert_eq!(r.error, "eui_frame(): child index 1, 1 axis entries");
    let r = eui_frame(&row(), &child, 0.0, &full, &full, -1);
    assert_eq!(r.error, "eui_frame(): child index -1, 1 axis entries");
    let r = eui_frame(&row(), &child, 0.0, &full, &full, 0);
    assert_eq!(r.error, "");
    assert_eq!((r.value.x, r.value.y, r.value.width), (2.0, 2.0, 4.0));
}

#[test]
fn lengths_eui_place_layout() {
    let b = B::new("p", "row").width(100.0).build();
    let cs = [C::new("a").pw(10.0).ph(5.0).ms(&[(30.0, 4.0)]).build()];
    let r = eui_place_layout(&b, &cs, 0.0, &axis(100.0, &[], &[]));
    assert_eq!(r.error, "eui_place_layout(): 1 children, 0 axis entries");
    let r = eui_place_layout(&b, &cs, 0.0, &axis(100.0, &[10.0], &[]));
    assert_eq!(r.error, "eui_place_layout(): 1 children, 0 axis entries");
    let r = eui_place_layout(&b, &cs, 0.0, &axis(100.0, &[10.0, 5.0], &[0.0, 10.0]));
    assert_eq!(r.error, "eui_place_layout(): 1 children, 2 axis entries");
}

#[test]
fn lengths_eui_clip_problems() {
    use ui_layout::layout::eui_clip_problems;
    let hidden = Frame {
        id: "a".to_string(),
        x: 0.0,
        y: 0.0,
        width: 100.0,
        height: 10.0,
        z: 0,
    };
    let clipping = B::new("p", "row").overflow("clip").build();
    let r = eui_clip_problems(&clipping, &[], std::slice::from_ref(&hidden), 50.0, 50.0);
    assert_eq!(r.error, "eui_clip_problems(): 1 frames, 0 children");
    let far = Frame {
        z: 3,
        ..hidden.clone()
    };
    let one = [C::new("a").required(true).build()];
    let r = eui_clip_problems(&clipping, &one, std::slice::from_ref(&far), 50.0, 50.0);
    assert_eq!(r.error, "eui_clip_problems(): frame z 3, 1 children");
    let r = eui_clip_problems(&clipping, &one, std::slice::from_ref(&hidden), 50.0, 50.0);
    assert_eq!(r.error, "");
    assert_eq!(r.value.len(), 1);
}

// Absent optional fields read as null in comparisons, `contains` and
// `default`, as in 0.6.x.

#[test]
fn absent_fields_read_as_null() {
    use ui_layout::layout::{
        eui_box_problems, eui_clip_problems, eui_layout, eui_matches_offer, eui_measured_height,
    };
    let r = eui_layout(
        &B::new("p", "row").width(80.0).build(),
        &[C::new("a").required(true).pw(100.0).ph(32.0).build()],
    );
    let codes: Vec<&str> = r.findings.iter().map(|f| f.code.as_str()).collect();
    assert_eq!(codes, ["UI102"]);
    assert_eq!(r.frames.len(), 1);
    let scroll = B::new("p", "scroll").width(80.0).build();
    assert_eq!(eui_layout(&scroll, &[]).findings[0].code, "UI100");
    assert_eq!(eui_box_problems(&scroll, &[]).len(), 1);
    let hidden = Frame {
        id: "a".to_string(),
        x: 0.0,
        y: 0.0,
        width: 100.0,
        height: 10.0,
        z: 0,
    };
    assert!(
        eui_clip_problems(
            &row(),
            &[C::new("a").required(true).build()],
            std::slice::from_ref(&hidden),
            50.0,
            50.0
        )
        .value
        .is_empty()
    );
    let hug = Demand {
        id: "a".to_string(),
        size: size("hug", None, None, None),
        preferred: some_num(5.0),
    };
    let w = eui_axis(&scroll, "width", 0.0, std::slice::from_ref(&hug));
    assert!(w.present);
    assert_eq!((w.value.inner, w.value.sizes.clone()), (80.0, vec![5.0]));
    let h = eui_axis(&scroll, "height", 0.0, std::slice::from_ref(&hug));
    assert_eq!((h.value.inner, h.value.sizes.clone()), (5.0, vec![5.0]));
    assert!(eui_matches_offer(
        &Default::default(),
        &variant("a", None, None, None)
    ));
    assert!(!eui_measured_height(&C::new("a").build(), 10.0).present);
}

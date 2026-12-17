//! The fixture `entaxis-layout-edges` (0.6.x
//! `fixtures/layout/entaxis-layout-edges.spec`): boundary tests for rounding,
//! capped allocation, validation and physical placement. Each test is one
//! example case of the fixture, numbered in source order.

mod common;

use common::{B, C, fill, size};
use ui_layout::layout::{eui_layout, eui_snap};

/// Shared edges remain coincident and the last edge never exceeds the rounded
/// parent.
fn layout_edges_at_scale(width: f64, scale: f64) -> bool {
    let b = B::new("columns", "row").width(width).build();
    let children: Vec<_> = (0..7)
        .map(|i| {
            C::new(&i.to_string())
                .w(size("fill", Some(f64::from(i + 1)), None, None))
                .build()
        })
        .collect();
    let r = eui_layout(&b, &children);
    let fs: Vec<_> = r
        .frames
        .iter()
        .map(|f| {
            let s = eui_snap(f, scale);
            assert!(s.error.is_empty());
            s.value
        })
        .collect();
    let last = &fs[fs.len() - 1];
    r.findings.is_empty()
        && fs[0].x == 0.0
        && (0..6).all(|i| fs[i].x + fs[i].width == fs[i + 1].x)
        && last.x + last.width == (width * scale).round() / scale
}

#[test]
fn layout_edges_at_scale_1() {
    assert!(layout_edges_at_scale(321.0, 1.0));
}

#[test]
fn layout_edges_at_scale_2() {
    assert!(layout_edges_at_scale(321.25, 2.0));
}

#[test]
fn layout_edges_at_scale_3() {
    assert!(layout_edges_at_scale(1000.0, 2.0));
}

/// Three different caps freeze in successive rounds before assigning the
/// remainder.
fn layout_repeated_caps(width: f64) -> Vec<f64> {
    let r = eui_layout(
        &B::new("four", "row").width(width).build(),
        &[
            C::new("one")
                .w(size("fill", None, None, Some(10.0)))
                .build(),
            C::new("two")
                .w(size("fill", None, None, Some(26.0)))
                .build(),
            C::new("three")
                .w(size("fill", None, None, Some(31.0)))
                .build(),
            C::new("four").w(fill()).build(),
        ],
    );
    r.frames.iter().map(|f| f.width).collect()
}

#[test]
fn layout_repeated_caps_1() {
    assert_eq!(layout_repeated_caps(100.0), [10.0, 26.0, 31.0, 33.0]);
}

#[test]
fn layout_repeated_caps_2() {
    assert_eq!(layout_repeated_caps(82.0), [10.0, 24.0, 24.0, 24.0]);
}

#[test]
fn layout_repeated_caps_3() {
    assert_eq!(layout_repeated_caps(40.0), [10.0, 10.0, 10.0, 10.0]);
}

/// A single item never divides spare width into gaps.
fn layout_single_offset(distribution: &str) -> f64 {
    let r = eui_layout(
        &B::new("row", "row")
            .width(200.0)
            .distribution(distribution)
            .build(),
        &[C::new("text").pw(20.0).build()],
    );
    r.frames[0].x
}

#[test]
fn layout_single_offset_1() {
    assert_eq!(layout_single_offset("start"), 0.0);
}

#[test]
fn layout_single_offset_2() {
    assert_eq!(layout_single_offset("end"), 180.0);
}

#[test]
fn layout_single_offset_3() {
    assert_eq!(layout_single_offset("center"), 90.0);
}

#[test]
fn layout_single_offset_4() {
    assert_eq!(layout_single_offset("space-between"), 0.0);
}

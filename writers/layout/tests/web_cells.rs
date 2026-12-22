//! The rules that the examples of `entaxis-layout-web` (0.6.x
//! `targets/layout/entaxis-layout-web.spec`) hold: its page of cells puts
//! each edge on a whole pixel and shows no cell when a required one is cut
//! off. Each test is one example, numbered in source order. The markup of
//! the cells is the layout gallery's; that a text is escaped is held by the
//! page writer (`writers/ui-web/tests/document.rs`).

mod common;

use common::{B, C};
use ui_layout::layout::{Frame, Result, eui_layout, eui_snap};

fn frame(id: &str, x: f64, y: f64, width: f64, height: f64, z: i64) -> Frame {
    Frame {
        id: id.to_string(),
        x,
        y,
        width,
        height,
        z,
    }
}

#[test]
fn eui_frame_style_1() {
    let snapped = eui_snap(&frame("cell", 1.2, 4.0, 44.2, 8.0, 2), 1.0);
    assert_eq!(snapped.error, "");
    assert_eq!(snapped.value, frame("cell", 1.0, 4.0, 44.0, 8.0, 2));
}

/// A required text `preferred` wide in a box 88 wide.
fn eui_layout_cell_sample(preferred: f64, overflow: &str) -> Result {
    let b = B::new("read", "row")
        .width(88.0)
        .height(24.0)
        .overflow(overflow)
        .build();
    let text = C::new("sample").pw(preferred).ph(24.0).required(true);
    eui_layout(&b, &[text.build()])
}

/// Any finding but UI102 leaves the box without cells.
#[test]
fn eui_layout_cell_sample_1() {
    let r = eui_layout_cell_sample(92.0, "clip");
    assert!(r.findings.iter().any(|f| f.code == "UI104"), "{r:?}");
}

#[test]
fn eui_layout_cell_sample_2() {
    let r = eui_layout_cell_sample(88.0, "ellipsis");
    assert_eq!(r.findings, []);
    assert_eq!(r.frames, [frame("sample", 0.0, 0.0, 88.0, 24.0, 0)]);
}

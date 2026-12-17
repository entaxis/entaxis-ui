//! The `examples` of `entaxis-ui-layout` (0.6.x
//! `0-spec/entaxis-ui-layout.spec`, `examples eui_variant`): variants are
//! chosen from complete ordered predicates. Each test is one case, numbered in
//! source order.

mod common;

use common::{nums, variant};
use ui_layout::layout::{Choice, OptChoice, Variant, eui_variant};

fn choice(selected: &str, code: &str) -> OptChoice {
    OptChoice {
        present: true,
        value: Choice {
            selected: selected.to_string(),
            code: code.to_string(),
        },
    }
}

fn wide_or_base() -> Vec<Variant> {
    vec![
        variant("wide", None, Some(320.0), None),
        variant("base", None, None, None),
    ]
}

#[test]
fn eui_variant_1() {
    assert_eq!(
        eui_variant(&nums(&[("viewport", 319.0)]), &wide_or_base()),
        choice("base", "")
    );
}

#[test]
fn eui_variant_2() {
    assert_eq!(
        eui_variant(&nums(&[("viewport", 320.0)]), &wide_or_base()),
        choice("wide", "")
    );
}

#[test]
fn eui_variant_3() {
    assert_eq!(
        eui_variant(&nums(&[("viewport", 321.0)]), &wide_or_base()),
        choice("wide", "")
    );
}

#[test]
fn eui_variant_4() {
    let vs = [
        variant("rail", Some("pane"), None, Some(360.0)),
        variant("body", None, Some(400.0), None),
        variant("base", None, None, None),
    ];
    assert_eq!(
        eui_variant(&nums(&[("viewport", 800.0), ("pane", 300.0)]), &vs),
        choice("rail", "")
    );
}

#[test]
fn eui_variant_5() {
    let vs = [
        variant("invalid", Some("self"), Some(300.0), None),
        variant("base", None, None, None),
    ];
    assert_eq!(
        eui_variant(&nums(&[("viewport", 300.0)]), &vs),
        choice("", "UI103")
    );
}

#[test]
fn eui_variant_6() {
    let vs = [
        variant("invalid", Some("self"), Some(300.0), None),
        variant("base", None, None, None),
    ];
    assert_eq!(
        eui_variant(&nums(&[("viewport", 300.0), ("self", 300.0)]), &vs),
        choice("", "UI103")
    );
}

#[test]
fn eui_variant_7() {
    let vs = [
        variant("narrow", None, None, Some(700.0)),
        variant("wide", None, Some(450.0), None),
        variant("base", None, None, None),
    ];
    assert_eq!(
        eui_variant(&nums(&[("viewport", 500.0)]), &vs),
        choice("narrow", "")
    );
}

#[test]
fn eui_variant_8() {
    let vs = [
        variant("compact", Some("pane"), None, Some(379.0)),
        variant("base", None, None, None),
    ];
    assert_eq!(
        eui_variant(&nums(&[("pane", 380.0)]), &vs),
        choice("base", "")
    );
}

#[test]
fn eui_variant_9() {
    let vs = [variant("missing", None, Some(300.0), None)];
    assert_eq!(
        eui_variant(&nums(&[("viewport", 800.0)]), &vs),
        choice("", "UI103")
    );
}

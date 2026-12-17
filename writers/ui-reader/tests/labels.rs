//! The reader over the synthetic screen of the buttons' texts
//! (records/console-design.md D80): writers/fixtures/jsx/labels reads into
//! the expected unit of writers/fixtures/labels byte for byte, which checks
//! with `.model/`, the kit's units as the reader writes them from `kit/` and
//! the screen's page, which gives no argument for the default of `title`. A
//! list and a map name the texts of their buttons, another list keeps the
//! kit's defaults; every declaration has its provenance, the default's
//! value too, and every construct its coverage. The answer is also written
//! to build/writers/labels-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/labels";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/labels",
        "build/writers/labels-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("labels", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/labels/page.spec"],
    );
}

/// The texts a call gives are its arguments; a call that gives none leaves
/// the kit's defaults, which the kit's parameters hold, to the writer.
#[test]
fn the_buttons_texts_are_arguments_and_the_kits_defaults_parameters() {
    let (_, units) = answer(DIR);
    let unit = &instances(&units.units[0].text);
    let literal = |name: &str| unit[name].1["literal"].clone();
    assert_eq!(literal("steps_n2_a_addLabel"), "\"Schritt hinzufügen\"");
    assert_eq!(literal("steps_n2_a_removeLabel"), "\"Schritt entfernen\"");
    assert_eq!(literal("steps_n4_a_addLabel"), "\"Artikel hinzufügen\"");
    assert_eq!(literal("steps_n4_a_removeLabel"), "\"Artikel entfernen\"");
    let notes = &unit["steps_n7_call"].1;
    assert_eq!(notes["component"], "ui::kit::kitListField");
    assert_eq!(
        notes["arguments"],
        "[steps_n7_a_id, steps_n7_a_name, steps_n7_a_label]"
    );
    assert_eq!(unit["steps_p_title"].1["default"], "\"Labels\"");

    let (_, kit) = answer("kit");
    for name in ["ListField", "MapField"] {
        let unit = kit
            .units
            .iter()
            .find(|u| u.path == format!("{name}.spec"))
            .expect("the kit's unit");
        let unit = instances(&unit.text);
        let p = |field: &str| unit[&format!("kit{name}_p_{field}")].1["default"].clone();
        assert_eq!(
            (p("addLabel"), p("removeLabel")),
            ("\"Add\"".into(), "\"Remove\"".into())
        );
        let sem = &unit[&format!("kit{name}_n0_sem")].1;
        assert_eq!(sem["addLabel"], format!("kit{name}_n0_addLabel"), "{name}");
        assert_eq!(
            sem["removeLabel"],
            format!("kit{name}_n0_removeLabel"),
            "{name}"
        );
    }
}

#[test]
fn coverage_maps_every_construct_and_keeps_the_summary_as_a_comment() {
    let (_, answer) = answer(DIR);
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 1);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    println!("{}", common::summary(&answer));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, units) = answer(DIR);
    assert_spans(&request, &units);
    let (request, kit) = answer("kit");
    assert_spans(&request, &kit);
}

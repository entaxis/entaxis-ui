//! The reader over the synthetic guide screen (records/console-design.md
//! D51 to D58): writers/fixtures/jsx/document reads into the expected units
//! of writers/fixtures/document byte for byte, which check with `.model/`,
//! the kit's units as the reader writes them from `kit/` and the screen's
//! page; every declaration has its provenance and every construct its
//! coverage. The screen calls the kit's document components. The answer is
//! also written to build/writers/document-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/document";

#[test]
fn document_screen_reads_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/document",
        "build/writers/document-units",
    );
}

#[test]
fn document_units_check_kit_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("document", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/document/page.spec"],
    );
}

/// `level={2}` on a call is an argument bound to the constant 2, and
/// `level={level}` on the kit's Text is the Binding of `Semantics.level`.
#[test]
fn level_constant_binding_semantics() {
    let (_, answer) = answer(DIR);
    let unit = instances(&answer.units[0].text);
    let (_, catalog) = &unit["guide_n3_a_level_v"];
    assert_eq!(catalog["expression"], "\"2\"");
    assert!(!catalog.contains_key("dependencies"), "{catalog:?}");
    let (_, kit) = common::answer("kit");
    let heading = kit
        .units
        .iter()
        .find(|u| u.path == "SectionHeading.spec")
        .expect("the kit's SectionHeading");
    let unit = instances(&heading.text);
    let (_, sem) = &unit["kitSectionHeading_n0_sem"];
    assert_eq!(sem["role"], "Heading");
    assert_eq!(sem["level"], "kitSectionHeading_n0_level");
    let (_, level) = &unit["kitSectionHeading_n0_level"];
    assert_eq!(level["expression"], "\"level\"");
    assert_eq!(level["dependencies"], "[\"level\"]");
}

#[test]
fn coverage_maps_one_comment() {
    let (_, answer) = answer(DIR);
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 1);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    println!("{}", common::summary(&answer));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer(DIR);
    assert_eq!(ui_reader::read(&request), first);
}

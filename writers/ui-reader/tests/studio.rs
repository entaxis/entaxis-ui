//! The reader over the synthetic studio screen (records/console-design.md
//! D67): writers/fixtures/jsx/studio reads into the expected units of
//! writers/fixtures/studio byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport, whose routes lie under `_/studio`, none under `api/`; every
//! declaration has its provenance and every construct its coverage. The
//! answer is also written to build/writers/studio-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans};

const DIR: &str = "writers/fixtures/jsx/studio";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/studio",
        "build/writers/studio-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("studio", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/studio/transport.spec"],
    );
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
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

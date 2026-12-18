//! The reader over the synthetic report screen (records/console-design.md
//! D105 to D107): writers/fixtures/jsx/report reads into the expected units of
//! writers/fixtures/report byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport; every declaration has its provenance and every construct its
//! coverage. It calls the kit's landmarks, a Meter with its low and high
//! part and best value and one that leaves them out, which the IR's rule of
//! a call takes for parameters of type `Option<T>`, and RankedBars of known
//! and of live bars. The answer is also written to build/writers/report-units/
//! for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/report";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/report",
        "build/writers/report-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("report", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/report/transport.spec"],
    );
}

/// The two calls of the kit's Meter: the first gives every parameter, the
/// second leaves out `low`, `high` and `optimum`, its parameters of type
/// `Option<Natural>` (D105); each gives the others once.
#[test]
fn a_meter_call_may_leave_out_its_optional_parameters() {
    let (_, answer) = answer(DIR);
    let unit = instances(&answer.units[0].text);
    let meters: Vec<_> = unit
        .iter()
        .filter(|(_, (ty, f))| ty == "Call" && f["component"] == "ui::kit::kitMeter")
        .collect();
    assert_eq!(meters.len(), 2);
    let parameters = |args: &str| -> Vec<String> {
        args.trim_matches(['[', ']'])
            .split(", ")
            .map(|a| literal(&unit[a].1["parameter"]))
            .collect()
    };
    assert_eq!(
        parameters(&meters[0].1.1["arguments"]),
        [
            "id", "label", "value", "min", "max", "low", "high", "optimum"
        ]
    );
    assert_eq!(
        parameters(&meters[1].1.1["arguments"]),
        ["id", "label", "value", "min", "max"]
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

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer(DIR);
    assert_eq!(ui_reader::read(&request), first);
}

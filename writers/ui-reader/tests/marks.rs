//! The reader over the synthetic marks screen (records/console-design.md
//! D168): writers/fixtures/jsx/marks reads into the expected units of
//! writers/fixtures/marks byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport. The kit's MachineGraph takes its graph and every mark from the
//! build-time service type: the state of a self-loop's edge as the current
//! node, the first transition as the one taken, the loop's transitions as
//! undecided guards and those into Deleted as failing ones. The answer is
//! also written to build/writers/marks-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/marks";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/marks",
        "build/writers/marks-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("marks", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/marks/transport.spec"],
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

/// The call of MachineGraph gives its graph and its marks from the
/// build-time service type and the two edges the page repeats over, the
/// maybe and the failing marks among them (D168).
#[test]
fn every_mark_is_bound_to_the_type_and_its_edges() {
    let (_, answer) = answer(DIR);
    let all = instances(&answer.units[0].text);
    let call = all
        .iter()
        .find(|(_, (ty, fields))| ty == "Call" && fields["component"] == "ui::kit::kitMachineGraph")
        .map(|(name, _)| name.clone())
        .expect("the call of MachineGraph");
    let binding = |parameter: &str| {
        let n = call.strip_suffix("_call").expect("a call instance");
        let (_, v) = &all[&format!("{n}_a_{parameter}_v")];
        v["expression"].clone()
    };
    assert_eq!(binding("graph"), "\"t.graph\"");
    assert_eq!(binding("current"), "\"a.from\"");
    assert_eq!(binding("taken"), "\"0\"");
    assert_eq!(binding("maybe"), "\"a.transitions\"");
    assert_eq!(binding("failing"), "\"b.transitions\"");
}

//! The reader over the synthetic live graph screen (records/console-design.md
//! D125): writers/fixtures/jsx/livegraph reads into the expected units of
//! writers/fixtures/livegraph byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport. The kit's MachineGraph takes its graph from the simulation its
//! Query reads, a graph known at run time alone, with the marks and the four
//! messages, `layout` among them. The answer is also written to
//! build/writers/livegraph-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};

const DIR: &str = "writers/fixtures/jsx/livegraph";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/livegraph",
        "build/writers/livegraph-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("livegraph", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/livegraph/transport.spec"],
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

/// The call of MachineGraph gives its graph and its marks from the Query
/// scope, and the kit's Graph names the message `layout`.
#[test]
fn the_graph_and_its_marks_are_bound_to_the_simulation() {
    let (_, units) = answer(DIR);
    let all = instances(&units.units[0].text);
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
    assert_eq!(binding("graph"), "\"sim.data.graph\"");
    assert_eq!(binding("current"), "\"sim.data.state\"");
    assert_eq!(binding("enabled"), "\"sim.data.enabled\"");
    assert_eq!(binding("taken"), "\"sim.data.taken\"");
    let (_, kit) = answer("kit");
    let unit = kit
        .units
        .iter()
        .find(|u| u.path.ends_with("MachineGraph.spec"))
        .expect("the kit's MachineGraph");
    let kit = instances(&unit.text);
    let (ty, message) = &kit["kitMachineGraph_n0_layoutMessage"];
    assert_eq!(ty, "MessageText");
    assert_eq!(message["code"], "\"layout\"");
}

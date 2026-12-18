//! The reader over the synthetic machine screen (records/console-design.md
//! D121 to D123): writers/fixtures/jsx/machine reads into the expected units of
//! writers/fixtures/machine byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport. The kit's MachineGraph lowers to an Element of kind Graph whose
//! Diagram binds the graph and the three marks and holds the three messages;
//! a Graph takes no children and no attribute outside its own. The answer is
//! also written to build/writers/machine-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances};
use spec_protocol::File;

const DIR: &str = "writers/fixtures/jsx/machine";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/machine",
        "build/writers/machine-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("machine", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/machine/transport.spec"],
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

/// The call of MachineGraph gives its graph from the build-time service
/// type and its marks from the Query scope.
#[test]
fn the_graph_is_bound_to_the_type_and_the_marks_to_the_simulation() {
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
    assert_eq!(binding("current"), "\"sim.data.state\"");
    assert_eq!(binding("enabled"), "\"sim.data.enabled\"");
    assert_eq!(binding("taken"), "\"sim.data.taken\"");
    assert_eq!(binding("maybe"), "\"sim.data.maybe\"");
    assert_eq!(binding("failing"), "\"sim.data.failing\"");
}

fn read_one(name: &str, text: &str) -> spec_protocol::ReaderAnswer {
    let request = common::request_with(
        vec![File {
            path: format!("screens/{name}.jsx"),
            text: text.into(),
        }],
        common::with_of(DIR),
        "machine",
    );
    ui_reader::read(&request)
}

/// A Graph holds no children, binds its graph and marks by expressions and
/// takes no attribute of another kind.
#[test]
fn a_graph_takes_its_own_attributes_alone() {
    let head = "---\nargs:\n  g: ui::StateGraph\n---\n";
    let cases = [
        (
            "Children",
            "<Graph id=\"g\" graph={g}><Column id=\"c\"></Column></Graph>",
            "a Graph holds no children",
        ),
        (
            "Literal",
            "<Graph id=\"g\" graph=\"g\" />",
            "graph takes an expression",
        ),
        (
            "Other",
            "<Graph id=\"g\" graph={g} name=\"n\" />",
            "Graph declares no attribute `name`",
        ),
        (
            "Message",
            "<Graph id=\"g\" graph={g} aboveMessage=\"x\" />",
            "Graph declares no attribute `aboveMessage`",
        ),
    ];
    for (name, template, reason) in cases {
        let answer = read_one(name, &format!("{head}{template}\n"));
        assert!(
            answer
                .diagnostics
                .iter()
                .any(|d| d.message.contains(reason)),
            "{name}: {:?}",
            answer.diagnostics
        );
        assert!(answer.units.is_empty(), "{name}");
    }
    let answer = read_one("Plain", &format!("{head}<Graph id=\"g\" graph={{g}} />\n"));
    assert_eq!(answer.diagnostics, vec![]);
    let all = instances(&answer.units[0].text);
    let (ty, diagram) = &all["plain_n0_diagram"];
    assert_eq!(ty, "Diagram");
    assert_eq!(diagram["graph"], "plain_n0_graph");
    assert!(!diagram.contains_key("current") && !diagram.contains_key("messages"));
}

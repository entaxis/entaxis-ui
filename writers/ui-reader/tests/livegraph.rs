//! The reader over the synthetic live graph screens (records/console-design.md
//! D125, D166, D167): writers/fixtures/jsx/livegraph reads into the expected
//! units of writers/fixtures/livegraph byte for byte, which check with
//! `.model/`, the kit's units as the reader writes them from `kit/` and the
//! screens' transport. The kit's MachineGraph takes its graph from the
//! simulation its Query reads, a graph known at run time alone, with the
//! marks, or the current one alone, and the four messages, `layout` among
//! them; Hidden.jsx draws it in a tab's panel and in a disclosure. The answer
//! is also written to build/writers/livegraph-units/ for review.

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
    assert_eq!(comments, 3);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    println!("{}", common::summary(&answer));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The bindings of the arguments of the call of MachineGraph in the unit
/// `path`, by parameter.
fn machine_graph_arguments(
    units: &spec_protocol::ReaderAnswer,
    path: &str,
) -> Vec<(String, String)> {
    let unit = units
        .units
        .iter()
        .find(|u| u.path == path)
        .unwrap_or_else(|| panic!("no unit {path}"));
    let all = instances(&unit.text);
    let call = all
        .iter()
        .find(|(_, (ty, fields))| ty == "Call" && fields["component"] == "ui::kit::kitMachineGraph")
        .map(|(name, _)| name.clone())
        .expect("the call of MachineGraph");
    let n = call.strip_suffix("_call").expect("a call instance");
    let arguments = all[&call].1["arguments"].clone();
    arguments
        .trim_matches(['[', ']'])
        .split(", ")
        .filter_map(|a| {
            let parameter = a.strip_prefix(&format!("{n}_a_"))?;
            let (_, v) = all.get(&format!("{a}_v"))?;
            Some((parameter.to_string(), v["expression"].clone()))
        })
        .collect()
}

/// The call of MachineGraph gives its graph and its marks from the Query
/// scope, and the kit's Graph names the message `layout`. Current.jsx gives
/// the graph and its state alone, leaving the enabled and the taken marks
/// out (D166).
#[test]
fn the_graph_and_its_marks_are_bound_to_the_simulation() {
    let (_, units) = answer(DIR);
    let bound = |pairs: &[(&str, &str)]| -> Vec<(String, String)> {
        pairs
            .iter()
            .map(|(p, e)| (p.to_string(), format!("\"{e}\"")))
            .collect()
    };
    assert_eq!(
        machine_graph_arguments(&units, "Live.spec"),
        bound(&[
            ("graph", "sim.data.graph"),
            ("current", "sim.data.state"),
            ("enabled", "sim.data.enabled"),
            ("taken", "sim.data.taken"),
            ("maybe", "sim.data.maybe"),
            ("failing", "sim.data.failing"),
        ])
    );
    assert_eq!(
        machine_graph_arguments(&units, "Current.spec"),
        bound(&[("graph", "sim.data.graph"), ("current", "sim.data.state")])
    );
    // Hidden.jsx calls MachineGraph in a Tab of SegmentedTabs and in a
    // Disclosure, each with the graph and its state alone (D167).
    assert_eq!(
        machine_graph_arguments(&units, "Hidden.spec"),
        bound(&[("graph", "sim.data.graph"), ("current", "sim.data.state")])
    );
    let hidden = units
        .units
        .iter()
        .find(|u| u.path == "Hidden.spec")
        .expect("Hidden's unit");
    let components: Vec<String> = instances(&hidden.text)
        .into_values()
        .filter(|(ty, _)| ty == "Call")
        .map(|(_, fields)| fields["component"].clone())
        .collect();
    for (component, calls) in [
        ("ui::kit::kitSegmentedTabs", 1),
        ("ui::kit::kitTab", 2),
        ("ui::kit::kitDisclosure", 1),
        ("ui::kit::kitDataTable", 1),
        ("ui::kit::kitMachineGraph", 2),
    ] {
        assert_eq!(
            components.iter().filter(|c| *c == component).count(),
            calls,
            "{component}"
        );
    }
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

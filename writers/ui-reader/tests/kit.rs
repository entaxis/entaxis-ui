//! The reader over the kit (records/console-design.md §3.6, IR-8): `spec
//! read jsx kit` writes one unit per component of `kit/`, the expected units
//! of writers/fixtures/kit byte for byte; they check with `.model/` alone;
//! every declaration has its provenance and every construct its coverage, at
//! the bytes its kind says. The answer is also written to
//! build/writers/kit-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

#[test]
fn the_kit_reads_into_the_expected_units() {
    let (request, answer) = answer("kit");
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(&answer, "writers/fixtures/kit", "build/writers/kit-units");
}

#[test]
fn the_kit_units_check_with_the_model_alone() {
    let (_, answer) = answer("kit");
    assert_check(&[("kit", &answer)], &[]);
}

#[test]
fn coverage_maps_every_construct_and_keeps_summaries_as_comments() {
    let (_, answer) = answer("kit");
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, ui_reader::KIT.len());
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    println!("{}", common::summary(&answer));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer("kit");
    assert_spans(&request, &answer);
}

/// The kit's components that compose others and declare no slot.
const COMPOSED: [&str; 7] = [
    "DeclaredTable",
    "DerivedTable",
    "LevelList",
    "RollUpTable",
    "RunLog",
    "RunStatus",
    "Step",
];

/// Each component is `kit<Name>` with its `children` slot, shown inline by
/// a Text and as a block by a Column or a Row, and its root binds `id` as
/// the anchor beside the local ID `n0`. MachineGraph's root is a Graph,
/// which holds no children, so it declares no slot (D121), and KpiLine's
/// is a Line, which holds none either (D219), as the
/// Time of Age and ClockTime (D221); RunLog, RunStatus
/// and Step compose the kit's components and declare none, as do the tables
/// and the list of what a model declares (D235).
#[test]
fn every_component_declares_its_slot_and_anchors_its_root() {
    let (_, answer) = answer("kit");
    for (unit, name) in answer.units.iter().zip(ui_reader::KIT) {
        assert_eq!(unit.path, format!("{name}.spec"));
        let all = instances(&unit.text);
        let comp = format!("kit{name}");
        let (ty, fields) = &all[&comp];
        assert_eq!(ty, "Component", "{name}");
        assert_eq!(literal(&fields["symbol"]), name);
        assert_eq!(fields["body"], format!("{comp}_n0"), "{name}");
        let (_, el) = &all[&format!("{comp}_n0_el")];
        assert_eq!(el["id"], "\"n0\"", "{name}");
        assert_eq!(el["anchor"], format!("{comp}_n0_id"), "{name}");
        let (_, anchor) = &all[&format!("{comp}_n0_id")];
        assert_eq!(anchor["expression"], "\"id\"", "{name}");
        if el["kind"] == "Graph" {
            assert_eq!(name, "MachineGraph");
            assert!(!fields.contains_key("slots") && !el.contains_key("children"));
            assert_eq!(el["diagram"], format!("{comp}_n0_diagram"));
            continue;
        }
        // The past of a figure is drawn of its points (D219): a leaf too.
        if el["kind"] == "Line" {
            assert_eq!(name, "KpiLine");
            assert!(!fields.contains_key("slots") && !el.contains_key("children"));
            assert_eq!(el["points"], format!("{comp}_n0_points"));
            continue;
        }
        // A time shows the times it binds (D221): a leaf too.
        if el["kind"] == "Time" {
            assert!(["Age", "ClockTime"].contains(&name), "{name}");
            assert!(!fields.contains_key("slots") && !el.contains_key("children"));
            let first = if name == "Age" { "since" } else { "at" };
            assert_eq!(el[first], format!("{comp}_n0_{first}"));
            continue;
        }
        // A cell with a figure or with a total of its column (D222): a leaf too.
        let figure = match name {
            "FigureCell" => Some(("number", format!("{comp}_n0_number"))),
            "DurationCell" => Some(("duration", format!("{comp}_n0_duration"))),
            "SumCell" => Some(("total", "Sum".into())),
            "LargestCell" => Some(("total", "Largest".into())),
            _ => None,
        };
        if let Some((field, holds)) = figure {
            assert_eq!(el["kind"], "Cell", "{name}");
            assert!(!fields.contains_key("slots") && !el.contains_key("children"));
            assert_eq!(el[field], holds, "{name}");
            continue;
        }
        // A cell that holds nothing (D222).
        if name == "EmptyCell" {
            assert_eq!(el["kind"], "Cell", "{name}");
            assert!(!fields.contains_key("slots") && !el.contains_key("children"));
            continue;
        }
        // The views of a run in the page and of what a model declares compose
        // the kit's own components and take no children
        // (records/run-host-design.md §3.2, D235).
        if COMPOSED.contains(&name) {
            assert!(!fields.contains_key("slots"), "{name}");
            assert!(el.contains_key("children"), "{name}");
            continue;
        }
        assert_eq!(fields["slots"], format!("[{comp}_s_children]"), "{name}");
        let (_, slot) = &all[&format!("{comp}_s_children")];
        let inline = el.contains_key("text");
        assert_eq!(
            slot["content"],
            if inline { "Inline" } else { "Block" },
            "{name}"
        );
        if inline {
            assert_eq!(el["text"], format!("{comp}_n0_runs"), "{name}");
            assert_eq!(all[&format!("{comp}_n0_r0")].1["form"], "SlotRef", "{name}");
        } else {
            assert_eq!(el["children"], format!("[{comp}_n1]"), "{name}");
            assert_eq!(all[&format!("{comp}_n1")].1["form"], "SlotRef", "{name}");
        }
    }
}

#[test]
fn textfield_and_stack_have_the_provenance_of_their_source() {
    let (_, answer) = answer("kit");
    let of = |unit: &str, node: &str| {
        answer
            .provenance
            .iter()
            .find(|p| p.unit == unit && p.node == common::node("ui::kit", node))
            .map(|p| {
                (
                    p.source.file.as_str(),
                    p.source.start.unwrap(),
                    p.source.end.unwrap(),
                )
            })
            .unwrap_or_else(|| panic!("no provenance of {node}"))
    };
    let file = "kit/TextField.jsx";
    for (node, start, end) in [
        ("kitTextField", 0, 742),
        ("kitTextField_p_id", 352, 360),
        ("kitTextField_p_required", 390, 404),
        ("kitTextField_s_children", 542, 556),
        ("kitTextField_n0", 561, 741),
        ("kitTextField_n0_el", 561, 741),
        ("kitTextField_n0_id", 571, 573),
        ("kitTextField_n0_runs", 724, 734),
        ("kitTextField_n0_r0", 724, 734),
        ("kitTextField_n0_r0_slot", 724, 734),
        ("kitTextField_n0_name", 647, 653),
        ("kitTextField_n0_name_r0", 647, 653),
        ("kitTextField_n0_name_r0_v", 648, 652),
        ("kitTextField_n0_required", 664, 672),
        ("kitTextField_n0_label_r0_v", 635, 640),
        ("kitTextField_n0_sem", 561, 724),
        ("kitTextField_n0_app", 561, 724),
    ] {
        assert_eq!(of("TextField.spec", node), (file, start, end), "{node}");
    }
    let file = "kit/Stack.jsx";
    for (node, start, end) in [
        ("kitStack_s_children", 87, 101),
        ("kitStack_n0", 106, 174),
        ("kitStack_n0_id", 118, 120),
        ("kitStack_n1", 155, 165),
        ("kitStack_n1_slot", 155, 165),
    ] {
        assert_eq!(of("Stack.spec", node), (file, start, end), "{node}");
    }
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer("kit");
    assert_eq!(ui_reader::read(&request), first);
}

/// The kit and the screens read in one request: every call of the kit
/// resolves to the kit's own unit.
#[test]
fn the_kit_reads_beside_the_screens() {
    let mut request = common::request("console/screens");
    request.inputs.extend(common::request("kit").inputs);
    let answer = ui_reader::read(&request);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.units.len(), 10 + ui_reader::KIT.len());
}

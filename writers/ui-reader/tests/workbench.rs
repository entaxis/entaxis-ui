//! The reader over the synthetic workbench screen (records/console-design.md
//! D140): writers/fixtures/jsx/workbench reads into the expected unit of
//! writers/fixtures/workbench byte for byte, which checks with `.model/`, the
//! kit's units, the screen's transport and its page. `count(path)` is spec's
//! built-in `count` of the path, which the binding lists as its dependency;
//! a count of anything but a list, a set or a map is refused at its path
//! (D140). An ordering, `<`, `<=`, `>` or `>=`, is spec's, between values of
//! one kind of number, and a chip's tone, a Value, takes its Boolean (D141).
//! A call of the kit's Form names its scope and binds its action (D142).
//! A data cell holds kit elements, a header cell its text (D143).
//! The answer is also written to build/writers/workbench-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, request_with, with_of};
use std::collections::BTreeMap;

use spec_protocol::File;

const DIR: &str = "writers/fixtures/jsx/workbench";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/workbench",
        "build/writers/workbench-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_the_transport_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_check(
        &[("workbench", &units), ("kit", &kit)],
        &[
            "writers/fixtures/jsx/workbench/transport.spec",
            "writers/fixtures/jsx/workbench/page.spec",
        ],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// A count is spec's `count` of its path, in a text run and as the
/// dependency of its binding.
#[test]
fn a_count_is_spec_s_count_of_its_path() {
    let (_, units) = answer(DIR);
    let unit = &units.units[0].text;
    for path in [
        "service.types",
        "report.data.errors",
        "report.data.warnings",
        "report.data.obligations",
        "scenarios.data",
    ] {
        assert!(
            unit.contains(&format!(
                "expression = \"count({path})\"\n    dependencies = [\"{path}\"]"
            )),
            "{path}: {unit}"
        );
    }
}

/// A count of a value that is no list, set or map is refused at its path,
/// and nothing is written.
#[test]
fn a_count_of_no_collection_is_refused_at_its_path() {
    let src = "---\nsummary: A count of a text.\nargs:\n  name: Text\n---\n\
               <Paragraph id=\"p\">{count(name)} letters</Paragraph>\n";
    let file = File {
        path: format!("{DIR}/Probe.jsx"),
        text: src.into(),
    };
    let request = request_with(vec![file], with_of(DIR), "workbench");
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty(), "{:?}", answer.units);
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    let d = &answer.diagnostics[0];
    assert_eq!(d.code, "jsx-invalid");
    assert_eq!(
        d.message,
        "count: `name` is a Text; count counts the items of a list or a set, or the entries of a \
         map"
    );
    let at = src.find("name)").expect("the path") as u32;
    let span = d.span.as_ref().expect("a span");
    assert_eq!((span.start, span.end), (at, at + 4));
}

/// The one diagnostic the reader answers for a probe component whose
/// parameters are `args` and whose template is `template`; it writes no
/// unit.
fn refused(args: &str, template: &str) -> spec_protocol::Diagnostic {
    let src = format!("---\nsummary: A probe.\nargs:\n{args}---\n{template}\n");
    let file = File {
        path: format!("{DIR}/Probe.jsx"),
        text: src,
    };
    let answer = ui_reader::read(&request_with(vec![file], with_of(DIR), "workbench"));
    assert!(answer.units.is_empty(), "{:?}", answer.units);
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    answer.diagnostics[0].clone()
}

/// A chip's tone is the comparison of a count and a natural, spec's
/// ordering, which the Badge's tone, a Value, takes; its mapping is a
/// literal of the Booleans' texts.
#[test]
fn a_tone_follows_the_comparison_of_a_count() {
    let (_, units) = answer(DIR);
    let unit = &units.units[0].text;
    for (comparison, path) in [
        ("count(service.types) > 0", "service.types"),
        ("count(report.data.errors) > 0", "report.data.errors"),
        ("count(report.data.warnings) > 0", "report.data.warnings"),
        (
            "count(report.data.obligations) >= 1",
            "report.data.obligations",
        ),
    ] {
        assert!(
            unit.contains(&format!(
                "expression = \"{comparison}\"\n    dependencies = [\"{path}\"]"
            )),
            "{comparison}: {unit}"
        );
    }
    assert!(
        unit.contains("literal = \"true=warn, false=ok, *=neutral\""),
        "{unit}"
    );
    let (_, kit) = answer("kit");
    for name in ["Badge", "KpiTrend"] {
        let badge = &kit
            .units
            .iter()
            .find(|u| u.path == format!("{name}.spec"))
            .expect("the unit")
            .text;
        assert!(
            badge.contains("name = \"tone\"\n    valueType = \"Value\"\n    default = \"neutral\""),
            "{badge}"
        );
    }
}

/// An ordering of a text and a natural is refused at the comparison, and an
/// ordering's bare name is a path, never a member, so a name nothing binds
/// is refused as one.
#[test]
fn an_ordering_of_no_two_numbers_is_refused() {
    let d = refused(
        "  name: Text\n",
        "<Paragraph id=\"p\">{name > 0}</Paragraph>",
    );
    assert_eq!(d.code, "jsx-invalid");
    assert_eq!(
        d.message,
        "comparison: `name` is a Text and `0` a Natural: `>` orders two naturals, two decimals \
         or two durations"
    );
    let d = refused(
        "  items: List<Text>\n",
        "<Paragraph id=\"p\">{count(items) <= Failed}</Paragraph>",
    );
    assert_eq!(d.message, "path: `Failed` names nothing in scope");
}

/// A call of the kit's Form names its scope and binds its action: the Call
/// holds `as` and its EventBinding, and neither is an argument; the
/// SubmitButton inside takes its variant as an argument.
#[test]
fn a_form_call_binds_its_scope_and_its_action() {
    let (_, units) = answer(DIR);
    let unit = &units.units[0].text;
    let all = common::instances(unit);
    let calls: Vec<(&String, &BTreeMap<String, String>)> = all
        .iter()
        .filter(|(_, (ty, f))| ty == "Call" && f["component"] == "ui::kit::kitForm")
        .map(|(n, (_, f))| (n, f))
        .collect();
    assert_eq!(calls.len(), 3, "{unit}");
    let mut scopes: Vec<&str> = calls.iter().map(|(_, f)| f["as"].as_str()).collect();
    scopes.sort();
    assert_eq!(scopes, ["\"redo\"", "\"run\"", "\"undo\""]);
    for (name, fields) in &calls {
        let n = name.strip_suffix("_call").expect("a call");
        let (action, arguments) = match fields["as"].as_str() {
            "\"undo\"" => ("workbenchUndo", None),
            "\"redo\"" => ("workbenchRedo", None),
            _ => ("workbenchRun", Some(format!("[{n}_x_scenario]"))),
        };
        assert_eq!(fields["events"], format!("[{n}_submit]"), "{name}");
        assert!(!fields["arguments"].contains("_a_as"), "{name}");
        assert!(!fields["arguments"].contains("_a_onSubmit"), "{name}");
        let (ty, binding) = &all[&format!("{n}_submit")];
        assert_eq!(ty, "EventBinding");
        assert_eq!(binding["event"], "Submit");
        assert_eq!(binding["action"], action);
        assert_eq!(binding["concurrency"], "Exclusive");
        assert_eq!(binding.get("arguments"), arguments.as_ref(), "{name}");
    }
    let (_, scenario) = &all["workbench_n29_x_scenario_v"];
    assert_eq!(scenario["expression"], "\"scenario.name\"");
    assert_eq!(
        unit.matches("parameter = \"variant\"\n    form = Literal\n    literal = \"secondary\"")
            .count(),
        2,
        "{unit}"
    );
    let (_, kit) = answer("kit");
    let button = &kit
        .units
        .iter()
        .find(|u| u.path == "SubmitButton.spec")
        .expect("the unit")
        .text;
    assert!(
        button.contains("name = \"variant\"\n    valueType = \"Text\"\n    default = \"primary\""),
        "{button}"
    );
    assert!(
        button.contains("emphasis = kitSubmitButton_n0_emphasis"),
        "{button}"
    );
}

/// A data cell holds kit elements (D143): the kit's TableCell is a Cell
/// whose block slot is among its children, its header cell keeps its text,
/// and the screen's status and run cells hold a call of Badge and of Form.
#[test]
fn a_table_cell_holds_kit_elements_and_a_header_cell_its_text() {
    let (_, kit) = answer("kit");
    let unit = |path: &str| {
        &kit.units
            .iter()
            .find(|u| u.path == path)
            .expect("the unit")
            .text
    };
    let cell = unit("TableCell.spec");
    for part in [
        "name = \"children\"\n    content = Block",
        "kind = Cell\n    anchor = kitTableCell_n0_id\n    children = [kitTableCell_n1]\n}",
        "kitTableCell_n1 : Body {\n    form = SlotRef",
    ] {
        assert!(cell.contains(part), "{part}: {cell}");
    }
    assert!(!cell.contains("text = "), "{cell}");
    let header = unit("TableHeader.spec");
    for part in [
        "name = \"children\"\n    content = Inline",
        "kind = HeaderCell\n    anchor = kitTableHeader_n0_id\n    text = kitTableHeader_n0_runs",
    ] {
        assert!(header.contains(part), "{part}: {header}");
    }
    let (_, units) = answer(DIR);
    let screen = &units.units[0].text;
    for (cell, body, component) in [("n25", "n26", "kitBadge"), ("n28", "n29", "kitForm")] {
        let part = format!(
            "workbench_{cell}_call : Call {{\n    component = ui::kit::kitTableCell\n    arguments \
             = [workbench_{cell}_a_id]\n    slots = [workbench_{cell}_children]\n}}"
        );
        assert!(screen.contains(&part), "{part}: {screen}");
        let fill = format!(
            "workbench_{cell}_children : SlotFill {{\n    slot = \"children\"\n    content = \
             [workbench_{body}]\n}}\n\nworkbench_{body} : Body {{\n    form = Call\n    call = \
             workbench_{body}_call\n}}\n\nworkbench_{body}_call : Call {{\n    component = \
             ui::kit::{component}\n"
        );
        assert!(screen.contains(&fill), "{fill}: {screen}");
    }
}

/// A call that binds a scope and an action on a component whose body is no
/// form is refused at its onSubmit.
#[test]
fn a_form_call_of_no_form_is_refused() {
    let d = refused(
        "  x: Text\n",
        "<Badge id=\"b\" as=\"run\" onSubmit={workbenchUndo()}>x</Badge>",
    );
    assert_eq!(d.code, "jsx-invalid");
    assert_eq!(
        d.message,
        "call: <Badge> binds onSubmit and its scope on the root of its body, which is no Form"
    );
}

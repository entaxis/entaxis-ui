//! The reader over the synthetic workbench screen (records/console-design.md
//! D140): writers/fixtures/jsx/workbench reads into the expected unit of
//! writers/fixtures/workbench byte for byte, which checks with `.model/`, the
//! kit's units, the screen's transport and its page. `count(path)` is spec's
//! built-in `count` of the path, which the binding lists as its dependency;
//! a count of anything but a list, a set or a map is refused at its path
//! (D140). An ordering, `<`, `<=`, `>` or `>=`, is spec's, between values of
//! one kind of number, and a chip's tone, a Value, takes its Boolean (D141).
//! The answer is also written to build/writers/workbench-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, request_with, with_of};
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

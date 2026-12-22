//! The reader over the synthetic screen that reads a model's records
//! (records/page-values-design.md §2.2; records/console-design.md D170):
//! writers/fixtures/jsx/records reads into the expected unit of
//! writers/fixtures/records byte for byte, which checks with `.model/`, the
//! kit's units as the reader writes them from `kit/`, the model the screen
//! reads (model.spec, package `gov`) and the screen's page, whose arguments
//! of the forms Record and Instances give the entry's parameters one
//! instance and every instance of a type. The reader types a parameter of a
//! record type of the model and every path through it, through a reference
//! and through a list of references. A path that names no field is refused
//! at the path, and so is one that names a query: no answer reaches a page.
//! The screen refused/Ready.jsx reads a derived field; it reads into the
//! expected unit of writers/fixtures/records/refused, and the writer
//! refuses its page (writers/ui-web/tests/records.rs). The screen
//! Reviews.jsx asks whether an optional reference is absent before it reads
//! through it (D191). The answers are also written to
//! build/writers/records-units/ for review.

mod common;

use common::{
    answer, assert_check, assert_expected_units, assert_spans, instances, literal, request_with,
    text, with_of,
};
use spec_protocol::{File, ReaderAnswer, ReaderRequest, Status};

const DIR: &str = "writers/fixtures/jsx/records";
const REFUSED: &str = "writers/fixtures/jsx/records/refused";
const MODEL: &str = "writers/fixtures/jsx/records/model.spec";

/// The reader's answer to the one screen `name` of [`REFUSED`], read into
/// the package of the fixture's units.
fn refused(name: &str) -> (ReaderRequest, ReaderAnswer) {
    let path = format!("{REFUSED}/{name}");
    let request = request_with(
        vec![File {
            text: text(&path),
            path,
        }],
        with_of(REFUSED),
        "records",
    );
    let answer = ui_reader::read(&request);
    (request, answer)
}

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/records",
        "build/writers/records-units",
    );
    println!("{}", common::summary(&answer));
}

/// The page gives the parameter `board` one instance by its name (form
/// Record) and `milestones` and `gaps` every instance of their item type
/// (form Instances); the unit, the model it reads and the page check as one
/// unit with `.model/`.
#[test]
fn the_units_check_with_the_read_kit_the_model_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("records", &units), ("kit", &kit)],
        &[
            MODEL,
            "writers/fixtures/jsx/records/page.spec",
            "writers/fixtures/jsx/records/reviews.spec",
        ],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// A parameter of a record type of the model and of a list of one is
/// written as authored; a path through a reference and the count of a list
/// of references are bindings with their path as the dependency.
#[test]
fn parameters_of_record_types_and_paths_through_references_are_written_as_authored() {
    let (_, answer) = answer(DIR);
    let unit = &answer.units[0].text;
    let all = instances(unit);
    for (name, ty) in [
        ("board", "gov::Board"),
        ("milestones", "List<gov::Milestone>"),
        ("gaps", "List<gov::Gap>"),
    ] {
        let (_, p) = &all[&format!("board_p_{name}")];
        assert_eq!(literal(&p["valueType"]), ty, "{name}");
    }
    let expressions: Vec<String> = all
        .values()
        .filter(|(ty, _)| ty == "Binding")
        .map(|(_, f)| literal(&f["expression"]))
        .collect();
    for expression in [
        "board.title",
        "board.lead.name",
        "board.first.title",
        "count(gaps)",
        "count(m.needs)",
        "n.title",
        "g.owner.name",
        "g.note",
    ] {
        assert!(
            expressions.iter().any(|e| e == expression),
            "{expression}: {expressions:?}"
        );
    }
}

/// The one refusal of an answer: its message and the bytes it points at.
fn refusal(name: &str) -> (String, String) {
    let (request, answer) = refused(name);
    assert_eq!(answer.problems(&request), Vec::<String>::new(), "{name}");
    assert!(answer.units.is_empty(), "{name}: an error writes nothing");
    let refused: Vec<_> = answer
        .coverage
        .entries
        .iter()
        .filter(|c| c.status == Status::Refused)
        .collect();
    assert_eq!(refused.len(), 1, "{name}: {refused:#?}");
    assert_eq!(answer.diagnostics.len(), 1, "{name}");
    let d = &answer.diagnostics[0];
    assert_eq!(d.code, "jsx-invalid", "{name}: {}", d.message);
    let span = d.span.as_ref().expect("a span");
    assert_eq!(
        (refused[0].source.start, refused[0].source.end),
        (Some(span.start), Some(span.end)),
        "{name}"
    );
    let source = request.input(&span.file).expect("an input");
    (
        d.message.clone(),
        source[span.start as usize..span.end as usize].to_string(),
    )
}

/// A path that names no field of its record type is refused at the path, as
/// any path is (records/page-values-design.md §4.2, first row).
#[test]
fn a_path_that_names_no_field_of_a_record_type_is_refused_at_the_path() {
    assert_eq!(
        refusal("NoField.jsx"),
        (
            "path: `g.titel`: `gov::Gap` has no field `titel`".to_string(),
            "g.titel".to_string()
        )
    );
}

/// A path that names a query is refused at the path, by what is missing: no
/// answer of a query reaches a page (records/page-values-design.md §3, last
/// row).
#[test]
fn a_path_that_names_a_query_is_refused_by_the_missing_answer() {
    assert_eq!(
        refusal("Answer.jsx"),
        (
            "path: `board.leader`: `leader` of `gov::Board` is a query, and a page reads no \
             answer: no evaluated answer of a model's query reaches a page yet"
                .to_string(),
            "board.leader".to_string()
        )
    );
}

/// The screen that reads a derived field reads: the reader types the path,
/// and what the field's value is on a page is the writer's.
#[test]
fn a_screen_that_reads_a_derived_field_reads_into_its_expected_unit() {
    let (request, answer) = refused("Ready.jsx");
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/records/refused",
        "build/writers/records-units/refused",
    );
    let (_, kit) = common::answer("kit");
    assert_check(
        &[("records/refused", &answer), ("kit", &kit)],
        &[MODEL, "writers/fixtures/jsx/records/refused/ready.spec"],
    );
}

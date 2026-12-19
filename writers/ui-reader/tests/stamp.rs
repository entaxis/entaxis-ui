//! The reader over the synthetic screen that shows the digest of the model
//! it is built from (records/page-values-design.md §4.1, §5.4;
//! records/console-design.md D171): writers/fixtures/jsx/stamp reads into
//! the expected unit of writers/fixtures/stamp byte for byte, which checks
//! with `.model/`, the kit's units as the reader writes them from `kit/`,
//! the model the screen reads (model.spec, package `notes`) and the
//! screen's page, which gives the entry's parameter of type `ui::Model` no
//! argument. The reader types the parameter by the IR's type and reads the
//! path `model.digest` as a Text; it reads no other field of it. The
//! answer is also written to build/writers/stamp-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/stamp";
const MODEL: &str = "writers/fixtures/jsx/stamp/model.spec";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/stamp",
        "build/writers/stamp-units",
    );
    println!("{}", common::summary(&answer));
}

/// The page gives the parameter `note` one instance by its name and the
/// parameter `model` of type `ui::Model` no argument: the unit, the model
/// it reads and the page check as one unit with `.model/`.
#[test]
fn the_units_check_with_the_read_kit_the_model_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("stamp", &units), ("kit", &kit)],
        &[MODEL, "writers/fixtures/jsx/stamp/page.spec"],
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The parameter of the model is written with its type as authored, and
/// the digest is a binding of its path.
#[test]
fn the_parameter_of_the_model_and_the_path_to_its_digest_are_written_as_authored() {
    let (_, answer) = answer(DIR);
    let unit = &answer.units[0].text;
    let all = instances(unit);
    let (_, p) = &all["stamp_p_model"];
    assert_eq!(literal(&p["valueType"]), "ui::Model");
    let expressions: Vec<String> = all
        .values()
        .filter(|(ty, _)| ty == "Binding")
        .map(|(_, f)| literal(&f["expression"]))
        .collect();
    assert!(
        expressions.iter().any(|e| e == "model.digest"),
        "{expressions:?}"
    );
}

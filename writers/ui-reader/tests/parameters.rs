//! The reader over components without `args` and with a plain-value
//! parameter (records/console-design.md D44, corpus row 72):
//! writers/fixtures/jsx/parameters reads into the expected units of
//! writers/fixtures/parameters byte for byte; they check with `.model/` and
//! the kit's units as the reader writes them from `kit/`; every declaration
//! has its provenance and every construct its coverage, at the bytes its kind
//! says. The answer is also written to build/writers/parameters-units/ for
//! review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/parameters";

#[test]
fn the_components_read_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/parameters",
        "build/writers/parameters-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_every_declaration_has_its_provenance() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(&[("parameters", &units), ("kit", &kit)], &[]);
}

#[test]
fn coverage_maps_every_construct_and_keeps_summaries_as_comments() {
    let (_, answer) = answer(DIR);
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 2);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    let args: Vec<&str> = answer
        .coverage
        .entries
        .iter()
        .filter(|c| c.kind.as_deref() == Some("field-block:args"))
        .map(|c| c.source.file.as_str())
        .collect();
    assert_eq!(args, [format!("{DIR}/Section.jsx")]);
    println!(
        "read jsx: {} units, {} declarations; coverage {mapped} mapped, {comments} as comments, 0 refused",
        answer.units.len(),
        answer.provenance.len()
    );
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// A component without `args` states neither parameters nor slots; a
/// plain-value parameter keeps its type as written; a caller passes it a
/// literal argument.
#[test]
fn parameters_are_what_the_field_block_declares() {
    let (_, answer) = answer(DIR);
    let unit = |path: &str| {
        let u = answer
            .units
            .iter()
            .find(|u| u.path == path)
            .unwrap_or_else(|| panic!("no unit {path}"));
        instances(&u.text)
    };
    for (path, name) in [("Overview.spec", "overview"), ("Footer.spec", "footer")] {
        let all = unit(path);
        let (ty, fields) = &all[name];
        assert_eq!(ty, "Component", "{name}");
        assert!(
            !fields.contains_key("parameters") && !fields.contains_key("slots"),
            "{name}: {fields:?}"
        );
        assert!(all.values().all(|(ty, _)| ty != "Parameter"), "{name}");
    }

    let section = unit("Section.spec");
    assert_eq!(section["section"].1["parameters"], "[section_p_title]");
    let (ty, fields) = &section["section_p_title"];
    assert_eq!(ty, "Parameter");
    assert_eq!(literal(&fields["name"]), "title");
    assert_eq!(literal(&fields["valueType"]), "Text");

    let overview = unit("Overview.spec");
    let (_, call) = &overview["overview_n2_call"];
    assert_eq!(call["component"], "section");
    let (_, argument) = &overview["overview_n2_a_title"];
    assert_eq!(argument["form"], "Literal");
    assert_eq!(literal(&argument["literal"]), "Types");
    let (_, footer) = &overview["overview_n4_call"];
    assert_eq!(footer["component"], "footer");
    assert!(!footer.contains_key("arguments"), "{footer:?}");
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer(DIR);
    assert_eq!(ui_reader::read(&request), first);
}

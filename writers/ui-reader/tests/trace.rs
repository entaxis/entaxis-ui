//! The reader over the synthetic trace screen (records/console-design.md
//! D50): writers/fixtures/jsx/trace reads into the expected units of
//! writers/fixtures/trace byte for byte, which check with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport; every declaration has its provenance and every construct its
//! coverage. Its Each keys its lines by position (`keyBy="index"`, D49), which
//! the reader writes as `keyBy = Index` and no key. The answer is also
//! written to build/writers/trace-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/trace";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/trace",
        "build/writers/trace-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("trace", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/trace/transport.spec"],
    );
}

/// `keyBy="index"` is a Repeat keyed by position: `keyBy = Index`, no key
/// and no key binding; the attribute is covered as a literal.
#[test]
fn a_key_by_position_states_key_by_index_and_no_key() {
    let (_, answer) = answer(DIR);
    let unit = instances(&answer.units[0].text);
    let repeats: Vec<_> = unit.iter().filter(|(_, (ty, _))| ty == "Repeat").collect();
    assert_eq!(repeats.len(), 1);
    let (name, (_, fields)) = repeats[0];
    assert_eq!(fields["keyBy"], "Index", "{name}");
    assert!(!fields.contains_key("key"), "{name}: {fields:?}");
    assert_eq!(literal(&fields["item"]), "line");
    assert!(
        unit.keys().all(|n| !n.ends_with("_key")),
        "a key binding is written"
    );
    let source = common::text(&format!("{DIR}/Trace.jsx"));
    let index = answer
        .coverage
        .entries
        .iter()
        .filter(|c| c.kind.as_deref() == Some("literal"))
        .filter(|c| match (c.source.start, c.source.end) {
            (Some(s), Some(e)) => &source[s as usize..e as usize] == "index",
            _ => false,
        })
        .count();
    assert_eq!(index, 1);
}

#[test]
fn coverage_maps_every_construct_and_keeps_the_summary_as_a_comment() {
    let (_, answer) = answer(DIR);
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 1);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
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

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer(DIR);
    assert_eq!(ui_reader::read(&request), first);
}

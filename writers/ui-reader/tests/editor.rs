//! The reader over the synthetic editor screen (records/console-design.md
//! D129 to D136): writers/fixtures/jsx/editor reads into the expected unit
//! of writers/fixtures/editor byte for byte, which checks with `.model/`, the
//! kit's units as the reader writes them from `kit/` and the screen's
//! transport; every declaration has its provenance and every construct its
//! coverage. A CodeEditor's and a CodeView's `markers`, `lines` and `file`,
//! the Tab key's `tabIndents` and a draft's `initial` are bindings, written
//! on its Text as the Element's field of each name, and refused as literals
//! and on another kind. The answer is also written to
//! build/writers/editor-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, request_with, with_of};
use spec_protocol::File;

const DIR: &str = "writers/fixtures/jsx/editor";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/editor",
        "build/writers/editor-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("editor", &units), ("kit", &kit)],
        &["writers/fixtures/jsx/editor/transport.spec"],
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

/// The answer to a one-component screen whose root is `root`.
fn read_root(root: &str) -> spec_protocol::ReaderAnswer {
    let text =
        format!("---\nsummary: A screen.\nargs:\n  on: Bool\n  children: html\n---\n{root}\n");
    let request = request_with(
        vec![File {
            path: "screens/One.jsx".into(),
            text,
        }],
        with_of("writers/fixtures/kit"),
        "screens",
    );
    ui_reader::read(&request)
}

#[test]
fn the_code_attributes_are_bindings_on_a_text() {
    let read = read_root(
        "<Text id=\"t\" role=\"field\" control=\"CodeEditor\" label=\"Code\" name=\"code\" \
         markers={on} tabIndents={on} lines={on} file={on} initial={on}>{children}</Text>",
    );
    assert_eq!(read.diagnostics, vec![]);
    let unit = &read.units[0].text;
    for field in ["markers", "tabIndents", "lines", "file", "initial"] {
        assert!(
            unit.contains(&format!("    {field} = one_n0_{field}\n")),
            "{field}: {unit}"
        );
    }
    assert!(
        unit.contains("one_n0_tabIndents : Binding {\n    expression = \"on\"\n"),
        "{unit}"
    );
}

#[test]
fn the_code_attributes_are_refused_as_literals_and_off_a_text() {
    for (root, why) in [
        (
            "<Text id=\"t\" markers=\"x\">{children}</Text>",
            "markers takes an expression",
        ),
        (
            "<Text id=\"t\" tabIndents=\"yes\">{children}</Text>",
            "tabIndents takes an expression",
        ),
        (
            "<Column id=\"c\" markers={on}></Column>",
            "Column declares no attribute `markers`",
        ),
        (
            "<Row id=\"r\" tabIndents={on}></Row>",
            "Row declares no attribute `tabIndents`",
        ),
        (
            "<Text id=\"t\" lines=\"x\">{children}</Text>",
            "lines takes an expression",
        ),
        (
            "<Text id=\"t\" file=\"x.spec\">{children}</Text>",
            "file takes an expression",
        ),
        (
            "<Text id=\"t\" initial=\"x\">{children}</Text>",
            "initial takes an expression",
        ),
        (
            "<Column id=\"c\" initial={on}></Column>",
            "Column declares no attribute `initial`",
        ),
    ] {
        let read = read_root(root);
        assert!(read.units.is_empty(), "{root}");
        let messages: Vec<&str> = read
            .diagnostics
            .iter()
            .map(|d| d.message.as_str())
            .collect();
        assert!(
            messages.iter().any(|m| m.contains(why)),
            "{root}: {messages:?}"
        );
    }
}

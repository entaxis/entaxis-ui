//! The reader over the seven console screens (records/console-design.md
//! §1.2, §5.2): its units are the expected units of writers/fixtures/console
//! byte for byte; they check with `.model/`, `console/console.spec`,
//! `console/page.spec` and the kit's units as the reader writes them from
//! `kit/`, no stub; every
//! declaration has its provenance and every construct its coverage, at the
//! bytes its kind says. The answer is also written to
//! build/writers/console-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, files, request, text};
use spec_protocol::{File, ReaderRequest};

#[test]
fn the_screens_read_into_the_expected_units() {
    let (request, answer) = answer("console/screens");
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/console",
        "build/writers/console-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_and_every_declaration_has_its_provenance() {
    let (_, screens) = answer("console/screens");
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_eq!(kit.units.len(), ui_reader::KIT.len());
    assert_check(
        &[("console", &screens), ("kit", &kit)],
        &["console/console.spec", "console/page.spec"],
    );
}

/// The transport checks with `.model/` alone, without the units the reader
/// writes: so `--with .model --with console/console.spec` is a model of its
/// own (spec gap S-4), and only `console/page.spec` names the read `console`.
#[test]
fn the_transport_checks_without_the_units() {
    assert_check(&[], &["console/console.spec"]);
}

#[test]
fn coverage_maps_every_construct_and_keeps_summaries_as_comments() {
    let (_, answer) = answer("console/screens");
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, 7);
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    let declarations = answer.provenance.len();
    println!(
        "read jsx: {} units, {declarations} declarations; coverage {mapped} mapped, {comments} as comments, 0 refused",
        answer.units.len()
    );
    assert!(answer.coverage.entries.iter().all(|c| c.kind.is_some()));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer("console/screens");
    assert_spans(&request, &answer);
}

#[test]
fn typeview_has_the_provenance_of_the_design() {
    let (_, answer) = answer("console/screens");
    let of = |node: &str| {
        answer
            .provenance
            .iter()
            .find(|p| p.unit == "TypeView.spec" && p.node == format!("instance:{node}"))
            .map(|p| {
                (
                    p.source.file.as_str(),
                    p.source.start.unwrap(),
                    p.source.end.unwrap(),
                )
            })
            .unwrap_or_else(|| panic!("no provenance of {node}"))
    };
    let file = "console/screens/TypeView.jsx";
    for (node, start, end) in [
        ("typeView", 0, 1210),
        ("typeView_p_type", 91, 112),
        ("typeView_n0", 117, 1209),
        ("typeView_n0_a_id", 124, 140),
        ("typeView_n2_of", 198, 209),
        ("typeView_n4_r0", 301, 313),
        ("typeView_n4_r0_v", 302, 312),
        ("typeView_n4_r1", 313, 315),
        ("typeView_n5", 352, 431),
        ("typeView_n5_test", 362, 373),
    ] {
        assert_eq!(of(node), (file, start, end), "{node}");
    }
}

#[test]
fn two_reads_are_equal() {
    let (request, first) = answer("console/screens");
    assert_eq!(ui_reader::read(&request), first);
}

#[test]
fn the_kit_is_the_components_of_kit() {
    let mut names: Vec<String> = files("kit", ".jsx")
        .iter()
        .map(|p| {
            p.trim_start_matches("kit/")
                .trim_end_matches(".jsx")
                .to_string()
        })
        .collect();
    names.sort();
    assert_eq!(names, ui_reader::KIT);
}

#[test]
fn a_kit_name_outside_kit_and_another_name_in_kit_are_refused() {
    let inputs = files("kit", ".jsx")
        .into_iter()
        .map(|path| File {
            text: text(&path),
            path: path.replace("kit/", "console/screens/"),
        })
        .collect();
    let answer = ui_reader::read(&ReaderRequest::new("jsx", inputs));
    assert!(answer.units.is_empty());
    let named: Vec<&str> = answer
        .diagnostics
        .iter()
        .filter(|d| d.message.starts_with("file: the kit has a component named"))
        .map(|d| d.span.as_ref().expect("a span").file.as_str())
        .collect();
    assert_eq!(
        named.len(),
        ui_reader::KIT.len(),
        "{:#?}",
        answer.diagnostics
    );
    assert_eq!(answer.diagnostics.len(), ui_reader::KIT.len());

    let request = ReaderRequest::new(
        "jsx",
        vec![File {
            path: "kit/TypeView.jsx".into(),
            text: text("console/screens/TypeView.jsx"),
        }],
    );
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-invalid");
    assert_eq!(
        answer.diagnostics[0].message,
        "file: the kit has no component named TypeView"
    );
}

#[test]
fn an_option_is_refused_and_another_file_is_a_note() {
    let mut request = request("console/screens");
    request.options.insert("theme".into(), "dark".into());
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-invalid");

    let mut request = common::request("console/screens");
    request.inputs.push(File {
        path: "console/screens/README.txt".into(),
        text: "Notes.\n".into(),
    });
    let answer = ui_reader::read(&request);
    assert_eq!(answer.units.len(), 7);
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "jsx-out-of-scope");
    assert_eq!(
        answer.diagnostics[0].severity,
        spec_protocol::Severity::Note
    );
    assert_eq!(answer.problems(&request), Vec::<String>::new());
}

//! Every refusal fixture of writers/fixtures/jsx/refusals (records/
//! console-design.md §3.5, §5.2): the reader answers no unit, one coverage
//! entry refused with the expected kind, class, range and reason, and one
//! diagnostic `jsx-<class>` at that range: an error, a note for out-of-scope.
//! A fixture is sent as the component `Refused.jsx`, unless it is about the
//! file itself. Each request carries the model of `writers/fixtures/model-01/` and the kit's
//! units, as `spec read jsx` gives it for `--with .model --with <kit units>`.

mod common;

use std::path::{Path, PathBuf};

use spec_protocol::{File, Severity, Status};

const WITH: [&str; 2] = ["writers/fixtures/model-01", "writers/fixtures/kit"];

/// The package of the units a fixture would be read into (D73).
const PACKAGE: &str = "refusals";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

#[test]
fn every_fixture_is_refused_as_expected() {
    let table = text("writers/fixtures/jsx/refusals/expected.tsv");
    let mut count = 0;
    for line in table
        .lines()
        .filter(|l| !l.starts_with('#') && !l.is_empty())
    {
        let f: Vec<&str> = line.split('\t').collect();
        let (file, kind, class, reason) = (f[0], f[1], f[2], f[5]);
        let (start, end): (u32, u32) = (f[3].parse().unwrap(), f[4].parse().unwrap());
        let path = if kind == "file" {
            file.to_string()
        } else {
            "Refused.jsx".to_string()
        };
        let request = common::request_with(
            vec![File {
                path: path.clone(),
                text: text(&format!("writers/fixtures/jsx/refusals/{file}")),
            }],
            &WITH,
            PACKAGE,
        );
        let answer = ui_reader::read(&request);
        assert_eq!(answer.problems(&request), Vec::<String>::new(), "{file}");
        assert!(
            answer.units.is_empty() && answer.provenance.is_empty(),
            "{file}"
        );
        let refused: Vec<_> = answer
            .coverage
            .entries
            .iter()
            .filter(|c| c.status == Status::Refused)
            .collect();
        assert_eq!(refused.len(), 1, "{file}: {refused:#?}");
        let c = refused[0];
        let got = (
            c.source.file.as_str(),
            c.source.start,
            c.source.end,
            c.kind.as_deref(),
            c.class.map(|c| c.name()),
            c.reason.as_deref(),
        );
        let want = (
            path.as_str(),
            Some(start),
            Some(end),
            Some(kind),
            Some(class),
            Some(reason),
        );
        assert_eq!(got, want, "{file}");
        assert_eq!(answer.diagnostics.len(), 1, "{file}");
        let d = &answer.diagnostics[0];
        assert_eq!(d.code, format!("jsx-{class}"), "{file}");
        assert_eq!(d.message, format!("{kind}: {reason}"), "{file}");
        let severity = if class == "out-of-scope" {
            Severity::Note
        } else {
            Severity::Error
        };
        assert_eq!(d.severity, severity, "{file}");
        let span = d.span.as_ref().expect("a span");
        assert_eq!(
            (span.file.as_str(), span.start, span.end),
            (path.as_str(), start, end),
            "{file}"
        );
        count += 1;
    }
    assert_eq!(count, 137);
}

#[test]
fn a_component_named_twice_is_refused() {
    let file = |path: &str| File {
        path: path.into(),
        text: text("console/screens/TypeView.jsx"),
    };
    let request = common::request_with(
        vec![file("a/TypeView.jsx"), file("b/TypeView.jsx")],
        &WITH,
        PACKAGE,
    );
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(
        answer.diagnostics[0].message,
        "file: a component named TypeView is read from a/TypeView.jsx"
    );
}

//! The fixtures the runtime's node tests read for the documents of the draft
//! `spec-plugin/4` (writers/fixtures/plugin4), held to the schemas they
//! stand for (`spec_protocol::v4::schemas`), so that the runtime is tested
//! against documents the schemas allow and refuse.

use std::path::{Path, PathBuf};

use serde_json::Value as Json;

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn fixture(name: &str) -> Json {
    let path = root().join("writers/fixtures/plugin4").join(name);
    let text = std::fs::read_to_string(&path).unwrap_or_else(|e| panic!("{name}: {e}"));
    serde_json::from_str(&text).unwrap_or_else(|e| panic!("{name}: {e}"))
}

fn schema(stem: &str) -> Json {
    spec_protocol::v4::schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem}"))
        .1
}

fn errors(schema: &Json, doc: &Json) -> Vec<String> {
    let validator = jsonschema::draft202012::new(schema).expect("a valid JSON Schema");
    validator
        .iter_errors(doc)
        .map(|e| format!("{} at {}", e, e.instance_path()))
        .collect()
}

fn entries<'f>(f: &'f Json, key: &str) -> &'f Vec<Json> {
    f[key].as_array().unwrap_or_else(|| panic!("no list {key}"))
}

#[test]
fn the_trace_lines_hold_to_the_schema() {
    let f = fixture("trace-lines.json");
    let s = schema("trace-line");
    for key in ["valid", "contract"] {
        for e in entries(&f, key) {
            let found = errors(&s, &e["line"]);
            assert!(found.is_empty(), "{key} {}: {found:#?}", e["line"]);
        }
    }
    for e in entries(&f, "end") {
        let found = errors(&s, e);
        assert!(found.is_empty(), "end {e}: {found:#?}");
    }
    for e in entries(&f, "invalid") {
        assert!(
            !errors(&s, &e["line"]).is_empty(),
            "invalid, {}: {}",
            e["why"],
            e["line"]
        );
    }
}

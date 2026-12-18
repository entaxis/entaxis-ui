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

/// A schema of one definition of the model schema: `{"$ref": "#/$defs/<def>"}` beside its
/// `$defs`, so that a value is held to the definition alone.
fn definition(def: &str) -> Json {
    let model = schema("spec-model");
    serde_json::json!({
        "$schema": model["$schema"],
        "$ref": format!("#/$defs/{def}"),
        "$defs": model["$defs"],
    })
}

/// The values the runtime's node tests format, decode and encode
/// (values.json): spec-model/2's valid against the definition Value, of
/// every kind it has, spec-model/1's against V1Value, and the refused ones
/// invalid.
#[test]
fn the_values_hold_to_the_model_schema() {
    let f = fixture("values.json");
    let value = definition("Value");
    let mut kinds = std::collections::BTreeSet::new();
    for e in entries(&f, "model2") {
        let found = errors(&value, &e["value"]);
        assert!(found.is_empty(), "model2 {}: {found:#?}", e["value"]);
        kinds.insert(e["value"]["kind"].as_str().expect("a kind").to_string());
    }
    let all: std::collections::BTreeSet<String> = schema("spec-model")["$defs"]["Value"]["oneOf"]
        .as_array()
        .expect("Value is oneOf")
        .iter()
        .map(|v| {
            v["properties"]["kind"]["const"]
                .as_str()
                .expect("a kind")
                .to_string()
        })
        .collect();
    assert_eq!(kinds, all, "the kinds of Value");
    let v1 = definition("V1Value");
    for e in entries(&f, "model1") {
        let found = errors(&v1, &e["value"]);
        assert!(found.is_empty(), "model1 {}: {found:#?}", e["value"]);
    }
    for e in entries(&f, "invalid2") {
        assert!(
            !errors(&value, &e["value"]).is_empty(),
            "invalid2, {}: {}",
            e["why"],
            e["value"]
        );
    }
}

/// The real answers of spec's interpreter over todo-docker and console-kinds
/// (sim-v2-todo.json, sim-v2-kinds.json): each line of the scenario's trace
/// and the step's line valid trace lines, the initial answer a valid
/// sim-initial, the step a valid sim-step, and each value of both states a
/// Value.
#[test]
fn the_simulation_answers_hold_to_the_schemas() {
    let line = schema("trace-line");
    let value = definition("Value");
    for name in ["sim-v2-todo.json", "sim-v2-kinds.json"] {
        let f = fixture(name);
        for l in entries(&f, "trace") {
            let found = errors(&line, l);
            assert!(found.is_empty(), "{name} trace {l}: {found:#?}");
        }
        let found = errors(&schema("sim-initial"), &f["initial"]);
        assert!(found.is_empty(), "{name} initial: {found:#?}");
        let found = errors(&schema("sim-step"), &f["step"]);
        assert!(found.is_empty(), "{name} step: {found:#?}");
        for state in [&f["initial"]["state"], &f["step"]["state"]] {
            let instances = state.as_object().expect("a state");
            assert!(!instances.is_empty());
            for (instance, parts) in instances {
                for part in ["params", "state", "lets"] {
                    for (field, v) in parts[part].as_object().into_iter().flatten() {
                        let found = errors(&value, v);
                        assert!(
                            found.is_empty(),
                            "{name} {instance}.{part}.{field}: {found:#?}"
                        );
                    }
                }
            }
        }
    }
}

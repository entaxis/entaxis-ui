//! The program `spec-ui` over `spec-plugin/1`: a writer request built from a
//! fixture's checked model goes to its stdin, and its stdout is held to the
//! JSON Schema of a writer answer (`spec_protocol::schemas`, which spec keeps
//! equal to `crates/protocol/schemas/writer-answer.schema.json`) and to the
//! protocol's rules (`WriterAnswer::from_json`).

use std::io::Write;
use std::process::{Command, Output, Stdio};

use serde_json::Value;
use spec_check::{SourceFile, check_sources};
use spec_protocol::{Model, Severity, WriterAnswer, WriterRequest, schemas, to_json};

const FIXTURES: [(&str, &str, &str); 2] = [
    (
        "todo-docker",
        include_str!("../../fixtures/todo-docker/todo.spec"),
        "TodoTask",
    ),
    (
        "todo-demo",
        include_str!("../../fixtures/todo-demo/todo.spec"),
        "Todo",
    ),
];

fn model(text: &str) -> Model {
    let checked = check_sources(&[SourceFile {
        name: "todo.spec".into(),
        text: text.into(),
    }]);
    checked
        .model
        .unwrap_or_else(|| panic!("the fixture checks: {:#?}", checked.diagnostics))
}

fn schema(stem: &str) -> Value {
    schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem}"))
        .1
}

fn assert_valid(stem: &str, text: &str, what: &str) {
    let value: Value = serde_json::from_str(text).unwrap_or_else(|e| panic!("{what}: {e}"));
    let s = schema(stem);
    let validator = jsonschema::draft202012::new(&s).expect("a valid JSON Schema");
    let errors: Vec<String> = validator
        .iter_errors(&value)
        .map(|e| format!("{} at {}", e, e.instance_path()))
        .collect();
    assert!(errors.is_empty(), "{what} against {stem}: {errors:#?}");
}

fn run(input: &str) -> Output {
    let mut child = Command::new(env!("CARGO_BIN_EXE_spec-ui"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("spec-ui starts");
    child
        .stdin
        .take()
        .expect("a stdin")
        .write_all(input.as_bytes())
        .expect("the request is written");
    child.wait_with_output().expect("spec-ui exits")
}

/// The answer of `spec-ui` to `request`: exit 0, valid against the schema
/// and the protocol's rules.
fn answer_of(request: &WriterRequest, what: &str) -> WriterAnswer {
    let input = to_json(request);
    assert_valid("writer-request", &input, what);
    let out = run(&input);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(out.status.success(), "{what}: {:?}: {stderr}", out.status);
    let stdout = String::from_utf8(out.stdout).expect("UTF-8");
    assert_valid("writer-answer", &stdout, what);
    WriterAnswer::from_json(&stdout).unwrap_or_else(|e| panic!("{what}: {}: {e}", e.code()))
}

#[test]
fn serves_the_writer_ui_web() {
    assert_eq!(spec_ui::WRITERS, ["ui-web"]);
}

#[test]
fn ui_web_refuses_until_it_is_built() {
    for (fixture, text, service) in FIXTURES {
        let request = WriterRequest::new("ui-web", model(text));
        let answer = answer_of(&request, fixture);
        assert!(answer.files.is_empty(), "{fixture}: {:?}", answer.files);
        assert_eq!(answer.diagnostics.len(), 1, "{fixture}");
        let d = &answer.diagnostics[0];
        assert_eq!(d.severity, Severity::Error, "{fixture}");
        assert_eq!(d.code, "ui-web-not-built", "{fixture}");
        assert!(
            d.message.contains(&format!("[{service}]")),
            "{fixture}: {}",
            d.message
        );
        assert_eq!(d.span, None, "{fixture}");
    }
}

#[test]
fn an_unknown_writer_is_refused() {
    let request = WriterRequest::new("ui-swift", model(FIXTURES[0].1));
    let answer = answer_of(&request, "ui-swift");
    assert!(answer.files.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    let d = &answer.diagnostics[0];
    assert_eq!(d.severity, Severity::Error);
    assert_eq!(d.code, "unknown-plugin");
    assert!(d.message.contains("`ui-swift`"), "{}", d.message);
}

#[test]
fn another_protocol_is_refused() {
    let out = run(r#"{"protocol": "spec-plugin/0", "contribution": "writer"}"#);
    assert!(!out.status.success());
    assert!(out.stdout.is_empty());
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(stderr.contains("protocol-mismatch"), "{stderr}");
}

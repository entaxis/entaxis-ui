//! The program `spec-ui` over `spec-plugin/1`: a writer request built from a
//! fixture's checked model, or a reader request of the console screens or
//! the kit, goes to its stdin, and its stdout is held to the JSON Schema of
//! the answer
//! (`spec_protocol::schemas`, which spec keeps equal to
//! `crates/protocol/schemas/`) and to the protocol's rules
//! (`WriterAnswer::from_json`, `ReaderAnswer::from_json`).

use std::io::Write;
use std::process::{Command, Output, Stdio};

use serde_json::Value;
use spec_check::{SourceFile, check_sources};
use spec_protocol::{
    File, Model, ReaderAnswer, ReaderRequest, Severity, WriterAnswer, WriterRequest, schemas,
    to_json,
};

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
fn serves_the_writer_ui_web_and_the_reader_jsx() {
    assert_eq!(spec_ui::WRITERS, ["ui-web"]);
    assert_eq!(spec_ui::READERS, ["jsx"]);
}

/// The model of the console's build (records/console-design.md §2.5):
/// `.model/`, `console/page.spec`, `console/console.spec`, the console's
/// units, the kit's units (the hand-written stand-in until the reader reads
/// kit/) and a service.
fn console_model(service: &str) -> Model {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut names: Vec<String> = Vec::new();
    for dir in [".model", "writers/fixtures/console"] {
        let mut files: Vec<String> = std::fs::read_dir(root.join(dir))
            .unwrap_or_else(|e| panic!("{dir}: {e}"))
            .map(|e| {
                e.expect("an entry")
                    .file_name()
                    .into_string()
                    .expect("UTF-8")
            })
            .filter(|n| n.ends_with(".spec") && n != ".spec")
            .map(|n| format!("{dir}/{n}"))
            .collect();
        files.sort();
        names.extend(files);
    }
    names.push("console/page.spec".into());
    names.push("console/console.spec".into());
    names.push("writers/fixtures/kit-stand-in/kit.spec".into());
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: std::fs::read_to_string(root.join(&name))
                .unwrap_or_else(|e| panic!("{name}: {e}")),
            name,
        })
        .collect();
    sources.push(SourceFile {
        name: "service.spec".into(),
        text: service.into(),
    });
    let checked = check_sources(&sources);
    checked
        .model
        .unwrap_or_else(|| panic!("the console's build checks: {:#?}", checked.diagnostics))
}

#[test]
fn ui_web_without_a_page_writes_nothing() {
    for (fixture, text, _) in FIXTURES {
        let request = WriterRequest::new("ui-web", model(text));
        let answer = answer_of(&request, fixture);
        assert!(answer.files.is_empty(), "{fixture}: {:?}", answer.files);
        assert_eq!(answer.diagnostics.len(), 1, "{fixture}");
        let d = &answer.diagnostics[0];
        assert_eq!(d.severity, Severity::Error, "{fixture}");
        assert_eq!(d.code, "ui-web-invalid", "{fixture}");
        assert!(
            d.message.contains("no ui::Page"),
            "{fixture}: {}",
            d.message
        );
    }
}

#[test]
fn ui_web_stops_at_gap_s1_for_the_console() {
    for (fixture, text, service) in FIXTURES {
        let request = WriterRequest::new("ui-web", console_model(text));
        let answer = answer_of(&request, fixture);
        assert!(answer.files.is_empty(), "{fixture}: {:?}", answer.files);
        assert_eq!(answer.diagnostics.len(), 1, "{fixture}");
        let d = &answer.diagnostics[0];
        assert_eq!(d.severity, Severity::Error, "{fixture}");
        assert_eq!(d.code, "missing-collection", "{fixture}");
        assert!(
            d.message.contains(&format!("`{service}`")) && d.message.contains("S-1"),
            "{fixture}: {}",
            d.message
        );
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

const SCREENS: [(&str, &str); 7] = [
    (
        "Console",
        include_str!("../../../console/screens/Console.jsx"),
    ),
    (
        "EventForm",
        include_str!("../../../console/screens/EventForm.jsx"),
    ),
    (
        "InputControl",
        include_str!("../../../console/screens/InputControl.jsx"),
    ),
    (
        "InstanceView",
        include_str!("../../../console/screens/InstanceView.jsx"),
    ),
    (
        "TraceLine",
        include_str!("../../../console/screens/TraceLine.jsx"),
    ),
    (
        "TypeScreen",
        include_str!("../../../console/screens/TypeScreen.jsx"),
    ),
    (
        "TypeView",
        include_str!("../../../console/screens/TypeView.jsx"),
    ),
];

fn reader_answer(request: &ReaderRequest, what: &str) -> ReaderAnswer {
    let input = to_json(request);
    assert_valid("reader-request", &input, what);
    let out = run(&input);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(out.status.success(), "{what}: {:?}: {stderr}", out.status);
    let stdout = String::from_utf8(out.stdout).expect("UTF-8");
    assert_valid("reader-answer", &stdout, what);
    ReaderAnswer::from_json(&stdout, request)
        .unwrap_or_else(|e| panic!("{what}: {}: {e}", e.code()))
}

#[test]
fn the_reader_jsx_reads_the_console_screens() {
    let inputs = SCREENS
        .iter()
        .map(|(name, text)| File {
            path: format!("console/screens/{name}.jsx"),
            text: (*text).into(),
        })
        .collect();
    let request = ReaderRequest::new("jsx", inputs);
    let answer = reader_answer(&request, "jsx");
    assert_eq!(answer.diagnostics, vec![]);
    let units: Vec<&str> = answer.units.iter().map(|u| u.path.as_str()).collect();
    assert_eq!(
        units,
        [
            "Console.spec",
            "EventForm.spec",
            "InputControl.spec",
            "InstanceView.spec",
            "TraceLine.spec",
            "TypeScreen.spec",
            "TypeView.spec"
        ]
    );
    assert!(
        answer
            .units
            .iter()
            .all(|u| u.text.starts_with("spec 0.1\n"))
    );
}

#[test]
fn an_unknown_reader_is_refused() {
    let request = ReaderRequest::new("tsx", Vec::new());
    let answer = reader_answer(&request, "tsx");
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "unknown-plugin");
    assert!(
        answer.diagnostics[0].message.contains("`tsx`"),
        "{}",
        answer.diagnostics[0].message
    );
}

#[test]
fn the_reader_jsx_reads_the_kit() {
    let dir = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../../kit");
    let mut names: Vec<String> = std::fs::read_dir(&dir)
        .expect("kit/")
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .collect();
    names.sort();
    let inputs = names
        .iter()
        .map(|name| File {
            path: format!("kit/{name}"),
            text: std::fs::read_to_string(dir.join(name)).expect("a kit component"),
        })
        .collect();
    let request = ReaderRequest::new("jsx", inputs);
    let answer = reader_answer(&request, "jsx kit");
    assert_eq!(answer.diagnostics, vec![]);
    let units: Vec<String> = answer.units.iter().map(|u| u.path.clone()).collect();
    let expected: Vec<String> = names.iter().map(|n| n.replace(".jsx", ".spec")).collect();
    assert_eq!(units, expected);
    assert!(
        answer
            .units
            .iter()
            .all(|u| u.text.starts_with("spec 0.1\n"))
    );
}

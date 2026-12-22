//! The reader over the synthetic screens of a program run in the page
//! (records/run-host-design.md §3, §9.1): writers/fixtures/jsx/run/Echo.jsx
//! and the screens of the browser test beside it (Actor, Actors, Pair,
//! Narrow) read into the expected units of writers/fixtures/run byte for
//! byte, which
//! checks with `.model/`, the kit's units as the reader writes them from
//! `kit/`, the screen's transport and its page. Its `<Program>` is a Body of
//! form Program whose ProgramScope names the run, the scope and the five
//! messages of the run's error; the kit's ActionButton binds the Press of
//! the call that gives it Start or Stop. The answer is also written to
//! build/writers/run-units/ for review.

mod common;

use common::{answer, assert_check, assert_expected_units, assert_spans, instances, literal};

const DIR: &str = "writers/fixtures/jsx/run";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(&answer, "writers/fixtures/run", "build/writers/run-units");
}

#[test]
fn the_units_check_with_the_read_kit_the_transport_and_the_page() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("run", &units), ("kit", &kit)],
        &[
            "writers/fixtures/jsx/run/transport.spec",
            "writers/fixtures/jsx/run/page.spec",
        ],
    );
}

#[test]
fn coverage_maps_every_construct_and_keeps_the_summary_as_a_comment() {
    let (_, answer) = answer(DIR);
    let (mapped, comments, refused) = answer.coverage.counts();
    assert_eq!(comments, answer.units.len());
    assert!(refused.is_empty(), "{refused:?}");
    assert_eq!(mapped + comments, answer.coverage.entries.len());
    assert!(
        answer
            .coverage
            .entries
            .iter()
            .any(|e| e.kind.as_deref() == Some("control:program"))
    );
    println!("{}", common::summary(&answer));
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

/// The unit of Echo.jsx.
fn echo(answer: &spec_protocol::ReaderAnswer) -> &spec_protocol::File {
    answer
        .units
        .iter()
        .find(|u| u.path == "Echo.spec")
        .expect("the unit of Echo.jsx")
}

/// The Program is a Body of its own form, its scope the run it names, and
/// its messages the five codes of a run's error, in source order.
#[test]
fn the_program_names_its_run_its_scope_and_its_messages() {
    let (_, answer) = answer(DIR);
    let all = instances(&echo(&answer).text);
    let (_, scope) = all
        .iter()
        .find(|(_, (ty, _))| ty == "ProgramScope")
        .map(|(n, v)| (n.clone(), v.1.clone()))
        .expect("a ProgramScope");
    assert_eq!(scope["run"], "echoRun");
    assert_eq!(literal(&scope["as"]), "run");
    let messages: Vec<String> = scope["messages"]
        .trim_matches(|c| c == '[' || c == ']')
        .split(", ")
        .map(|m| literal(&all[m].1["code"]))
        .collect();
    assert_eq!(messages, ["isolation", "start", "load", "refused", "trap"]);
    let body = all
        .values()
        .find(|(ty, f)| ty == "Body" && f.get("form").map(String::as_str) == Some("Program"))
        .expect("a Body of form Program");
    assert!(body.1["program"].ends_with("_program"));
}

/// The calls of ActionButton bind Press with the run's actions and no
/// scope (records/run-host-design.md §3.1).
#[test]
fn a_call_of_the_button_binds_press() {
    let (_, answer) = answer(DIR);
    let all = instances(&echo(&answer).text);
    let mut actions: Vec<String> = all
        .values()
        .filter(|(ty, f)| ty == "EventBinding" && f["event"] == "Press")
        .map(|(_, f)| f["action"].clone())
        .collect();
    actions.sort();
    assert_eq!(actions, ["startEcho", "stopEcho"]);
    for (ty, call) in all.values() {
        if ty == "Call"
            && call.contains_key("events")
            && call["component"].ends_with("kitActionButton")
        {
            assert!(!call.contains_key("as"));
        }
    }
}

/// The one refusal of a probe component read with the fixture's sources:
/// the diagnostic's message and the bytes of its span.
fn refusal(template: &str) -> (String, String) {
    let file = spec_protocol::File {
        path: "Probe.jsx".into(),
        text: format!("---\nsummary: A probe.\nargs:\n  x: Text\n---\n{template}"),
    };
    let request = common::request_with(vec![file.clone()], common::with_of(DIR), "run");
    let answer = ui_reader::read(&request);
    assert!(answer.units.is_empty(), "{:#?}", answer.units);
    assert_eq!(answer.diagnostics.len(), 1, "{:#?}", answer.diagnostics);
    let d = &answer.diagnostics[0];
    assert_eq!(d.code, "jsx-invalid", "{}", d.message);
    let span = d.span.as_ref().expect("a span");
    let bytes = file.text[span.start as usize..span.end as usize].to_string();
    (d.message.clone(), bytes)
}

/// A Program names a run the model declares; a call binds onPress only on
/// a component whose body is a button.
#[test]
fn an_unknown_run_and_a_press_on_no_button_are_refused_by_name() {
    let (message, bytes) = refusal(
        "<Stack id=\"s\">\n  <Program run=\"noRun\" as=\"run\">\n    <Badge id=\"b\">{run.phase}</Badge>\n  </Program>\n</Stack>\n",
    );
    assert!(
        message.contains("the model has no ui::ProgramRun `noRun`"),
        "{message}"
    );
    assert_eq!(bytes, "run=\"noRun\"");
    let (message, bytes) =
        refusal("<Stack id=\"s\">\n  <Badge id=\"b\" onPress={startEcho()}>x</Badge>\n</Stack>\n");
    assert!(
        message.contains("<Badge> binds onPress on the root of its body, which is no button"),
        "{message}"
    );
    assert_eq!(bytes, "onPress={startEcho()}");
}

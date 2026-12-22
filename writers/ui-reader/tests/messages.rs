//! The reader over the synthetic screen of the messages
//! (records/console-design.md D83): writers/fixtures/jsx/messages reads
//! into the expected unit of writers/fixtures/messages byte for byte, which
//! checks with `writers/fixtures/model-01/`, the kit's units as the reader writes them from
//! `kit/`, the screen's page and its transport. Its controls take their
//! messages as the kit's parameters, its form and its Query name theirs as
//! attributes, each a MessageText with the text and its placeholders, and a
//! label is a Message filled when the page is built; every declaration has
//! its provenance and every construct its coverage. The answer is also
//! written to build/writers/messages-units/ for review.

mod common;

use common::{
    answer, assert_check, assert_expected_units, assert_spans, instances, literal, request_with,
};
use spec_protocol::File;

const DIR: &str = "writers/fixtures/jsx/messages";

#[test]
fn the_screen_reads_into_the_expected_units() {
    let (request, answer) = answer(DIR);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    assert_expected_units(
        &answer,
        "writers/fixtures/messages",
        "build/writers/messages-units",
    );
}

#[test]
fn the_units_check_with_the_read_kit_the_page_and_the_transport() {
    let (_, units) = answer(DIR);
    let (_, kit) = answer("kit");
    assert_eq!(kit.diagnostics, vec![]);
    assert_check(
        &[("messages", &units), ("kit", &kit)],
        &[
            "writers/fixtures/jsx/messages/page.spec",
            "writers/fixtures/jsx/messages/transport.spec",
        ],
    );
}

/// The Query's and the form's messages are MessageTexts by their codes,
/// each text a literal with its placeholders; a control's message is an
/// argument of its call; the item's label is a Message whose key is the
/// screen's parameter and whose argument fills its placeholder.
#[test]
fn messages_read_into_message_texts_arguments_and_a_message() {
    let (_, answer) = answer(DIR);
    let unit = instances(&answer.units[0].text);
    let codes = |owner: &str| -> Vec<String> {
        let list = &unit[owner].1["messages"];
        list.trim_matches(['[', ']'])
            .split(", ")
            .map(|m| literal(&unit[m].1["code"]))
            .collect()
    };
    assert_eq!(
        codes("messages_n2_query"),
        [
            "http",
            "httpText",
            "httpEmpty",
            "network",
            "answer",
            "input"
        ]
    );
    assert_eq!(
        codes("messages_n6_sem"),
        [
            "http",
            "httpText",
            "httpEmpty",
            "network",
            "answer",
            "input",
            "timeout",
            "unknown",
            "repeated"
        ]
    );
    let text = &unit["messages_n6_timeoutMessage"].1["text"];
    let run = unit[text.as_str()].1["runs"]
        .trim_matches(['[', ']'])
        .to_string();
    assert_eq!(
        literal(&unit[run.as_str()].1["literal"]),
        "Keine Antwort; der Ausgang ist unbekannt"
    );
    let arguments: Vec<(&String, &String)> = unit
        .iter()
        .filter(|(_, (ty, f))| {
            ty == "Argument"
                && f.get("parameter").map(String::as_str) == Some("\"negativeMessage\"")
        })
        .map(|(n, (_, f))| (n, &f["literal"]))
        .collect();
    assert_eq!(arguments.len(), 4, "{arguments:?}");
    for (_, value) in arguments {
        assert_eq!(literal(value), "{label}: {entry} ist negativ");
    }
    let (_, message) = unit
        .iter()
        .find(|(_, (ty, _))| ty == "Message")
        .expect("the item's label");
    assert_eq!(literal(&message.1["key"]), "partLabel");
    assert_eq!(
        literal(&unit["messages_p_partLabel"].1["default"]),
        "{label} (Teil)"
    );
}

/// A default holds any character a literal attribute's text holds
/// (records/console-design.md D84): the reader writes `: `, `=`, `,`, `)`,
/// the `}` that closes a placeholder and ` #` into the Parameter's default
/// as written, with the range of its text, and the unit checks.
#[test]
fn a_default_holds_any_text_a_literal_attribute_holds() {
    let defaults = [
        (
            "colon",
            "{label}: {entry} is negative; a decimal is 0 or more",
        ),
        ("equals", "a = b, c=d"),
        ("comma", "one, two,three"),
        ("paren", "f(x) (y))"),
        ("brace", "({label}) {entry}{limit}"),
        ("hash", "#1: done # not a comment"),
    ];
    let mut src = String::from("---\nsummary: Defaults.\nargs:\n");
    for (name, text) in defaults {
        src.push_str(&format!("  {name}: Text = \"{text}\"\n"));
    }
    src.push_str("---\n<Stack id=\"defaults\">\n");
    for (name, _) in defaults {
        src.push_str(&format!("  <Badge id=\"{name}\">{{{name}}}</Badge>\n"));
    }
    src.push_str("</Stack>\n");
    let file = File {
        path: "defaults/Defaults.jsx".into(),
        text: src,
    };
    let request = request_with(
        vec![file],
        &["writers/fixtures/model-01", "writers/fixtures/kit"],
        "defaults",
    );
    let answer = ui_reader::read(&request);
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.problems(&request), Vec::<String>::new());
    let unit = instances(&answer.units[0].text);
    for (name, text) in defaults {
        let parameter = &unit[&format!("defaults_p_{name}")].1;
        assert_eq!(literal(&parameter["default"]), text, "{name}");
    }
    assert_spans(&request, &answer);
    let (_, kit) = common::answer("kit");
    assert_check(&[("defaults", &answer), ("kit", &kit)], &[]);
}

#[test]
fn spans_hold_what_their_kind_says() {
    let (request, answer) = answer(DIR);
    assert_spans(&request, &answer);
}

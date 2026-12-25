//! The messages of the IR (records/console-design.md D83): a text whose
//! placeholders, each a name in braces (`{label}`, an identifier), are
//! filled with machine values, never translated. The page's words around
//! them are the IR's; the writer holds none.
//!
//! A `ui::Message` is filled when the page is built: its arguments give the
//! placeholders' values ([`fill`]); where an argument is live, such as a
//! field of a row, the message is its parts, each a text or a live part the
//! runtime fills for each row ([`fill_parts`], D146). A `ui::MessageText` of an element's
//! semantics or of a Query is filled by the runtime when it meets the case
//! its code names: the writer checks that each code is one its control or
//! Query meets and each placeholder one the runtime gives for it
//! ([`codes`]), and writes its parts into the live program, a text or
//! `{"ph": name}` each ([`parts_json`]).

use std::collections::BTreeMap;

use serde_json::{Value as Json, json};

/// A code of a message the runtime shows, with the placeholders it fills.
pub(crate) type Code = (&'static str, &'static [&'static str]);

/// A NaturalField: a number above the largest natural.
const NATURAL: &[Code] = &[("above", &["label", "entry", "limit"])];

/// An IntegerField: the entries it does not take, a whole number outside
/// spec-model/2's Int among them (D145).
const INTEGER: &[Code] = &[
    ("empty", &["label"]),
    ("malformed", &["label", "entry"]),
    ("below", &["label", "entry", "limit"]),
    ("above", &["label", "entry", "limit"]),
];

/// A DecimalField: the entries it does not take (D76).
const DECIMAL: &[Code] = &[
    ("empty", &["label"]),
    ("negative", &["label", "entry"]),
    ("malformed", &["label", "entry"]),
    ("fraction", &["label", "entry", "digits"]),
    ("above", &["label", "entry", "limit"]),
];

/// A DurationField: the entries it does not take (D76).
const DURATION: &[Code] = &[
    ("empty", &["label"]),
    ("negative", &["label", "entry"]),
    ("malformed", &["label", "entry"]),
    ("above", &["label", "entry", "limit"]),
];

/// A ListField: the name of an item in a message, and an entry without its
/// value (D78).
const LIST: &[Code] = &[("item", &["label", "position"]), ("missing", &["label"])];

/// A MapField: the names of an entry's key and value in a message, an entry
/// without one, and a key two entries hold (D79).
const MAP: &[Code] = &[
    ("key", &["label", "position"]),
    ("value", &["label", "position"]),
    ("missing", &["label"]),
    ("duplicate", &["label", "key", "earlier", "later"]),
];

/// An OptionalField: the name of its value in a message, and an entry
/// without it (D77).
const OPTION: &[Code] = &[("value", &["label"]), ("missing", &["label"])];

/// A CodeEditor (D129): the heading of the list of its markers, the names of
/// the severities, and a marker in the list, its severity named by its
/// message, its place counted from 1 (D130), and the note that the data's
/// text changed under the person's draft (D136).
const CODE_EDITOR: &[Code] = &[
    ("heading", &[]),
    ("error", &[]),
    ("warning", &[]),
    ("note", &[]),
    ("marker", &["severity", "line", "column", "message"]),
    ("changed", &["label"]),
];

/// A CodeView (D135): a CodeEditor's but `changed`.
const CODE_VIEW: &[Code] = &[
    ("heading", &[]),
    ("error", &[]),
    ("warning", &[]),
    ("note", &[]),
    ("marker", &["severity", "line", "column", "message"]),
];

/// A TextField that takes its first text from the data (D136), and a Choice
/// its first option (D244): the note that the data changed under the person's
/// draft.
const FIRST_FROM_DATA: &[Code] = &[("changed", &["label"])];

/// A FilterCount (D187): how many of the rows show.
const FILTER_COUNT: &[Code] = &[("shown", &["shown", "total"])];

/// A CopyButton (D239): that it copied, and that the browser refused, with the
/// text the reader then takes by hand.
const COPY_BUTTON: &[Code] = &[("copied", &[]), ("refused", &["text"])];

/// A Line (D219): the text of what it shows, for a reader without it.
pub(crate) const LINE: &[Code] = &[("past", &["first", "last", "lowest", "highest"])];

/// A Cell that shows a figure (D222): the text of one the data does not have.
pub(crate) const FIGURE: &[Code] = &[("unknown", &[])];

/// A Cell that shows a total (D222): the text of a column without a figure, and
/// beside a total how many figures of its column are missing.
pub(crate) const TOTAL: &[Code] = &[("unknown", &[]), ("missing", &["missing"])];

/// A Cell that shows the largest figure of its column (D222): a total's texts,
/// and the one that says beside the figure that it is no sum.
pub(crate) const LARGEST: &[Code] = &[
    ("unknown", &[]),
    ("missing", &["missing"]),
    ("largest", &[]),
];

/// A Table or a Collection: its line while it has no row or entry (D225). It
/// may have none.
pub(crate) const EMPTY: &[Code] = &[("empty", &[])];

/// A Query: the failures of a read, the texts of its scope's `error`.
pub(crate) const QUERY: &[Code] = &[
    ("http", &["status", "code", "error"]),
    ("httpText", &["status", "text"]),
    ("httpEmpty", &["status"]),
    ("network", &["reason"]),
    ("answer", &["detail"]),
    ("input", &["detail"]),
];

/// A Program scope: the failures and ends of the page's run of a program
/// (records/run-host-design.md §2, `ui::ProgramScope.messages`).
pub(crate) const RUN: &[Code] = &[
    ("isolation", &["detail"]),
    ("start", &["code", "detail"]),
    ("load", &["detail"]),
    ("refused", &["primitive", "refused", "detail"]),
    ("trap", &["detail"]),
];

/// A form: the failures of a submission, a Query's and the timeout, and last the
/// texts of its scope's `note` ([`FORM_NOTE`]).
pub(crate) const FORM: &[Code] = &[
    ("http", &["status", "code", "error"]),
    ("httpText", &["status", "text"]),
    ("httpEmpty", &["status"]),
    ("network", &["reason"]),
    ("answer", &["detail"]),
    ("input", &["detail"]),
    ("timeout", &[]),
    ("unknown", &[]),
    ("repeated", &[]),
];

/// How many codes at the end of [`FORM`] are the texts of the scope's `note`:
/// that the outcome of a request is not known, and that the answer came to a
/// request sent before (records/console-design.md D208).
pub(crate) const FORM_NOTE: usize = 2;

/// The codes of the messages of a control (`ui::Semantics.messages`), or
/// none for a control that shows none.
pub(crate) fn codes(control: &str) -> Option<&'static [Code]> {
    match control {
        "NaturalField" => Some(NATURAL),
        "IntegerField" => Some(INTEGER),
        "DecimalField" => Some(DECIMAL),
        "DurationField" => Some(DURATION),
        "ListField" => Some(LIST),
        "MapField" => Some(MAP),
        "OptionalField" => Some(OPTION),
        "TextField" | "Choice" => Some(FIRST_FROM_DATA),
        "CodeEditor" => Some(CODE_EDITOR),
        "CodeView" => Some(CODE_VIEW),
        "FilterCount" => Some(FILTER_COUNT),
        "CopyButton" => Some(COPY_BUTTON),
        "Collection" => Some(EMPTY),
        "Form" => Some(FORM),
        _ => None,
    }
}

/// The codes as a refusal lists them: `empty`, `negative` and `above`.
pub(crate) fn listed(codes: &[Code]) -> String {
    let names: Vec<String> = codes.iter().map(|(c, _)| format!("`{c}`")).collect();
    match names.split_last() {
        Some((last, [])) => last.clone(),
        Some((last, rest)) => format!("{} and {last}", rest.join(", ")),
        None => String::new(),
    }
}

/// A part of a message's text.
#[derive(Debug, PartialEq, Eq)]
pub(crate) enum Part<'t> {
    Text(&'t str),
    Placeholder(&'t str),
}

/// The parts of the text of a message, in order; why not, when a brace is
/// no part of a placeholder `{name}`.
pub(crate) fn parts(text: &str) -> Result<Vec<Part<'_>>, String> {
    let mut out = Vec::new();
    let mut rest = text;
    while let Some(at) = rest.find(['{', '}']) {
        if rest[at..].starts_with('}') {
            return Err("a `}` outside a placeholder `{name}`".into());
        }
        if at > 0 {
            out.push(Part::Text(&rest[..at]));
        }
        let after = &rest[at + 1..];
        let close = after
            .find('}')
            .ok_or_else(|| "a `{` without its `}`".to_string())?;
        let name = &after[..close];
        let ident = name
            .chars()
            .next()
            .is_some_and(|c| c.is_ascii_alphabetic() || c == '_')
            && name.chars().all(|c| c.is_ascii_alphanumeric() || c == '_');
        if !ident {
            return Err(format!(
                "`{{{name}}}`: a placeholder is a name in braces, `{{name}}`"
            ));
        }
        out.push(Part::Placeholder(name));
        rest = &after[close + 1..];
    }
    if !rest.is_empty() {
        out.push(Part::Text(rest));
    }
    Ok(out)
}

/// The parts of a message's text the runtime fills, as the live program
/// holds them: a text, or `{"ph": name}`; why not, when its braces are no
/// placeholders or it names one outside `given`.
pub(crate) fn parts_json(text: &str, given: &[&str]) -> Result<Json, String> {
    let mut out = Vec::new();
    for part in parts(text)? {
        match part {
            Part::Text(t) => out.push(json!(t)),
            Part::Placeholder(p) if given.contains(&p) => out.push(json!({ "ph": p })),
            Part::Placeholder(p) => {
                return Err(format!(
                    "the placeholder `{{{p}}}`, which the case does not give; it gives {}",
                    if given.is_empty() {
                        "none".to_string()
                    } else {
                        given
                            .iter()
                            .map(|g| format!("`{{{g}}}`"))
                            .collect::<Vec<_>>()
                            .join(", ")
                    }
                ));
            }
        }
    }
    Ok(Json::Array(out))
}

/// The text of a message filled with `values` by name; why not, when its
/// braces are no placeholders or a placeholder has no value.
pub(crate) fn fill(text: &str, values: &BTreeMap<&str, String>) -> Result<String, String> {
    let mut out = String::new();
    for part in parts(text)? {
        match part {
            Part::Text(t) => out.push_str(t),
            Part::Placeholder(p) => match values.get(p) {
                Some(v) => out.push_str(v),
                None => {
                    return Err(format!(
                        "no argument fills the placeholder `{{{p}}}` of the message"
                    ));
                }
            },
        }
    }
    Ok(out)
}

/// The parts of a message filled with `values` by name, each a text or a
/// live part `{"x": expr}` the runtime fills, such as a field of a row
/// (records/console-design.md D146); why not, when its braces are no
/// placeholders or a placeholder has no value.
pub(crate) fn fill_parts(text: &str, values: &BTreeMap<&str, Json>) -> Result<Vec<Json>, String> {
    let mut out = Vec::new();
    for part in parts(text)? {
        match part {
            Part::Text(t) => out.push(json!(t)),
            Part::Placeholder(p) => match values.get(p) {
                Some(v) => out.push(v.clone()),
                None => {
                    return Err(format!(
                        "no argument fills the placeholder `{{{p}}}` of the message"
                    ));
                }
            },
        }
    }
    Ok(out)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_message_is_its_texts_and_placeholders_in_order() {
        assert_eq!(
            parts("{label}: {entry} is negative").unwrap(),
            [
                Part::Placeholder("label"),
                Part::Text(": "),
                Part::Placeholder("entry"),
                Part::Text(" is negative"),
            ]
        );
        assert_eq!(parts("no answer").unwrap(), [Part::Text("no answer")]);
        for bad in ["a } b", "a { b", "{}", "{1a}", "{a b}", "{{a}}"] {
            assert!(parts(bad).is_err(), "{bad}");
        }
    }

    #[test]
    fn the_runtime_fills_only_the_placeholders_its_case_gives() {
        assert_eq!(
            parts_json("HTTP {status}: {code}", &["status", "code", "error"]).unwrap(),
            json!(["HTTP ", { "ph": "status" }, ": ", { "ph": "code" }])
        );
        let refused = parts_json("{label} {entry}", &["label"]).unwrap_err();
        assert!(refused.contains("`{entry}`"), "{refused}");
    }

    #[test]
    fn a_message_filled_when_the_page_is_built_takes_every_placeholder() {
        let values = BTreeMap::from([("label", "steps".to_string())]);
        assert_eq!(fill("{label} item", &values).unwrap(), "steps item");
        assert_eq!(
            fill("Eintrag von {label}", &values).unwrap(),
            "Eintrag von steps"
        );
        assert!(fill("{label} {position}", &values).is_err());
    }

    #[test]
    fn a_message_with_a_live_placeholder_is_its_parts_in_order() {
        let row = json!({ "x": { "p": ["v1", "name"] } });
        let values = BTreeMap::from([("name", row.clone()), ("verb", json!("Run"))]);
        assert_eq!(
            fill_parts("{verb} {name}", &values).unwrap(),
            [json!("Run"), json!(" "), row.clone()]
        );
        assert_eq!(
            fill_parts("{name} ausführen", &values).unwrap(),
            [row, json!(" ausführen")]
        );
        let refused = fill_parts("{verb} {scenario}", &values).unwrap_err();
        assert!(refused.contains("`{scenario}`"), "{refused}");
    }
}

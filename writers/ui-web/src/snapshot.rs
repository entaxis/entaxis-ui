//! Recorded answers (records/console-design.md §4.5, D171): the writer's
//! option `snapshot` names a `std::core::Resource` of placement Product
//! whose file is a document of the format `recorded-answers/1`, published as
//! `runtime/recorded.schema.json`: per request a method and a path relative
//! to the site's root directory, and the status and body of its answer. A
//! recorder of any kind writes it, entaxis-studio from its simulation or a
//! service run; nothing in it is ui-web's own.
//!
//! The writer holds the document to its schema and to the rule the schema
//! does not state, one answer per method and path, and refuses what breaks
//! either by name, the resource and the answer's place among them included.
//! It puts the answers into the live program of every page that calls a
//! use (`snapshot`), so the page's runtime answers each request from them
//! and sends none: a page opened from disk, a single file, shows the
//! recorded data with no service.

use std::collections::BTreeSet;

use serde_json::{Map, Value as Json};
use spec_protocol::BinaryFile;

use crate::Refusal;
use crate::model::Ir;

/// The format, the version key of a document of recorded answers.
pub const FORMAT: &str = "recorded-answers/1";

/// The published JSON Schema of the format [`FORMAT`].
pub const SCHEMA: &str = include_str!("../runtime/recorded.schema.json");

/// The keys of the document.
const KEYS: [&str; 2] = ["format", "answers"];

/// The keys of an answer.
const ANSWER_KEYS: [&str; 4] = ["method", "path", "status", "body"];

/// The answers of the document in the resource `name`, as the live program
/// holds them: the document's `answers`, each as it is written.
pub(crate) fn answers(ir: &Ir, name: &str, resources: &[BinaryFile]) -> Result<Json, Refusal> {
    let r = ir
        .obj(name, "std::core::Resource")
        .map_err(|refusal| Refusal {
            message: format!(
                "the option `snapshot` names `{name}`, the resource of the recorded answers: {}",
                refusal.message
            ),
            ..refusal
        })?;
    if r.member("placement")?.unwrap_or("Product") != "Product" {
        return Err(r.invalid(
            "the recorded answers of the option `snapshot` are a resource of placement Host, \
             read on the host when the system runs: they are a resource of placement Product, \
             whose bytes the build ships (spec docs/resources.md)",
        ));
    }
    let path = r
        .text("path")?
        .ok_or_else(|| r.invalid("the recorded answers name no path"))?;
    let Some(file) = resources.iter().find(|f| f.path == path) else {
        return Err(r.invalid(format!(
            "the recorded answers (`{path}`) have no bytes in the writer's request: \
             spec-plugin/3 carries the file of every Product resource of the unit \
             (WriterRequest.resources); a directory is no document"
        )));
    };
    let refuse = |why: String| r.invalid(format!("the recorded answers (`{path}`): {why}"));
    let text =
        std::str::from_utf8(&file.bytes).map_err(|e| refuse(format!("no UTF-8 text: {e}")))?;
    let document: Json =
        serde_json::from_str(text).map_err(|e| refuse(format!("no JSON document: {e}")))?;
    check(&document).map_err(refuse)?;
    Ok(document["answers"].clone())
}

/// The problem of a document of recorded answers, by name, or none: the
/// schema's rules and one answer per method and path.
pub fn check(document: &Json) -> Result<(), String> {
    let Json::Object(fields) = document else {
        return Err(format!(
            "the document is {}, not an object of `format` and `answers`",
            kind(document)
        ));
    };
    unknown_keys(fields, &KEYS, "the document")?;
    match fields.get("format") {
        None => {
            return Err(format!(
                "the document names no `format`, its version: ui-web reads `{FORMAT}`"
            ));
        }
        Some(Json::String(f)) if f == FORMAT => {}
        Some(other) => {
            return Err(format!(
                "the document's `format` is {other}: ui-web reads `{FORMAT}`"
            ));
        }
    }
    let answers = match fields.get("answers") {
        None => return Err("the document holds no `answers`".into()),
        Some(Json::Array(items)) => items,
        Some(other) => {
            return Err(format!(
                "the document's `answers` is {}, not a list",
                kind(other)
            ));
        }
    };
    let mut seen = BTreeSet::new();
    for (i, answer) in answers.iter().enumerate() {
        let at = format!("answer {}", i + 1);
        let (method, path) = check_answer(answer, &at)?;
        if !seen.insert((method, path)) {
            return Err(format!(
                "{at} answers {method} {path} a second time: one answer per method and path"
            ));
        }
    }
    Ok(())
}

/// The method and path of the answer `answer`, `at` among the document's,
/// once it holds to the schema.
fn check_answer<'a>(answer: &'a Json, at: &str) -> Result<(&'a str, &'a str), String> {
    let Json::Object(fields) = answer else {
        return Err(format!(
            "{at} is {}, not an object of `method`, `path`, `status` and `body`",
            kind(answer)
        ));
    };
    unknown_keys(fields, &ANSWER_KEYS, at)?;
    let method = match fields.get("method") {
        Some(Json::String(m)) if m == "GET" || m == "POST" => m.as_str(),
        Some(other) => return Err(format!("{at}: the method {other} is neither GET nor POST")),
        None => return Err(format!("{at} names no `method`")),
    };
    let path = match fields.get("path") {
        Some(Json::String(p)) => p.as_str(),
        Some(other) => return Err(format!("{at}: the path is {}, not a text", kind(other))),
        None => return Err(format!("{at} names no `path`")),
    };
    if let Some(problem) = path_problem(path) {
        return Err(format!("{at}: the path `{path}` {problem}"));
    }
    let status = match fields.get("status") {
        Some(Json::Number(n)) => n.as_u64().filter(|s| (200..=599).contains(s)),
        Some(_) => None,
        None => return Err(format!("{at} ({method} {path}) names no `status`")),
    };
    let Some(status) = status else {
        return Err(format!(
            "{at} ({method} {path}): the status {} is no whole number from 200 to 599",
            fields["status"]
        ));
    };
    if (200..300).contains(&status) && !fields.contains_key("body") {
        return Err(format!(
            "{at} ({method} {path}) of status {status} holds no `body`, which the page decodes"
        ));
    }
    Ok((method, path))
}

/// The keys of `fields` other than `known`, refused by name.
fn unknown_keys(fields: &Map<String, Json>, known: &[&str], at: &str) -> Result<(), String> {
    let unknown: Vec<String> = fields
        .keys()
        .filter(|k| !known.contains(&k.as_str()))
        .map(|k| format!("`{k}`"))
        .collect();
    if unknown.is_empty() {
        return Ok(());
    }
    let names: Vec<String> = known.iter().map(|k| format!("`{k}`")).collect();
    Err(format!(
        "{at} holds {}, which {FORMAT} does not name; it holds {}",
        unknown.join(", "),
        names.join(", ")
    ))
}

/// What a path breaks of the paths a page sends: relative to the site's
/// root directory, its segments not empty and none `.` or `..`, a query
/// after `?`, every byte a character of RFC 3986's paths and queries or
/// percent-encoded, no fragment and no scheme.
fn path_problem(path: &str) -> Option<String> {
    if path.is_empty() {
        return Some("is empty".into());
    }
    if path.starts_with('/') {
        return Some(
            "begins with `/`: a path is relative to the site's root directory, as `api/todotasks`"
                .into(),
        );
    }
    let route = path.split_once('?').map_or(path, |(route, _)| route);
    if route.split('/').next().is_some_and(|s| s.contains(':')) {
        return Some("names a scheme: a page calls its own origin alone".into());
    }
    if let Some(s) = route
        .split('/')
        .find(|s| s.is_empty() || *s == "." || *s == "..")
    {
        return Some(format!(
            "has the segment `{s}`: a segment is neither empty, `.` nor `..`"
        ));
    }
    let bytes = path.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        let b = bytes[i];
        if b == b'%' {
            let hex = bytes
                .get(i + 1..i + 3)
                .filter(|h| h.iter().all(u8::is_ascii_hexdigit));
            if hex.is_none() {
                return Some(format!(
                    "has a `%` at byte {} without two hexadecimal digits",
                    i + 1
                ));
            }
            i += 3;
            continue;
        }
        let fine = b.is_ascii_alphanumeric() || b"-._~!$&'()*+,;=:@/?".contains(&b);
        if !fine {
            let shown = path[i..].chars().next().unwrap_or('?');
            return Some(format!(
                "holds `{shown}` at byte {}, which a page sends percent-encoded{}",
                i + 1,
                if b == b'#' {
                    "; a fragment is never sent"
                } else {
                    ""
                }
            ));
        }
        i += 1;
    }
    None
}

/// A JSON value's kind as a refusal names it.
fn kind(v: &Json) -> &'static str {
    match v {
        Json::Null => "null",
        Json::Bool(_) => "a Boolean",
        Json::Number(_) => "a number",
        Json::String(_) => "a text",
        Json::Array(_) => "a list",
        Json::Object(_) => "an object",
    }
}

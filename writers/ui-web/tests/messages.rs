//! The messages of the IR (records/console-design.md D83, IR-11): the
//! synthetic screen writers/fixtures/jsx/messages/Messages.jsx as the reader
//! writes it (writers/fixtures/messages, captured from the reader), the kit's
//! units of writers/fixtures/kit, and the screen's page and transport beside
//! the screen. The screen names every message the runtime shows in German:
//! the entries a natural, a decimal and a duration field do not take, the
//! names of the parts of a list, a map and an option, a value an entry
//! lacks, a key two entries hold, the failures of a read and of a form, and
//! a label filled when the page is built. The output is held byte for byte
//! to tests/golden/messages-page/, which the runtime's node tests read; it is
//! also written to build/writers/ui-web/messages-page/ for review.
//! `UI_WEB_BLESS=1` writes the golden file anew.
//!
//! The writer holds no word of a page: every word the German page shows or
//! announces is a word of the screen's own texts, and the console's labels
//! and messages follow its IR's texts when they change.

use std::collections::BTreeSet;
mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

/// The console's build on the route table of the synthetic service's build
/// (records/console-design.md D160).
fn on_kinds() -> ui_web::Options {
    ui_web::Options {
        routes: Some(common::table(
            &["writers/fixtures/console-kinds/routes/build.spec"],
            "kinds",
            &[],
        )),
        ..ui_web::Options::default()
    }
}

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The `.spec` files of `dir`, sorted, as `dir/<name>`.
fn spec_files(dir: &str) -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(root().join(dir))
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
    names.sort();
    names
}

/// The checked model of `writers/fixtures/model-01/` and the files of `dirs`, each text
/// through `edit` (name, text); the errors of its check, if any.
fn model_of(
    dirs: &[&str],
    files: &[&str],
    edit: &dyn Fn(&str, String) -> String,
) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    for d in dirs {
        names.extend(spec_files(d));
    }
    names.extend(files.iter().map(|f| f.to_string()));
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(&name, text(&name)),
            name,
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    if errors.is_empty() {
        Ok(checked.model.expect("a model"))
    } else {
        Err(errors)
    }
}

/// The German screen's model, each text through `edit`.
fn messages(edit: &dyn Fn(&str, String) -> String) -> Model {
    model_of(
        &[
            "writers/fixtures/messages",
            "writers/fixtures/jsx/messages",
            "writers/fixtures/kit",
        ],
        &[],
        edit,
    )
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

/// The console over the synthetic service, each text through `edit`.
fn console(edit: &dyn Fn(&str, String) -> String) -> Model {
    model_of(
        &["writers/fixtures/console", "writers/fixtures/kit"],
        &[
            "writers/fixtures/console-01/page.spec",
            "writers/fixtures/console-01/console.spec",
            "writers/fixtures/console-kinds/kinds.spec",
        ],
        edit,
    )
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

fn same(_: &str, text: String) -> String {
    text
}

/// The files of the model's pages: the console's on the synthetic service's
/// table, the German page on none.
fn render(m: &Model) -> Vec<WrittenFile> {
    let options = if m.type_decl("Ticket").is_some() {
        on_kinds()
    } else {
        ui_web::Options::default()
    };
    ui_web::render_with(m, &options).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The live program the page holds.
fn live(page: &str) -> Json {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

/// The bindings of the program that hold messages, by the label they fill
/// (`""` for a form or a Query).
fn messages_by_label(program: &Json) -> Vec<(String, Json)> {
    program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("messages").is_some())
        .map(|b| {
            (
                b.get("label")
                    .and_then(Json::as_str)
                    .unwrap_or("")
                    .to_string(),
                b["messages"].clone(),
            )
        })
        .collect()
}

/// A message's parts as its text, each placeholder `{name}`.
fn shown(parts: &Json) -> String {
    parts
        .as_array()
        .expect("parts")
        .iter()
        .map(|p| match p {
            Json::String(s) => s.clone(),
            other => format!("{{{}}}", other["ph"].as_str().expect("a placeholder")),
        })
        .collect()
}

#[test]
fn the_german_page_is_its_golden_page() {
    let files = render(&messages(&same));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["messages.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/messages-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/messages-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("messages.html"), file(&files, "messages.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("messages.html"))
        .unwrap_or_else(|e| panic!("golden messages.html: {e}"));
    assert!(
        file(&files, "messages.html") == expected,
        "messages.html differs from tests/golden/messages-page; see build/writers/ui-web/messages-page"
    );
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// Each control, the form and the Query hold the screen's German message
/// of every case they meet, its placeholders the runtime fills, and the
/// label it fills them with.
#[test]
fn every_message_is_the_screen_s_text_with_its_placeholders() {
    let files = render(&messages(&same));
    let program = live(file(&files, "messages.html"));
    let found: Vec<(String, Vec<(String, String)>)> = messages_by_label(&program)
        .into_iter()
        .map(|(label, m)| {
            let texts = m
                .as_object()
                .expect("messages by code")
                .iter()
                .map(|(code, parts)| (code.clone(), shown(parts)))
                .collect();
            (label, texts)
        })
        .collect();
    let decimal = |label: &str| {
        (
            label.to_string(),
            vec![
                ("above".into(), "{label}: {entry} liegt über {limit}".into()),
                (
                    "empty".into(),
                    "{label}: keine Dezimalzahl angegeben".into(),
                ),
                (
                    "fraction".into(),
                    "{label}: {entry} hat mehr als {digits} Nachkommastellen".into(),
                ),
                (
                    "malformed".into(),
                    "{label}: {entry} ist keine Dezimalzahl".into(),
                ),
                ("negative".into(), "{label}: {entry} ist negativ".into()),
            ],
        )
    };
    let duration = |label: &str| {
        (
            label.to_string(),
            vec![
                ("above".into(), "{label}: {entry} liegt über {limit}".into()),
                ("empty".into(), "{label}: keine Dauer angegeben".into()),
                (
                    "malformed".into(),
                    "{label}: {entry} ist keine Dauer mit Einheit".into(),
                ),
                ("negative".into(), "{label}: {entry} ist negativ".into()),
            ],
        )
    };
    let natural = |label: &str| {
        (
            label.to_string(),
            vec![("above".into(), "{label}: {entry} liegt über {limit}".into())],
        )
    };
    let failures = |what: &str, input: &str| -> Vec<(String, String)> {
        vec![
            ("answer".into(), "Antwort unlesbar: {detail}".into()),
            (
                "http".into(),
                format!("{what} mit Status {{status}} abgewiesen, {{code}}: {{error}}"),
            ),
            (
                "httpEmpty".into(),
                format!("{what} mit Status {{status}} ohne Antworttext abgewiesen"),
            ),
            (
                "httpText".into(),
                format!("{what} mit Status {{status}} abgewiesen: {{text}}"),
            ),
            ("input".into(), input.into()),
            (
                "network".into(),
                "Netzwerk nicht erreichbar: {reason}".into(),
            ),
        ]
    };
    let mut form = failures("Senden", "Eingabe nicht gesendet: {detail}");
    form.push((
        "repeated".into(),
        "Die Anfrage von vorhin ist beantwortet".into(),
    ));
    form.push((
        "timeout".into(),
        "Keine Antwort; der Ausgang ist unbekannt".into(),
    ));
    form.push((
        "unknown".into(),
        "Es ist nicht bekannt, ob die Anfrage gewirkt hat; vor dem nächsten Senden den Stand prüfen"
            .into(),
    ));
    let expected: Vec<(String, Vec<(String, String)>)> = vec![
        (
            "".into(),
            failures("Lesen", "Anfrage nicht gebaut: {detail}"),
        ),
        ("".into(), form),
        natural("Anzahl"),
        decimal("Betrag"),
        duration("Dauer"),
        (
            "Schritte".into(),
            vec![
                ("item".into(), "{label}, Eintrag {position}".into()),
                ("missing".into(), "{label}: kein Wert angegeben".into()),
            ],
        ),
        // The label of the list's item, filled when the page is built.
        decimal("Schritte (Teil)"),
        (
            "Bestand".into(),
            vec![
                (
                    "duplicate".into(),
                    "{label}: der Schlüssel {key} steht doppelt, in den Einträgen {earlier} und \
                     {later}"
                        .into(),
                ),
                ("key".into(), "{label}, Schlüssel {position}".into()),
                ("missing".into(), "{label}: kein Wert angegeben".into()),
                ("value".into(), "{label}, Wert {position}".into()),
            ],
        ),
        natural("Menge"),
        (
            "Notiz".into(),
            vec![
                ("missing".into(), "{label}: kein Wert angegeben".into()),
                ("value".into(), "{label}, Wert".into()),
            ],
        ),
        duration("Frist"),
    ];
    assert_eq!(found, expected);
    // The label filled when the page is built is the item's label.
    assert!(
        file(&files, "messages.html").contains(">Schritte (Teil)</label>"),
        "the item's label"
    );
}

/// The words of a text: its runs of letters, two or more.
fn words(text: &str) -> BTreeSet<String> {
    text.split(|c: char| !c.is_alphabetic())
        .filter(|w| w.chars().count() >= 2)
        .map(str::to_string)
        .collect()
}

/// The text of HTML text `t`, its character references replaced.
fn unescape(t: &str) -> String {
    t.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", "\"")
        .replace("&#39;", "'")
        .replace("&amp;", "&")
}

/// Every text of the staged page a person sees or hears: its text nodes and
/// accessible names, and the texts of the live program, its live texts, its
/// labels and its messages, placeholders left out.
fn page_texts(page: &str) -> Vec<String> {
    let mut out = Vec::new();
    let body = page
        .split("<script type=\"application/json\"")
        .next()
        .expect("the page");
    let body = &body[body.find("<body>").expect("a body")..];
    let mut rest = body;
    while let Some(close) = rest.find('>') {
        let tag = &rest[..close];
        for attribute in ["aria-label=\"", "title=\"", "alt=\""] {
            if let Some(at) = tag.find(attribute) {
                let value = &tag[at + attribute.len()..];
                out.push(unescape(&value[..value.find('"').unwrap_or(value.len())]));
            }
        }
        rest = &rest[close + 1..];
        let end = rest.find('<').unwrap_or(rest.len());
        out.push(unescape(&rest[..end]));
        rest = &rest[end..];
    }
    fn strings(v: &Json, out: &mut Vec<String>) {
        match v {
            Json::String(s) => out.push(s.clone()),
            Json::Array(items) => items.iter().for_each(|i| strings(i, out)),
            Json::Object(o) => {
                for (k, x) in o {
                    // A placeholder's or an expression's names are no text.
                    if !matches!(k.as_str(), "ph" | "x" | "p") {
                        strings(x, out);
                    }
                }
            }
            _ => {}
        }
    }
    for b in live(page)["bindings"].as_array().expect("the bindings") {
        for key in ["t", "label", "messages"] {
            if let Some(v) = b.get(key) {
                strings(v, &mut out);
            }
        }
        if let Some(Json::Object(a)) = b.get("a")
            && let Some(v) = a.get("aria-label")
        {
            strings(v, &mut out);
        }
    }
    out
}

/// The strictness check of IR-11 for the writer: the German page, which
/// holds every control, entry control, form and Query the console has and
/// every message the runtime shows, shows and announces only words of the
/// screen's own texts (its unit and its page), so the writer adds no word
/// of its own; the kit's English defaults, which the screen overrides,
/// appear nowhere.
#[test]
fn every_word_of_the_german_page_is_a_word_of_the_screen() {
    let files = render(&messages(&same));
    let page = file(&files, "messages.html");
    let allowed = text_words(&[
        "writers/fixtures/messages/Messages.spec".into(),
        "writers/fixtures/jsx/messages/page.spec".into(),
    ]);
    let shown: BTreeSet<String> = page_texts(page).iter().flat_map(|t| words(t)).collect();
    let foreign: Vec<&String> = shown.difference(&allowed).collect();
    assert_eq!(foreign, Vec::<&String>::new(), "words the IR does not hold");
    for english in ["holds", "item", "key", "value", "Add", "Remove", "decimal"] {
        assert!(!shown.contains(english), "{english} on the German page");
    }
}

/// The words of the texts the units `sources` hold: their literals, the
/// defaults of their parameters and their pages' titles.
fn text_words(sources: &[String]) -> BTreeSet<String> {
    let mut allowed = BTreeSet::new();
    for source in sources {
        for line in text(source).lines() {
            let line = line.trim();
            for field in ["literal = \"", "default = \"", "title = \""] {
                if let Some(v) = line.strip_prefix(field) {
                    allowed.extend(words(v.trim_end_matches('"')));
                }
            }
        }
    }
    allowed
}

/// The same check over the console, whose service view the writer builds
/// from the service model (records/console-design.md D83): every word it
/// shows or announces is a word of the texts of its units, the kit's units
/// and its page, or a name the service model declares (a type, a field, a
/// member, an event, a collection), which the console shows as data.
#[test]
fn every_word_of_the_console_is_a_text_of_its_ir_or_a_name_of_its_service() {
    let files = render(&console(&same));
    let page = file(&files, "index.html");
    let mut sources = spec_files("writers/fixtures/console");
    sources.extend(spec_files("writers/fixtures/kit"));
    sources.push("writers/fixtures/console-01/page.spec".into());
    sources.push("writers/fixtures/console-01/console.spec".into());
    let mut allowed = text_words(&sources);
    let service = text("writers/fixtures/console-kinds/kinds.spec");
    for line in service.lines() {
        let code = line.split("//").next().unwrap_or("");
        allowed.extend(words(code));
    }
    let shown: BTreeSet<String> = page_texts(page).iter().flat_map(|t| words(t)).collect();
    let foreign: Vec<&String> = shown.difference(&allowed).collect();
    assert_eq!(foreign, Vec::<&String>::new(), "words the IR does not hold");
}

/// The console names a part by InputControl's messages, and its controls
/// show the kit's messages, its event forms the kit Form's (D147): with
/// those texts of the IR changed, its labels and messages change with them;
/// the writer and its service view hold none of their own
/// (records/console-design.md D83).
#[test]
fn the_console_s_labels_and_messages_follow_the_ir() {
    let english = render(&console(&same));
    let page = file(&english, "index.html");
    for label in [
        ">steps item<",
        ">costs item item<",
        ">counts key<",
        ">budget value<",
    ] {
        assert!(page.contains(label), "{label}");
    }
    let edit = |name: &str, text: String| {
        if name.ends_with("console/InputControl.spec") {
            text.replace("\"{label} item\"", "\"Eintrag von {label}\"")
                .replace("\"{label} key\"", "\"Schlüssel von {label}\"")
                .replace("\"{label} value\"", "\"Wert von {label}\"")
        } else if name.ends_with("kit/DecimalField.spec") {
            text.replace(
                "\"{label}: {entry} is negative; a decimal is 0 or more\"",
                "\"{label}: {entry} ist negativ\"",
            )
        } else if name.ends_with("kit/Form.spec") {
            text.replace("\"no answer; the outcome is unknown\"", "\"keine Antwort\"")
        } else {
            text
        }
    };
    let german = render(&console(&edit));
    let page = file(&german, "index.html");
    for label in [
        ">Eintrag von steps<",
        ">Eintrag von Eintrag von costs<",
        ">Schlüssel von counts<",
        ">Wert von counts<",
        ">Wert von budget<",
    ] {
        assert!(page.contains(label), "{label}");
    }
    for label in [" item<", " key<", " value<"] {
        assert!(!page.contains(label), "{label}");
    }
    let program = live(page);
    let by_label = messages_by_label(&program);
    let cost = by_label
        .iter()
        .find(|(l, _)| l == "cost")
        .map(|(_, m)| m)
        .expect("the decimal field cost");
    assert_eq!(
        cost["negative"],
        json!([{ "ph": "label" }, ": ", { "ph": "entry" }, " ist negativ"])
    );
    let form = by_label
        .iter()
        .find(|(_, m)| m.get("timeout").is_some())
        .map(|(_, m)| m)
        .expect("a form");
    assert_eq!(form["timeout"], json!(["keine Antwort"]));
}

/// A control without the message of a case it meets is refused by name, as
/// a form or a Query whose page shows its error; a message whose
/// placeholder its case does not give is refused, and a message filled when
/// the page is built takes every placeholder it holds.
#[test]
fn a_missing_or_unknown_message_is_refused_by_name() {
    let refused = |edit: &dyn Fn(&str, String) -> String| -> String {
        match model_of(
            &[
                "writers/fixtures/messages",
                "writers/fixtures/jsx/messages",
                "writers/fixtures/kit",
            ],
            &[],
            edit,
        ) {
            Err(errors) => errors.join("\n"),
            Ok(m) => match ui_web::render(&m) {
                Ok(_) => panic!("written"),
                Err(r) => format!("{}: {}", r.code, r.message),
            },
        }
    };
    // The checker holds the rules it decides: a DecimalField names every
    // case it meets (`writers/fixtures/model-01/semantics.spec`).
    let without = refused(&|name, text| {
        if name.ends_with("kit/DecimalField.spec") {
            text.replace(
                "messages = [kitDecimalField_n0_emptyMessage, ",
                "messages = [",
            )
        } else {
            text
        }
    });
    assert!(
        without.contains("check-failed") && without.contains("contains(messages.code, \"empty\")"),
        "{without}"
    );
    let unknown = refused(&|name, text| {
        if name.ends_with("messages/Messages.spec") {
            text.replace(
                "\"{label}: keine Dezimalzahl angegeben\"",
                "\"{label}: {entry} fehlt\"",
            )
        } else {
            text
        }
    });
    assert!(
        unknown.starts_with("ui-web-invalid: ") && unknown.contains("`{entry}`"),
        "{unknown}"
    );
    let unfilled = refused(&|name, text| {
        if name.ends_with("messages/Messages.spec") {
            text.replace("\"{label} (Teil)\"", "\"{label} ({position})\"")
        } else {
            text
        }
    });
    assert!(
        unfilled.starts_with("ui-web-invalid: ") && unfilled.contains("`{position}`"),
        "{unfilled}"
    );
    // The page shows the Query's error and the form's: each names every
    // failure.
    for (last, case) in [
        ("messages_n2_inputMessage", "input"),
        ("messages_n6_repeatedMessage", "repeated"),
    ] {
        let refused = refused(&|name, text| {
            if name.ends_with("messages/Messages.spec") {
                text.replace(&format!(", {last}]"), "]")
            } else {
                text
            }
        });
        assert!(
            refused.starts_with("ui-web-invalid: ") && refused.contains(&format!("`{case}`")),
            "{last}: {refused}"
        );
    }
}

//! What a unit computes, on a page (records/page-values-design.md §9): the
//! screen writers/fixtures/jsx/computed/Progress.jsx over the instances of
//! two systems, whose params, state fields and lets a request of the draft
//! `spec-plugin/4` carries as spec evaluated them. The states here are what
//! `spec sim --v2 --step --initial` prints for the unit; `task writers:values`
//! holds the page of a build to that command itself. The unit is no
//! `spec-model/1`: it has aliases, closures, an `Int` and a function. The
//! screen Notes.jsx beside it shows a record whose items a file of data gives
//! as maps (§9.6).
//!
//! A value that is not known refuses the page by name, as a stored one does
//! (tests/records.rs): the instance, the field and what is missing.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::v2;
use spec_protocol::WriterAnswer;
use spec_protocol::v4::WriterRequest;
use ui_web::v4;

const UNITS: [&str; 4] = [
    ".model",
    "writers/fixtures/kit-03",
    "writers/fixtures/jsx/computed",
    "writers/fixtures/computed",
];
const MODEL: &str = "writers/fixtures/jsx/computed/model.spec";
const SCREEN: &str = "writers/fixtures/computed/Progress.spec";
const GOLDEN: &str = "writers/ui-web/tests/golden/computed-page/progress.html";
const NOTES: &str = "writers/ui-web/tests/golden/computed-page/notes.html";
const SINGLE: &str = "writers/ui-web/tests/golden/single-file/progress.html";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

/// The unit in Spec 0.3, each text through `edit` (name, text).
fn model(edit: &dyn Fn(&str, String) -> String) -> v2::Model {
    unit(UNITS, edit)
}

fn unit(dirs: [&str; 4], edit: &dyn Fn(&str, String) -> String) -> v2::Model {
    let mut sources = Vec::new();
    for dir in dirs {
        let entries = std::fs::read_dir(root().join(dir)).unwrap_or_else(|e| panic!("{dir}: {e}"));
        for path in entries.map(|e| e.expect("an entry").path()) {
            let file = path.file_name().expect("a name").to_str().expect("UTF-8");
            let unit = !file.starts_with('.') && !file.ends_with(".world.spec");
            if unit && file.ends_with(".spec") {
                let text = std::fs::read_to_string(&path).expect("a unit");
                let name = format!("{dir}/{file}");
                sources.push(SourceFile {
                    text: edit(&name, text),
                    name,
                });
            }
        }
    }
    sources.sort_by(|a, b| a.name.cmp(&b.name));
    let checked = check_sources(&sources);
    let errors: Vec<_> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .collect();
    assert!(errors.is_empty(), "{errors:#?}");
    checked.systems.expect("a model of spec 0.3")
}

fn string(value: &str) -> Json {
    json!({"kind": "string", "value": value})
}

fn gaps(names: &[&str]) -> Json {
    let items = names.iter().map(|n| json!({"kind": "ref", "name": n}));
    json!({"kind": "list", "items": items.collect::<Vec<_>>()})
}

fn row(gap: &str, ready: bool) -> Json {
    json!({"kind": "record", "type": "gov::Row", "fields": [
        {"field": "gap", "value": {"kind": "ref", "name": gap}},
        {"field": "ready", "value": {"kind": "bool", "value": ready}},
    ]})
}

/// A note as the file of data gives it: a map with a text for each key.
fn note(entries: &[(&str, &str)]) -> Json {
    let entries = entries
        .iter()
        .map(|(key, value)| json!({"key": string(key), "value": string(value)}));
    json!({"kind": "map", "entries": entries.collect::<Vec<_>>()})
}

fn state() -> Json {
    json!({
        "board::harbour": {
            "params": {},
            "state": {},
            "lets": {
                "view": {"kind": "record", "type": "board::BoardView", "fields": [
                    {"field": "name", "value": string("Harbour")},
                    {"field": "notes", "value": {"kind": "list", "items": [
                        note(&[("word", "Tides")]),
                        note(&[("word", "Lanterns")]),
                    ]}},
                ]},
            },
        },
        "gov::progress": {
            "params": {
                "title": string("Progress of the gaps"),
                "gaps": gaps(&["gov::collections", "gov::loops", "gov::tables"]),
                "share": {"kind": "decimal", "value": "0.50"},
                "window": {"kind": "duration", "seconds": "1.5"},
            },
            "state": {
                "frozen": {"kind": "bool", "value": false},
                "phase": {"kind": "member", "type": "gov::Status", "name": "Open"},
            },
            "lets": {
                "open": {"kind": "int", "value": 2},
                "next": gaps(&["gov::tables", "gov::loops"]),
                "rows": {"kind": "list", "items": [
                    row("gov::collections", false),
                    row("gov::loops", true),
                    row("gov::tables", false),
                ]},
                "blocked": {"kind": "null"},
            },
        },
        "work::effort": {
            "params": {},
            "state": {},
            "lets": {
                "total": {"kind": "int", "value": 16},
                "names": string("Ada, Ben"),
            },
        },
    })
}

fn request(model: v2::Model, state: Json) -> WriterRequest {
    let mut request = WriterRequest::new("ui-web", model);
    request.state = serde_json::from_value(state).expect("the state of a request");
    request
}

fn answer(model: v2::Model, state: Json) -> WriterAnswer {
    v4::write(&request(model, state))
}

fn page(answer: &WriterAnswer) -> &str {
    page_named(answer, "progress.html")
}

fn page_named<'a>(answer: &'a WriterAnswer, name: &str) -> &'a str {
    assert!(answer.diagnostics.is_empty(), "{:#?}", answer.diagnostics);
    let page = answer.files.iter().find(|f| f.path() == name);
    page.expect("the page").text().expect("a text file")
}

/// The one refusal of the page over the state that `edit` leaves.
fn refusal(edit: impl Fn(&mut Json)) -> String {
    let mut state = state();
    edit(&mut state);
    message(&answer(model(&|_, text| text), state))
}

fn message(answer: &WriterAnswer) -> String {
    assert!(answer.files.is_empty(), "a refused page writes no file");
    let [one] = &answer.diagnostics[..] else {
        panic!("one refusal, not {:#?}", answer.diagnostics);
    };
    format!("{}: {}", one.code, one.message)
}

#[test]
fn a_page_shows_what_the_unit_computes() {
    let answer = answer(model(&|_, text| text), state());
    let page = page(&answer);
    let golden = root().join(GOLDEN);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("a directory");
        std::fs::write(&golden, page).expect("the golden page");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(page == expected, "the page differs from {GOLDEN}");
    for shown in [
        ">Progress of the gaps<",
        ">Share 0.50, every 1500ms, frozen: false, in Open<",
        ">2 open, 2 ranked<",
        ">16 hours by Ada, Ben<",
        ">Nothing is blocked<",
    ] {
        assert!(page.contains(shown), "{shown}");
    }
    let place = |text: &str| page.find(text).unwrap_or_else(|| panic!("{text}"));
    assert!(place("progress.next.tables.gap") < place("progress.next.loops.gap"));
    let problems = spec_protocol::v4::coverage_problems(&answer, &model(&|_, text| text));
    assert!(problems.is_empty(), "{problems:#?}");
}

/// The page binds nothing live, so a single file holds it, with the elements
/// and the values of the page of a site. The browser test opens both.
#[test]
fn the_page_as_a_single_file_holds_the_same_values() {
    let mut request = request(model(&|_, text| text), state());
    request
        .options
        .insert("output".into(), "single-file".into());
    let answer = v4::write(&request);
    let single = page(&answer);
    let files: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(
        files,
        ["progress.html", "notes.html"],
        "a file for each page"
    );
    assert!(single.contains("\"bindings\":[]"));
    let golden = root().join(SINGLE);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(&golden, single).expect("the golden file");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden file");
    assert!(single == expected, "the page differs from {SINGLE}");
    let site = std::fs::read_to_string(root().join(GOLDEN)).expect("the golden page");
    let main = |page: &str| {
        let (_, rest) = page.split_once("<main id=\"ui-root\">").expect("a main");
        rest.split_once("</main>").expect("its end").0.to_owned()
    };
    assert_eq!(main(single), main(&site));
}

/// A page of the unit takes the digest of its request, the one of the model
/// in Spec 0.3, and another value of the unit is another digest.
#[test]
fn a_page_shows_the_digest_of_the_unit() {
    let shown = |edit: &dyn Fn(&str, String) -> String| {
        let request = request(
            model(&|name, text| edit(name, stamped(name, text))),
            state(),
        );
        assert_eq!(request.digest, request.model.digest());
        let answer = v4::write(&request);
        let title = format!(
            "id=\"progress.title\" class=\"kit-heading\">{}<",
            request.digest
        );
        assert!(page(&answer).contains(&title), "{title}");
        request.digest
    };
    let first = shown(&|_, text| text);
    let changed = shown(&|name, text| match name {
        MODEL => replaced(&text, "title: \"Loops over a list\"", "title: \"Loops\""),
        _ => text,
    });
    assert_ne!(first, changed);
}

/// The screen with the digest of the model for its title.
fn stamped(name: &str, text: String) -> String {
    if name != SCREEN {
        return text;
    }
    let parameters = "parameters: [progress_p_progress,";
    let text = replaced(
        &text,
        parameters,
        "parameters: [progress_p_model, progress_p_progress,",
    );
    let text = text.replace("\"progress.title\"", "\"model.digest\"");
    text + "\nParameter progress_p_model { name: \"model\"; valueType: \"ui::Model\"; }\n"
}

fn replaced(text: &str, from: &str, to: &str) -> String {
    assert_eq!(text.matches(from).count(), 1, "{from}");
    text.replace(from, to)
}

/// The request carries no answer of a query, so a page that reads one is
/// refused by its name, as over the published protocol (tests/records.rs).
#[test]
fn a_page_that_reads_an_answer_is_refused_by_the_missing_answer() {
    let model = model(&|name, text| match name {
        MODEL => {
            let own = "let blocked: Gap? = null;";
            let query = "query leader() -> String { params.title }";
            replaced(&text, own, &format!("{own} {query}"))
        }
        SCREEN => text.replace("\"progress.title\"", "\"progress.leader\""),
        _ => text,
    });
    let refused = message(&answer(model, state()));
    let expected = "`progress.leader` on the page `computed::progressPage`: the field `leader` \
                    of gov::Progress is a query, and a page shows only the values a model \
                    stores: no evaluated answer of a query reaches the writer yet";
    assert!(refused.ends_with(expected), "{refused}");
}

/// A list keyed by a field that no rule holds as the identity of its records
/// is refused, and the message gives the rule as a unit in Spec 0.3 writes it:
/// the text that stands in the model of the page that is built.
#[test]
fn a_key_without_its_rule_is_refused_with_the_rule_of_spec_0_3() {
    let rule = "identity(self.id)";
    let own = format!("#[rules([{rule}])]\n");
    let model = model(&|name, text| match name {
        MODEL => replaced(&text, &own, ""),
        _ => text,
    });
    let refused = message(&answer(model, state()));
    let expected = format!(
        "gov::Gap declares no rule that `id` is its identity (`{rule}` among its `#[rules]`, or \
         `check identity(id)` in spec 0.1)"
    );
    assert!(refused.contains(&expected), "{refused}");
}

#[test]
fn an_optional_let_with_a_value_is_shown() {
    let mut state = state();
    state["gov::progress"]["lets"]["blocked"] = json!({"kind": "ref", "name": "gov::tables"});
    let answer = answer(model(&|_, text| text), state);
    assert!(page(&answer).contains(">Blocked: Tables of rows<"));
}

/// The four refusals of records/page-values-design.md §9.4, and those of a
/// value that has no form on a page.
#[test]
fn a_value_that_is_not_known_refuses_the_page() {
    let error = json!({"error": {
        "code": "index-out-of-range",
        "message": "params.gaps[7]: index 7, length 3",
        "node": "system:gov::Progress/let:blocked",
    }});
    type Edit<'a> = &'a dyn Fn(&mut Json);
    let progress = |field: &'static str, value: Json| {
        move |state: &mut Json| state["gov::progress"]["lets"][field] = value.clone()
    };
    let cases: [(Edit<'_>, &str); 7] = [
        (
            &|state| _ = state.as_object_mut().unwrap().remove("gov::progress"),
            "`gov::progress` is a gov::Progress, a system, and the request carries no evaluated \
             state of it",
        ),
        (
            &progress("open", Json::Null),
            "`open` of `gov::progress` is unknown when the unit starts",
        ),
        (
            &progress("blocked", error.clone()),
            "the evaluation of `blocked` of `gov::progress` stopped at \
             system:gov::Progress/let:blocked, index-out-of-range: params.gaps[7]: index 7, \
             length 3",
        ),
        (
            &|state| state["gov::progress"] = error.clone(),
            "the evaluation of `gov::progress` stopped at system:gov::Progress/let:blocked",
        ),
        (
            &|state| {
                let rows = &mut state["gov::progress"]["lets"]["rows"]["items"];
                rows[1]["fields"][1]["value"] = Json::Null;
            },
            "`rows[1].ready` of `gov::progress` is unknown when the unit starts",
        ),
        (
            &progress("open", json!({"kind": "int", "value": -1})),
            "the field `open` of gov::Progress holds a",
        ),
        (
            &|state| {
                state["gov::progress"]["params"]["title"] = json!({"kind": "secret"});
            },
            "the field `title` of gov::Progress holds a secret, which a page does not show",
        ),
    ];
    for (edit, expected) in cases {
        let refused = refusal(edit);
        assert!(refused.contains(expected), "{refused}\nlacks: {expected}");
        // The path stands before the page.
        let at = refused
            .split("` on the page `computed::progressPage`: ")
            .next();
        let path = at.and_then(|text| text.rsplit('`').next());
        assert!(path.is_some_and(|p| p.contains("progress.")), "{refused}");
    }
}

#[test]
fn another_let_that_stops_leaves_the_page() {
    let mut state = state();
    state["work::effort"]["lets"]["share"] = json!({"error": {
        "code": "division-by-zero",
        "message": "1 / 0",
        "node": "system:work::Effort/let:share",
    }});
    page(&answer(model(&|_, text| text), state));
}

/// Spec allows a param and a state field of one name, which a path of a page
/// does not tell apart.
#[test]
fn a_name_of_a_param_and_a_state_field_is_refused() {
    let model = model(&|name, text| match name {
        MODEL => {
            let own = "frozen: Bool = false;";
            replaced(&text, own, &format!("{own} share: Bool = true;"))
        }
        _ => text,
    });
    let mut state = state();
    state["gov::progress"]["state"]["share"] = json!({"kind": "bool", "value": true});
    let refused = message(&answer(model, state));
    let expected = "`share` names a param and a state field of gov::Progress";
    assert!(refused.contains(expected), "{refused}");
}

/// The board with the notes `items`, and the notes of the type `note`, beside
/// what `gov` adds to the model in Spec 0.3.
fn noted(note: &str, gov: &str, items: &[Json]) -> WriterAnswer {
    const BOARD: &str = "writers/fixtures/jsx/computed/board.spec";
    let model = model(&|name, text| match name {
        BOARD => replaced(&text, "struct Note { word: String }", note),
        MODEL => text + gov,
        _ => text,
    });
    let mut state = state();
    let view = &mut state["board::harbour"]["lets"]["view"];
    view["fields"][1]["value"]["items"] = json!(items);
    answer(model, state)
}

/// A file of data gives its records as maps, and the run keeps them so where
/// the unit puts them unchanged into a record. The page reads each by the
/// struct declared at its place.
#[test]
fn a_map_is_the_record_that_its_place_declares() {
    let answer = answer(model(&|_, text| text), state());
    let page = page_named(&answer, "notes.html");
    let golden = root().join(NOTES);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(&golden, page).expect("the golden page");
    }
    for shown in [">Harbour<", ">Tides<", ">Lanterns<"] {
        assert!(page.contains(shown), "{shown}");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(page == expected, "the page differs from {NOTES}");
}

/// A field that may be absent and one with a default may be missing in the
/// map, as in a record that the unit writes.
#[test]
fn a_map_takes_the_defaults_of_its_struct() {
    let of = "type Note = gov::Note;";
    let gov = "\nstruct Note { at: String?, #[default(\"Tides\")] word: String }\n";
    let answer = noted(of, gov, &[note(&[]), note(&[("word", "Lanterns")])]);
    let page = page_named(&answer, "notes.html");
    assert!(page.contains(">Tides<") && page.contains(">Lanterns<"));
}

/// A map that is no record of the struct refuses the page. The message names
/// the field that holds the map, and not only the let of the system.
#[test]
fn a_map_that_is_not_its_record_is_refused_by_name() {
    let own = "struct Note { word: String }";
    let moods = "enum Mood { Calm, Loud } struct Note { word: String, mood: Mood }";
    let tides = || note(&[("word", "Tides")]);
    let mut unknown = tides();
    unknown["entries"][0]["value"] = Json::Null;
    let mut numbered = tides();
    numbered["entries"][0]["key"] = json!({"kind": "int", "value": 1, "natural": true});
    let mut nested = tides();
    nested["entries"][0]["value"] = tides();
    let cases = [
        (
            own,
            note(&[]),
            "the field `view.notes[1]` of board::Board lacks the field `word` of board::Note",
        ),
        (
            own,
            note(&[("word", "Lanterns"), ("wrod", "Lanterns")]),
            "the field `view.notes[1]` of board::Board holds the entry `wrod`, which is no field \
             of board::Note: it has word",
        ),
        (
            own,
            numbered,
            "the field `view.notes[1]` of board::Board holds the entry `1`, which is no field of \
             board::Note: it has word",
        ),
        (
            own,
            nested,
            "the field `view.notes[1].word` of board::Board holds a Map, which a page does not \
             show",
        ),
        (
            own,
            unknown,
            "`view.notes[1].word` of `board::harbour` is unknown when the unit starts",
        ),
        (
            moods,
            note(&[("word", "Lanterns"), ("mood", "Calm")]),
            "the field `view.notes[1].mood` of board::Board holds the text \"Calm\" where \
             board::Mood is declared, and a text is none of its members",
        ),
    ];
    for (declared, item, expected) in cases {
        let first = match declared == own {
            true => tides(),
            false => json!({"kind": "record", "type": "board::Note", "fields": [
                {"field": "word", "value": string("Tides")},
                {"field": "mood", "value": {"kind": "member", "type": "board::Mood", "name": "Calm"}},
            ]}),
        };
        let refused = message(&noted(declared, "", &[first, item]));
        assert!(refused.contains(expected), "{refused}\nlacks: {expected}");
    }
}

/// A page that reads an instance of a system from the service that Spec builds
/// of it (records/console-design.md D227). `task writers:service` builds both.
const GAUGES: [&str; 4] = [
    ".model",
    "writers/fixtures/kit-03",
    "writers/fixtures/jsx/gauges",
    "writers/fixtures/gauges",
];
const PROGRAM: &str = "writers/fixtures/jsx/gauges/program.spec";
const TRANSPORT: &str = "writers/fixtures/jsx/gauges/transport.spec";
const GAUGES_SCREEN: &str = "writers/fixtures/gauges/Gauges.spec";
const GAUGES_PAGE: &str = "writers/ui-web/tests/golden/gauges-page/gauges.html";

/// The page with `from` as `to` in the unit `file`.
fn gauges(file: &str, from: &str, to: &str) -> WriterAnswer {
    let edit = |name: &str, text: String| match name == file {
        true => {
            assert!(text.contains(from), "{file}: {from}");
            text.replace(from, to)
        }
        false => text,
    };
    answer(unit(GAUGES, &edit), json!({}))
}

/// The page describes of the system what it reads and nothing else: neither
/// the operation, nor the state field and the sum that no binding names.
#[test]
fn a_page_reads_the_lets_of_a_served_program() {
    let answer = gauges(PROGRAM, "", "");
    let page = page_named(&answer, "gauges.html");
    let golden = root().join(GAUGES_PAGE);
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("a directory");
        std::fs::write(&golden, page).expect("the golden page");
    }
    let (_, rest) = page.split_once("\"meters::Station\":").expect("the system");
    let mut read = serde_json::Deserializer::from_str(rest).into_iter::<Json>();
    let system = read.next().expect("its type").expect("JSON");
    let fields = system["fields"].as_array().expect("its fields");
    let names: Vec<_> = fields.iter().map(|f| (&f["name"], &f["of"])).collect();
    assert_eq!(system["system"], json!(true));
    let lets = ["gauges", "shares", "mean", "begun"].map(|name| (json!(name), json!("lets")));
    assert_eq!(names, lets.each_ref().map(|(name, of)| (name, of)));
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(page == expected, "the page differs from {GAUGES_PAGE}");
}

/// The package of the program may have a hyphen in its name: the page is the
/// same but for that name, with a field of a record, the items of a list and
/// the number of the entries of a map. A type that the model does not declare
/// is refused as before.
#[test]
fn a_page_reads_a_program_of_a_package_with_a_hyphen() {
    let hyphen = |screen: &dyn Fn(String) -> String, transport: (&str, &str)| {
        let edit = |name: &str, text: String| match name {
            PROGRAM => replaced(&text, "package meters;", "package meters-live;"),
            TRANSPORT => {
                let text = replaced(&text, "\"meters::Station\"", "\"meters-live::Station\"");
                text.replace(transport.0, transport.1)
            }
            GAUGES_SCREEN => screen(text),
            _ => text,
        };
        answer(unit(GAUGES, &edit), json!({}))
    };
    let same = hyphen(&|text| text, ("", ""));
    let golden = std::fs::read_to_string(root().join(GAUGES_PAGE)).expect("the golden page");
    let types = page_named(&same, "gauges.html").replace("meters-live::", "meters::");
    assert!(types == golden, "the page differs in more than the package");

    let mean = "gauges_n9_r0_v {\n    expression: \"station.data.mean\";\n    \
                dependencies: [\"station.data.mean\"];";
    let entries = mean.replace(
        "\"station.data.mean\";",
        "\"count(station.data.readings)\";",
    );
    let entries = entries.replace("[\"station.data.mean\"]", "[\"station.data.readings\"]");
    let map = hyphen(&|text| replaced(&text, mean, &entries), ("", ""));
    let page = page_named(&map, "gauges.html");
    let (_, rest) = page
        .split_once("\"meters-live::Station\":")
        .expect("the system");
    let mut read = serde_json::Deserializer::from_str(rest).into_iter::<Json>();
    let system = read.next().expect("its type").expect("JSON");
    let fields = system["fields"].as_array().expect("its fields");
    let readings = fields.iter().find(|f| f["name"] == "readings");
    let of = &readings.expect("the map")["type"]["args"][1]["args"][0]["name"];
    assert_eq!(of, "meters-live::Reading");

    let undeclared = ("meters-live::Station", "meters-live::Statio");
    let refused = message(&hyphen(&|text| text, undeclared));
    let expected = "the answer type meters-live::Statio: the runtime decodes a record type";
    assert!(refused.contains(expected), "{refused}\nlacks: {expected}");
}

/// What a page does not read of the system leaves the page as it is: a let of a
/// type that no page decodes, and a param and a state field of one name. Each
/// refuses a page that reads it.
#[test]
fn what_no_page_reads_of_a_system_is_refused_when_the_page_reads_it() {
    let cases = [
        (
            "    let mean: Int =",
            "    let wait: Duration = 1.5;\n    let mean: Int =",
            "the field `wait`",
        ),
        (
            "    state { readings",
            "    params { wait: Int = 0; }\n    state { wait: Int = 0; readings",
            "the field `wait`: a param and a state field have this name",
        ),
    ];
    for (from, to, expected) in cases {
        page_named(&gauges(PROGRAM, from, to), "gauges.html");
        let edit = |name: &str, text: String| match name {
            PROGRAM => replaced(&text, from, to),
            GAUGES_SCREEN => text.replace("\"station.data.mean\"", "\"station.data.wait\""),
            _ => text,
        };
        let refused = message(&answer(unit(GAUGES, &edit), json!({})));
        assert!(refused.contains(expected), "{refused}\nlacks: {expected}");
    }
}

/// A name that the types of the program do not have refuses the page, and so
/// does an answer that is more than one instance or in no form of its values.
#[test]
fn a_page_that_a_served_program_cannot_answer_is_refused_by_name() {
    let cases = [
        (
            GAUGES_SCREEN,
            "\"share.percent\"",
            "\"share.part\"",
            "`share` is a meters::Share, which declares no field `part`",
        ),
        (
            GAUGES_SCREEN,
            "\"station.data.shares\"",
            "\"station.data.parts\"",
            "`station.data` is a meters::Station, which declares no field `parts`",
        ),
        (
            TRANSPORT,
            "\"meters::Station\"",
            "\"List<meters::Station>\"",
            "the answer type List<meters::Station>: of the system meters::Station a query reads \
             one instance",
        ),
        (
            TRANSPORT,
            "    values: ui::ValueModel.SpecModel2;\n",
            "",
            "the use says `values: ui::ValueModel.SpecModel2`",
        ),
    ];
    for (file, from, to, expected) in cases {
        let refused = message(&gauges(file, from, to));
        assert!(refused.contains(expected), "{refused}\nlacks: {expected}");
    }
}

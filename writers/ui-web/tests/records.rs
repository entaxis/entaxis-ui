//! A model's records on an authored page (records/page-values-design.md
//! §2.2, part 1 of its §3; records/console-design.md D170): the synthetic
//! screen writers/fixtures/jsx/records/Board.jsx as the reader writes it
//! (writers/fixtures/records, captured from the reader), the model it reads
//! (model.spec, package `gov`), the kit's units of writers/fixtures/kit and
//! the screen's page, whose arguments of the forms Record and Instances
//! give the entry's parameters one instance by its name and every instance
//! of a type in the model's order. The page is rendered to
//! tests/golden/records-page/board.html (`UI_WEB_BLESS=1` writes it anew)
//! and to build/writers/ui-web/records-page/ for review, and as a single
//! file to tests/golden/single-file/board.html, which the browser test
//! opens. It shows what the model stores: a field of a record, a field
//! through a reference, every record of a type as a row of chosen columns
//! and the number of items of a list; an absent option shows nothing. The
//! values are the model's own, read as a run reads a field through a
//! reference (`spec_model::builtin::through`); nothing is evaluated. An
//! argument that names no instance or one of another type, a derived field,
//! an answer of a query and a field without a value are refused by name,
//! never shown as an empty or a stored stand-in (org adr-0010).

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{WriterRequest, WrittenFile};

const UNITS: &str = "writers/fixtures/records";
const REFUSED_UNITS: &str = "writers/fixtures/records/refused";
const MODEL: &str = "writers/fixtures/jsx/records/model.spec";
const PAGE: &str = "writers/fixtures/jsx/records/page.spec";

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

/// The checked model of `.model/`, the read units of `units`, the model the
/// screen reads, the page `page` and the kit's units, each text through
/// `edit` (name, text).
fn model_of(units: &str, page: &str, edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files(".model");
    names.extend(spec_files(units));
    names.push(MODEL.into());
    names.push(page.into());
    names.extend(spec_files("writers/fixtures/kit"));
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
    assert_eq!(errors, Vec::<String>::new());
    checked.model.expect("a model")
}

/// The model of the board's screen and its page.
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    model_of(UNITS, PAGE, edit)
}

fn page(files: &[WrittenFile]) -> &str {
    files
        .iter()
        .find(|f| f.path() == "board.html")
        .expect("board.html")
        .text()
        .expect("a text file")
}

fn render() -> Vec<WrittenFile> {
    ui_web::render(&model(&|_, t| t)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The refusal of `model`: its code and its message, which has a span.
fn refusal(model: &Model) -> (&'static str, String) {
    match ui_web::render(model) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => {
            assert!(r.span.is_some(), "{}", r.message);
            (r.code, r.message)
        }
    }
}

#[test]
fn the_board_page_is_its_golden_page() {
    let files = render();
    let out = root().join("build/writers/ui-web/records-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/records-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("board.html"), page(&files)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("board.html"))
        .unwrap_or_else(|e| panic!("golden board.html: {e}"));
    assert!(
        page(&files) == expected,
        "board.html differs from tests/golden/records-page; see build/writers/ui-web/records-page"
    );
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    let written = files
        .iter()
        .find(|f| f.path() == "app.css")
        .expect("app.css")
        .text()
        .expect("a text file");
    assert_eq!(
        written, &css,
        "one app.css for every page of the kit's theme"
    );
}

/// The page shows the model's stored values: a field of the record its
/// argument names, a field through a reference, the number of items of a
/// list of instances and of a list of references, each milestone with the
/// gaps it needs, and every gap as a row of the columns the screen names,
/// its status the default where the instance gives none and its absent note
/// nothing. A stored number, duration, decimal and Boolean show as the
/// writer shows such a value of a literal, the instance's where it assigns
/// one and the type's default where it does not. The rows stand in the
/// model's order. Nothing is live.
#[test]
fn the_page_shows_the_stored_values_of_the_models_records() {
    let files = render();
    let html = page(&files);
    for fragment in [
        "<h1 id=\"board.title\" class=\"kit-heading\">Gaps and roadmap</h1>",
        "<p id=\"board.lead\" class=\"kit-paragraph\">Led by Language, first First page</p>",
        "<p id=\"board.totals\" class=\"kit-paragraph\">Gaps: 3, milestones: 3</p>",
        "<p id=\"board.first-page.milestone.name\" class=\"kit-label\">First page</p>",
        "<p id=\"board.first-page.milestone.needs\" class=\"kit-paragraph\">Gaps needed: 2</p>",
        "<p id=\"board.first-page.milestone.plan\" class=\"kit-paragraph\">12 tasks in 3600000ms, share 0.5, fixed: true</p>",
        "<p id=\"board.later.milestone.plan\" class=\"kit-paragraph\">0 tasks in 0ms, share 0.0, fixed: false</p>",
        "<li id=\"board.first-page.milestone.needed.collections.gap\">Collections in a type</li>",
        "<li id=\"board.first-page.milestone.needed.tables.gap\">A table of records</li>",
        "<li id=\"board.ranking.milestone.needed.loops.gap\">Loops over a list</li>",
        "<p id=\"board.later.milestone.needs\" class=\"kit-paragraph\">Gaps needed: 0</p>",
        "<td id=\"board.gaps.collections.gap.title\">Collections in a type</td>",
        "<td id=\"board.gaps.collections.gap.status\">Resolved</td>",
        "<td id=\"board.gaps.collections.gap.owner\">Language</td>",
        "<td id=\"board.gaps.collections.gap.needs\">0</td>",
        "<td id=\"board.gaps.collections.gap.note\"></td>",
        "<td id=\"board.gaps.loops.gap.status\">Open</td>",
        "<td id=\"board.gaps.loops.gap.needs\">1</td>",
        "<td id=\"board.gaps.loops.gap.note\">Waits for collections</td>",
        "<td id=\"board.gaps.tables.gap.owner\">Writers</td>",
        "<td id=\"board.gaps.tables.gap.needs\">2</td>",
    ] {
        assert!(html.contains(fragment), "{fragment}\n{html}");
    }
    let rows: Vec<usize> = ["collections", "loops", "tables"]
        .iter()
        .map(|id| {
            html.find(&format!("<tr id=\"board.gaps.{id}.gap\">"))
                .unwrap_or_else(|| panic!("no row of {id}\n{html}"))
        })
        .collect();
    assert!(rows.is_sorted(), "the rows in the model's order: {rows:?}");
    let tiles: Vec<usize> = ["first-page", "ranking", "later"]
        .iter()
        .map(|id| {
            html.find(&format!("id=\"board.{id}.milestone\""))
                .unwrap_or_else(|| panic!("no tile of {id}\n{html}"))
        })
        .collect();
    assert!(
        tiles.is_sorted(),
        "the tiles in the model's order: {tiles:?}"
    );
    assert!(html.contains("\"bindings\":[]"), "{html}");
}

/// The text of `page` between `open` and the next `close`.
fn between<'t>(page: &'t str, open: &str, close: &str) -> &'t str {
    let start = page.find(open).unwrap_or_else(|| panic!("no {open}")) + open.len();
    let end = start + page[start..].find(close).expect("its end");
    &page[start..end]
}

/// The page holds no live binding, so it is written as a single file
/// (records/console-design.md D104): the page alone, its body the site
/// page's, held byte for byte to tests/golden/single-file/board.html, which
/// the browser test opens from a file:// URL; `UI_WEB_BLESS=1` writes it
/// anew.
#[test]
fn the_board_page_as_a_single_file_holds_the_same_values() {
    let mut request = WriterRequest::new("ui-web", model(&|_, t| t));
    request
        .options
        .insert("output".into(), "single-file".into());
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["board.html"]);
    let single = answer.files[0].text().expect("a text file");
    let site = render();
    let open = "<main id=\"ui-root\">";
    assert_eq!(
        between(single, open, "</main>"),
        between(page(&site), open, "</main>")
    );
    assert!(single.contains("\"bindings\":[]"));
    let out = root().join("build/writers/ui-web/single-file");
    std::fs::create_dir_all(&out).expect("the review directory");
    std::fs::write(out.join("board.html"), single).expect("a file written for review");
    let golden = root().join("writers/ui-web/tests/golden/single-file/board.html");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(&golden, single).expect("the golden file");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden single file");
    assert!(
        *single == expected,
        "the single file differs from tests/golden/single-file; see build/writers/ui-web/single-file"
    );
}

/// `page.spec` with `from` replaced by `to`, once.
fn page_with(from: &'static str, to: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name == PAGE {
            assert!(t.contains(from), "{from}");
            t.replacen(from, to, 1)
        } else {
            t
        }
    }
}

/// An argument of form Record names one instance of its parameter's type:
/// a name of no instance, and one of an instance of another type, are
/// refused by the argument, the name and the type
/// (records/page-values-design.md §4.2).
#[test]
fn a_record_argument_names_an_instance_of_its_parameters_type() {
    let no_instance = model_of(
        UNITS,
        "writers/fixtures/jsx/records/refused/no-instance.spec",
        &|_, t| t,
    );
    assert_eq!(
        refusal(&no_instance),
        (
            "ui-web-invalid",
            "ui::Argument `records::boardPage_board`: argument `board` of the page \
             `records::boardPage`: `gov::plan` names no instance of the model; an argument of \
             form Record names one instance of its parameter's type, gov::Board"
                .to_string()
        )
    );
    let other_type = model_of(
        UNITS,
        "writers/fixtures/jsx/records/refused/other-type.spec",
        &|_, t| t,
    );
    assert_eq!(
        refusal(&other_type),
        (
            "ui-web-invalid",
            "ui::Argument `records::boardPage_board`: argument `board` of the page \
             `records::boardPage`: `gov::firstPage` is a gov::Milestone, and the parameter \
             `board` takes a gov::Board"
                .to_string()
        )
    );
}

/// A bare name is an instance of the page's package, else of the root
/// package, as spec resolves a name in the page's unit: `roadmap` names no
/// instance of the package `records`, whose page it is, and none of the
/// root package.
#[test]
fn a_bare_record_name_is_resolved_in_the_pages_package_then_the_root() {
    let m = model(&page_with(
        "record = \"gov::roadmap\"",
        "record = \"roadmap\"",
    ));
    let (code, message) = refusal(&m);
    assert_eq!(code, "ui-web-invalid");
    assert!(
        message.ends_with(
            "`roadmap` names no instance of the model; an argument of form Record names one \
             instance of its parameter's type, gov::Board"
        ),
        "{message}"
    );
}

/// The forms hold to their parameter's type: Instances gives a parameter of
/// type `List<T>`, Record one of a record type, and a literal neither.
#[test]
fn the_forms_of_records_hold_to_the_type_of_their_parameter() {
    let cases: [(&str, &str, &str, &str); 3] = [
        (
            "    form = Record\n    record = \"gov::roadmap\"\n",
            "    form = Instances\n",
            "ui-web-invalid",
            "argument `board` of the page `records::boardPage`: an argument of form Instances \
             gives a parameter of type List<T> every instance of the record type T, and the \
             parameter `board` is of type gov::Board",
        ),
        (
            "    parameter = \"gaps\"\n    form = Instances\n",
            "    parameter = \"gaps\"\n    form = Record\n    record = \"gov::loops\"\n",
            "ui-web-invalid",
            "argument `gaps` of the page `records::boardPage`: an argument of form Record gives \
             a parameter of a record type one instance of it, and the parameter `gaps` is of \
             type List<gov::Gap>",
        ),
        (
            "    form = Record\n    record = \"gov::roadmap\"\n",
            "    form = Literal\n    literal = \"roadmap\"\n",
            "ui-web-unsupported",
            "argument `board` of the page `records::boardPage`: the parameter `board` of type \
             gov::Board: an entry's parameter takes a plain value (Text, Natural, Bool) from a \
             literal or a binding, one record of the model from an argument of form Record, \
             every record of a type from one of form Instances, the service view for a \
             ui::Service, or the model the page is built from for a ui::Model",
        ),
    ];
    for (from, to, code, says) in cases {
        let (got, message) = refusal(&model(&page_with(from, to)));
        assert_eq!(got, code, "{message}");
        assert!(message.ends_with(says), "{says}\n{message}");
    }
}

/// A page that reads a derived field is refused with one diagnostic that
/// names the page, the path, the field and what is missing: no evaluated
/// state of the model reaches the writer (records/page-values-design.md §3,
/// second row). The screen refused/Ready.jsx reads `g.ready`.
#[test]
fn a_page_that_reads_a_derived_field_is_refused_by_the_missing_evaluated_state() {
    let m = model_of(
        REFUSED_UNITS,
        "writers/fixtures/jsx/records/refused/ready.spec",
        &|_, t| t,
    );
    let (code, message) = refusal(&m);
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.starts_with("ui::Binding `records::ready_")
            && message.ends_with(
                "`g.ready` on the page `records::readyPage`: the field `ready` of gov::Gap is \
                 derived, and a page shows only the values a model stores: no evaluated state \
                 of the model reaches the writer yet, so `gov::collections` has no value for \
                 `ready` here"
            ),
        "{message}"
    );
}

/// The unit of the board's screen with its binding of `from` reading `to`.
fn unit_reading(from: &'static str, to: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            assert!(t.contains(&format!("\"{from}\"")), "{from}");
            t.replace(&format!("\"{from}\""), &format!("\"{to}\""))
        } else {
            t
        }
    }
}

/// A page that reads the answer of a query is refused likewise, by the
/// missing answer (records/page-values-design.md §3, last row). The reader
/// refuses such a path in JSX (writers/ui-reader/tests/records.rs), so the
/// unit is edited here: its binding of `board.title` reads `board.leader`.
#[test]
fn a_page_that_reads_an_answer_is_refused_by_the_missing_answer() {
    let (code, message) = refusal(&model(&unit_reading("board.title", "board.leader")));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.ends_with(
            "`board.leader` on the page `records::boardPage`: the field `leader` of gov::Board \
             is a query, and a page shows only the values a model stores: no evaluated answer \
             of a query reaches the writer yet"
        ),
        "{message}"
    );
}

/// A field no instance and no default gives a value is unknown in the
/// model: the page is refused by the record and the field, never shown with
/// an empty text in its place. An absent option, which is a known value,
/// shows nothing (the golden page).
#[test]
fn a_stored_field_without_a_value_is_refused_never_shown_as_empty() {
    let edit = |name: &str, t: String| {
        if name == MODEL {
            assert!(t.contains("note : Option<Text> = absent"));
            t.replacen("note : Option<Text> = absent", "note : Option<Text>", 1)
        } else {
            t
        }
    };
    let (code, message) = refusal(&model(&edit));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(
            "`g.note` on the page `records::boardPage`: `gov::collections` gives its field \
             `note` no value and gov::Gap declares no default for it: the value is unknown in \
             the model, and a page shows no unknown value as an empty one"
        ),
        "{message}"
    );
}

/// A path that names no field of an instance's type is refused by name; the
/// reader refuses it first in JSX, so the unit is edited here.
#[test]
fn a_path_that_names_no_field_of_an_instance_is_refused_by_name() {
    let (code, message) = refusal(&model(&unit_reading("board.title", "board.titel")));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(
            "`board.titel` on the page `records::boardPage`: `gov::roadmap` is a gov::Board, \
             which declares no field `titel`"
        ),
        "{message}"
    );
}

/// The key of a repetition over a model's records is the identity their
/// type declares (`check identity(id)`), held when the page is built: two
/// gaps of one id are refused by the key.
#[test]
fn two_records_of_one_identity_are_refused_by_the_key() {
    let edit = |name: &str, t: String| {
        if name == MODEL {
            assert!(t.contains("id = \"tables\""));
            t.replacen("id = \"tables\"", "id = \"loops\"", 1)
        } else {
            t
        }
    };
    let (code, message) = refusal(&model(&edit));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with("the key `loops` occurs twice"),
        "{message}"
    );
}

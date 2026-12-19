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
//!
//! A path is judged against the types before any value, so a derived
//! field, a field a run changes, a query and a name no type declares are
//! refused behind a reference whether the records set that reference or
//! leave it absent. A field read through an absent reference, and the
//! number of items of an absent list, are unknown in spec
//! (docs/contracts.md §3, row `var`; docs/records.md §2.4) and refuse the
//! page by name. The absent value itself is decided: it equals itself and
//! no other value (docs/records.md:410 at the writers' pin).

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
#[track_caller]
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

/// `text` with `from` replaced by `to`, once; `from` stands in it.
fn replaced(text: String, from: &str, to: &str) -> String {
    assert!(text.contains(from), "{from}");
    text.replacen(from, to, 1)
}

/// Both edits, `first` before `then`.
fn both(
    first: impl Fn(&str, String) -> String,
    then: impl Fn(&str, String) -> String,
) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| then(name, first(name, t))
}

/// The unit of the board's screen with its text `from` replaced by `to`,
/// once.
fn unit_with(from: &'static str, to: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            replaced(t, from, to)
        } else {
            t
        }
    }
}

/// The binding of the board's unit that counts the gaps a milestone needs.
const COUNT_OF_NEEDS: &str =
    "    expression = \"count(m.needs)\"\n    dependencies = [\"m.needs\"]\n";

/// The binding of the board's unit that repeats over the gaps a milestone
/// needs.
const EACH_OF_NEEDS: &str =
    "    expression = \"m.needs\"\n    resultType = \"List\"\n    dependencies = [\"m.needs\"]\n";

/// The board's model with `first` an optional reference that the board
/// leaves absent.
fn without_a_first_milestone(name: &str, t: String) -> String {
    if name == MODEL {
        let t = replaced(
            t,
            "    first : Milestone\n",
            "    first : Option<Milestone> = absent\n",
        );
        replaced(t, "    first = firstPage\n", "")
    } else {
        t
    }
}

/// The board's model with a machine on a milestone, whose state a run
/// changes, an event that moves it and a query it answers.
fn with_a_machine_and_a_query(name: &str, t: String) -> String {
    if name == MODEL {
        replaced(
            t,
            "    derived open : Natural = count(needs.status, Open)\n",
            "    derived open : Natural = count(needs.status, Open)\n    close : () -> ()\n    \
             query size : () -> (n : Natural)\n    state : Planned | Closed = Planned\n\n    \
             Planned -> Closed on close\n\n    on size answer n = tasks\n",
        )
    } else {
        t
    }
}

/// The board's model with an optional list of gaps that the board leaves
/// absent.
fn with_an_absent_list(name: &str, t: String) -> String {
    if name == MODEL {
        replaced(
            t,
            "    lead : Team\n",
            "    lead : Team\n    extra : Option<List<Gap>> = absent\n",
        )
    } else {
        t
    }
}

/// What a read through the absent reference `reference` to the field
/// `field` is refused with, after the path and the page.
fn through_an_absent_reference(reference: &str, field: &str) -> String {
    format!(
        "`{reference}` is absent in the model's records, so its field `{field}` is unknown in \
         the model, and a page shows no unknown value as an empty one"
    )
}

/// A field read through an absent reference is unknown (spec
/// docs/contracts.md §3, row `var`: a further segment of a path after a
/// value that is no reference is unknown): `board.first.title`, with
/// `first` an optional reference the board leaves absent, refuses the page
/// by the path, the reference and the field, as a field without a value
/// does. It is not the empty text.
#[test]
fn a_field_behind_an_absent_reference_is_refused_never_shown_as_empty() {
    let (code, message) = refusal(&model(&without_a_first_milestone));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.starts_with("ui::Binding `records::board_n2_r3_v`: ")
            && message.ends_with(&format!(
                "`board.first.title` on the page `records::boardPage`: {}",
                through_an_absent_reference("board.first", "title")
            )),
        "{message}"
    );
}

/// `count(board.first.needs)` with `first` absent counts a list read
/// through an absent reference: the path is unknown, so the page is
/// refused by it and no tile reads "Gaps needed: " with nothing after it.
/// The unit is edited: the lead reads the board's title in place of the
/// first milestone's, and a tile counts `board.first.needs`.
#[test]
fn a_count_behind_an_absent_reference_is_refused_never_shown_as_empty() {
    let unit = both(
        unit_reading("board.first.title", "board.title"),
        unit_with(
            COUNT_OF_NEEDS,
            "    expression = \"count(board.first.needs)\"\n    dependencies = \
             [\"board.first.needs\"]\n",
        ),
    );
    let (code, message) = refusal(&model(&both(without_a_first_milestone, unit)));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.starts_with("ui::Binding `records::board_n7_r1_v`: ")
            && message.ends_with(&format!(
                "`board.first.needs` on the page `records::boardPage`: {}",
                through_an_absent_reference("board.first", "needs")
            )),
        "{message}"
    );
}

/// A repetition over a list read through an absent reference is refused
/// likewise, by the binding of its collection; it does not repeat over no
/// items.
#[test]
fn a_repetition_behind_an_absent_reference_is_refused_never_empty() {
    let unit = both(
        unit_reading("board.first.title", "board.title"),
        unit_with(
            EACH_OF_NEEDS,
            "    expression = \"board.first.needs\"\n    resultType = \"List\"\n    dependencies \
             = [\"board.first.needs\"]\n",
        ),
    );
    let (code, message) = refusal(&model(&both(without_a_first_milestone, unit)));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.starts_with("ui::Binding `records::board_n10_of`: ")
            && message.ends_with(&format!(
                "`board.first.needs` on the page `records::boardPage`: {}",
                through_an_absent_reference("board.first", "needs")
            )),
        "{message}"
    );
}

/// A path is judged against the types before any value: a derived field, a
/// field a run changes, a query and a name the type does not declare are
/// refused behind the reference `board.first` with one text, whether the
/// board names its first milestone or leaves the reference absent. Whether
/// a page builds does not depend on which records happen to leave a
/// reference out. Behind a reference the refusal names the path that reads
/// the record, since no value says which record it is.
#[test]
fn a_name_behind_a_reference_is_judged_whether_the_reference_is_set_or_absent() {
    let stored_alone = "and a page shows only the values a model stores: no evaluated state of \
                        the model reaches the writer yet, so `board.first` has no value for";
    let cases: [(&'static str, &str, String); 4] = [
        (
            "board.first.open",
            "ui-web-unsupported",
            format!("the field `open` of gov::Milestone is derived, {stored_alone} `open` here"),
        ),
        (
            "board.first.state",
            "ui-web-unsupported",
            format!(
                "the field `state` of gov::Milestone changes in a run, as its machine's state or \
                 by an update, {stored_alone} `state` here"
            ),
        ),
        (
            "board.first.size",
            "ui-web-unsupported",
            "the field `size` of gov::Milestone is a query, and a page shows only the values a \
             model stores: no evaluated answer of a query reaches the writer yet"
                .to_string(),
        ),
        (
            "board.first.titel",
            "ui-web-invalid",
            "`board.first` is a gov::Milestone, which declares no field `titel`".to_string(),
        ),
    ];
    for (path, code, says) in cases {
        for reference in ["set", "absent"] {
            let typed = both(
                with_a_machine_and_a_query,
                unit_reading("board.first.title", path),
            );
            let (got, message) = if reference == "absent" {
                refusal(&model(&both(without_a_first_milestone, typed)))
            } else {
                refusal(&model(&typed))
            };
            assert_eq!(got, code, "{path}, the reference {reference}: {message}");
            assert!(
                message.ends_with(&format!(
                    "`{path}` on the page `records::boardPage`: {says}"
                )),
                "{path}, the reference {reference}: {message}"
            );
        }
    }
}

/// The unit of the board's screen with the cell of a gap's note showing
/// `expression`, which reads `g.note`, instead.
fn note_showing(expression: &str) -> impl Fn(&str, String) -> String {
    let to = format!(
        "    expression = \"{}\"\n    dependencies = [\"g.note\"]\n",
        expression.replace('\\', "\\\\").replace('"', "\\\"")
    );
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            replaced(
                t,
                "    expression = \"g.note\"\n    dependencies = [\"g.note\"]\n",
                &to,
            )
        } else {
            t
        }
    }
}

/// The absent value is decided, not unknown: "The absent value equals
/// itself and no other value, so `x == absent` is true exactly when `x` is
/// absent, and false for every present value" (spec docs/records.md:410 at
/// the writers' pin, §2.4, row `a == b`, `a != b`). The note of the gaps
/// `collections` and `tables` is absent and the one of `loops` a text: a
/// comparison of a note with a text is false and true, its negation true
/// and false, and a note equals itself, absent or not. None is unknown, so
/// no cell is empty.
#[test]
fn an_absent_value_equals_itself_and_no_other_value() {
    let cases: [(&str, [&str; 3]); 3] = [
        (
            "g.note == \"Waits for collections\"",
            ["false", "true", "false"],
        ),
        (
            "g.note != \"Waits for collections\"",
            ["true", "false", "true"],
        ),
        ("g.note == g.note", ["true", "true", "true"]),
    ];
    for (expression, shown) in cases {
        let files = ui_web::render(&model(&note_showing(expression)))
            .unwrap_or_else(|r| panic!("{expression}: {}: {}", r.code, r.message));
        let html = page(&files);
        for (id, shown) in ["collections", "loops", "tables"].into_iter().zip(shown) {
            let cell = format!("<td id=\"board.gaps.{id}.gap.note\">{shown}</td>");
            assert!(html.contains(&cell), "{expression}: {cell}\n{html}");
        }
    }
}

/// The number of items of an absent list is unknown (spec docs/records.md
/// §2.4: a built-in with an absent argument where it takes a collection),
/// so `count(board.extra)`, with `extra` an optional list the board leaves
/// absent, refuses the page by the path. It is not the empty text.
#[test]
fn the_count_of_an_absent_list_is_refused_never_shown_as_empty() {
    let unit = unit_with(
        COUNT_OF_NEEDS,
        "    expression = \"count(board.extra)\"\n    dependencies = [\"board.extra\"]\n",
    );
    let (code, message) = refusal(&model(&both(with_an_absent_list, unit)));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.starts_with("ui::Binding `records::board_n7_r1_v`: ")
            && message.ends_with(
                "`board.extra` on the page `records::boardPage`: it is absent in the model's \
                 records, so its number of items is unknown in the model, and a page shows no \
                 unknown value as an empty one"
            ),
        "{message}"
    );
}

/// An absent option that the page shows itself is a stored value: a text
/// run shows nothing for it (the golden page's notes), and a repetition
/// over an absent list repeats over no item.
#[test]
fn a_repetition_over_an_absent_list_shows_no_item() {
    let unit = unit_with(
        EACH_OF_NEEDS,
        "    expression = \"board.extra\"\n    resultType = \"List\"\n    dependencies = \
         [\"board.extra\"]\n",
    );
    let files = ui_web::render(&model(&both(with_an_absent_list, unit)))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    assert!(
        html.contains("<ul id=\"board.first-page.milestone.needed\"></ul>"),
        "{html}"
    );
    assert!(!html.contains(".milestone.needed."), "{html}");
}

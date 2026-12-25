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
//! reference (`spec_model::builtin::through`); nothing is evaluated, and
//! what spec evaluated for a request of `/4` is shown in tests/computed.rs. An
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
//!
//! An expression over a value of a model's record whose result is unknown
//! refuses the page by name where it stands: an ordering, `not`, `and` and
//! `or` with an absent operand (docs/records.md:411 and :414 at the pin), a
//! count of a value that has no number of items, and a choice whose
//! condition is unknown. A page shows no unknown value of a model's record
//! as an empty one, a false one or a branch. Where `and` and `or` are known
//! beside an absent operand (`false and x`, `true or x`), the result is
//! written. The values of a running service are not held to this here: the
//! runtime evaluates them. An unknown result over a value of a model's
//! record is refused as an operand too, where the same binding reads a
//! value of a running service; a known one and an absent stored value stand
//! beside it.
//!
//! `present(x)`, `absent(x)` and `x` beside the name `absent`, spec's
//! literal of the absent value (docs/contracts.md:227 at the pin), ask
//! whether a stored value is there (D191), so a choice guards a read through
//! an optional reference: the screen Reviews.jsx, whose page
//! tests/golden/records-page/reviews.html shows a gap with a reviewer and
//! two without. An unknown value and a value of a running service are not
//! asked, and a binding that holds the literal anywhere else refuses the
//! page by name; it is never read as a member. A call keyed by an absent
//! value takes the segment of an empty text.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::{Assignment, Instance, Model, Value};
use spec_protocol::{Severity, WriterRequest, WrittenFile};

const UNITS: &str = "writers/fixtures/records";
const REFUSED_UNITS: &str = "writers/fixtures/records/refused";
const MODEL: &str = "writers/fixtures/jsx/records/model.spec";
const PAGE: &str = "writers/fixtures/jsx/records/page.spec";
const REVIEWS_PAGE: &str = "writers/fixtures/jsx/records/reviews.spec";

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

/// The checked model of `writers/fixtures/model-01/`, the read units of `units`, the model the
/// screen reads, the page `page` and the kit's units, each text through
/// `edit` (name, text).
fn model_of(units: &str, page: &str, edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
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
    page_named(files, "board.html")
}

fn page_named<'f>(files: &'f [WrittenFile], name: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == name)
        .unwrap_or_else(|| panic!("{name}"))
        .text()
        .expect("a text file")
}

fn render() -> Vec<WrittenFile> {
    ui_web::render(&model(&|_, t| t)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The rule a refusal of an unknown value ends with.
const NO_UNKNOWN: &str = "a page shows no unknown value of a model's record as an empty one, a \
                          false one or a branch";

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

/// The page `name` of `files` is its golden page of tests/golden/records-page
/// byte for byte; the files are written for review first.
fn assert_golden(files: &[WrittenFile], name: &str) {
    let out = root().join("build/writers/ui-web/records-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/records-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join(name), page_named(files, name)).expect("a golden file");
    }
    let expected =
        std::fs::read_to_string(golden.join(name)).unwrap_or_else(|e| panic!("golden {name}: {e}"));
    assert!(
        page_named(files, name) == expected,
        "{name} differs from tests/golden/records-page; see build/writers/ui-web/records-page"
    );
}

#[test]
fn the_board_page_is_its_golden_page() {
    let files = render();
    assert_golden(&files, "board.html");
    common::holds_style(&files, "console-kinds");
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

/// D175. The declaration serves both a linked page and a file opened offline.
#[test]
fn each_output_declares_only_the_language_the_page_names() {
    let board = model(&page_with("language = \"en\"", "language = \"sr-Latn-RS\""));
    let site = ui_web::render(&board).expect("the site");
    let start = "<!doctype html>\n<html lang=\"sr-Latn-RS\">\n";
    assert!(page(&site).starts_with(start));
    let mut request = WriterRequest::new("ui-web", board);
    request
        .options
        .insert("output".into(), "single-file".into());
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    assert!(answer.files[0].text().unwrap().starts_with(start));
}

/// D232. A page without a language is written, and the answer warns of it at the declaration of the
/// page, with its file and the word that sets it.
#[test]
fn a_page_without_a_language_is_written_with_a_warning_that_names_it() {
    let unnamed = model(&page_with("    language = \"en\"\n", ""));
    let answer = ui_web::write(&WriterRequest::new("ui-web", unnamed.clone()));
    let [warning] = &answer.diagnostics[..] else {
        panic!("{:?}", answer.diagnostics);
    };
    assert_eq!(warning.code, ui_web::NO_LANGUAGE);
    assert_eq!(warning.severity, Severity::Warning);
    for part in ["`board.html`", "`Page.language`", "the option `language`"] {
        assert!(
            warning.message.contains(part),
            "{part}: {}",
            warning.message
        );
    }
    let declared = unnamed
        .spans
        .get("instance:records::boardPage")
        .expect("its span");
    assert_eq!(warning.span.as_ref(), Some(declared));
    assert!(page(&answer.files).starts_with("<!doctype html>\n<html>\n"));
}

/// D232. The option names the language of a page that names none and of no other; a value that is no
/// language is refused.
#[test]
fn the_option_names_the_language_of_a_page_that_names_none() {
    let written = |edit: &dyn Fn(&str, String) -> String, tag: &str| {
        let mut request = WriterRequest::new("ui-web", model(edit));
        request.options.insert("language".into(), tag.into());
        ui_web::write(&request)
    };
    let unnamed = written(&page_with("    language = \"en\"\n", ""), "de");
    assert_eq!(unnamed.diagnostics, vec![]);
    assert!(page(&unnamed.files).starts_with("<!doctype html>\n<html lang=\"de\">\n"));
    let named = written(&|_, t| t, "de");
    assert!(page(&named.files).starts_with("<!doctype html>\n<html lang=\"en\">\n"));
    let refused = written(&|_, t| t, "German");
    assert!(refused.files.is_empty());
    assert_eq!(refused.diagnostics[0].code, ui_web::INVALID);
    assert!(
        refused.diagnostics[0]
            .message
            .contains("the option `language` is `German`")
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
             every record of a type from one of form Instances, a system as the model declares \
             it from one of form Declared, the service view for a ui::Service, or the model the \
             page is built from for a ui::Model",
        ),
    ];
    for (from, to, code, says) in cases {
        let (got, message) = refusal(&model(&page_with(from, to)));
        assert_eq!(got, code, "{message}");
        assert!(message.ends_with(says), "{says}\n{message}");
    }
}

/// The board's page whose argument `gaps` has the filter `expression`.
fn filtered(expression: &'static str) -> impl Fn(&str, String) -> String {
    move |name: &str, t: String| {
        if name == PAGE {
            let from = "    parameter = \"gaps\"\n    form = Instances\n";
            assert!(t.contains(from), "{t}");
            format!(
                "{}\nboardPage_gaps_v : Binding {{\n    expression = \"{expression}\"\n    \
                 dependencies = [\"record\"]\n}}\n",
                t.replacen(from, &format!("{from}    filter = boardPage_gaps_v\n"), 1)
                    .replacen(
                        "use ui::{Argument, Page}",
                        "use ui::{Argument, Binding, Page}",
                        1
                    )
            )
        } else {
            t
        }
    }
}

/// A list of every record of a type is refused by name when a record in it
/// stands in an installed package (records/console-design.md D224): spec gives
/// the writer only those of its records that the project leads to. The project's
/// own records of an installed type are all there, so their list is written.
#[test]
fn a_list_of_the_records_of_an_installed_package_is_refused_by_name() {
    let hex = "0123456789abcdef".repeat(4);
    let installed = format!("/home/a/.local/share/spec/packages/gov/sha256-{hex}/gov/model.spec");
    let placed = |node: &str| {
        let mut m = model(&|_, t| t);
        let span = m.spans.get_mut(node).expect("the place of a declaration");
        span.file.clone_from(&installed);
        m
    };
    let own = ui_web::render(&placed("type:gov::Gap"))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert!(page(&own) == page(&render()), "the page differs");
    let (code, message) = refusal(&placed("instance:gov::loops"));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.ends_with(
            "argument `gaps` of the page `records::boardPage`: `gov::loops` is a record of an \
             installed package, and spec gives a page only those of its records that the \
             project leads to, so a list of every gov::Gap can lack some"
        ),
        "{message}"
    );
}

/// An argument of form Instances with a filter takes the records it is true
/// for, in the model's order (records/console-design.md D185); the other
/// arguments keep theirs.
#[test]
fn a_filter_chooses_the_records_of_an_argument() {
    let row = |id: &str| format!("id=\"board.gaps.{id}.gap");
    for (expression, kept) in [
        ("record.status == Open", ["loops", "tables"].as_slice()),
        ("record.status != Open", &["collections"]),
        (
            r#"not (record.status == Open) or record.owner.id == \"writers\""#,
            &["collections", "tables"],
        ),
        ("count(record.needs.status, Open) > 0", &["tables"]),
        (r#"record.id == \"none\""#, &[]),
    ] {
        let files = ui_web::render(&model(&filtered(expression)))
            .unwrap_or_else(|r| panic!("{expression}: {}: {}", r.code, r.message));
        for id in ["collections", "loops", "tables"] {
            assert_eq!(
                page(&files).contains(&row(id)),
                kept.contains(&id),
                "{expression}: {id}"
            );
        }
    }
}

/// What a filter cannot decide is refused by name (D185): a member the
/// field's type does not declare, a field the type does not declare, a name
/// that is not the record, a result that is no Boolean, and a filter beside
/// another form.
#[test]
fn a_filter_that_decides_nothing_is_refused_by_name() {
    for (expression, says) in [
        (
            "record.status == Opne",
            "`Opne` is no member of Open | Resolved, the type of `record.status`",
        ),
        (
            "record.title != Open",
            "`Open` is no member of Text, the type of `record.title`",
        ),
        (
            "record.size == 1",
            "`gov::collections` is a gov::Gap, which declares no field `size`",
        ),
        (
            "record.title",
            "is no Boolean, so it chooses no record for the argument `gaps`",
        ),
    ] {
        let (code, message) = refusal(&model(&filtered(expression)));
        assert_eq!(code, "ui-web-invalid", "{message}");
        assert!(message.contains(says), "{says}\n{message}");
    }
    let (code, message) = refusal(&model(&|name, t| {
        filtered("record.status == Open")(name, t).replacen(
            "    form = Record\n",
            "    form = Record\n    filter = boardPage_gaps_v\n",
            1,
        )
    }));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with("an argument of form Record holds `filter`"),
        "{message}"
    );
}

/// A page that reads a derived field is refused with one diagnostic that
/// names the page, the path, the field and what is missing: a request of
/// `spec-plugin/3` carries no evaluated state (records/page-values-design.md
/// §3, second row). The screen refused/Ready.jsx reads `g.ready`.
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
                 derived, and a page shows only the values a model stores: a request of \
                 spec-plugin/3 carries no evaluated state of the model, so `gov::collections` \
                 has no value for `ready` here (spec-plugin/4 carries it)"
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
        message.ends_with(&format!(
            "`g.note` on the page `records::boardPage`: `gov::collections` gives its field \
             `note` no value and gov::Gap declares no default for it: the value is unknown in \
             the model, and {NO_UNKNOWN}"
        )),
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
         the model, and {NO_UNKNOWN}"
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
    let stored_alone = "and a page shows only the values a model stores: a request of \
                        spec-plugin/3 carries no evaluated state of the model, so `board.first` \
                        has no value for";
    let carried = "here (spec-plugin/4 carries it)";
    let cases: [(&'static str, &str, String); 4] = [
        (
            "board.first.open",
            "ui-web-unsupported",
            format!(
                "the field `open` of gov::Milestone is derived, {stored_alone} `open` {carried}"
            ),
        ),
        (
            "board.first.state",
            "ui-web-unsupported",
            format!(
                "the field `state` of gov::Milestone changes in a run, as its machine's state or \
                 by an update, {stored_alone} `state` {carried}"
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
            && message.ends_with(&format!(
                "`board.extra` on the page `records::boardPage`: it is absent in the model's \
                 records, so its number of items is unknown in the model, and {NO_UNKNOWN}"
            )),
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

/// The board's model with two optional fields of a gap that the type leaves
/// absent, the number `estimate` and the Boolean `urgent`: the gap `loops`
/// sets both, the gaps `collections` and `tables` neither.
fn with_an_estimate_and_an_urgency(name: &str, t: String) -> String {
    if name == MODEL {
        let t = replaced(
            t,
            "    note : Option<Text> = absent\n",
            "    note : Option<Text> = absent\n    estimate : Option<Natural> = absent\n    \
             urgent : Option<Bool> = absent\n",
        );
        replaced(
            t,
            "    note = \"Waits for collections\"\n",
            "    note = \"Waits for collections\"\n    estimate = 5\n    urgent = true\n",
        )
    } else {
        t
    }
}

/// That model with both fields set by every gap: the estimates 1, 5 and 8,
/// and `loops` alone urgent.
fn with_every_estimate_and_urgency(name: &str, t: String) -> String {
    let t = with_an_estimate_and_an_urgency(name, t);
    if name == MODEL {
        let t = replaced(
            t,
            "    status = Resolved\n    owner = language\n",
            "    status = Resolved\n    owner = language\n    estimate = 1\n    urgent = false\n",
        );
        replaced(
            t,
            "    owner = writers\n",
            "    owner = writers\n    estimate = 8\n    urgent = false\n",
        )
    } else {
        t
    }
}

/// The binding of the board's unit that the cell of a gap's note shows.
const THE_NOTE: &str = "    expression = \"g.note\"\n    dependencies = [\"g.note\"]\n";

/// The unit of the board's screen with the cell of a gap's note showing
/// `expression`, which reads `reads`, instead.
fn note_cell_showing(expression: &str, reads: &str) -> impl Fn(&str, String) -> String {
    let to = format!(
        "    expression = \"{}\"\n    dependencies = [\"{reads}\"]\n",
        expression.replace('\\', "\\\\").replace('"', "\\\"")
    );
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            replaced(t, THE_NOTE, &to)
        } else {
            t
        }
    }
}

/// What the cells of the notes of the gaps `collections`, `loops` and
/// `tables` hold on the page of the model `edit` gives.
fn note_cells(edit: &dyn Fn(&str, String) -> String) -> [String; 3] {
    let files =
        ui_web::render(&model(edit)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    ["collections", "loops", "tables"].map(|id| {
        let open = format!("<td id=\"board.gaps.{id}.gap.note\">");
        let start = html
            .find(&open)
            .unwrap_or_else(|| panic!("no note cell of {id}\n{html}"))
            + open.len();
        let end = start + html[start..].find("</td>").expect("the cell's end");
        html[start..end].to_string()
    })
}

/// What the binding `binding` of the board's unit is refused with when the
/// result of its expression `expression` is unknown for the reason `cause`.
fn an_unknown_result(binding: &str, expression: &str, cause: &str) -> String {
    format!(
        "ui::Binding `records::{binding}`: `{expression}` on the page `records::boardPage`: \
         {cause}, so the result is unknown in the model, and {NO_UNKNOWN}"
    )
}

/// An ordering with an absent operand is unknown: "`<`, `<=`, `>`, `>=`,
/// `+`, `-`, `*` | an absent operand: unknown (it is no number, text or
/// duration)" (spec docs/records.md:411 at the writers' pin, §2.4). The
/// gaps `collections` and `tables` leave their estimate absent, so a cell
/// that shows `g.estimate < 3` refuses the page by the binding, the
/// expression and the absent operand, on either side of the ordering. It
/// is not the empty text. With an estimate for every gap the ordering is
/// known and written.
#[test]
fn an_ordering_over_an_absent_number_of_a_record_refuses_the_page() {
    assert_eq!(
        note_cells(&both(
            with_every_estimate_and_urgency,
            note_cell_showing("g.estimate < 3", "g.estimate")
        )),
        ["true", "false", "false"]
    );
    for expression in [
        "g.estimate < 3",
        "g.estimate <= 3",
        "3 > g.estimate",
        "3 >= g.estimate",
    ] {
        let (code, message) = refusal(&model(&both(
            with_an_estimate_and_an_urgency,
            note_cell_showing(expression, "g.estimate"),
        )));
        assert_eq!(code, "ui-web-invalid", "{expression}: {message}");
        assert_eq!(
            message,
            an_unknown_result(
                "board_n26_r0_v",
                expression,
                "`g.estimate` is absent in the model's records"
            )
        );
    }
}

/// `not`, `and` and `or` with an absent operand are unknown: "`not e`,
/// `and`, `or`, `implies`, a guard, a `require` | an absent operand is no
/// Boolean: unknown" (spec docs/records.md:414 at the writers' pin, §2.4),
/// unless the other operand of `and` is false or the other operand of `or`
/// is true (the test below). The gaps `collections` and `tables` leave
/// `urgent` absent, so each expression refuses the page by the binding, the
/// expression and the absent operand. With `urgent` set by every gap the
/// negation is known and written.
#[test]
fn not_and_and_or_over_an_absent_boolean_of_a_record_refuse_the_page() {
    assert_eq!(
        note_cells(&both(
            with_every_estimate_and_urgency,
            note_cell_showing("not g.urgent", "g.urgent")
        )),
        ["true", "false", "true"]
    );
    for expression in [
        "not g.urgent",
        "g.urgent and true",
        "true and g.urgent",
        "g.urgent or false",
        "false or g.urgent",
    ] {
        let (code, message) = refusal(&model(&both(
            with_an_estimate_and_an_urgency,
            note_cell_showing(expression, "g.urgent"),
        )));
        assert_eq!(code, "ui-web-invalid", "{expression}: {message}");
        assert_eq!(
            message,
            an_unknown_result(
                "board_n26_r0_v",
                expression,
                "`g.urgent` is absent in the model's records"
            )
        );
    }
}

/// Where spec's rule gives a known result although an operand is absent,
/// the page is written as before: `and` is "False if either is false; else
/// unknown if either is unknown; else true", and `or` true if either is
/// true (spec crates/sim/src/eval.rs:595-614 at the writers' pin). So
/// `false and x` is false and `true or x` true for every gap, whether `x`
/// is absent, unknown or known.
#[test]
fn false_and_x_and_true_or_x_are_known_beside_an_absent_value_and_written() {
    let cases: [(&str, &str, &str); 6] = [
        ("false and g.urgent", "g.urgent", "false"),
        ("g.urgent and false", "g.urgent", "false"),
        ("true or g.urgent", "g.urgent", "true"),
        ("g.urgent or true", "g.urgent", "true"),
        ("false and g.estimate < 3", "g.estimate", "false"),
        ("true or not g.urgent", "g.urgent", "true"),
    ];
    for (expression, reads, shown) in cases {
        assert_eq!(
            note_cells(&both(
                with_an_estimate_and_an_urgency,
                note_cell_showing(expression, reads)
            )),
            [shown; 3],
            "{expression}"
        );
    }
}

/// `count` takes "a `List`, a `Set` or a `Map`" (spec docs/contracts.md:556
/// at the writers' pin, the row `count(c)`). The title of a gap is a Text,
/// which the type says before any value: `count(g.title)` refuses the page
/// by the binding, the path and its type, and so does
/// `count(board.first.title)` with one text whether the board names its
/// first milestone or leaves the reference absent. Neither is the empty
/// text.
#[test]
fn the_count_of_a_text_of_a_record_is_refused_from_its_type() {
    let no_count = |path: &str| {
        format!(
            "`{path}` on the page `records::boardPage`: its type is Text, which has no number \
             of items: `count` takes a List, a Set or a Map"
        )
    };
    let (code, message) = refusal(&model(&note_cell_showing("count(g.title)", "g.title")));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        format!(
            "ui::Binding `records::board_n26_r0_v`: {}",
            no_count("g.title")
        )
    );
    for reference in ["set", "absent"] {
        let unit = both(
            unit_reading("board.first.title", "board.title"),
            unit_with(
                COUNT_OF_NEEDS,
                "    expression = \"count(board.first.title)\"\n    dependencies = \
                 [\"board.first.title\"]\n",
            ),
        );
        let (code, message) = if reference == "absent" {
            refusal(&model(&both(without_a_first_milestone, unit)))
        } else {
            refusal(&model(&unit))
        };
        assert_eq!(
            code, "ui-web-invalid",
            "the reference {reference}: {message}"
        );
        assert_eq!(
            message,
            format!(
                "ui::Binding `records::board_n7_r1_v`: {}",
                no_count("board.first.title")
            ),
            "the reference {reference}"
        );
    }
}

/// Where no type tells, the value does: the number of the gaps a gap needs
/// is a natural, and `count` of it has no number of items, so its result is
/// unknown and the page is refused by the binding, the expression and the
/// value counted. It is not the empty text.
#[test]
fn the_count_of_a_value_without_a_number_of_items_is_refused_by_the_value() {
    let expression = "count(count(g.needs))";
    let (code, message) = refusal(&model(&note_cell_showing(expression, "g.needs")));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        an_unknown_result(
            "board_n26_r0_v",
            expression,
            "`count(g.needs)` is the natural 0, which has no number of items"
        )
    );
}

/// The unit of the board's screen with a choice in the cell of a gap's
/// note: the note where `condition`, which reads `g.urgent`, is true, and
/// the text "No hurry" in its else branch.
fn note_cell_choosing(condition: &str) -> impl Fn(&str, String) -> String {
    let choice = format!(
        "board_n26_text : Body {{\n    form = Choose\n    choose = board_n26_choice\n}}\n\n\
         board_n26_choice : Choose {{\n    predicate = board_n26_test\n    thenBody = \
         board_n26_then\n    elseBody = board_n26_else\n}}\n\nboard_n26_test : Binding {{\n    \
         expression = \"{condition}\"\n    resultType = \"Bool\"\n    dependencies = \
         [\"g.urgent\"]\n}}\n\nboard_n26_then : Body {{\n    form = TextRuns\n    runs = \
         board_n26_runs\n}}\n\nboard_n26_else : Body {{\n    form = TextRuns\n    runs = \
         board_n26_else_runs\n}}\n\nboard_n26_else_runs : TextRuns {{\n    runs = \
         [board_n26_else_r0]\n}}\n\nboard_n26_else_r0 : Run {{\n    form = Literal\n    literal = \
         \"No hurry\"\n}}\n"
    );
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            let t = replaced(
                t,
                "use ui::{Argument, Binding, Body, Call, Component,",
                "use ui::{Argument, Binding, Body, Call, Choose, Component,",
            );
            replaced(
                t,
                "board_n26_text : Body {\n    form = TextRuns\n    runs = board_n26_runs\n}\n",
                &choice,
            )
        } else {
            t
        }
    }
}

/// A choice whose condition is unknown is refused; it does not take its
/// else branch. The condition of a choice is a guard of the page: "`not
/// e`, `and`, `or`, `implies`, a guard, a `require` | an absent operand is
/// no Boolean: unknown" (spec docs/records.md:414 at the writers' pin).
/// `g.urgent` is absent for the gaps `collections` and `tables`: the choice
/// refuses the page by the binding of its condition, and so does a choice
/// on `not g.urgent`, whose result is unknown. The equality
/// `g.urgent == true` is decided (docs/records.md:410), false for an absent
/// `urgent`, so that choice is written with its else branch for those gaps.
#[test]
fn a_choice_whose_condition_is_unknown_is_refused_and_takes_no_branch() {
    assert_eq!(
        note_cells(&both(
            with_an_estimate_and_an_urgency,
            note_cell_choosing("g.urgent == true")
        )),
        ["No hurry", "Waits for collections", "No hurry"]
    );
    let (code, message) = refusal(&model(&both(
        with_an_estimate_and_an_urgency,
        note_cell_choosing("g.urgent"),
    )));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        format!(
            "ui::Binding `records::board_n26_test`: `g.urgent` on the page \
             `records::boardPage`: `g.urgent` is absent in the model's records, so the condition \
             of the choice is unknown in the model, and {NO_UNKNOWN}"
        )
    );
    let (code, message) = refusal(&model(&both(
        with_an_estimate_and_an_urgency,
        note_cell_choosing("not g.urgent"),
    )));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        an_unknown_result(
            "board_n26_test",
            "not g.urgent",
            "`g.urgent` is absent in the model's records"
        )
    );
}

/// The unit of the board's screen with the cell of a gap's note showing the
/// message "Small: {small}", the default of a parameter `estimated` the
/// screen declares, with `expression`, which reads `g.estimate`, for its
/// placeholder.
fn note_cell_with_a_placeholder(expression: &str) -> impl Fn(&str, String) -> String {
    let filled = note_cell_showing(expression, "g.estimate");
    move |name: &str, t: String| {
        let t = filled(name, t);
        if name.ends_with("records/Board.spec") {
            let t = replaced(
                t,
                "Component, Element, Parameter,",
                "Component, Element, Message, Parameter,",
            );
            let t = replaced(
                t,
                "    parameters = [board_p_board, board_p_milestones, board_p_gaps]\n",
                "    parameters = [board_p_board, board_p_milestones, board_p_gaps, \
                 board_p_estimated]\n",
            );
            let t = replaced(
                t,
                "board_n26_r0 : Run {\n    form = Binding\n    binding = board_n26_r0_v\n}\n",
                "board_n26_r0 : Run {\n    form = Message\n    message = board_n26_r0_m\n}\n\n\
                 board_n26_r0_m : Message {\n    key = \"estimated\"\n    arguments = \
                 [board_n26_r0_m_small]\n}\n\nboard_n26_r0_m_small : Argument {\n    parameter = \
                 \"small\"\n    form = Binding\n    value = board_n26_r0_v\n}\n",
            );
            t + "\nboard_p_estimated : Parameter {\n    name = \"estimated\"\n    valueType = \
                 \"Text\"\n    default = \"Small: {small}\"\n}\n"
        } else {
            t
        }
    }
}

/// No writer of a value receives an unknown one: the placeholder of a
/// message is refused as a text run is, by the binding that gives it its
/// value. The message "Small: {small}" with `g.estimate < 3` for its
/// placeholder refuses the page for a gap without an estimate; it is not
/// "Small: " with nothing after it. With the decided `g.estimate == 5` the
/// message is filled and written.
#[test]
fn a_placeholder_of_a_message_takes_no_unknown_result() {
    assert_eq!(
        note_cells(&both(
            with_an_estimate_and_an_urgency,
            note_cell_with_a_placeholder("g.estimate == 5")
        )),
        ["Small: false", "Small: true", "Small: false"]
    );
    let (code, message) = refusal(&model(&both(
        with_an_estimate_and_an_urgency,
        note_cell_with_a_placeholder("g.estimate < 3"),
    )));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        an_unknown_result(
            "board_n26_r0_v",
            "g.estimate < 3",
            "`g.estimate` is absent in the model's records"
        )
    );
}

/// The rule a refusal of the literal `absent` ends with.
const NO_ABSENT: &str = "`absent` is the literal of the absent value, and a binding takes it as \
                         one side of `==` or `!=` beside the value it asks for";

/// What the binding `binding` of the board's unit is refused with for the
/// literal `absent` in its expression `expression`.
fn the_literal_absent(binding: &str, expression: &str) -> String {
    format!(
        "ui::Binding `records::{binding}`: `{expression}` on the page `records::boardPage`: \
         {NO_ABSENT}"
    )
}

/// The page of the screen Reviews.jsx: a choice on `present(g.reviewer)`
/// guards the read `g.reviewer.name`, so the page is written for the gap
/// `loops`, whose reviewer is set, and for `collections` and `tables`, which
/// leave it absent, and a choice on `g.note == absent` shows its text for
/// the two gaps without a note. Without the guard the read refuses the page.
/// The page holds no live program, since every value is the model's.
#[test]
fn a_choice_guards_a_read_through_an_optional_reference() {
    let reviews = |edit: &dyn Fn(&str, String) -> String| model_of(UNITS, REVIEWS_PAGE, edit);
    let files =
        ui_web::render(&reviews(&|_, t| t)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert_golden(&files, "reviews.html");
    let html = page_named(&files, "reviews.html");
    for (id, shows) in [
        (
            "collections",
            ["unreviewed\">No reviewer<", "unnoted\">No note<"],
        ),
        (
            "tables",
            ["unreviewed\">No reviewer<", "unnoted\">No note<"],
        ),
        (
            "loops",
            [
                "name\">Loops over a list<",
                "reviewer\">Reviewed by Writers<",
            ],
        ),
    ] {
        for show in shows {
            let (part, text) = show.split_once('>').expect("a part and its text");
            let open = format!("id=\"reviews.{id}.gap.{part}");
            let at = html
                .find(&open)
                .unwrap_or_else(|| panic!("no {open}\n{html}"));
            let body = &html[at + html[at..].find('>').expect("the tag's end") + 1..];
            assert!(body.starts_with(text), "{open}: {}", &body[..40]);
        }
    }
    for hidden in [
        "reviews.loops.gap.unreviewed",
        "reviews.loops.gap.unnoted",
        "reviews.tables.gap.reviewer",
    ] {
        assert!(!html.contains(hidden), "{hidden}");
    }
    let (code, message) = refusal(&reviews(&|name, t| {
        if name.ends_with("records/Reviews.spec") {
            replaced(t, "\"present(g.reviewer)\"", "\"true\"")
        } else {
            t
        }
    }));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(&format!(
            "`g.reviewer.name` on the page `records::reviewsPage`: {}",
            through_an_absent_reference("g.reviewer", "name")
        )),
        "{message}"
    );
}

/// `present(x)` and `absent(x)` ask whether a stored value is there, and
/// `x == absent` is "true exactly when `x` is absent" (spec
/// docs/records.md:410 at the writers' pin, §2.4), on either side and with
/// `!=` for the opposite. The gap `loops` alone sets its note, its estimate
/// and its urgency. A stored value is there whatever it is, an empty list
/// among them, and a guard decides an `and` or an `or` whose other operand
/// reads through an absent reference, as `false` and `true` do beside any
/// unknown operand (spec crates/sim/src/eval.rs:595-614).
#[test]
fn a_binding_asks_whether_a_stored_value_is_absent() {
    let cases: [(&str, &str, [&str; 3]); 14] = [
        ("present(g.note)", "g.note", ["false", "true", "false"]),
        ("absent(g.note)", "g.note", ["true", "false", "true"]),
        ("g.note == absent", "g.note", ["true", "false", "true"]),
        ("absent == g.note", "g.note", ["true", "false", "true"]),
        ("g.note != absent", "g.note", ["false", "true", "false"]),
        (
            "not (g.urgent == absent)",
            "g.urgent",
            ["false", "true", "false"],
        ),
        ("(g.note == absent) or true", "g.note", ["true"; 3]),
        ("present(g.needs)", "g.needs", ["true"; 3]),
        ("present(g.title)", "g.title", ["true"; 3]),
        ("absent(count(g.needs))", "g.needs", ["false"; 3]),
        (
            "present(g.reviewer) and g.reviewer.name == \"Writers\"",
            "g.reviewer",
            ["false", "true", "false"],
        ),
        (
            "g.reviewer.name == \"Writers\" and present(g.reviewer)",
            "g.reviewer",
            ["false", "true", "false"],
        ),
        (
            "absent(g.reviewer) or g.reviewer.name == \"Language\"",
            "g.reviewer",
            ["true", "false", "true"],
        ),
        (
            "present(g.estimate) and g.estimate < 3",
            "g.estimate",
            ["false"; 3],
        ),
    ];
    for (expression, reads, shown) in cases {
        assert_eq!(
            note_cells(&both(
                with_an_estimate_and_an_urgency,
                note_cell_showing(expression, reads)
            )),
            shown,
            "{expression}"
        );
    }
}

/// An unknown value is neither there nor absent (spec docs/records.md §2.4:
/// an unknown operand makes the result unknown), so a question over a read
/// through an absent reference and over an unknown result refuses the page
/// as those do alone, and a guard that decides nothing leaves its other
/// operand refused.
#[test]
fn a_question_over_an_unknown_value_refuses_the_page() {
    for expression in [
        "present(g.reviewer.name)",
        "g.reviewer.name == absent",
        "absent(g.reviewer) and g.reviewer.name == \"Writers\"",
    ] {
        let (code, message) = refusal(&model(&note_cell_showing(expression, "g.reviewer.name")));
        assert_eq!(code, "ui-web-invalid", "{expression}: {message}");
        assert_eq!(
            message,
            format!(
                "ui::Binding `records::board_n26_r0_v`: `g.reviewer.name` on the page \
                 `records::boardPage`: {}",
                through_an_absent_reference("g.reviewer", "name")
            ),
            "{expression}"
        );
    }
    let expression = "present(g.estimate < 3)";
    let (code, message) = refusal(&model(&both(
        with_an_estimate_and_an_urgency,
        note_cell_showing(expression, "g.estimate"),
    )));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert_eq!(
        message,
        an_unknown_result(
            "board_n26_r0_v",
            expression,
            "`g.estimate` is absent in the model's records"
        )
    );
}

/// A page holds one absent value for a value of a running service that is
/// absent and for one it does not know yet, so a binding that asks a live
/// value whether it is absent refuses the page by the binding, the
/// expression and the value asked.
#[test]
fn a_question_over_a_live_value_refuses_the_page() {
    for (expression, asked) in [
        ("absent(list)", "list"),
        ("list != absent", "list"),
        ("present(g.note) and present(count(list))", "count(list)"),
    ] {
        let (code, message) = refusal(&model(&note_cell_beside_a_live_value(
            expression,
            ["g.note", "list"],
        )));
        assert_eq!(code, "ui-web-unsupported", "{expression}: {message}");
        assert_eq!(
            message,
            format!(
                "ui::Binding `records::board_n26_r0_v`: `{expression}` on the page \
                 `records::boardPage`: `{asked}` is a value of a running service or of its \
                 view, where a page holds one absent value for a value that is absent and for \
                 one that is not known, so a binding asks only a value of the model's records \
                 whether it is absent"
            )
        );
    }
}

/// The name `absent` alone is the literal of the absent value: "Names in
/// expressions resolve in this order: the name `absent` alone, the absent
/// literal" (spec docs/contracts.md:227 at the writers' pin, §1, What the
/// checker puts in a model), and no declaration takes the name (the same
/// document, Absent values, Reserved). Where it is not one side of `==` or
/// `!=` beside a value it asks nothing, and read as a path it would answer
/// otherwise than the model, so the binding refuses the page by its name,
/// the page and the rule: as an operand of an ordering, as the argument of
/// a call, beside itself, inside an expression whose result would be known
/// and alone (D170, D191).
#[test]
fn the_literal_absent_that_asks_nothing_refuses_the_page() {
    let cases: [(&str, &str); 7] = [
        ("g.estimate < absent", "g.estimate"),
        ("(g.estimate < absent) or true", "g.estimate"),
        ("not (g.estimate < absent)", "g.estimate"),
        ("count(absent)", "g.note"),
        ("present(absent)", "g.note"),
        ("absent == absent", "g.note"),
        ("absent", "g.note"),
    ];
    for (expression, reads) in cases {
        let (code, message) = refusal(&model(&both(
            with_an_estimate_and_an_urgency,
            note_cell_showing(expression, reads),
        )));
        assert_eq!(code, "ui-web-unsupported", "{expression}: {message}");
        assert_eq!(message, the_literal_absent("board_n26_r0_v", expression));
    }
}

/// The text runs of the cell of a gap's note, which an edit below puts
/// into a component or a Query.
const THE_NOTE_BODY: &str =
    "board_n26_text : Body {\n    form = TextRuns\n    runs = board_n26_runs\n}\n";

/// The cell of a gap's note as a call of `NoteProbe`, a component of the
/// board's unit whose body is the text runs of the cell: the call gives the
/// parameter `x`, of type `@TYPE@`, the binding `@ARGUMENT@`, which reads
/// `@READS@`.
const A_CALL_OF_THE_NOTE: &str = r#"board_n26_text : Body {
    form = Call
    call = board_n26_probe
}

board_n26_probe : Call {
    component = noteProbe
    arguments = [board_n26_probe_x]
}

board_n26_probe_x : Argument {
    parameter = "x"
    form = Binding
    value = board_n26_probe_x_v
}

board_n26_probe_x_v : Binding {
    expression = "@ARGUMENT@"
    dependencies = ["@READS@"]
}

noteProbe : Component {
    symbol = "NoteProbe"
    parameters = [noteProbe_p_x]
    body = noteProbe_n0
}

noteProbe_p_x : Parameter {
    name = "x"
    valueType = "@TYPE@"
}

noteProbe_n0 : Body {
    form = TextRuns
    runs = board_n26_runs
}
"#;

/// The unit of the board's screen with the cell of a gap's note as a call
/// of a component ([`A_CALL_OF_THE_NOTE`]): the call gives the parameter
/// `x`, of type `ty`, the binding `argument`, which reads `argument_reads`,
/// and the component shows `shown`, which reads `shown_reads`.
fn note_cell_calling(
    (argument, argument_reads): (&str, &str),
    ty: &str,
    (shown, shown_reads): (&str, &str),
) -> impl Fn(&str, String) -> String {
    let shows = note_cell_showing(shown, shown_reads);
    let call = A_CALL_OF_THE_NOTE
        .replace("@ARGUMENT@", argument)
        .replace("@READS@", argument_reads)
        .replace("@TYPE@", ty);
    move |name: &str, t: String| {
        // The binding the component shows first: the argument's binding
        // may read the note as the cell's did.
        let t = shows(name, t);
        if name.ends_with("records/Board.spec") {
            replaced(t, THE_NOTE_BODY, &call)
        } else {
            t
        }
    }
}

/// A question is answered wherever a binding stands: in the condition of a
/// choice, in an argument of a call, in the placeholder of a message and in
/// a component over its own parameter, of type `Value` here, which a call
/// gives a stored note.
#[test]
fn a_question_of_absence_stands_in_a_condition_an_argument_and_a_placeholder() {
    assert_eq!(
        note_cells(&both(
            with_an_estimate_and_an_urgency,
            note_cell_choosing("g.urgent == absent")
        )),
        ["", "No hurry", ""]
    );
    assert_eq!(
        note_cells(&note_cell_calling(
            ("g.note == absent", "g.note"),
            "Bool",
            ("x", "x")
        )),
        ["true", "false", "true"]
    );
    assert_eq!(
        note_cells(&both(
            with_an_estimate_and_an_urgency,
            note_cell_with_a_placeholder("g.estimate == absent")
        )),
        ["Small: true", "Small: false", "Small: true"]
    );
    assert_eq!(
        note_cells(&note_cell_calling(
            ("g.note", "g.note"),
            "Value",
            ("x == absent", "x")
        )),
        ["true", "false", "true"]
    );
}

/// The cell of a gap's note inside a Query, the smallest live value beside
/// the model's records: the Query reads the instances of `api/items` and
/// binds its answer to `list`, so the binding of the cell reads the gap `g`
/// of the model and the answer of a running service.
const A_LIVE_NOTE: &str = r#"board_n26_text : Body {
    form = Query
    query = board_n26_query
}

board_n26_query : Query {
    source = board_items
    as = "list"
    body = board_n26_shown
}

board_items_route : HttpRoutePlan {
    name = "items"
    method = "GET"
    path = "api/items"
}

board_items : HttpUse {
    name = "items"
    query = true
    fields = []
    opening = false
    route = board_items_route
    answer = "List<ui::ServiceInstance>"
}

board_n26_shown : Body {
    form = TextRuns
    runs = board_n26_runs
}
"#;

/// The unit of the board's screen with the cell of a gap's note inside a
/// Query ([`A_LIVE_NOTE`]) and showing `expression`, which reads `reads`: a
/// value of the gap and a value of the Query's answer `list`.
fn note_cell_beside_a_live_value(
    expression: &str,
    reads: [&str; 2],
) -> impl Fn(&str, String) -> String {
    let to = format!(
        "    expression = \"{expression}\"\n    dependencies = [\"{}\", \"{}\"]\n",
        reads[0], reads[1]
    );
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            let t = replaced(
                t,
                "Component, Element, Parameter, Repeat,",
                "Component, Element, HttpRoutePlan, HttpUse, Parameter, Query, Repeat,",
            );
            let t = replaced(t, THE_NOTE, &to);
            replaced(t, THE_NOTE_BODY, A_LIVE_NOTE)
        } else {
            t
        }
    }
}

/// What the note's binding is refused with when an operand of its
/// expression `expression` is unknown, for the reason `cause`, beside a
/// live value.
fn an_unknown_operand(expression: &str, cause: &str) -> String {
    format!(
        "ui::Binding `records::board_n26_r0_v`: `{expression}` on the page \
         `records::boardPage`: {cause}, so an operand beside a live value is unknown in the \
         model, and {NO_UNKNOWN}"
    )
}

/// An unknown result over a value of a model's record refuses the page as
/// an operand too, where the same binding reads a live value: the runtime
/// would take it as its one absent value, and show nothing or take a
/// branch for it. The rows are spec's: an ordering with an absent operand
/// and `not`, `and` and `or` with one that is no Boolean are unknown
/// (docs/records.md:411 and :414 at the writers' pin, §2.4), and `count`
/// takes "a `List`, a `Set` or a `Map`" (docs/contracts.md:556). The gaps
/// `collections` and `tables` leave `estimate` and `urgent` absent, and the
/// number of the gaps a gap needs is a natural. Each binding refuses the
/// page by the binding, the expression and the operand that makes the
/// result unknown, on either side of the live value.
#[test]
fn an_unknown_result_beside_a_live_value_refuses_the_page() {
    let cases: [(&str, [&str; 2], &str); 4] = [
        (
            "(g.estimate < 3) or list.phase == Ready",
            ["g.estimate", "list.phase"],
            "`g.estimate` is absent in the model's records",
        ),
        (
            "list.phase == Ready and g.estimate < 3",
            ["g.estimate", "list.phase"],
            "`g.estimate` is absent in the model's records",
        ),
        (
            "(not g.urgent) == (list.phase == Ready)",
            ["g.urgent", "list.phase"],
            "`g.urgent` is absent in the model's records",
        ),
        (
            "count(count(g.needs)) < count(list.data)",
            ["g.needs", "list.data"],
            "`count(g.needs)` is the natural 0, which has no number of items",
        ),
    ];
    for (expression, reads, cause) in cases {
        let (code, message) = refusal(&model(&both(
            with_an_estimate_and_an_urgency,
            note_cell_beside_a_live_value(expression, reads),
        )));
        assert_eq!(code, "ui-web-invalid", "{expression}: {message}");
        assert_eq!(message, an_unknown_operand(expression, cause));
    }
}

/// An absent operand makes an ordering unknown for every service answer
/// (spec docs/records.md §2.4). A present number still reaches the runtime.
#[test]
fn an_ordering_of_an_absent_stored_value_and_a_live_value_refuses_the_page() {
    for (expression, reads) in [
        ("g.estimate < count(list.data)", ["g.estimate", "list.data"]),
        (
            "g.estimate <= count(list.data)",
            ["g.estimate", "list.data"],
        ),
        ("count(list.data) > g.estimate", ["list.data", "g.estimate"]),
        (
            "count(list.data) >= g.estimate",
            ["list.data", "g.estimate"],
        ),
    ] {
        let edit = note_cell_beside_a_live_value(expression, reads);
        let (code, message) = refusal(&model(&both(with_an_estimate_and_an_urgency, &edit)));
        assert_eq!(code, "ui-web-invalid", "{expression}: {message}");
        assert_eq!(
            message,
            an_unknown_result(
                "board_n26_r0_v",
                expression,
                "`g.estimate` is absent in the model's records",
            )
        );
        let cells = live_note_cells(&both(with_every_estimate_and_urgency, &edit));
        assert_eq!(cells.len(), 3);
    }
}

/// The live program of the page `html`.
fn program(html: &str) -> serde_json::Value {
    let json = between(
        html,
        "<script type=\"application/json\" id=\"ui-live\">",
        "</script>",
    );
    serde_json::from_str(json).expect("the live program is JSON")
}

/// What the cells of the notes of the gaps `collections`, `loops` and
/// `tables` show when the page of the model `edit` gives runs: for each the
/// name its Query binds the answer to, and the expression of its one live
/// text.
fn live_note_cells(edit: &dyn Fn(&str, String) -> String) -> Vec<(String, serde_json::Value)> {
    let files =
        ui_web::render(&model(edit)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let program = program(page(&files));
    let bindings = program["bindings"]
        .as_array()
        .expect("the bindings of the program");
    let queries: Vec<String> = bindings
        .iter()
        .filter(|b| b.get("query").is_some())
        .map(|b| b["as"].as_str().expect("the name of an answer").to_string())
        .collect();
    let texts: Vec<serde_json::Value> = bindings
        .iter()
        .filter_map(|b| b.get("t"))
        .map(|t| t[0]["x"].clone())
        .collect();
    assert_eq!((queries.len(), texts.len()), (3, 3), "{bindings:#?}");
    queries.into_iter().zip(texts).collect()
}

/// What stays written beside a live value. A result that spec's rule
/// leaves known beside an absent operand is a Boolean of the program:
/// `false and x` is false and `true or x` true (spec
/// crates/sim/src/eval.rs:595-614 at the writers' pin). An absent stored
/// value that is no unknown result is the runtime's one absent value
/// beside a live one, as D170 says under *Not built*: the urgency of a gap
/// compared with the readiness of the answer.
#[test]
fn a_known_result_and_an_absent_value_beside_a_live_value_are_written() {
    let ready =
        |query: &str| serde_json::json!({ "eq": [{ "p": [query, "phase"] }, { "m": "Ready" }] });
    let known: [(&str, [&str; 2], &str, bool); 2] = [
        (
            "(false and g.urgent) or list.phase == Ready",
            ["g.urgent", "list.phase"],
            "or",
            false,
        ),
        (
            "(true or g.estimate < 3) and list.phase == Ready",
            ["g.estimate", "list.phase"],
            "and",
            true,
        ),
    ];
    for (expression, reads, operator, value) in known {
        let cells = live_note_cells(&both(
            with_an_estimate_and_an_urgency,
            note_cell_beside_a_live_value(expression, reads),
        ));
        for (query, shown) in cells {
            let live = ready(query.as_str());
            assert_eq!(
                shown,
                serde_json::json!({ operator: [{ "v": value }, live] }),
                "{expression}"
            );
        }
    }
    let cells = live_note_cells(&both(
        with_an_estimate_and_an_urgency,
        note_cell_beside_a_live_value(
            "g.urgent == (list.phase == Ready)",
            ["g.urgent", "list.phase"],
        ),
    ));
    let urgent = [
        serde_json::json!({ "none": true }),
        serde_json::json!({ "v": true }),
        serde_json::json!({ "none": true }),
    ];
    for ((query, shown), urgent) in cells.into_iter().zip(urgent) {
        let live = ready(query.as_str());
        assert_eq!(shown, serde_json::json!({ "eq": [urgent, live] }));
    }
}

/// The unit of the board's screen with the call of the cell of a gap's
/// note keyed by `expression`, which reads `reads` (`ui::Call.key`).
fn note_cell_keyed_by(expression: &str, reads: &str) -> impl Fn(&str, String) -> String {
    let key = format!(
        "\nboard_key_aa : Binding {{\n    expression = \"{expression}\"\n    dependencies = \
         [\"{reads}\"]\n}}\n"
    );
    move |name: &str, t: String| {
        if name.ends_with("records/Board.spec") {
            replaced(
                t,
                "    arguments = [board_n26_a_id]\n    slots = [board_n26_children]\n",
                "    arguments = [board_n26_a_id]\n    slots = [board_n26_children]\n    key = \
                 board_key_aa\n",
            ) + &key
        } else {
            t
        }
    }
}

/// The ids of the cells of the notes on the page `html`, in its order.
fn note_cell_ids(html: &str) -> Vec<&str> {
    html.split("<td id=\"")
        .skip(1)
        .map(|rest| &rest[..rest.find('"').expect("the end of an id")])
        .filter(|id| id.ends_with(".note"))
        .collect()
}

/// The ids two calls get whose key is absent. A key is a segment of the
/// instance path of its call (`ui::Call.key`: "`key` identifies the
/// instance among its siblings", `writers/fixtures/model-01/ir.spec`). The call of the cell of
/// a gap's note keyed by `g.estimate`: the gap `loops` has the estimate 5,
/// the gaps `collections` and `tables` leave it absent. An absent stored
/// value shows nothing, so its segment is the one of an empty text, `_`.
/// The ids of the two cells are distinct and well formed, by the key of the
/// row each stands in.
#[test]
fn a_call_keyed_by_an_absent_value_takes_the_segment_of_an_empty_text() {
    let files = ui_web::render(&model(&both(
        with_an_estimate_and_an_urgency,
        note_cell_keyed_by("g.estimate", "g.estimate"),
    )))
    .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert_eq!(
        note_cell_ids(page(&files)),
        [
            "board.gaps.collections.gap._.note",
            "board.gaps.loops.gap.5.note",
            "board.gaps.tables.gap._.note",
        ]
    );
}

/// The instance `name` of `model`, to change after the check what no
/// checked source gives the writer.
fn instance_mut<'m>(model: &'m mut Model, name: &str) -> &'m mut Instance {
    model
        .instances
        .iter_mut()
        .find(|i| i.name == name)
        .unwrap_or_else(|| panic!("no instance {name}"))
}

/// A model reaches the writer as its caller gives it, and the writer
/// refuses by name what spec's check would have: a reference to an
/// instance the model does not hold, and an instance of a type the model
/// does not declare. Each model is the checked one with a record or a type
/// taken out after the check, since no checked source holds either.
#[test]
fn a_reference_into_a_model_without_its_record_or_its_type_is_refused_by_name() {
    let mut no_instance = model(&|_, t| t);
    let instances = no_instance.instances.len();
    no_instance.instances.retain(|i| i.name != "gov::language");
    assert_eq!(no_instance.instances.len(), instances - 1);
    let (code, message) = refusal(&no_instance);
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(
            "`board.lead.name` on the page `records::boardPage`: the model has no instance \
             `gov::language`"
        ),
        "{message}"
    );
    let mut no_type = model(&|_, t| t);
    let types = no_type.types.len();
    no_type.types.retain(|t| t.name != "gov::Team");
    assert_eq!(no_type.types.len(), types - 1);
    let (code, message) = refusal(&no_type);
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(
            "`board.lead.name` on the page `records::boardPage`: `gov::language` is a \
             gov::Team, a type the model does not declare"
        ),
        "{message}"
    );
}

/// An event of a record's type is no value: a path that names one is
/// refused by the event and the type. The unit is edited: its lead reads
/// `board.first.close`.
#[test]
fn an_event_is_refused_as_no_value() {
    let unit = unit_reading("board.first.title", "board.first.close");
    let (code, message) = refusal(&model(&both(with_a_machine_and_a_query, unit)));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.ends_with(
            "`board.first.close` on the page `records::boardPage`: `close` of gov::Milestone is \
             an event, no value"
        ),
        "{message}"
    );
}

/// The board's model with a map the board's type gives a default and a
/// field of type Value the board assigns.
fn with_a_map_and_a_value(name: &str, t: String) -> String {
    if name == MODEL {
        let t = replaced(
            t,
            "    lead : Team\n",
            "    lead : Team\n    limits : Map<Text, Natural> = [[\"open\", 2]]\n    mark : \
             Value\n",
        );
        replaced(
            t,
            "    lead = language\n",
            "    lead = language\n    mark = 3\n",
        )
    } else {
        t
    }
}

/// A stored field of type Map or Value is refused by the field and its
/// type: a page reads a map's entries and a value of any kind from a
/// service's answer alone. The unit is edited: its heading reads the field.
#[test]
fn a_stored_map_and_a_stored_value_are_refused_by_the_field_and_its_type() {
    let cases: [(&'static str, &str, &str); 2] = [
        ("board.limits", "limits", "Map"),
        ("board.mark", "mark", "Value"),
    ];
    for (path, field, holds) in cases {
        let unit = unit_reading("board.title", path);
        let (code, message) = refusal(&model(&both(with_a_map_and_a_value, unit)));
        assert_eq!(code, "ui-web-unsupported", "{path}: {message}");
        assert!(
            message.ends_with(&format!(
                "`{path}` on the page `records::boardPage`: the field `{field}` of gov::Board \
                 holds a {holds}, which a page reads from a service's answer alone: a stored \
                 value of a model's record is a text, a number, a Boolean, a duration, a \
                 member, an absent option, a record or a list of these"
            )),
            "{path}: {message}"
        );
    }
}

/// An argument of the form Record or Instances holds no field of another
/// form. The rule of `ui::Argument` says so and spec's check leaves it
/// open, so the writer holds it: each argument is given the other field
/// after the check.
#[test]
fn an_argument_of_a_form_of_records_holds_no_field_of_another_form() {
    let mut record = model(&|_, t| t);
    instance_mut(&mut record, "records::boardPage_board")
        .values
        .push(Assignment {
            field: "literal".into(),
            value: Value::Text {
                value: "roadmap".into(),
            },
        });
    assert_eq!(
        refusal(&record),
        (
            "ui-web-invalid",
            "ui::Argument `records::boardPage_board`: an argument of form Record holds `literal`"
                .to_string()
        )
    );
    let mut instances = model(&|_, t| t);
    instance_mut(&mut instances, "records::boardPage_gaps")
        .values
        .push(Assignment {
            field: "record".into(),
            value: Value::Text {
                value: "gov::loops".into(),
            },
        });
    assert_eq!(
        refusal(&instances),
        (
            "ui-web-invalid",
            "ui::Argument `records::boardPage_gaps`: an argument of form Instances holds `record`"
                .to_string()
        )
    );
}

/// The forms Record, Instances and Declared give a page's entry what the
/// model holds and nothing else: in an argument of a call each is refused by the form.
/// No source of a screen writes one, so the argument `id` of the screen's
/// first call is given the form after the check.
#[test]
fn a_call_takes_no_argument_of_a_form_of_records() {
    for form in ["Record", "Instances", "Declared"] {
        let mut m = model(&|_, t| t);
        let argument = instance_mut(&mut m, "records::board_n0_a_id");
        argument.values.retain(|a| a.field != "literal");
        argument.values.retain(|a| a.field != "form");
        argument.values.push(Assignment {
            field: "form".into(),
            value: Value::Member { name: form.into() },
        });
        if form == "Record" {
            argument.values.push(Assignment {
                field: "record".into(),
                value: Value::Text {
                    value: "gov::roadmap".into(),
                },
            });
        }
        assert_eq!(
            refusal(&m),
            (
                "ui-web-invalid",
                format!(
                    "ui::Argument `records::board_n0_a_id`: the argument form {form} gives an \
                     entry's parameter what the model holds, in an argument of a page; a call, an \
                     action and a message take a literal, a binding or a message"
                )
            )
        );
    }
}

/// A stored text and a stored key are written as text: in an element, in a
/// table cell, in a list item and in the `id` of the row its key names, on
/// the site's page and in the single file, which holds no more script and
/// style elements for it.
#[test]
fn a_stored_text_is_written_as_text_wherever_the_page_shows_it() {
    let title = "</td><script>alert(1)</script><img src=x onerror=alert(2)>&\"'";
    let id = "x\"><svg onload=alert(3)>";
    let literal = |text: &str| text.replace('\\', "\\\\").replace('"', "\\\"");
    let hostile = |name: &str, t: String| {
        if name == MODEL {
            let t = replaced(
                t,
                "title = \"A table of records\"",
                &format!("title = \"{}\"", literal(title)),
            );
            replaced(t, "id = \"tables\"", &format!("id = \"{}\"", literal(id)))
        } else {
            t
        }
    };
    let files =
        ui_web::render(&model(&hostile)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    assert!(
        html.contains(
            "&lt;/td&gt;&lt;script&gt;alert(1)&lt;/script&gt;&lt;img src=x \
             onerror=alert(2)&gt;&amp;&quot;&#39;"
        ),
        "{html}"
    );
    for raw in ["<script>alert(1)", "<img src=x", "<svg", "onload=alert(3)>"] {
        assert!(!html.contains(raw), "{raw}\n{html}");
    }
    let single = |model: Model| {
        let mut request = WriterRequest::new("ui-web", model);
        request
            .options
            .insert("output".into(), "single-file".into());
        let answer = ui_web::write(&request);
        assert_eq!(answer.diagnostics, vec![]);
        answer.files[0].text().expect("a text file").to_string()
    };
    let plain = single(model(&|_, t| t));
    let with_it = single(model(&hostile));
    for tag in ["<script", "</script", "<style", "</style"] {
        assert_eq!(
            plain.matches(tag).count(),
            with_it.matches(tag).count(),
            "{tag}"
        );
    }
    assert!(!with_it.contains("<script>alert(1)"));
}

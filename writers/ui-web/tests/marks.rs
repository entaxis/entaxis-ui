//! The writer over the synthetic marks page (records/console-design.md D168):
//! the screen writers/fixtures/jsx/marks/Marks.jsx as the reader writes it
//! (writers/fixtures/marks, captured from the reader), the kit's units of
//! writers/fixtures/kit, and the screen's page and transport beside the
//! screen. Its service's Task has a state with seven transitions to itself
//! and two into Deleted; the page draws its graph when it is built and marks
//! it with values the service's model gives then: the current state, the
//! step taken, the loop's transitions as guards that cannot be decided and
//! those into Deleted as guards that failed. The page shows the mode its
//! reader prefers. The output is held byte for byte to
//! tests/golden/marks-page/ and also written to
//! build/writers/ui-web/marks-page/ for review; the browser test serves it.
//! `UI_WEB_BLESS=1` writes the golden files anew.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

/// The route table of the marks service's build: the default table of its
/// `Api` for Task, as `spec routes --default --build marks` prints it, on
/// which the page is built (records/console-design.md D160).
const ROUTES: &str = "spec 0.1

marks : Build {
    sources = [\"transport.spec\"]
}

taskList : Route {
    build = marks
    method = GET
    path = \"/api/tasks\"
    target = \"list Task\"
}

taskShow : Route {
    build = marks
    method = GET
    path = \"/api/tasks/{id}\"
    target = \"show Task\"
}

taskFire : Route {
    build = marks
    method = POST
    path = \"/api/tasks/{id}/{event}\"
    target = \"fire Task\"
}

taskAsk : Route {
    build = marks
    method = GET
    path = \"/api/tasks/{id}/queries/{query}\"
    target = \"ask Task\"
}

taskAskBody : Route {
    build = marks
    method = POST
    path = \"/api/tasks/{id}/queries/{query}\"
    target = \"ask Task\"
}
";

fn on_marks() -> ui_web::Options {
    ui_web::Options {
        routes: Some(common::table_of(
            &[("routes.spec".into(), ROUTES.into())],
            "marks",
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

/// The checked model of the marks page's sources, each text through `edit`
/// (name, text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/marks"));
    names.extend(spec_files("writers/fixtures/jsx/marks"));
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
    if errors.is_empty() {
        Ok(checked.model.expect("a model"))
    } else {
        Err(errors)
    }
}

fn model() -> Model {
    checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}"))
}

/// The sources with each `from` of `edits` replaced by its `to` in the file
/// whose name ends with `file`, which holds each.
fn edited(file: &str, edits: &[(&str, &str)]) -> Model {
    checked(&|name, t| {
        if name.ends_with(file) {
            edits.iter().fold(t, |t, (from, to)| {
                assert!(t.contains(from), "{file} holds {from}");
                t.replace(from, to)
            })
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

fn render(model: &Model) -> Vec<WrittenFile> {
    ui_web::render_with(model, &on_marks()).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The start tag of the element whose attributes hold `marker`.
fn tag<'p>(page: &'p str, marker: &str) -> &'p str {
    let at = page
        .find(marker)
        .unwrap_or_else(|| panic!("the page holds {marker}"));
    let start = page[..at].rfind('<').expect("its tag");
    let end = at + page[at..].find('>').expect("its end");
    &page[start..=end]
}

#[test]
fn the_marks_page_renders_its_graph_in_both_modes() {
    let files = render(&model());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "marks.html",
            "app.css",
            "app.js",
            "routes.json",
            "marks.sourcemap.json"
        ]
    );
    let out = root().join("build/writers/ui-web/marks-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/marks-page");
    for page in ["marks.html", "app.css"] {
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::create_dir_all(&golden).expect("the golden directory");
            std::fs::write(golden.join(page), file(&files, page)).expect("a golden file");
        }
        let expected = std::fs::read_to_string(golden.join(page))
            .unwrap_or_else(|e| panic!("golden {page}: {e}"));
        assert!(
            file(&files, page) == expected,
            "{page} differs from tests/golden/marks-page; see build/writers/ui-web/marks-page"
        );
    }
    // The mode System: the dark tokens, and the light ones for a reader who
    // prefers them.
    let css = file(&files, "app.css");
    assert!(css.contains("color-scheme: dark light;"), "{css}");
    assert!(css.contains("@media (prefers-color-scheme: light)"));
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// Every mark known when the page is built is written (D168): Active is
/// current, the step taken is open's, the loop's seven transitions are
/// undecided and the edge into Deleted failing, each edge named by its
/// state; no edge is disabled, since the enabled transitions are not known;
/// the legend lists the four marks in use and no other; no mark is bound.
#[test]
fn known_marks_are_written_and_listed_in_the_legend() {
    let files = render(&model());
    let page = file(&files, "marks.html");
    assert_eq!(page.matches("<svg").count(), 1, "one graph");
    assert!(
        tag(page, "data-node=\"Active\"").contains("class=\"ui-node ui-current\""),
        "{}",
        tag(page, "data-node=\"Active\"")
    );
    let open = tag(page, "data-transitions=\"0\"");
    assert!(open.contains("class=\"ui-edge ui-taken\"") && open.contains("aria-current=\"true\""));
    let loop_ = tag(page, "data-transitions=\"1 2 3 4 5 6 7\"");
    assert!(loop_.contains("class=\"ui-edge ui-maybe\""), "{loop_}");
    assert!(loop_.contains(
        "aria-label=\"Active to Active: rename, note, tag, untag, assign, schedule, estimate, may \
         be enabled\""
    ));
    let gone = tag(page, "data-transitions=\"10\"");
    assert!(gone.contains("class=\"ui-edge ui-failing\""), "{gone}");
    assert!(gone.contains("aria-label=\"Active to Deleted: delete, guard failed\""));
    let done = tag(page, "data-transitions=\"11\"");
    assert!(
        done.contains("class=\"ui-edge\"")
            && done.contains("aria-label=\"Done to Deleted: delete\"")
    );
    assert!(
        !page.contains("aria-disabled"),
        "no enabled transitions are known"
    );
    assert!(!page.contains("data-name-"), "no state is set at run time");
    assert!(page.contains(
        "<ul class=\"ui-graph-legend\"><li class=\"ui-key\" data-mark=\"current\"><span \
         aria-hidden=\"true\" class=\"ui-key-sample\"></span>current state</li><li \
         class=\"ui-key\" data-mark=\"taken\"><span aria-hidden=\"true\" \
         class=\"ui-key-sample\"></span>last step</li><li class=\"ui-key\" \
         data-mark=\"maybe\"><span aria-hidden=\"true\" class=\"ui-key-sample\"></span>may be \
         enabled</li><li class=\"ui-key\" data-mark=\"failing\"><span aria-hidden=\"true\" \
         class=\"ui-key-sample\"></span>guard failed</li></ul>"
    ));
    assert!(
        !page.contains("data-mark=\"enabled\""),
        "enabled is left out"
    );
    assert!(!page.contains("\"marks\":{"), "no mark is live");
}

/// Two marks of an edge's state known when the page is built that share a
/// transition are refused by name (D168): the failing guards bound to the
/// loop's transitions, which are undecided.
#[test]
fn two_state_marks_that_share_a_transition_are_refused() {
    let model = edited(
        "fixtures/marks/Marks.spec",
        &[
            (
                "expression = \"b.transitions\"",
                "expression = \"a.transitions\"",
            ),
            (
                "dependencies = [\"b.transitions\"]",
                "dependencies = [\"a.transitions\"]",
            ),
        ],
    );
    let r = ui_web::render_with(&model, &on_marks()).expect_err("a shared transition");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(
        r.message
            .contains("the transition 1 is in both the marks `maybe` and `failing` of a Graph")
            && r.message.contains("D168"),
        "{}",
        r.message
    );
}

/// A state mark known when the page is built is the indices of transitions:
/// a text is refused by name, as the other marks are (D166, D168).
#[test]
fn a_state_mark_of_another_kind_is_refused() {
    let model = edited(
        "fixtures/marks/Marks.spec",
        &[
            ("expression = \"a.transitions\"", "expression = \"a.from\""),
            (
                "dependencies = [\"a.transitions\"]",
                "dependencies = [\"a.from\"]",
            ),
        ],
    );
    let r = ui_web::render_with(&model, &on_marks()).expect_err("a text as the maybe mark");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(
        r.message
            .contains("argument `maybe` of MachineGraph: a Text is no List<Natural>"),
        "{}",
        r.message
    );
}

/// A graph that binds the mark `maybe` needs the message that names an edge
/// in that state, and the legend's text of each mark it binds.
#[test]
fn a_bound_mark_needs_its_messages() {
    for (message, attribute) in [
        ("kitMachineGraph_n0_maybeMessage", "maybeMessage"),
        (
            "kitMachineGraph_n0_legendFailingMessage",
            "legendFailingMessage",
        ),
    ] {
        let model = checked(&|name, t| {
            if name.ends_with("kit/MachineGraph.spec") {
                t.replace(&format!(", {message}"), "")
            } else {
                t
            }
        })
        .unwrap_or_else(|e| panic!("{e:#?}"));
        let r = ui_web::render_with(&model, &on_marks()).expect_err("a message left out");
        assert_eq!(r.code, ui_web::INVALID);
        assert!(
            r.message.contains(&format!("(`{attribute}`)")),
            "{}",
            r.message
        );
    }
}

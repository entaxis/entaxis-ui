//! The writer over the synthetic machine page (records/console-design.md D121
//! to D125): the screen writers/fixtures/jsx/machine/Machines.jsx as the
//! reader writes it (writers/fixtures/machine, captured from the reader),
//! the kit's units of writers/fixtures/kit, and the screen's page and
//! transport beside the screen. Its service's Article has five states, a
//! self-loop and two parallel edges; the page draws its graph when it is
//! built, placed by ui-layout, and binds the marks to the simulation its
//! Query reads. The output is held byte for byte to
//! tests/golden/machine-page/ and also written to
//! build/writers/ui-web/machine-page/ for review; the browser test serves it.
//! `UI_WEB_BLESS=1` writes the golden file anew.

mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

/// The route table of the machine service's build: the default table of
/// its `Api` for Article, as `spec routes --default --build machine` prints
/// it, on which the page is built (records/console-design.md D160): the
/// page's service types are the types the table's targets name.
const ROUTES: &str = "spec 0.1

machine : Build {
    sources = [\"transport.spec\"]
}

articleList : Route {
    build = machine
    method = GET
    path = \"/api/articles\"
    target = \"list Article\"
}

articleShow : Route {
    build = machine
    method = GET
    path = \"/api/articles/{id}\"
    target = \"show Article\"
}

articleFire : Route {
    build = machine
    method = POST
    path = \"/api/articles/{id}/{event}\"
    target = \"fire Article\"
}

articleAsk : Route {
    build = machine
    method = GET
    path = \"/api/articles/{id}/queries/{query}\"
    target = \"ask Article\"
}

articleAskBody : Route {
    build = machine
    method = POST
    path = \"/api/articles/{id}/queries/{query}\"
    target = \"ask Article\"
}
";

/// The page's build on [`ROUTES`].
fn on_machine() -> ui_web::Options {
    ui_web::Options {
        routes: Some(common::table_of(
            &[("routes.spec".into(), ROUTES.into())],
            "machine",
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

/// The checked model of the machine page's sources, each text through
/// `edit` (name, text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/machine"));
    names.extend(spec_files("writers/fixtures/jsx/machine"));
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

/// The sources with `from` replaced by `to` in the file whose name ends with
/// `file`, which holds it.
fn edited(file: &str, from: &str, to: &str) -> Model {
    checked(&|name, t| {
        if name.ends_with(file) {
            assert!(t.contains(from), "{file} holds {from}");
            t.replace(from, to)
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

fn render(model: &Model) -> Vec<WrittenFile> {
    ui_web::render_with(model, &on_machine())
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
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

/// The binding that marks a graph.
fn marks(page: &str) -> Json {
    let program = live(page);
    let found: Vec<&Json> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("marks").is_some())
        .collect();
    assert_eq!(found.len(), 1, "one graph's marks");
    found[0]["marks"].clone()
}

#[test]
fn the_machine_page_renders_its_graph() {
    let files = render(&checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}")));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "machines.html",
            "app.css",
            "app.js",
            "routes.json",
            "machines.sourcemap.json"
        ]
    );
    let out = root().join("build/writers/ui-web/machine-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/machine-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("machines.html"), file(&files, "machines.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("machines.html"))
        .unwrap_or_else(|e| panic!("golden machines.html: {e}"));
    assert!(
        file(&files, "machines.html") == expected,
        "machines.html differs from tests/golden/machine-page; see build/writers/ui-web/machine-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// The graph is drawn inside the Query's template: five nodes by their ids,
/// six edges by their transitions (the self-loop and the two parallel edges
/// among them), each named by the kit's messages; the marks are the
/// simulation's, bound for the runtime.
#[test]
fn the_graph_is_drawn_and_its_marks_are_live() {
    let files = render(&checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}")));
    let page = file(&files, "machines.html");
    let template = page.find("<template").expect("the Query's template");
    let svg = page.find("<svg").expect("the drawing");
    assert!(template < svg, "the drawing is the Query's content");
    for id in ["Draft", "Review", "Approved", "Published", "Archived"] {
        assert_eq!(
            page.matches(&format!("data-node=\"{id}\"")).count(),
            1,
            "{id}"
        );
    }
    for t in ["0", "1", "2", "3", "4", "5 6"] {
        assert_eq!(
            page.matches(&format!("data-transitions=\"{t}\"")).count(),
            1,
            "{t}"
        );
    }
    assert!(page.contains("aria-label=\"Draft, initial\""));
    assert!(page.contains("aria-label=\"Review to Review: comment\""));
    assert!(page.contains("aria-label=\"Published to Archived: archive, retire\""));
    assert!(page.contains("class=\"ui-graph kit-graph\" role=\"group\""));
    assert!(
        !page.contains("ui-current"),
        "no mark is known when the page is built"
    );
    let m = marks(page);
    let scope = m["current"]["p"][0].clone();
    assert_eq!(m["current"], json!({ "p": [scope, "data", "state"] }));
    assert_eq!(m["enabled"], json!({ "p": [scope, "data", "enabled"] }));
    assert_eq!(m["taken"], json!({ "p": [scope, "data", "taken"] }));
    assert_eq!(m["maybe"], json!({ "p": [scope, "data", "maybe"] }));
    assert_eq!(m["failing"], json!({ "p": [scope, "data", "failing"] }));
    // The edges take their state at run time, so each holds the names of
    // the states the graph binds (D168); the legend lists the five marks,
    // each hidden until the runtime finds one carried.
    assert!(page.contains(
        "data-name-failing=\"Review to Review: comment, guard failed\" data-name-maybe=\"Review \
         to Review: comment, may be enabled\""
    ));
    assert_eq!(page.matches("data-name-maybe=").count(), 6);
    for mark in ["current", "enabled", "taken", "maybe", "failing"] {
        assert!(
            page.contains(&format!("data-mark=\"{mark}\" hidden>")),
            "{mark}"
        );
    }
}

/// A state mark known when the page is built is the indices of transitions
/// (D168): the list of the graph's edges, records, is refused by name.
#[test]
fn a_state_mark_of_records_is_refused() {
    let model = checked(&|name, t| {
        if name.ends_with("fixtures/machine/Machines.spec") {
            t.replace(
                "expression = \"sim.data.failing\"",
                "expression = \"t.graph.edges\"",
            )
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"));
    let r = ui_web::render_with(&model, &on_machine()).expect_err("a list of edges as a mark");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(
        r.message
            .contains("argument `failing` of MachineGraph: an item: a ui::GraphEdge is no Natural"),
        "{}",
        r.message
    );
}

/// A mark known when the page is built is written, and only the live marks
/// are bound.
#[test]
fn a_known_mark_is_written() {
    let model = edited(
        "fixtures/machine/Machines.spec",
        "expression = \"sim.data.state\"",
        "expression = \"\\\"Review\\\"\"",
    );
    let files = render(&model);
    let page = file(&files, "machines.html");
    assert!(page.contains(
        "aria-current=\"step\" aria-label=\"Review\" class=\"ui-node ui-current\" \
         data-node=\"Review\" role=\"graphics-symbol\""
    ));
    let m = marks(page);
    assert!(m.get("current").is_none() && m.get("enabled").is_some());
}

/// A graph known only at run time needs ui-layout's wasm module beside the
/// runtime (D125): a writer that does not carry it refuses such a graph by
/// name (D165).
#[test]
fn a_live_graph_is_refused_by_name() {
    let model = checked(&|name, t| {
        if name.ends_with("jsx/machine/transport.spec") {
            t.replace(
                "    taken : Option<Natural>\n",
                "    taken : Option<Natural>\n    graph : Option<ui::StateGraph>\n",
            )
        } else if name.ends_with("fixtures/machine/Machines.spec") {
            t.replace(
                "expression = \"t.graph\"",
                "expression = \"sim.data.graph\"",
            )
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"));
    let r = ui_web::render_with(&model, &on_machine()).expect_err("a live graph is refused");
    assert_eq!(r.code, ui_web::UNSUPPORTED);
    assert!(
        r.message.contains("a state graph known only at run time")
            && r.message.contains("graph.wasm")
            && r.message.contains("D125")
            && r.message.contains("D165"),
        "{}",
        r.message
    );
}

/// A writer that carries ui-layout's wasm module answers it only beside a
/// page that draws a graph known at run time alone: the machine page draws
/// its graphs when it is built, so nothing joins its files (D165).
#[test]
fn a_graph_known_when_built_ships_no_layout_module() {
    let options = ui_web::Options {
        layout: Some(ui_web::LayoutModule {
            glue: "export async function init(source) {}\n",
            wasm: b"\0asm\x01\0\0\0",
        }),
        ..on_machine()
    };
    let model = checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}"));
    let files = ui_web::render_with(&model, &options)
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "machines.html",
            "app.css",
            "app.js",
            "routes.json",
            "machines.sourcemap.json"
        ]
    );
}

/// The layout library refuses a grid whose node labels need a pitch above
/// 112 units (0.6.x `graph_limits`, reason `pitch-limit`), by name.
#[test]
fn an_unsupported_graph_is_refused_by_its_reason() {
    let model = checked(&|name, t| {
        if name.ends_with("jsx/machine/transport.spec") {
            t.replace("Published", "PublishedEverywhere")
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"));
    let r = ui_web::render_with(&model, &on_machine()).expect_err("a pitch above 112 is refused");
    assert_eq!(r.code, ui_web::UNSUPPORTED);
    assert!(r.message.contains("(pitch-limit)"), "{}", r.message);
}

/// The IR decides that a Graph names its nodes, its initial node and its
/// edges: a Diagram without one of the three messages does not check.
#[test]
fn a_diagram_names_its_nodes_and_edges() {
    let errors = checked(&|name, t| {
        if name.ends_with("kit/MachineGraph.spec") {
            t.replace(", kitMachineGraph_n0_edgeMessage, ", ", ")
        } else {
            t
        }
    })
    .expect_err("a Diagram without its edge message");
    assert!(!errors.is_empty());
}

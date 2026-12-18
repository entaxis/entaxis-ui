//! The writer over the synthetic live graph page (records/console-design.md
//! D125): the screen writers/fixtures/jsx/livegraph/Live.jsx as the reader
//! writes it (writers/fixtures/livegraph, captured from the reader), the
//! kit's units of writers/fixtures/kit, and the screen's page and transport
//! beside the screen. Its graph is known at run time alone, from the
//! simulation its Query reads: for a writer that carries ui-layout's wasm
//! module (`ui_web::LayoutModule`, D165) the page holds an empty SVG bound as
//! `graph`, the template of the parts the runtime clones and the paragraph
//! that says why the graph is not drawn, and the module and its glue lie
//! beside it; without the module it is refused by name. The output is held
//! byte for byte to tests/golden/livegraph-page/ and also written to
//! build/writers/ui-web/livegraph-page/ for review; the browser test serves
//! it. `UI_WEB_BLESS=1` writes the golden file anew.

mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;
use ui_web::{LayoutModule, Options};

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

/// The checked model of the live graph page's sources, each text through
/// `edit` (name, text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/livegraph"));
    names.extend(spec_files("writers/fixtures/jsx/livegraph"));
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

/// A stand-in of ui-layout's wasm module and its glue: the writer answers
/// the bytes it carries as they are, whatever they hold. spec-ui's test holds
/// the module spec-ui builds in (writers/spec-ui/tests/protocol.rs).
const MODULE: LayoutModule = LayoutModule {
    glue: "export async function init(source) {}\n",
    wasm: b"\0asm\x01\0\0\0",
};

/// The options of a writer that carries [`MODULE`].
fn carrying() -> Options {
    Options {
        layout: Some(MODULE),
        ..Options::default()
    }
}

fn render(model: &Model) -> Vec<WrittenFile> {
    ui_web::render_with(model, &carrying()).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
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

/// The binding of the graph's SVG.
fn graph_binding(page: &str) -> Json {
    let program = live(page);
    let found: Vec<&Json> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("graph").is_some())
        .collect();
    assert_eq!(found.len(), 1, "one live graph");
    found[0].clone()
}

/// The live page, and beside it the module and its glue the writer carries:
/// the glue a text file, the module a binary one, each as it is (D165).
#[test]
fn the_live_page_is_written_with_the_layout_module_beside_it() {
    let files = render(&model());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        ["live.html", "app.css", "app.js", "graph.mjs", "graph.wasm"]
    );
    let glue = files
        .iter()
        .find(|f| f.path() == "graph.mjs")
        .expect("the glue");
    assert_eq!(glue.text(), Some(MODULE.glue));
    let wasm = files
        .iter()
        .find(|f| f.path() == "graph.wasm")
        .expect("the module");
    assert!(matches!(wasm, WrittenFile::Bytes(_)), "a binary file");
    assert_eq!(wasm.bytes(), MODULE.wasm);
    let out = root().join("build/writers/ui-web/livegraph-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/livegraph-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("live.html"), file(&files, "live.html")).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("live.html"))
        .unwrap_or_else(|e| panic!("golden live.html: {e}"));
    assert!(
        file(&files, "live.html") == expected,
        "live.html differs from tests/golden/livegraph-page; see build/writers/ui-web/livegraph-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// The page holds no geometry: an empty SVG of the drawing's face with its
/// three groups, bound to the simulation's graph with the kit's four messages
/// as parts and the labels' line height, the live marks beside it; a template
/// of the parts the runtime clones; and a hidden paragraph for the reason.
#[test]
fn the_graph_is_bound_and_its_parts_are_a_template() {
    let files = render(&model());
    let page = file(&files, "live.html");
    let svg = &page[page.find("<svg").expect("the SVG")..];
    let svg = &svg[..svg.find("</svg>").expect("its end")];
    assert!(
        svg.contains("<defs></defs><g class=\"ui-nodes\"></g><g class=\"ui-edges\"></g>"),
        "{svg}"
    );
    assert!(!svg.contains("viewBox") && !svg.contains("data-node"));
    assert!(page.contains(
        "<template class=\"ui-graph-parts\"><svg><marker markerUnits=\"strokeWidth\" \
         orient=\"auto\" refX=\"10\" refY=\"5\" viewBox=\"0 0 10 10\"><path d=\"M 0 0 L 10 5 L 0 \
         10 z\"></path></marker><g class=\"ui-node\" role=\"graphics-symbol\"><circle></circle>\
         <text></text></g><g class=\"ui-edge\" role=\"graphics-symbol\"><path></path><text></text>\
         </g><tspan></tspan></svg></template>"
    ));
    assert!(page.contains("<p class=\"ui-graph-fault\" role=\"alert\" hidden></p>"));
    let b = graph_binding(page);
    let scope = b["graph"]["value"]["p"][0].clone();
    assert_eq!(
        b["graph"]["value"],
        json!({ "p": [scope, "data", "graph"] })
    );
    assert_eq!(b["graph"]["line"], json!(14));
    assert_eq!(
        b["graph"]["messages"],
        json!({
            "node": [{ "ph": "id" }],
            "initial": [{ "ph": "id" }, ", initial"],
            "edge": [{ "ph": "from" }, " to ", { "ph": "to" }, ": ", { "ph": "labels" }],
            "layout": ["The diagram cannot be drawn: ", { "ph": "detail" }],
        })
    );
    assert_eq!(
        b["marks"]["current"],
        json!({ "p": [scope, "data", "state"] })
    );
    assert_eq!(
        b["marks"]["enabled"],
        json!({ "p": [scope, "data", "enabled"] })
    );
    assert_eq!(
        b["marks"]["taken"],
        json!({ "p": [scope, "data", "taken"] })
    );
}

/// A writer that does not carry the module, `write` among them, answers
/// nothing beside the pages: a graph known at run time alone is refused by
/// name, and so it is in a single file, which is the page alone (D165).
#[test]
fn without_the_layout_module_a_live_graph_is_refused() {
    let single = Options {
        output: ui_web::Output::SingleFile,
        ..carrying()
    };
    for options in [Options::default(), single] {
        let r = ui_web::render_with(&model(), &options).expect_err("a live graph is refused");
        assert_eq!(r.code, ui_web::UNSUPPORTED);
        assert!(
            r.message.contains("graph.wasm")
                && r.message.contains("graph.mjs")
                && r.message.contains("spec-ui builds them in")
                && r.message.contains("D125")
                && r.message.contains("D165"),
            "{}",
            r.message
        );
    }
}

/// A graph known at run time alone needs the message that says why it is
/// not drawn, and its marks are live.
#[test]
fn a_live_graph_needs_its_layout_message_and_live_marks() {
    let model = edited(
        "kit/MachineGraph.spec",
        ", kitMachineGraph_n0_layoutMessage]",
        "]",
    );
    let r = ui_web::render_with(&model, &carrying()).expect_err("no layout message");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(r.message.contains("(`layoutMessage`)"), "{}", r.message);
    let model = edited(
        "fixtures/livegraph/Live.spec",
        "expression = \"sim.data.state\"",
        "expression = \"\\\"Draft\\\"\"",
    );
    let r = ui_web::render_with(&model, &carrying()).expect_err("a known mark");
    assert_eq!(r.code, ui_web::UNSUPPORTED);
    assert!(r.message.contains("the mark `current`"), "{}", r.message);
}

/// The layout module's files are the front end's: no route of the table
/// the pages call takes their paths (front-end-route, spec docs/routes.md
/// §3.1).
#[test]
fn the_layout_module_is_a_file_of_the_front_end() {
    assert_eq!(ui_web::LAYOUT_MODULE, "graph.mjs");
    assert_eq!(ui_web::LAYOUT_WASM, "graph.wasm");
    for path in ["/graph.wasm", "/graph.mjs"] {
        let unit = format!(
            "spec 0.1\n\nservice : Build {{\n    sources = [\"live.spec\"]\n}}\n\n\
             moduleRoute : Route {{\n    build = service\n    method = GET\n    path = \"{path}\"\n    \
             target = \"list Article\"\n}}\n"
        );
        let options = Options {
            routes: Some(common::table_of(
                &[("routes.spec".into(), unit)],
                "service",
                &[],
            )),
            ..carrying()
        };
        let r = ui_web::render_with(&model(), &options).expect_err("the route is refused");
        assert_eq!(r.code, "front-end-route", "{}", r.message);
        assert!(r.message.contains(path), "{}", r.message);
    }
}

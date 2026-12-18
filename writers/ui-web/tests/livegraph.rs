//! The writer over the synthetic live graph pages (records/console-design.md
//! D125, D166, D167): the screens writers/fixtures/jsx/livegraph/Live.jsx,
//! Current.jsx and Hidden.jsx as the reader writes them
//! (writers/fixtures/livegraph, captured from the reader), the kit's units of
//! writers/fixtures/kit, and the screens' pages and transport beside them.
//! Their graph is known at run
//! time alone, from the simulation their Query reads: for a writer that
//! carries ui-layout's wasm module (`ui_web::LayoutModule`, D165) a page
//! holds an empty SVG bound as `graph`, the template of the parts the
//! runtime clones and the paragraph that says why the graph is not drawn,
//! and the module and its glue lie beside it; without the module it is
//! refused by name. Live.jsx binds every mark, Current.jsx the current node
//! alone, and Hidden.jsx draws the graph in the second panel of segmented
//! tabs and in a disclosure. The output is held byte for byte to
//! tests/golden/livegraph-page/
//! and also written to build/writers/ui-web/livegraph-page/ for review; the
//! browser test serves it. `UI_WEB_BLESS=1` writes the golden files anew.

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
    edited_all(file, &[(from, to)])
}

/// The sources with each `from` of `edits` replaced by its `to` in the file
/// whose name ends with `file`, which holds each.
fn edited_all(file: &str, edits: &[(&str, &str)]) -> Model {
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

/// A stand-in of ui-layout's wasm module and its glue: the writer answers
/// the bytes it carries as they are, whatever they hold. spec-ui's test holds
/// the module spec-ui builds in (writers/spec-ui/tests/protocol.rs).
const MODULE: LayoutModule = LayoutModule {
    glue: "export async function init(source) {}\n",
    wasm: b"\0asm\x01\0\0\0",
};

/// The pages, in the order the writer answers them: Live.jsx's, every mark
/// bound, Current.jsx's, the current node's alone (D166), and Hidden.jsx's,
/// the graph in a tab's second panel and in a disclosure (D167).
const PAGES: [&str; 3] = ["live.html", "current.html", "hidden.html"];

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

/// The live pages, and beside them the module and its glue the writer
/// carries, once: the glue a text file, the module a binary one, each as it
/// is (D165).
#[test]
fn the_live_page_is_written_with_the_layout_module_beside_it() {
    let files = render(&model());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            PAGES[0],
            PAGES[1],
            PAGES[2],
            "app.css",
            "app.js",
            "graph.mjs",
            "graph.wasm",
            "live.sourcemap.json",
            "current.sourcemap.json",
            "hidden.sourcemap.json"
        ]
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
    for page in PAGES {
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::create_dir_all(&golden).expect("the golden directory");
            std::fs::write(golden.join(page), file(&files, page)).expect("a golden file");
        }
        let expected = std::fs::read_to_string(golden.join(page))
            .unwrap_or_else(|e| panic!("golden {page}: {e}"));
        assert!(
            file(&files, page) == expected,
            "{page} differs from tests/golden/livegraph-page; see build/writers/ui-web/livegraph-page"
        );
    }
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
    // Each page's source map holds it (D180).
    assert_eq!(common::assert_sourcemaps(&files, &model()).len(), 3);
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
            "maybe": [
                { "ph": "from" }, " to ", { "ph": "to" }, ": ", { "ph": "labels" },
                ", may be enabled"
            ],
            "failing": [
                { "ph": "from" }, " to ", { "ph": "to" }, ": ", { "ph": "labels" },
                ", guard failed"
            ],
            "layout": ["The diagram cannot be drawn: ", { "ph": "detail" }],
        })
    );
    for (mark, field) in [
        ("current", "state"),
        ("enabled", "enabled"),
        ("taken", "taken"),
        ("maybe", "maybe"),
        ("failing", "failing"),
    ] {
        assert_eq!(
            b["marks"][mark],
            json!({ "p": [scope, "data", field] }),
            "{mark}"
        );
    }
    // The legend lists the five marks, each hidden until the runtime finds
    // a node or an edge that carries it (D168).
    assert!(page.contains(
        "<ul class=\"ui-graph-legend\" hidden><li class=\"ui-key\" data-mark=\"current\" \
         hidden><span aria-hidden=\"true\" class=\"ui-key-sample\"></span>current state</li>"
    ));
    for mark in ["current", "enabled", "taken", "maybe", "failing"] {
        assert!(
            page.contains(&format!("data-mark=\"{mark}\" hidden>")),
            "{mark}"
        );
    }
}

/// Hidden.jsx's page holds the graph twice, each SVG bound as `graph` with
/// its current node: in the panel of the second Tab of SegmentedTabs, which
/// the style sheet hides while the first is shown, no Tab being checked in a
/// live place, and in a closed disclosure (D167). The runtime draws each
/// when it is rendered.
#[test]
fn the_hidden_page_holds_the_graph_in_a_tab_and_in_a_disclosure() {
    let files = render(&model());
    let page = file(&files, "hidden.html");
    let program = live(page);
    let graphs: Vec<&Json> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("graph").is_some())
        .collect();
    assert_eq!(graphs.len(), 2, "two live graphs");
    for b in graphs {
        let scope = b["graph"]["value"]["p"][0].clone();
        assert_eq!(
            b["graph"]["value"],
            json!({ "p": [scope, "data", "graph"] })
        );
        assert_eq!(
            b["marks"],
            json!({ "current": { "p": [scope, "data", "state"] } })
        );
    }
    let tab = page
        .find("<label for=\"hidden.sim.views.machine-tab\">Machine</label><div class=\"ui-panel\">")
        .expect("the second tab's panel");
    let in_tab = page
        .find("<div id=\"hidden.sim.views.machine.tab-graph\" aria-label=\"Article in a tab\"")
        .expect("the graph in the tab");
    let details = page
        .find("<details id=\"hidden.sim.more\"")
        .expect("the disclosure");
    let in_details = page
        .find("<div id=\"hidden.sim.more.disclosure-graph\" aria-label=\"Article in a disclosure\"")
        .expect("the graph in the disclosure");
    assert!(tab < in_tab && in_tab < details && details < in_details);
    assert!(
        !page[details..in_details].contains(" open"),
        "a closed disclosure"
    );
    let tabs = page
        .find("<fieldset id=\"hidden.sim.views\"")
        .expect("the tabs");
    assert!(tabs < tab && tab < details);
    assert!(
        !page[tabs..details].contains(" checked"),
        "no tab checked in a live place"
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
/// not drawn.
#[test]
fn a_live_graph_needs_its_layout_message() {
    let model = edited(
        "kit/MachineGraph.spec",
        ", kitMachineGraph_n0_layoutMessage,",
        ",",
    );
    let r = ui_web::render_with(&model, &carrying()).expect_err("no layout message");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(r.message.contains("(`layoutMessage`)"), "{}", r.message);
}

/// A mark the call leaves out is known to be absent, so it is no mark of a
/// graph known at run time alone, as of a drawn one (D126, D166): the kit
/// passes it on to the Graph all the same. Current.jsx binds the current
/// node alone, and the runtime touches no edge; with `current` left out too
/// the graph binds no mark.
#[test]
fn a_mark_left_out_of_a_live_graph_is_no_mark() {
    let files = render(&model());
    let page = file(&files, "current.html");
    let b = graph_binding(page);
    let scope = b["graph"]["value"]["p"][0].clone();
    assert_eq!(
        b["marks"],
        json!({ "current": { "p": [scope, "data", "state"] } })
    );
    let model = edited(
        "fixtures/livegraph/Current.spec",
        ", current_n6_a_current]",
        "]",
    );
    let files = render(&model);
    let b = graph_binding(file(&files, "current.html"));
    assert!(b.get("marks").is_none(), "{b}");
    assert!(b.get("graph").is_some(), "{b}");
}

/// A mark known when the page is built, of a graph known at run time alone,
/// is checked as a drawn graph's and bound as the literal the runtime
/// applies once the graph is drawn, beside the live marks (D166); one of
/// the wrong kind is refused as on a drawn graph.
#[test]
fn a_known_mark_of_a_live_graph_is_applied_when_it_is_drawn() {
    let model = edited_all(
        "fixtures/livegraph/Live.spec",
        &[
            (
                "expression = \"sim.data.state\"",
                "expression = \"\\\"Draft\\\"\"",
            ),
            ("expression = \"sim.data.taken\"", "expression = \"3\""),
        ],
    );
    let files = render(&model);
    let b = graph_binding(file(&files, "live.html"));
    let scope = b["graph"]["value"]["p"][0].clone();
    assert_eq!(
        b["marks"],
        json!({
            "current": { "v": "Draft" },
            "enabled": { "p": [scope, "data", "enabled"] },
            "taken": { "n": "3" },
            "maybe": { "p": [scope, "data", "maybe"] },
            "failing": { "p": [scope, "data", "failing"] },
        })
    );
    let model = edited(
        "fixtures/livegraph/Live.spec",
        "expression = \"sim.data.taken\"",
        "expression = \"\\\"first\\\"\"",
    );
    let r = ui_web::render_with(&model, &carrying()).expect_err("a text as the taken mark");
    assert_eq!(r.code, ui_web::INVALID);
    assert!(
        r.message.contains("the mark `taken` of a Graph is")
            && r.message.contains("the index of a transition, a Natural"),
        "{}",
        r.message
    );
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

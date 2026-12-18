//! The lowering of documents (records/console-design.md D70): documents of
//! the catalog contract `contracts::document`, checked with the contract of
//! the spec revision Cargo.lock pins and with `.model/`, the IR, rendered by
//! ui-web. The contract and its scenario `spec/contracts/scenarios/
//! document.spec` are read from the dependency's checkout, never copied; the
//! documents of writers/fixtures/documents are authored contract instances.
//! The tables and lists of Tabled and Listed implementations are the blocks
//! spec-document expands (D82): the scenario's, in its `test` block, with
//! the phase `test` active, and the catalog fixture's, in a build block.
//! Each page is held byte for byte to its golden page under tests/golden
//! (`document-lowered/` for the scenario, `document-expanded/` for it with
//! its tests, `documents/` for the fixtures), which `UI_WEB_BLESS=1` writes
//! anew from the writer's output; the pages
//! are also written to build/writers/ui-web/ for review, and the browser
//! test serves the golden pages. Every refusal class has its case: the
//! lowering refuses by name, at the instance's span, and writes nothing.

mod common;

use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::OnceLock;

use spec_check::{Options, Phase, SourceFile, check_sources_with};
use spec_model::{Model, Value};
use spec_protocol::WrittenFile;
use ui_web::Refusal;

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(path: &Path) -> String {
    std::fs::read_to_string(path).unwrap_or_else(|e| panic!("{}: {e}", path.display()))
}

/// The checkout of the spec revision Cargo.lock pins, as Cargo fetched it
/// for `spec-model`: its catalog holds the contract and its scenario.
fn spec_checkout() -> &'static Path {
    static CHECKOUT: OnceLock<PathBuf> = OnceLock::new();
    CHECKOUT.get_or_init(|| {
        let cargo = std::env::var("CARGO").unwrap_or_else(|_| env!("CARGO").into());
        let out = Command::new(cargo)
            .args(["metadata", "--format-version", "1", "--locked", "--offline"])
            .arg("--manifest-path")
            .arg(root().join("writers/Cargo.toml"))
            .output()
            .expect("cargo metadata runs");
        assert!(
            out.status.success(),
            "cargo metadata: {}",
            String::from_utf8_lossy(&out.stderr)
        );
        let metadata: serde_json::Value =
            serde_json::from_slice(&out.stdout).expect("cargo metadata answers JSON");
        let manifest = metadata["packages"]
            .as_array()
            .expect("packages")
            .iter()
            .find(|p| p["name"] == "spec-model")
            .and_then(|p| p["manifest_path"].as_str())
            .expect("the package spec-model");
        // <checkout>/crates/model/Cargo.toml
        Path::new(manifest)
            .ancestors()
            .nth(3)
            .expect("the checkout")
            .to_path_buf()
    })
}

const CONTRACT: &str = "spec/contracts/document/document.spec";
const SCENARIO: &str = "spec/contracts/scenarios/document.spec";
const HANDBOOK: &str = "writers/fixtures/documents/handbook.spec";
const CATALOG: &str = "writers/fixtures/documents/catalog.spec";
const REPORT: &str = "writers/fixtures/documents/report.spec";

/// A source of the pinned spec checkout, named by its path there.
fn from_spec(rel: &str) -> SourceFile {
    SourceFile {
        name: rel.into(),
        text: text(&spec_checkout().join(rel)),
    }
}

/// A source of this repository, named by its path here.
fn from_here(rel: &str) -> SourceFile {
    SourceFile {
        name: rel.into(),
        text: text(&root().join(rel)),
    }
}

/// The `.spec` files of `.model/`, the IR.
fn ir() -> Vec<SourceFile> {
    let mut names: Vec<String> = std::fs::read_dir(root().join(".model"))
        .expect(".model")
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(".spec") && n != ".spec")
        .map(|n| format!(".model/{n}"))
        .collect();
    names.sort();
    names.iter().map(|n| from_here(n)).collect()
}

/// The model of `sources`, with `phases` active, or the errors of its
/// check.
fn checked(sources: &[SourceFile], phases: &[Phase]) -> Result<Model, Vec<String>> {
    let options = Options::active(phases.iter().copied(), Vec::<String>::new());
    let checked = check_sources_with(sources, &options);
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

/// The IR, the contract and `units` (name, text), checked with the phase
/// `build` active, as `spec build` checks them; or the errors.
fn documents_or_errors(units: &[(&str, &str)]) -> Result<Model, Vec<String>> {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    for (name, t) in units {
        sources.push(SourceFile {
            name: (*name).into(),
            text: (*t).into(),
        });
    }
    checked(&sources, &[Phase::Build])
}

fn documents(units: &[(&str, &str)]) -> Model {
    documents_or_errors(units).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of the contract's scenario.
fn scenario() -> Model {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    sources.push(from_spec(SCENARIO));
    checked(&sources, &[Phase::Build]).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of the contract's scenario with the phase `test` active, as
/// `spec test` checks it: the Tabled and Listed implementations of its
/// `test` block are in the model.
fn scenario_with_tests() -> Model {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    sources.push(from_spec(SCENARIO));
    checked(&sources, &[Phase::Test]).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of the handbook fixture.
fn handbook() -> Model {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    sources.push(from_here(HANDBOOK));
    checked(&sources, &[Phase::Build]).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of the catalog fixture, whose build block implements Tabled
/// and Listed.
fn catalog() -> Model {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    sources.push(from_here(CATALOG));
    checked(&sources, &[Phase::Build]).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of the report fixture, whose tables and lists hold data with
/// the characters a markup format reads.
fn report() -> Model {
    let mut sources = ir();
    sources.push(from_spec(CONTRACT));
    sources.push(from_here(REPORT));
    checked(&sources, &[Phase::Build]).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

fn render(model: &Model) -> Vec<WrittenFile> {
    ui_web::render(model).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn refused(what: &str, model: &Model) -> Refusal {
    match ui_web::render(model) {
        Ok(_) => panic!("{what}: written"),
        Err(r) => r,
    }
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The text of `page` between `open` and the next `close`.
fn between<'t>(page: &'t str, open: &str, close: &str) -> &'t str {
    let start = page.find(open).unwrap_or_else(|| panic!("no {open}")) + open.len();
    let end = start + page[start..].find(close).expect("its end");
    &page[start..end]
}

/// The page's HTML.
fn body(page: &str) -> &str {
    between(page, "<main id=\"ui-root\">", "</main>")
}

/// The live program the page holds.
fn live(page: &str) -> serde_json::Value {
    let json = between(
        page,
        "<script type=\"application/json\" id=\"ui-live\">",
        "</script>",
    );
    serde_json::from_str(json).expect("the live program is JSON")
}

/// Holds the pages `pages` of `files` to the golden pages of
/// tests/golden/`golden`, after writing every file to
/// build/writers/ui-web/`golden` for review; `UI_WEB_BLESS=1` writes the
/// golden pages anew. app.css is the console's, the kit's theme, and app.js
/// the runtime.
fn hold_to_golden(files: &[WrittenFile], golden: &str, pages: &[&str]) {
    let out = root().join("build/writers/ui-web").join(golden);
    for f in files {
        let path = out.join(f.path());
        std::fs::create_dir_all(path.parent().expect("a directory")).expect("the review directory");
        std::fs::write(path, f.bytes()).expect("a file written for review");
    }
    let dir = root().join("writers/ui-web/tests/golden").join(golden);
    for page in pages {
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            let path = dir.join(page);
            std::fs::create_dir_all(path.parent().expect("a directory"))
                .expect("the golden directory");
            std::fs::write(path, file(files, page)).expect("a golden file");
        }
        let expected = std::fs::read_to_string(dir.join(page))
            .unwrap_or_else(|e| panic!("golden {golden}/{page}: {e}"));
        assert!(
            file(files, page) == expected,
            "{page} differs from tests/golden/{golden}; see build/writers/ui-web/{golden}"
        );
    }
    let css = text(&root().join("writers/ui-web/tests/golden/console-kinds/app.css"));
    assert_eq!(file(files, "app.css"), css);
    assert_eq!(file(files, "app.js"), ui_web::RUNTIME);
}

const GUIDE: &str = "guides/getting-started.html";
const INDEX: &str = "handbook/index.html";
const RETURNS: &str = "handbook/shop/returns.html";
const CATALOG_PAGE: &str = "shop/catalog.html";
const REPORT_PAGE: &str = "report/data.html";

#[test]
fn the_contract_s_scenario_lowers_to_its_golden_page() {
    let m = scenario();
    // ui-web takes a model of documents that holds no ui::Page.
    assert!(m.instances.iter().all(|i| i.ty != "ui::Page"));
    let files = render(&m);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            GUIDE,
            "app.css",
            "app.js",
            "guides/getting-started.sourcemap.json"
        ]
    );
    hold_to_golden(&files, "document-lowered", &[GUIDE]);
}

/// The scenario's `test` block implements Tabled and Listed for Product in
/// the section `catalog`: with it active, the page gains the table and the
/// list that spec-document expands, and nothing else changes.
#[test]
fn the_contract_s_scenario_with_its_tests_expands_to_its_golden_page() {
    let m = scenario_with_tests();
    assert_eq!(m.impls.len(), 2);
    let files = render(&m);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            GUIDE,
            "app.css",
            "app.js",
            "guides/getting-started.sourcemap.json"
        ]
    );
    hold_to_golden(&files, "document-expanded", &[GUIDE]);
}

/// The catalog's four implementations in two sections, of fields of every
/// kind the expansion gives a text.
#[test]
fn the_catalog_expands_to_its_golden_page() {
    let files = render(&catalog());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            CATALOG_PAGE,
            "app.css",
            "app.js",
            "shop/catalog.sourcemap.json"
        ]
    );
    hold_to_golden(&files, "documents", &[CATALOG_PAGE]);
}

/// The report's authored table, its Tabled table and its Listed list hold
/// data with every character a markup format reads.
#[test]
fn the_report_renders_its_data_to_its_golden_page() {
    let files = render(&report());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            REPORT_PAGE,
            "app.css",
            "app.js",
            "report/data.sourcemap.json"
        ]
    );
    hold_to_golden(&files, "documents", &[REPORT_PAGE]);
}

#[test]
fn the_handbook_lowers_to_its_golden_pages() {
    let files = render(&handbook());
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            INDEX,
            RETURNS,
            "app.css",
            "app.js",
            "handbook/index.sourcemap.json",
            "handbook/shop/returns.sourcemap.json"
        ]
    );
    hold_to_golden(&files, "documents", &[INDEX, RETURNS]);
    // Each lowered page's source map holds it: an element the writer added
    // when it lowered a document names no node, and keeps the span of the
    // block it was lowered from (D180).
    let maps = common::assert_sourcemaps(&files, &handbook());
    assert_eq!(maps.len(), 2);
    for (_, map) in &maps {
        for e in map["elements"].as_array().expect("the elements") {
            assert!(e.get("node").is_none(), "{e}");
            assert!(e.get("span").is_some(), "{e}");
        }
    }
}

/// A lowered page is production content alone: no template, no binding, no
/// use; below the site's root directory its program holds the way up.
#[test]
fn a_lowered_page_is_static() {
    let files = render(&handbook());
    for (page, up) in [(INDEX, "../"), (RETURNS, "../../")] {
        let html = file(&files, page);
        assert!(!body(html).contains("<template"), "{html}");
        let p = live(html);
        assert_eq!(p["bindings"], serde_json::json!([]), "{page}");
        assert_eq!(p["uses"], serde_json::json!({}), "{page}");
        assert_eq!(p["root"], serde_json::json!(up), "{page}");
        assert!(html.contains(&format!("<link rel=\"stylesheet\" href=\"{up}app.css\">")));
        assert!(html.contains(&format!("<script type=\"module\" src=\"{up}app.js\">")));
    }
}

/// The title is level 1 and each section one level deeper than the section
/// that holds it, in the document's order, each heading its section's name
/// as its ID.
#[test]
fn headings_take_their_level_from_the_depth_of_their_section() {
    let files = render(&scenario());
    let page = body(file(&files, GUIDE));
    assert!(page.starts_with("<div id=\"guide\" class=\"Column\"><h1 id=\"guide.title\">"));
    let mut at = 0;
    for (level, id, name) in [
        (1, "title", "Getting started"),
        (2, "install", "Install"),
        (3, "notes", "Notes"),
        (2, "catalog", "Catalog"),
    ] {
        let tag = format!("<h{level} id=\"guide.{id}\">{name}</h{level}>");
        at += page[at..]
            .find(&tag)
            .unwrap_or_else(|| panic!("{tag} after byte {at}: {page}"))
            + tag.len();
    }
    let files = render(&handbook());
    let page = body(file(&files, RETURNS));
    let mut at = 0;
    for (level, id, name) in [
        (1, "title", "Returns"),
        (2, "accept", "Accepting a return"),
        (3, "refunds", "Refunds"),
        (4, "exceptions", "Exceptions"),
        (5, "perishables", "Perishables"),
        (6, "approvals", "Approvals"),
    ] {
        let tag = format!("<h{level} id=\"returns.{id}\">{name}</h{level}>");
        at += page[at..]
            .find(&tag)
            .unwrap_or_else(|| panic!("{tag} after byte {at}: {page}"))
            + tag.len();
    }
}

/// Each block kind is the element its decision names, each run of the
/// contract an inline form of the IR.
#[test]
fn blocks_and_runs_are_the_elements_and_inline_forms_of_the_ir() {
    let files = render(&scenario());
    let page = body(file(&files, GUIDE));
    for html in [
        // Paragraph: a Text of role Paragraph; runs Plain and Strong.
        "<p id=\"guide.intro\">A shop sells <strong>products</strong>; this guide installs it.</p>",
        // Numbered: an OrderedList of ListItems; a Code run.
        "<ol id=\"guide.steps\"><li id=\"guide.steps.1\">Download the release</li><li \
         id=\"guide.steps.2\">Run <code>shop serve</code></li></ol>",
        // Code: a Text of role Code with its language, its line feed kept.
        "<pre id=\"guide.serve\"><code class=\"language-sh\">shop serve --port 8080\n</code></pre>",
        // Quote, with a Link run to an external address.
        "<blockquote id=\"guide.note\">Read the <a href=\"https://example.org/shop/releases\" \
         rel=\"noopener\">release notes</a></blockquote>",
        // Bullets: an UnorderedList.
        "<ul id=\"guide.platforms\"><li id=\"guide.platforms.1\">Linux</li><li \
         id=\"guide.platforms.2\">macOS</li></ul>",
        // Table: its caption first, a header row of its columns, a row per
        // Row, an Emphasis run, and a cell without runs.
        "<table id=\"guide.support\"><caption id=\"guide.support.caption\">Support</caption><thead><tr \
         id=\"guide.support.head\"><th \
         id=\"guide.support.head.1\" scope=\"col\">Platform</th><th id=\"guide.support.head.2\" \
         scope=\"col\">Status</th></tr></thead><tbody><tr id=\"guide.support.linuxRow\"><td \
         id=\"guide.support.linuxRow.1\">Linux</td><td \
         id=\"guide.support.linuxRow.2\"><em>supported</em></td></tr><tr \
         id=\"guide.support.macosRow\"><td id=\"guide.support.macosRow.1\">macOS</td><td \
         id=\"guide.support.macosRow.2\"></td></tr></tbody></table>",
    ] {
        assert!(page.contains(html), "{html}\nin {page}");
    }
}

/// A link to a document of the site is named from the site's root
/// directory and written from the page's directory; an anchor of the page
/// stays as it is; a block shown twice takes an ID of its own each time.
#[test]
fn links_are_written_from_the_page_s_directory() {
    let files = render(&handbook());
    let index = body(file(&files, INDEX));
    for html in [
        "<a href=\"../handbook/shop/returns.html\">Returns</a>",
        "<a href=\"../handbook/shop/returns.html#returns.refunds\">Refunds</a>",
    ] {
        assert!(index.contains(html), "{html}\nin {index}");
    }
    let returns = body(file(&files, RETURNS));
    for html in [
        "<a href=\"../../handbook/index.html\">the handbook</a>",
        "<a href=\"#returns.refunds\">the refunds</a>",
        "<a href=\"https://example.org/consumer-rights\" rel=\"noopener\">consumer rights</a>",
        "<p id=\"returns.contact\">Ask the manager on duty when in doubt.</p>",
        "<p id=\"returns.contact-2\">Ask the manager on duty when in doubt.</p>",
    ] {
        assert!(returns.contains(html), "{html}\nin {returns}");
    }
}

// ---- Refusals ----------------------------------------------------------

/// Holds the refusal of `model` to `code`, at the span of the instance
/// `node` (`instance:serve`, `impl:… for …`), naming each of `parts`.
fn assert_refused(what: &str, model: &Model, code: &str, node: &str, parts: &[&str]) {
    let r = refused(what, model);
    assert_eq!(r.code, code, "{what}: {}", r.message);
    for part in parts {
        assert!(r.message.contains(part), "{what}: {part}: {}", r.message);
    }
    let span = model
        .spans
        .get(node)
        .unwrap_or_else(|| panic!("{what}: no span of {node}"));
    assert_eq!(r.span.as_ref(), Some(span), "{what}: {}", r.message);
}

/// `model` with the field `field` of its instance `name` set to `value`: a
/// model no checker gave, to hold the lowering's own refusal of a rule the
/// contract's checks decide.
fn with_value(mut model: Model, name: &str, field: &str, value: Value) -> Model {
    let i = model
        .instances
        .iter_mut()
        .find(|i| i.name == name)
        .unwrap_or_else(|| panic!("no instance {name}"));
    i.values.retain(|a| a.field != field);
    i.values.push(spec_model::Assignment {
        field: field.into(),
        value,
    });
    model
}

fn text_value(value: &str) -> Value {
    Value::Text {
        value: value.into(),
    }
}

fn refs(names: &[&str]) -> Value {
    Value::List {
        items: names
            .iter()
            .map(|n| Value::Ref { name: (*n).into() })
            .collect(),
    }
}

/// A unit of one document `doc` at the path `guide` titled "Guide", with
/// the declarations `more`.
fn unit(doc_fields: &str, more: &str) -> String {
    format!(
        "spec 0.1\n\nuse contracts::document::{{Block, Document, Listed, Row, Run, Section, \
         Tabled}}\n\ndoc : Document {{\n    path = \"guide\"\n    title = \"Guide\"\n{doc_fields}}}\n\n{more}"
    )
}

/// A unit whose document holds the block `block` (declared in `more`).
fn with_block(more: &str) -> String {
    unit("    blocks = [block]\n", more)
}

#[test]
fn a_section_below_level_6_is_refused() {
    let mut more = String::new();
    for n in 1..=6 {
        let sub = if n < 6 {
            format!("    sections = [s{}]\n", n + 1)
        } else {
            String::new()
        };
        more.push_str(&format!(
            "s{n} : Section {{\n    title = \"Level {}\"\n{sub}}}\n\n",
            n + 1
        ));
    }
    let m = documents(&[("doc.spec", &unit("    sections = [s1]\n", &more))]);
    assert_refused(
        "a section of level 7",
        &m,
        "ui-web-unsupported",
        "instance:s6",
        &[
            "contracts::document::Section `s6`",
            "a section of level 7 in the document `doc`",
            "levels 1 to 6",
        ],
    );
    // Level 6 is the deepest a page has.
    let five = more.replace("    sections = [s6]\n", "");
    let files = render(&documents(&[(
        "doc.spec",
        &unit("    sections = [s1]\n", &five),
    )]));
    assert!(file(&files, "guide.html").contains("<h6 id=\"doc.s5\">Level 6</h6>"));
}

#[test]
fn a_literal_holding_markup_characters_is_refused() {
    for c in ["*", "_", "`", "[", "<", "\\"] {
        let quoted = format!("{c}x{c}").replace('\\', "\\\\");
        let run = format!(
            "block : Block {{\n    text = [run]\n}}\n\nrun : Run {{\n    text = \"a {quoted} b\"\n}}\n"
        );
        let m = documents(&[("doc.spec", &with_block(&run))]);
        assert_refused(
            &format!("a run holding {c}"),
            &m,
            "ui-web-unsupported",
            "instance:run",
            &[
                "contracts::document::Run `run`",
                &format!("holds `{c}`"),
                "rather than guess its markup",
            ],
        );
    }
    // A title, a section's title and a column are literals too.
    let m = documents(&[(
        "doc.spec",
        &unit("", "").replace("\"Guide\"", "\"A *bold* guide\""),
    )]);
    assert_refused(
        "a title holding *",
        &m,
        "ui-web-unsupported",
        "instance:doc",
        &[
            "contracts::document::Document `doc`",
            "the title",
            "holds `*`",
        ],
    );
    let m = documents(&[(
        "doc.spec",
        &unit(
            "    sections = [s]\n",
            "s : Section {\n    title = \"Use [this]\"\n}\n",
        ),
    )]);
    assert_refused(
        "a section's title holding [",
        &m,
        "ui-web-unsupported",
        "instance:s",
        &["contracts::document::Section `s`", "holds `[`"],
    );
    let m = documents(&[(
        "doc.spec",
        &with_block("block : Block {\n    kind = Table\n    columns = [\"a_b\"]\n}\n"),
    )]);
    assert_refused(
        "a column holding _",
        &m,
        "ui-web-unsupported",
        "instance:block",
        &[
            "contracts::document::Block `block`",
            "the column \"a_b\"",
            "holds `_`",
        ],
    );
    let m = documents(&[(
        "doc.spec",
        &with_block(
            "block : Block {\n    kind = Table\n    columns = [\"A\"]\n    caption = \"See `this`\"\n}\n",
        ),
    )]);
    assert_refused(
        "a caption holding a backquote",
        &m,
        "ui-web-unsupported",
        "instance:block",
        &[
            "contracts::document::Block `block`",
            "the caption \"See `this`\"",
            "holds ```",
        ],
    );
}

/// A table's caption (spec 0359178, `Block.caption`) is a Caption, the
/// Table's first child; a table without one has none.
#[test]
fn a_table_s_caption_is_its_first_child() {
    let table = "block : Block {\n    kind = Table\n    columns = [\"A\"]\n    rows = [caption]\n    caption = \"Totals\"\n}\n\ncaption : Row {\n    cells = [[a]]\n}\n\na : Run {\n    text = \"a\"\n}\n";
    let files = render(&documents(&[("doc.spec", &with_block(table))]));
    let page = body(file(&files, "guide.html"));
    let html = "<table id=\"doc.block\"><caption id=\"doc.block.caption\">Totals</caption><thead><tr \
                id=\"doc.block.head\"><th id=\"doc.block.head.1\" \
                scope=\"col\">A</th></tr></thead><tbody><tr id=\"doc.block.caption-2\"><td \
                id=\"doc.block.caption-2.1\">a</td></tr></tbody></table>";
    assert!(page.contains(html), "{html}\nin {page}");
    let files = render(&documents(&[(
        "doc.spec",
        &with_block(&table.replace("    caption = \"Totals\"\n", "")),
    )]));
    let page = body(file(&files, "guide.html"));
    assert!(!page.contains("<caption"), "{page}");
}

/// A code block's text is verbatim code (D72): the characters a markup
/// format reads in prose are text there, escaped as any text. So is a table
/// cell's, which is data (D97). The same text as a Plain run in a
/// paragraph, a list item or a quote is still refused.
#[test]
fn a_code_block_s_text_is_verbatim_code_escaped_as_any_text() {
    let code = "<div class=\"a_b\">*x* [`y`] \\ z</div>\n";
    let run = format!("run : Run {{\n    text = {code:?}\n}}\n");
    let block = format!(
        "block : Block {{\n    kind = Code\n    text = [run]\n    language = \"html\"\n}}\n\n{run}"
    );
    let files = render(&documents(&[("doc.spec", &with_block(&block))]));
    let html = "<pre id=\"doc.block\"><code class=\"language-html\">&lt;div \
                class=&quot;a_b&quot;&gt;*x* [`y`] \\ z&lt;/div&gt;\n</code></pre>";
    let page = body(file(&files, "guide.html"));
    assert!(page.contains(html), "{html}\nin {page}");
    let table = format!(
        "block : Block {{\n    kind = Table\n    columns = [\"Code\"]\n    rows = [row]\n}}\n\nrow \
         : Row {{\n    cells = [[run]]\n}}\n\n{run}"
    );
    let files = render(&documents(&[("doc.spec", &with_block(&table))]));
    let html = "<td id=\"doc.block.row.1\">&lt;div class=&quot;a_b&quot;&gt;*x* [`y`] \\ \
                z&lt;/div&gt;\n</td>";
    let page = body(file(&files, "guide.html"));
    assert!(page.contains(html), "{html}\nin {page}");
    for (what, prose) in [
        ("a paragraph", "block : Block {\n    text = [run]\n}\n"),
        (
            "a list item",
            "block : Block {\n    kind = Bullets\n    items = [[run]]\n}\n",
        ),
        (
            "a quote",
            "block : Block {\n    kind = Quote\n    text = [run]\n}\n",
        ),
    ] {
        let m = documents(&[("doc.spec", &with_block(&format!("{prose}\n{run}")))]);
        assert_refused(
            &format!("the code's text in {what}"),
            &m,
            "ui-web-unsupported",
            "instance:run",
            &[
                "contracts::document::Run `run`",
                "holds `<`",
                "only code, a code block's text and a Code run's,",
            ],
        );
    }
}

/// A Code run's text in prose is verbatim code, as a code block's is
/// (D97): a paragraph, a list item and a quote write it as it is, escaped
/// as any text, around Plain runs that keep the markup rule. The same text
/// as a Plain run is refused, and so is a markup character in the Plain run
/// beside it.
#[test]
fn a_code_run_s_text_in_prose_is_verbatim_code_escaped_as_any_text() {
    let code =
        "CIR_SCHEDULE=\"*/5 * * * *\" run <in.txt >out.txt [--dry] `date` C:\\tmp && echo 'ok'";
    let escaped = "<code>CIR_SCHEDULE=&quot;*/5 * * * *&quot; run &lt;in.txt &gt;out.txt [--dry] \
                   `date` C:\\tmp &amp;&amp; echo &#39;ok&#39;</code>";
    let runs = |plain: &str, kind: &str| {
        format!(
            "set : Run {{\n    text = {plain:?}\n}}\n\nrun : Run {{\n    kind = {kind}\n    text = \
             {code:?}\n}}\n"
        )
    };
    for (what, block, open, close) in [
        (
            "a paragraph",
            "block : Block {\n    text = [set, run]\n}\n",
            "<p id=\"doc.block\">",
            "</p>",
        ),
        (
            "a list item",
            "block : Block {\n    kind = Bullets\n    items = [[set, run]]\n}\n",
            "<li id=\"doc.block.1\">",
            "</li>",
        ),
        (
            "a quote",
            "block : Block {\n    kind = Quote\n    text = [set, run]\n}\n",
            "<blockquote id=\"doc.block\">",
            "</blockquote>",
        ),
    ] {
        let m = documents(&[(
            "doc.spec",
            &with_block(&format!("{block}\n{}", runs("Set ", "Code"))),
        )]);
        let files = render(&m);
        let page = body(file(&files, "guide.html"));
        let html = format!("{open}Set {escaped}{close}");
        assert!(page.contains(&html), "{what}: {html}\nin {page}");
        let m = documents(&[(
            "doc.spec",
            &with_block(&format!("{block}\n{}", runs("Set ", "Plain"))),
        )]);
        assert_refused(
            &format!("the code as a Plain run in {what}"),
            &m,
            "ui-web-unsupported",
            "instance:run",
            &[
                "contracts::document::Run `run`",
                "holds `_`",
                "rather than guess its markup",
            ],
        );
        let m = documents(&[(
            "doc.spec",
            &with_block(&format!("{block}\n{}", runs("Set *this*", "Code"))),
        )]);
        assert_refused(
            &format!("a markup character beside the Code run in {what}"),
            &m,
            "ui-web-unsupported",
            "instance:set",
            &["contracts::document::Run `set`", "holds `*`"],
        );
    }
}

#[test]
fn a_code_language_that_is_not_safe_in_a_class_is_refused() {
    for language in ["c c", "-x", "x\"y", "a/b", "<script>"] {
        let block = format!(
            "block : Block {{\n    kind = Code\n    text = [run]\n    language = {language:?}\n}}\n\nrun : Run {{\n    text = \"x\"\n}}\n"
        );
        let m = documents(&[("doc.spec", &with_block(&block))]);
        assert_refused(
            language,
            &m,
            "ui-web-invalid",
            "instance:block",
            &[
                "contracts::document::Block `block`",
                &format!("the language `{language}`"),
                "rule codeLanguage",
            ],
        );
    }
}

#[test]
fn an_href_that_is_no_document_of_the_site_and_no_external_address_is_refused() {
    for href in [
        "javascript:alert(1)",
        "//example.org/x",
        "ftp://example.org/x",
        "https://user@example.org/",
        "../up.html",
        "/guide.html",
        "guide",
        "file:///tmp/report.csv",
        "ftp://127.0.0.1/report.csv",
        "http://user@127.0.0.1:7431/",
        "http://[::2]:7431/",
        "http://[fe80::1]/",
        "../report.csv",
        "report.csv#top",
    ] {
        let block = format!(
            "block : Block {{\n    text = [run]\n}}\n\nrun : Run {{\n    kind = Link\n    text = \"x\"\n    href = {href:?}\n}}\n"
        );
        let m = documents(&[("doc.spec", &with_block(&block))]);
        assert_refused(
            href,
            &m,
            "ui-web-invalid",
            "instance:run",
            &[
                "contracts::document::Run `run`",
                &format!("the href `{href}`"),
                "rule localPageLink",
                "rule externalLink",
            ],
        );
    }
}

/// A document whose blocks hold one paragraph of a Link run to each href
/// of `hrefs`, at the path `guides/run`, with the declarations `more`.
fn linking(hrefs: &[&str], more: &str) -> Model {
    let runs: Vec<String> = (0..hrefs.len()).map(|i| format!("run{i}")).collect();
    let mut block = format!("block : Block {{\n    text = [{}]\n}}\n\n", runs.join(", "));
    for (run, href) in runs.iter().zip(hrefs) {
        block.push_str(&format!(
            "{run} : Run {{\n    kind = Link\n    text = \"{run}\"\n    href = {href:?}\n}}\n\n"
        ));
    }
    block.push_str(more);
    let doc = with_block(&block).replace("\"guide\"", "\"guides/run\"");
    documents(&[(&shipped_unit(), &doc)])
}

/// The name of a unit beside the files of writers/fixtures/shipped, against
/// whose directory the checker resolves a resource's path
/// (`resource-missing`, spec docs/resources.md §2).
fn shipped_unit() -> String {
    root()
        .join("writers/fixtures/shipped/doc.spec")
        .display()
        .to_string()
}

/// The files the build ships (records/console-design.md D108): each a
/// `std::core::Resource` of placement Product, the default, whose file lies
/// in writers/fixtures/shipped.
const SHIPPED: &str = "report : Resource {\n    path = \"report.csv\"\n    media = \
                       \"text/csv\"\n}\n\nlog : Resource {\n    path = \"logs/run.txt\"\n    \
                       placement = Product\n}\n\n";

/// A link to a file beside the site's documents that the build ships is
/// written from the page's directory as a document of the site is, and a
/// local server's URL is an external address (D108).
#[test]
fn a_link_to_a_shipped_file_or_a_local_server_is_written() {
    let m = linking(
        &[
            "report.csv",
            "logs/run.txt",
            "http://127.0.0.1:7431/report?run=3",
            "http://localhost:7431/",
            "http://[::1]:7431/logs/run.txt",
        ],
        SHIPPED,
    );
    let files = render(&m);
    let page = body(file(&files, "guides/run.html"));
    for html in [
        "<a href=\"../report.csv\">run0</a>",
        "<a href=\"../logs/run.txt\">run1</a>",
        "<a href=\"http://127.0.0.1:7431/report?run=3\" rel=\"noopener\">run2</a>",
        "<a href=\"http://localhost:7431/\" rel=\"noopener\">run3</a>",
        "<a href=\"http://[::1]:7431/logs/run.txt\" rel=\"noopener\">run4</a>",
    ] {
        assert!(page.contains(html), "{html}\nin {page}");
    }
}

/// A link to a file the build does not ship is refused by name: no
/// Resource of that path, or one that stays on the host (D108).
#[test]
fn a_link_to_a_file_the_build_does_not_ship_is_refused() {
    let host = "notes : Resource {\n    path = \"notes.txt\"\n    placement = Host\n    \
                digest = \"sha256:0000000000000000000000000000000000000000000000000000000000000000\"\n}\n\n";
    for (href, more) in [
        ("guide.md", SHIPPED.to_string()),
        ("logs/other.txt", SHIPPED.to_string()),
        ("report.csv", String::new()),
        ("notes.txt", host.to_string()),
    ] {
        let m = linking(&[href], &more);
        assert_refused(
            href,
            &m,
            "ui-web-invalid",
            "instance:run0",
            &[
                &format!("the href `{href}` names a file beside the site's documents"),
                &format!(
                    "no std::core::Resource of placement Product the model declares has the path `{href}`"
                ),
            ],
        );
    }
}

#[test]
fn a_path_outside_the_contract_s_segments_is_refused() {
    for path in ["guides/start.md", "", "a//b", "a b"] {
        // The contract's check decides it.
        let bad = unit("", "").replace("\"guide\"", &format!("{path:?}"));
        let errors = documents_or_errors(&[("doc.spec", &bad)]).expect_err("refused");
        assert_eq!(errors.len(), 1, "{path}: {errors:#?}");
        assert!(
            errors[0].starts_with("check-failed: `doc` fails the check `all s in split(path, "),
            "{path}: {}",
            errors[0]
        );
        // The lowering holds it too, on a model no checker gave.
        let m = with_value(
            documents(&[("doc.spec", &unit("", ""))]),
            "doc",
            "path",
            text_value(path),
        );
        assert_refused(
            path,
            &m,
            "ui-web-invalid",
            "instance:doc",
            &[
                "contracts::document::Document `doc`",
                &format!("the path `{path}`"),
                "<path>.html",
            ],
        );
    }
}

#[test]
fn a_row_whose_cells_do_not_match_the_columns_is_refused() {
    let table = "block : Block {\n    kind = Table\n    columns = [\"A\", \"B\"]\n    rows = [row]\n}\n\nrow : Row {\n    cells = [[a], [b]]\n}\n\na : Run {\n    text = \"a\"\n}\n\nb : Run {\n    text = \"b\"\n}\n";
    // The contract's check decides it.
    let bad = table.replace("[[a], [b]]", "[[a]]");
    let errors = documents_or_errors(&[("doc.spec", &with_block(&bad))]).expect_err("refused");
    assert_eq!(errors.len(), 1, "{errors:#?}");
    assert!(
        errors[0].starts_with("check-failed: `block` fails the check `kind == Table implies"),
        "{}",
        errors[0]
    );
    // The lowering holds it too, on a model no checker gave.
    let m = with_value(
        documents(&[("doc.spec", &with_block(table))]),
        "row",
        "cells",
        Value::List {
            items: vec![refs(&["a"]), refs(&["b"]), refs(&["a"])],
        },
    );
    assert_refused(
        "three cells for two columns",
        &m,
        "ui-web-invalid",
        "instance:row",
        &[
            "contracts::document::Row `row`",
            "3 cells in a row of the table `block` of 2 columns",
        ],
    );
}

/// A unit of one document whose section `s` holds the paragraph `intro`,
/// the type Product with `fields` and the instances `instances`, and the
/// implementations `impls` in a build block.
fn with_impls(fields: &str, instances: &str, impls: &str) -> String {
    unit(
        "    sections = [s]\n",
        &format!(
            "introText : Run {{\n    text = \"Intro\"\n}}\n\nintro : Block {{\n    text = \
             [introText]\n}}\n\ns : Section {{\n    title = \"Catalog\"\n    blocks = \
             [intro]\n}}\n\ntype Product {{\n{fields}}}\n\n{instances}build {{\n{impls}}}\n"
        ),
    )
}

const MUG: &str = "mug : Product {\n    name = \"Mug\"\n    stock = 3\n}\n\n";
const TABLED: &str =
    "    impl Tabled for Product {\n        section = s\n        title = \"Products\"\n    }\n";
const LISTED: &str = "    impl Listed for Product {\n        section = s\n    }\n";

/// A Tabled implementation is a captioned table and a Listed one a bullet
/// list, after the section's own blocks in the order of the
/// implementations, as spec-document expands them: the IDs are the
/// expanded instances' names, each `.` written `_2E` as in any segment of an
/// ID, the header cells the fields, a cell the value's text.
#[test]
fn a_table_or_a_list_of_instances_is_the_block_spec_document_expands() {
    let fields = "    name : Text\n    stock : Natural\n";
    let m = documents(&[(
        "doc.spec",
        &with_impls(fields, MUG, &format!("{TABLED}\n{LISTED}")),
    )]);
    assert_eq!(m.impls.len(), 2);
    let files = render(&m);
    let page = body(file(&files, "guide.html"));
    let table = "<table id=\"doc.Product_2ETabled\"><caption \
                 id=\"doc.Product_2ETabled.caption\">Products</caption><thead><tr \
                 id=\"doc.Product_2ETabled.head\"><th id=\"doc.Product_2ETabled.head.1\" \
                 scope=\"col\">name</th><th id=\"doc.Product_2ETabled.head.2\" \
                 scope=\"col\">stock</th></tr></thead><tbody><tr \
                 id=\"doc.Product_2ETabled.Product_2ETabled_2Erow_2Emug\"><td \
                 id=\"doc.Product_2ETabled.Product_2ETabled_2Erow_2Emug.1\">Mug</td><td \
                 id=\"doc.Product_2ETabled.Product_2ETabled_2Erow_2Emug.2\">3</td></tr></tbody></table>";
    let list = "<ul id=\"doc.Product_2EListed\"><li id=\"doc.Product_2EListed.1\">Mug</li></ul>";
    let intro = "<p id=\"doc.intro\">Intro</p>";
    let at = |html: &str| {
        page.find(html)
            .unwrap_or_else(|| panic!("{html}\nin {page}"))
    };
    assert!(at(intro) < at(table) && at(table) < at(list), "{page}");
    // In the other order of the implementations, the list comes first; a
    // table without a title has no caption.
    let untitled = TABLED.replace("        title = \"Products\"\n", "");
    let files = render(&documents(&[(
        "doc.spec",
        &with_impls(fields, MUG, &format!("{LISTED}\n{untitled}")),
    )]));
    let page = body(file(&files, "guide.html"));
    let table = page.find("<table id=\"doc.Product_2ETabled\"><thead>");
    let list = page.find(list);
    assert!(list.is_some() && table.is_some() && list < table, "{page}");
    assert!(!page.contains("<caption"), "{page}");
}

/// An error of the expansion refuses the model with the crate's code at
/// the span the crate names, and nothing is written.
#[test]
fn an_expansion_error_is_refused_with_the_crate_s_code_at_its_span() {
    let m = documents(&[("doc.spec", &with_impls("    name : Text\n", "", LISTED))]);
    assert_refused(
        "a list of no instance",
        &m,
        "no-instances",
        "impl:contracts::document::Listed for Product",
        &[
            "the expansion of Tabled and Listed (spec-document) refuses the model",
            "no-instances: `impl contracts::document::Listed for Product`: `Product` has no \
             instance, and a bullet list needs an item",
        ],
    );
    let m = documents(&[(
        "doc.spec",
        &with_impls(
            "    name : Text\n    tags : Map<Text, Text>\n",
            "mug : Product {\n    name = \"Mug\"\n    tags = [[\"a\", \"b\"]]\n}\n\n",
            TABLED,
        ),
    )]);
    assert_refused(
        "a map in a table",
        &m,
        "no-text-form",
        "type:Product/field:tags",
        &["no-text-form: the field `tags` of `Product` is a map"],
    );
}

/// The findings of the report fixture: each one's name and raw value, each
/// holding one character a markup format reads or HTML escapes, then the
/// text HTML writes for them.
const FINDINGS: [(&str, &str, &str, &str); 9] = [
    ("*starred*", "2 * 3", "*starred*", "2 * 3"),
    ("snake_case", "__init__", "snake_case", "__init__"),
    ("`tick`", "a``b", "`tick`", "a``b"),
    ("[label](target)", "[0-9]+", "[label](target)", "[0-9]+"),
    (
        "<b>bold</b>",
        "<script>alert(1)</script>",
        "&lt;b&gt;bold&lt;/b&gt;",
        "&lt;script&gt;alert(1)&lt;/script&gt;",
    ),
    ("C:\\temp", "\\d+\\.\\d*", "C:\\temp", "\\d+\\.\\d*"),
    ("Fish & Chips", "&amp;", "Fish &amp; Chips", "&amp;amp;"),
    ("a > b", "->", "a &gt; b", "-&gt;"),
    (
        "\"double\" and 'single'",
        "x=\"1\" y='2'",
        "&quot;double&quot; and &#39;single&#39;",
        "x=&quot;1&quot; y=&#39;2&#39;",
    ),
];

/// Data is written as it is and escaped as any text (D97): an authored
/// table's cells, an expanded table's cells and columns, the names of the
/// fields of a type, and an expanded list's items hold the characters a
/// markup format reads. The same text in a paragraph or an authored list
/// item is prose, still refused.
#[test]
fn data_is_written_as_it_is_and_the_same_text_in_prose_is_refused() {
    let files = render(&report());
    let page = body(file(&files, REPORT_PAGE));
    for html in [
        "<p id=\"report.schedule\">Each check runs as <code>CIR_SCHEDULE=&quot;*/5 * * * \
         *&quot; run &lt;in.txt &gt;out.txt [--dry] `date` C:\\tmp &amp;&amp; echo \
         &#39;ok&#39;</code></p>",
        "<td id=\"report.characters.marks.1\">*a* _b_ `c` [d] &lt;e&gt; \\f</td>",
        "<td id=\"report.characters.marks.2\">x &amp; y &gt; z &quot;q&quot; &#39;r&#39;</td>",
        "<th id=\"report.Finding_2ETabled.head.2\" scope=\"col\">raw_value</th>",
    ] {
        assert!(page.contains(html), "{html}\nin {page}");
    }
    for (_, _, name, raw) in FINDINGS {
        for html in [
            format!("\">{name}</td><td"),
            format!("\">{raw}</td></tr>"),
            format!("\">{name}</li>"),
        ] {
            assert!(page.contains(&html), "{html}\nin {page}");
        }
    }
    for (name, ..) in &FINDINGS[..6] {
        let c = name
            .chars()
            .find(|c| "*_`[<\\".contains(*c))
            .expect("a markup character");
        let run = format!("run : Run {{\n    text = {name:?}\n}}\n");
        for (what, prose) in [
            ("a paragraph", "block : Block {\n    text = [run]\n}\n"),
            (
                "an authored list item",
                "block : Block {\n    kind = Bullets\n    items = [[run]]\n}\n",
            ),
        ] {
            let m = documents(&[("doc.spec", &with_block(&format!("{prose}\n{run}")))]);
            assert_refused(
                &format!("{name} in {what}"),
                &m,
                "ui-web-unsupported",
                "instance:run",
                &[
                    "contracts::document::Run `run`",
                    &format!("holds `{c}`"),
                    "rather than guess its markup",
                ],
            );
        }
    }
}

#[test]
fn documents_without_the_ir_are_refused() {
    let sources = vec![
        from_spec(CONTRACT),
        SourceFile {
            name: "doc.spec".into(),
            text: unit("", ""),
        },
    ];
    let m = checked(&sources, &[Phase::Build]).unwrap_or_else(|e| panic!("{e:#?}"));
    assert_refused(
        "no IR",
        &m,
        "ui-web-invalid",
        "instance:doc",
        &[
            "contracts::document::Document `doc`",
            "the IR, the package ui, as a dependency",
        ],
    );
}

#[test]
fn an_empty_title_is_refused() {
    let m = documents(&[("doc.spec", &unit("", "").replace("\"Guide\"", "\"  \""))]);
    assert_refused(
        "a blank title",
        &m,
        "ui-web-invalid",
        "instance:doc",
        &["contracts::document::Document `doc`", "an empty title"],
    );
}

/// What the contract's checks refuse, the lowering refuses too on a model
/// no checker gave: a field a block's kind does not read, a run of another
/// kind than Plain in a code block, an href on a run that is no Link, a
/// Link without one.
#[test]
fn what_the_contract_refuses_the_lowering_refuses_too() {
    /// A change the contract's checks refuse: in the source, `from` written
    /// as `to`; in a model no checker gave, the field `field` of `name` set
    /// to `value`, which the lowering refuses at `node`, naming `part`.
    struct Breach {
        what: &'static str,
        block: &'static str,
        from: &'static str,
        to: &'static str,
        name: &'static str,
        field: &'static str,
        value: Value,
        node: &'static str,
        part: &'static str,
    }
    let paragraph = "block : Block {\n    text = [run]\n}\n\nrun : Run {\n    text = \"x\"\n}\n";
    let code = "block : Block {\n    kind = Code\n    text = [run]\n}\n\nrun : Run {\n    text = \"x\"\n}\n";
    let run_text = "    text = \"x\"\n";
    for b in [
        Breach {
            what: "items on a paragraph",
            block: paragraph,
            from: "    text = [run]\n",
            to: "    text = [run]\n    items = [[run]]\n",
            name: "block",
            field: "items",
            value: Value::List {
                items: vec![refs(&["run"])],
            },
            node: "instance:block",
            part: "a Paragraph block holds `items`, which a Paragraph block does not read",
        },
        Breach {
            what: "a caption on a paragraph",
            block: paragraph,
            from: "    text = [run]\n",
            to: "    text = [run]\n    caption = \"x\"\n",
            name: "block",
            field: "caption",
            value: text_value("x"),
            node: "instance:block",
            part: "a Paragraph block holds `caption`, which a Paragraph block does not read",
        },
        Breach {
            what: "a Strong run in a code block",
            block: code,
            from: run_text,
            to: "    kind = Strong\n    text = \"x\"\n",
            name: "run",
            field: "kind",
            value: Value::Member {
                name: "Strong".into(),
            },
            node: "instance:block",
            part: "the run `run` of kind Strong: the runs of a Code block are Plain",
        },
        Breach {
            what: "an href on a plain run",
            block: paragraph,
            from: run_text,
            to: "    text = \"x\"\n    href = \"index.html\"\n",
            name: "run",
            field: "href",
            value: text_value("index.html"),
            node: "instance:run",
            part: "the href `index.html` on a run of kind Plain: only a Link has an href",
        },
        Breach {
            what: "a Link without an href",
            block: paragraph,
            from: run_text,
            to: "    kind = Link\n    text = \"x\"\n",
            name: "run",
            field: "kind",
            value: Value::Member {
                name: "Link".into(),
            },
            node: "instance:run",
            part: "a Link without an href",
        },
    ] {
        let source = with_block(&b.block.replace(b.from, b.to));
        let errors = documents_or_errors(&[("doc.spec", &source)]).expect_err("refused");
        assert_eq!(errors.len(), 1, "{}: {errors:#?}", b.what);
        assert!(
            errors[0].starts_with("check-failed: "),
            "{}: {}",
            b.what,
            errors[0]
        );
        let m = with_value(
            documents(&[("doc.spec", &with_block(b.block))]),
            b.name,
            b.field,
            b.value,
        );
        assert_refused(b.what, &m, "ui-web-invalid", b.node, &[b.part]);
    }
}

/// A model with nothing to write says so, naming both.
#[test]
fn a_model_without_pages_or_documents_has_nothing_to_write() {
    let m = checked(&ir(), &[]).unwrap_or_else(|e| panic!("{e:#?}"));
    let r = refused("nothing", &m);
    assert_eq!(r.code, "ui-web-invalid");
    assert!(
        r.message
            .contains("no ui::Page and no document of contracts::document"),
        "{}",
        r.message
    );
}

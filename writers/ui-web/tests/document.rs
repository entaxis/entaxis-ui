//! The writer over the document kinds (records/console-design.md D51 to
//! D58): the synthetic guide page, the screen writers/fixtures/jsx/document/
//! Guide.jsx as the reader writes it (writers/fixtures/document, captured
//! from the reader), the kit's units of writers/fixtures/kit and the
//! screen's page, held byte for byte to tests/golden/document-page/ and also
//! written to build/writers/ui-web/document-page/ for review; the browser
//! test serves it beside the console. `UI_WEB_BLESS=1` writes the golden
//! file anew. Small IR probes, one form each, render or refuse what the
//! screen does not show.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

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

/// The checked model of `writers/fixtures/model-01/`, the files `rel` and the units `inline`
/// (name, text).
fn model(rel: &[String], inline: &[(&str, &str)]) -> Model {
    model_or_errors(rel, inline).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of [`model`], or the errors of its check: since spec batch
/// 2b the checker decides rules of the IR the writer holds too, such as a
/// page's file, and refuses an IR that breaks one before any writer reads
/// it.
fn model_or_errors(rel: &[String], inline: &[(&str, &str)]) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(rel.iter().cloned());
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name,
        })
        .collect();
    for (name, t) in inline {
        sources.push(SourceFile {
            name: (*name).into(),
            text: (*t).into(),
        });
    }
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

fn render_guide() -> Vec<WrittenFile> {
    let mut rel = spec_files("writers/fixtures/document");
    rel.extend(spec_files("writers/fixtures/jsx/document"));
    rel.extend(spec_files("writers/fixtures/kit"));
    let m = model(&rel, &[]);
    ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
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

const GUIDE: &str = "docs/guide.html";

#[test]
fn the_guide_page_renders_its_document_kinds() {
    let files = render_guide();
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, [GUIDE, "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/document-page");
    for f in &files {
        let path = out.join(f.path());
        std::fs::create_dir_all(path.parent().expect("a directory")).expect("the review directory");
        std::fs::write(path, f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/document-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        let path = golden.join(GUIDE);
        std::fs::create_dir_all(path.parent().expect("a directory")).expect("the golden directory");
        std::fs::write(path, file(&files, GUIDE)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join(GUIDE))
        .unwrap_or_else(|e| panic!("golden {GUIDE}: {e}"));
    assert!(
        file(&files, GUIDE) == expected,
        "{GUIDE} differs from tests/golden/document-page; see build/writers/ui-web/document-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// A document is production content alone: no template, no binding, no
/// use.
#[test]
fn the_guide_page_is_static() {
    let files = render_guide();
    let page = file(&files, GUIDE);
    assert!(!body(page).contains("<template"), "{page}");
    let p = live(page);
    assert_eq!(p["bindings"], serde_json::json!([]));
    assert_eq!(p["uses"], serde_json::json!({}));
}

/// Its headings are h1 to h6 in order, one per level.
#[test]
fn the_guide_page_has_a_heading_of_every_level_in_order() {
    let files = render_guide();
    let page = body(file(&files, GUIDE));
    let mut at = 0;
    for (level, (id, title)) in [
        ("title", "Shop guide"),
        ("catalog", "Catalog"),
        ("products", "Products"),
        ("prices", "Prices"),
        ("taxes", "Taxes"),
        ("rounding", "Rounding"),
    ]
    .iter()
    .enumerate()
    {
        let tag = format!("<h{n} id=\"guide.{id}\">{title}</h{n}>", n = level + 1);
        let found = page[at..]
            .find(&tag)
            .unwrap_or_else(|| panic!("{tag} after byte {at}: {page}"));
        at += found + tag.len();
    }
}

/// A page whose entry is the body `body` (the instances after the Body
/// `probe_n0`).
fn probe(uses: &str, body: &str) -> String {
    format!(
        "spec 0.1

use ui::{{{uses}}}

probePage : Page {{
    file = \"index.html\"
    title = \"Probe\"
    entry = probe
}}

probe : Component {{
    symbol = \"Probe\"
    body = probe_n0
}}

probe_n0 : Body {{
    form = Element
    element = probe_el
}}

{body}"
    )
}

fn render(unit: &str) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    let m = model(&[], &[("probe.spec", unit)]);
    ui_web::render(&m)
}

fn rendered(what: &str, unit: &str) -> String {
    let files = render(unit).unwrap_or_else(|r| panic!("{what}: {}: {}", r.code, r.message));
    body(file(&files, "index.html")).to_string()
}

fn refused(what: &str, unit: &str) -> ui_web::Refusal {
    match render(unit) {
        Ok(_) => panic!("{what}: written"),
        Err(r) => {
            assert!(r.span.is_some(), "{what}: no span: {}", r.message);
            r
        }
    }
}

/// An element of kind `kind` whose text is "Title", with the semantics
/// `semantics` (fields of `probe_sem`) when given.
fn titled(kind: &str, semantics: Option<&str>) -> String {
    let (uses, sem_field, sem) = match semantics {
        Some(fields) => (
            "Binding, Body, Component, Element, Page, Run, Semantics, TextRuns",
            "\n    semantics = probe_sem",
            format!("\nprobe_sem : Semantics {{\n{fields}}}\n"),
        ),
        None => (
            "Binding, Body, Component, Element, Page, Run, TextRuns",
            "",
            String::new(),
        ),
    };
    probe(
        uses,
        &format!(
            "probe_el : Element {{\n    id = \"root\"\n    kind = {kind}\n    text = probe_runs{sem_field}\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Literal\n    literal = \"Title\"\n}}\n{sem}\nprobe_level : Binding {{\n    expression = \"3\"\n}}\n"
        ),
    )
}

/// `titled` with a heading of the level the expression `level` gives.
fn leveled(kind: &str, level: &str) -> String {
    titled(kind, Some("    role = Heading\n    level = probe_level\n")).replace(
        "    expression = \"3\"",
        &format!("    expression = {level:?}"),
    )
}

#[test]
fn a_heading_takes_its_tag_from_its_level() {
    for n in 1..=6 {
        let level = n.to_string();
        assert_eq!(
            rendered(&level, &leveled("Text", &level)),
            format!("<h{n} id=\"root\">Title</h{n}>")
        );
    }
    assert_eq!(
        rendered("a Heading of level 3", &leveled("Heading", "3")),
        "<h3 id=\"root\">Title</h3>"
    );
    assert_eq!(
        rendered(
            "a heading without a level",
            &titled("Text", Some("    role = Heading\n"))
        ),
        "<h1 id=\"root\">Title</h1>"
    );
    assert_eq!(
        rendered(
            "a subheading",
            &titled("Text", Some("    role = Subheading\n"))
        ),
        "<h2 id=\"root\">Title</h2>"
    );
}

#[test]
fn a_level_outside_1_to_6_or_off_a_heading_is_refused_by_name() {
    for (level, given) in [
        ("0", "the natural 0"),
        ("7", "the natural 7"),
        ("\"2\"", "the text \"2\""),
    ] {
        let r = refused(level, &leveled("Text", level));
        assert_eq!(r.code, "ui-web-invalid", "{level}: {}", r.message);
        for part in ["ui::Semantics `probe_sem`", given, "a Natural from 1 to 6"] {
            assert!(r.message.contains(part), "{level}: {part}: {}", r.message);
        }
    }
    let r = refused(
        "a level on a paragraph",
        &titled(
            "Text",
            Some("    role = Paragraph\n    level = probe_level\n"),
        ),
    );
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "a level belongs to a heading (role Heading), not to an element of role Paragraph"
        ),
        "{}",
        r.message
    );
}

/// A node of a probe's tree: an element of a kind with its local ID, its
/// text when it holds runs and its children; or bare text runs.
enum Node<'a> {
    El(&'a str, &'a str, Option<&'a str>, Vec<Node<'a>>),
    Runs(&'a str),
}

use Node::{El, Runs};

/// An element without children.
fn leaf<'a>(kind: &'a str, id: &'a str, text: &'a str) -> Node<'a> {
    El(kind, id, Some(text), Vec::new())
}

/// The TextRuns `name` of one literal run.
fn literal_runs(name: &str, text: &str, out: &mut String) {
    out.push_str(&format!(
        "\n{name} : TextRuns {{\n    runs = [{name}_r0]\n}}\n\n{name}_r0 : Run {{\n    form = Literal\n    literal = {text:?}\n}}\n"
    ));
}

/// The instances of `node` as the Body `name`.
fn tree(name: &str, node: &Node, out: &mut String) {
    match node {
        Runs(text) => {
            out.push_str(&format!(
                "\n{name} : Body {{\n    form = TextRuns\n    runs = {name}_runs\n}}\n"
            ));
            literal_runs(&format!("{name}_runs"), text, out);
        }
        El(kind, id, text, kids) => {
            out.push_str(&format!(
                "\n{name} : Body {{\n    form = Element\n    element = {name}_el\n}}\n\n{name}_el : Element {{\n    id = {id:?}\n    kind = {kind}\n"
            ));
            if text.is_some() {
                out.push_str(&format!("    text = {name}_runs\n"));
            }
            if !kids.is_empty() {
                let names: Vec<String> = (0..kids.len()).map(|i| format!("{name}_{i}")).collect();
                out.push_str(&format!("    children = [{}]\n", names.join(", ")));
            }
            out.push_str("}\n");
            if let Some(t) = text {
                literal_runs(&format!("{name}_runs"), t, out);
            }
            for (i, k) in kids.iter().enumerate() {
                tree(&format!("{name}_{i}"), k, out);
            }
        }
    }
}

/// A page whose entry is the tree `root`, and the units `more` after it.
fn page_of(root: &Node, more: &str) -> String {
    let mut out = String::new();
    tree("probe_n0", root, &mut out);
    format!(
        "spec 0.1

use ui::{{Body, Component, Element, Page, Run, Semantics, TextRuns}}

probePage : Page {{
    file = \"index.html\"
    title = \"Probe\"
    entry = probe
}}

probe : Component {{
    symbol = \"Probe\"
    body = probe_n0
}}
{out}{more}"
    )
}

#[test]
fn lists_are_ol_and_ul_of_li() {
    for (kind, tag) in [("OrderedList", "ol"), ("UnorderedList", "ul")] {
        let root = El(
            kind,
            "steps",
            None,
            vec![
                leaf("ListItem", "weigh", "Weigh"),
                leaf("ListItem", "price", "Price"),
            ],
        );
        assert_eq!(
            rendered(kind, &page_of(&root, "")),
            format!(
                "<{tag} id=\"steps\"><li id=\"steps.weigh\">Weigh</li><li \
                 id=\"steps.price\">Price</li></{tag}>"
            )
        );
    }
}

/// A list item and the details of a term hold elements (D215): a list of its
/// own, a paragraph, a heading; or their runs, which a slot gives them as a
/// body, and the page is the same.
#[test]
fn a_list_item_and_the_details_of_a_term_hold_elements_or_runs() {
    let sorts = || {
        El(
            "UnorderedList",
            "sorts",
            None,
            vec![leaf("ListItem", "apple", "Apple")],
        )
    };
    let details = |kids| {
        El(
            "DescriptionList",
            "goods",
            None,
            vec![El(
                "DescriptionGroup",
                "fruit",
                None,
                vec![
                    leaf("DescriptionTerm", "name", "Fruit"),
                    El("DescriptionDetails", "value", None, kids),
                ],
            )],
        )
    };
    let item = |kids| {
        El(
            "OrderedList",
            "kinds",
            None,
            vec![El("ListItem", "fruit", None, kids)],
        )
    };
    let nested =
        |at: &str| format!("<ul id=\"{at}.sorts\"><li id=\"{at}.sorts.apple\">Apple</li></ul>");
    let cases = [
        (
            "a list in an item, beside its text",
            item(vec![Runs("Fruit"), sorts()]),
            format!(
                "<ol id=\"kinds\"><li id=\"kinds.fruit\">Fruit{}</li></ol>",
                nested("kinds.fruit")
            ),
        ),
        (
            "a paragraph in an item",
            item(vec![leaf("Text", "note", "Fruit")]),
            "<ol id=\"kinds\"><li id=\"kinds.fruit\"><p id=\"kinds.fruit.note\">Fruit</p></li></ol>"
                .into(),
        ),
        (
            "runs as the body of an item",
            item(vec![Runs("Fruit")]),
            "<ol id=\"kinds\"><li id=\"kinds.fruit\">Fruit</li></ol>".into(),
        ),
        (
            "a list in the details of a term",
            details(vec![sorts()]),
            format!(
                "<dl id=\"goods\"><div id=\"goods.fruit\"><dt id=\"goods.fruit.name\">Fruit</dt><dd \
                 id=\"goods.fruit.value\">{}</dd></div></dl>",
                nested("goods.fruit.value")
            ),
        ),
    ];
    for (what, root, html) in cases {
        assert_eq!(rendered(what, &page_of(&root, "")), html, "{what}");
    }
    let strong = |page: String| {
        let run = "    form = Literal\n    literal = \"Fruit\"\n";
        page.replace(run, &format!("{run}    inline = Strong\n"))
    };
    for root in [
        item(vec![Runs("Fruit")]),
        El(
            "OrderedList",
            "kinds",
            None,
            vec![leaf("ListItem", "fruit", "Fruit")],
        ),
    ] {
        assert_eq!(
            rendered("strong runs", &strong(page_of(&root, ""))),
            "<ol id=\"kinds\"><li id=\"kinds.fruit\"><strong>Fruit</strong></li></ol>"
        );
    }
    for (kind, root) in [
        (
            "ListItem",
            El(
                "OrderedList",
                "kinds",
                None,
                vec![El("ListItem", "fruit", Some("Fruit"), vec![sorts()])],
            ),
        ),
        (
            "DescriptionDetails",
            El(
                "DescriptionList",
                "goods",
                None,
                vec![El(
                    "DescriptionGroup",
                    "fruit",
                    None,
                    vec![El(
                        "DescriptionDetails",
                        "value",
                        Some("Fruit"),
                        vec![sorts()],
                    )],
                )],
            ),
        ),
    ] {
        let r = refused(kind, &page_of(&root, ""));
        assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
        let part = format!("a {kind} holds runs or children, not both");
        assert!(r.message.contains(&part), "{}", r.message);
    }
}

#[test]
fn a_quote_is_a_blockquote_of_its_runs() {
    assert_eq!(
        rendered(
            "a quote",
            &page_of(&leaf("Quote", "rule", "Prices include the tax."), "")
        ),
        "<blockquote id=\"rule\">Prices include the tax.</blockquote>"
    );
    let r = refused(
        "a quote in a list",
        &page_of(
            &El(
                "UnorderedList",
                "kinds",
                None,
                vec![leaf("Quote", "rule", "Prices include the tax.")],
            ),
            "",
        ),
    );
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("a Quote in a list, which holds elements of the kind ListItem"),
        "{}",
        r.message
    );
}

#[test]
fn a_list_holds_list_items_and_an_item_stands_in_a_list() {
    let cases = [
        (
            "a paragraph in a list",
            El(
                "UnorderedList",
                "kinds",
                None,
                vec![leaf("Text", "fruit", "Fruit")],
            ),
            "ui-web-invalid",
            "a Text in a list, which holds elements of the kind ListItem",
        ),
        (
            "text runs in a list",
            El("OrderedList", "steps", None, vec![Runs("Weigh")]),
            "ui-web-invalid",
            "text runs in a list, which holds elements of the kind ListItem",
        ),
        (
            "an item outside a list",
            El(
                "Column",
                "page",
                None,
                vec![leaf("ListItem", "fruit", "Fruit")],
            ),
            "ui-web-invalid",
            "a ListItem is a child of an OrderedList or an UnorderedList",
        ),
    ];
    for (what, root, code, part) in cases {
        let r = refused(what, &page_of(&root, ""));
        assert_eq!(r.code, code, "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
    }
    let with_role = page_of(
        &El("UnorderedList", "kinds", None, vec![]),
        "\nprobe_sem : Semantics {\n    role = Collection\n}\n",
    )
    .replace(
        "    kind = UnorderedList\n",
        "    kind = UnorderedList\n    semantics = probe_sem\n",
    );
    let r = refused("a role on a list", &with_role);
    assert_eq!(r.code, "ui-web-unsupported", "{}", r.message);
    assert!(
        r.message.contains(
            "a UnorderedList with a role: the kind of a document's block is its semantics"
        ),
        "{}",
        r.message
    );
}

/// A row of `cells`, each (kind, local ID, text).
fn row<'a>(id: &'a str, cells: &[(&'a str, &'a str, &'a str)]) -> Node<'a> {
    El(
        "TableRow",
        id,
        None,
        cells.iter().map(|&(k, i, t)| leaf(k, i, t)).collect(),
    )
}

#[test]
fn a_table_has_its_caption_a_head_of_header_rows_and_a_body() {
    let table = El(
        "Table",
        "t",
        None,
        vec![
            leaf("Caption", "cap", "Prices"),
            row(
                "head",
                &[
                    ("HeaderCell", "name", "Product"),
                    ("HeaderCell", "price", "Price"),
                ],
            ),
            row(
                "apple",
                &[("HeaderCell", "name", "Apple"), ("Cell", "price", "2")],
            ),
        ],
    );
    assert_eq!(
        rendered("a table", &page_of(&table, "")),
        "<table id=\"t\"><caption id=\"t.cap\">Prices</caption><thead><tr id=\"t.head\"><th \
         id=\"t.head.name\" scope=\"col\">Product</th><th id=\"t.head.price\" \
         scope=\"col\">Price</th></tr></thead><tbody><tr id=\"t.apple\"><th id=\"t.apple.name\" \
         scope=\"row\">Apple</th><td id=\"t.apple.price\">2</td></tr></tbody></table>"
    );
    let body_only = El(
        "Table",
        "t",
        None,
        vec![row(
            "apple",
            &[("Cell", "name", "Apple"), ("Cell", "price", "2")],
        )],
    );
    assert_eq!(
        rendered("a table without a head", &page_of(&body_only, "")),
        "<table id=\"t\"><tbody><tr id=\"t.apple\"><td id=\"t.apple.name\">Apple</td><td \
         id=\"t.apple.price\">2</td></tr></tbody></table>"
    );
}

#[test]
fn a_table_holds_its_caption_first_and_rows_of_cells() {
    let cases = [
        (
            "a caption after a row",
            El(
                "Table",
                "t",
                None,
                vec![
                    row("apple", &[("Cell", "name", "Apple")]),
                    leaf("Caption", "cap", "Prices"),
                ],
            ),
            "a Caption of a Table is its first child, once and outside any repetition or choice",
        ),
        (
            "a second caption",
            El(
                "Table",
                "t",
                None,
                vec![leaf("Caption", "a", "A"), leaf("Caption", "b", "B")],
            ),
            "a Caption of a Table is its first child",
        ),
        (
            "a cell in a table",
            El("Table", "t", None, vec![leaf("Cell", "name", "Apple")]),
            "a Cell in a table, which holds elements of the kinds Caption and TableRow",
        ),
        (
            "text runs in a row",
            El(
                "Table",
                "t",
                None,
                vec![El("TableRow", "apple", None, vec![Runs("Apple")])],
            ),
            "text runs in a row, which holds elements of the kinds HeaderCell and Cell",
        ),
        (
            "a row outside a table",
            El(
                "Column",
                "page",
                None,
                vec![row("apple", &[("Cell", "name", "Apple")])],
            ),
            "a TableRow is a child of a Table",
        ),
        (
            "a cell outside a row",
            El("Column", "page", None, vec![leaf("Cell", "name", "Apple")]),
            "a Cell is a child of a TableRow",
        ),
        (
            "a caption outside a table",
            El(
                "Column",
                "page",
                None,
                vec![leaf("Caption", "cap", "Prices")],
            ),
            "a Caption is a child of a Table",
        ),
    ];
    for (what, root, part) in cases {
        let r = refused(what, &page_of(&root, ""));
        assert_eq!(r.code, "ui-web-invalid", "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
    }
}

/// A run of a probe: its inline form, its literal text and the destination
/// a link run goes to, by its field (`href`) and literal value.
struct InlineRun<'a> {
    form: &'a str,
    text: &'a str,
    to: Option<(&'a str, &'a str)>,
}

const fn run<'a>(form: &'a str, text: &'a str) -> InlineRun<'a> {
    InlineRun {
        form,
        text,
        to: None,
    }
}

/// A page whose one element is of the kind `kind` with the runs `runs` as
/// its text.
fn runs_page(kind: &str, runs: &[InlineRun]) -> String {
    let names: Vec<String> = (0..runs.len()).map(|i| format!("probe_r{i}")).collect();
    let mut out = format!(
        "probe_el : Element {{\n    id = \"root\"\n    kind = {kind}\n    text = probe_runs\n}}\n\nprobe_runs : TextRuns {{\n    runs = [{}]\n}}\n",
        names.join(", ")
    );
    for (r, name) in runs.iter().zip(&names) {
        out.push_str(&format!(
            "\n{name} : Run {{\n    form = Literal\n    literal = {:?}\n",
            r.text
        ));
        if r.form != "Plain" {
            out.push_str(&format!("    inline = {}\n", r.form));
        }
        if let Some((field, value)) = r.to {
            out.push_str(&format!("    destination = {name}_d\n}}\n\n{name}_d : Destination {{\n    {field} = {name}_to\n}}\n"));
            literal_runs(&format!("{name}_to"), value, &mut out);
        } else {
            out.push_str("}\n");
        }
    }
    probe(
        "Body, Component, Destination, Element, Page, Run, Semantics, TextRuns",
        &out,
    )
}

#[test]
fn inline_runs_are_em_strong_code_and_a_around_their_text() {
    let runs = [
        run("Plain", "Read "),
        run("Emphasis", "this"),
        run("Plain", ", "),
        run("Strong", "that"),
        run("Plain", ", run "),
        run("Code", "spec check"),
        run("Plain", " or see "),
        InlineRun {
            form: "Link",
            text: "the guide",
            to: Some(("href", "guide.html#start")),
        },
        run("Plain", "."),
    ];
    assert_eq!(
        rendered("inline runs", &runs_page("Text", &runs)),
        "<p id=\"root\">Read <em>this</em>, <strong>that</strong>, run <code>spec \
         check</code> or see <a href=\"guide.html#start\">the guide</a>.</p>"
    );
}

/// A literal is text: nothing in it is read as markup, until the lowering
/// of a document, which refuses such text, writes structured runs.
#[test]
fn a_literal_with_markup_characters_stays_literal() {
    let text = "*a* _b_ `c` [d](e.html) <f> \\g";
    assert_eq!(
        rendered(
            "markup characters",
            &runs_page("Text", &[run("Plain", text)])
        ),
        "<p id=\"root\">*a* _b_ `c` [d](e.html) &lt;f&gt; \\g</p>"
    );
    assert_eq!(
        rendered(
            "markup characters in code",
            &runs_page("Text", &[run("Code", "<b>*x*</b>")])
        ),
        "<p id=\"root\"><code>&lt;b&gt;*x*&lt;/b&gt;</code></p>"
    );
}

#[test]
fn inline_forms_where_they_cannot_stand_are_refused_by_name() {
    let link = InlineRun {
        form: "Link",
        text: "guide",
        to: Some(("href", "guide.html")),
    };
    let cases = [
        (
            "a link run in a link",
            runs_page("Link", &[link]).replace(
                "    text = probe_runs\n}",
                "    text = probe_runs\n    destination = probe_r0_d\n    semantics = probe_sem\n}\n\nprobe_sem : Semantics {\n    role = Link\n}",
            ),
            "ui-web-invalid",
            "a link inside a link or a button",
        ),
        (
            "a destination on an emphasis",
            runs_page(
                "Text",
                &[InlineRun {
                    form: "Emphasis",
                    text: "guide",
                    to: Some(("href", "guide.html")),
                }],
            ),
            "ui-web-invalid",
            "a destination belongs to a run of the inline form Link",
        ),
        (
            "a link run without a destination",
            runs_page("Text", &[run("Link", "guide")]),
            "ui-web-invalid",
            "a run of the inline form Link needs a destination",
        ),
    ];
    for (what, unit, code, part) in cases {
        let r = refused(what, &unit);
        assert_eq!(r.code, code, "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
    }
    let label = page_of(
        &El("Column", "page", None, vec![]),
        "\nprobe_sem : Semantics {\n    label = probe_label\n}\n\nprobe_label : TextRuns {\n    runs = [probe_label_r0]\n}\n\nprobe_label_r0 : Run {\n    form = Literal\n    literal = \"Page\"\n    inline = Strong\n}\n",
    )
    .replace(
        "    kind = Column\n",
        "    kind = Column\n    semantics = probe_sem\n",
    );
    let r = refused("an emphasized label", &label);
    assert_eq!(r.code, "ui-web-unsupported", "{}", r.message);
    assert!(
        r.message
            .contains("the inline form Strong in a text that is plain"),
        "{}",
        r.message
    );
}

/// A page whose one element is a Link to the destination field `field`
/// (`href` or `external`) of the literal value `value`.
fn link_to(field: &str, value: &str) -> String {
    let mut out = format!(
        "probe_el : Element {{\n    id = \"root\"\n    kind = Link\n    text = probe_runs\n    destination = probe_d\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = Link\n}}\n\nprobe_d : Destination {{\n    {field} = probe_to\n}}\n"
    );
    literal_runs("probe_to", value, &mut out);
    literal_runs("probe_runs", "Site", &mut out);
    probe(
        "Body, Component, Destination, Element, Page, Run, Semantics, TextRuns",
        &out,
    )
}

#[test]
fn an_external_address_opens_with_noopener_and_no_target() {
    for address in [
        "https://example.org",
        "https://docs.example.org:8443/guide/start.html?lang=en#top",
    ] {
        assert_eq!(
            rendered(address, &link_to("external", address)),
            format!("<a id=\"root\" href=\"{address}\" rel=\"noopener\">Site</a>")
        );
    }
    let runs = [
        run("Plain", "See "),
        InlineRun {
            form: "Link",
            text: "the site",
            to: Some(("external", "http://example.org/a&b")),
        },
    ];
    assert_eq!(
        rendered("an external link run", &runs_page("Text", &runs)),
        "<p id=\"root\">See <a href=\"http://example.org/a&amp;b\" rel=\"noopener\">the \
         site</a></p>"
    );
}

#[test]
fn an_external_address_that_is_no_absolute_http_url_is_refused_by_name() {
    for address in [
        "javascript:alert(1)",
        "//example.org",
        "ftp://example.org",
        "https://user@example.org",
        "https://example.org/a b",
        "guide.html",
    ] {
        let r = refused(address, &link_to("external", address));
        assert_eq!(r.code, "ui-web-invalid", "{address}: {}", r.message);
        for part in [
            "ui::Destination `probe_d`",
            &format!("the external address `{address}`"),
            "rule externalLink",
        ] {
            assert!(r.message.contains(part), "{address}: {part}: {}", r.message);
        }
    }
    let both = link_to("href", "guide.html").replace(
        "    href = probe_to\n",
        "    href = probe_to\n    external = probe_to\n",
    );
    let r = refused("an href and an external address", &both);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("a destination with both an href and an external address"),
        "{}",
        r.message
    );
}

/// A page whose one element is a Text of role `role` holding `code`, in the
/// language `language`.
fn code_block(role: &str, language: &str, code: &str) -> String {
    let mut out = format!(
        "probe_el : Element {{\n    id = \"root\"\n    kind = Text\n    text = probe_runs\n    language = probe_language\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = {role}\n}}\n"
    );
    literal_runs("probe_language", language, &mut out);
    literal_runs("probe_runs", code, &mut out);
    probe(
        "Body, Component, Element, Page, Run, Semantics, TextRuns",
        &out,
    )
}

#[test]
fn a_code_block_names_its_language_in_the_class_of_its_code() {
    for language in ["rust", "c++", "objective-c"] {
        assert_eq!(
            rendered(language, &code_block("Code", language, "fn main() {\n}")),
            format!(
                "<pre id=\"root\"><code class=\"language-{language}\">fn main() {{\n}}</code></pre>"
            )
        );
    }
}

#[test]
fn a_language_that_is_unsafe_or_off_a_code_block_is_refused_by_name() {
    for language in ["rust lang", "\"><script>", "-x", "ruby/rails"] {
        let r = refused(language, &code_block("Code", language, "x"));
        assert_eq!(r.code, "ui-web-invalid", "{language}: {}", r.message);
        for part in [
            "ui::Element `probe_el`",
            &format!("the language `{language}`"),
            "rule codeLanguage",
        ] {
            assert!(
                r.message.contains(part),
                "{language}: {part}: {}",
                r.message
            );
        }
    }
    let r = refused(
        "a language on a paragraph",
        &code_block("Paragraph", "rust", "x"),
    );
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("a language belongs to a code block, a Text of role Code"),
        "{}",
        r.message
    );
}

/// A page written to `file` whose one element is a Column of links to the
/// local `hrefs` and of a Link run to the first of them.
fn links_page(file: &str, hrefs: &[&str]) -> String {
    let mut kids = Vec::new();
    let mut out = String::new();
    for (i, href) in hrefs.iter().enumerate() {
        kids.push(format!("probe_l{i}"));
        out.push_str(&format!(
            "\nprobe_l{i} : Body {{\n    form = Element\n    element = probe_l{i}_el\n}}\n\nprobe_l{i}_el : Element {{\n    id = \"l{i}\"\n    kind = Link\n    text = probe_l{i}_runs\n    destination = probe_l{i}_d\n    semantics = probe_sem\n}}\n\nprobe_l{i}_d : Destination {{\n    href = probe_l{i}_href\n}}\n"
        ));
        literal_runs(&format!("probe_l{i}_href"), href, &mut out);
        literal_runs(&format!("probe_l{i}_runs"), "Go", &mut out);
    }
    kids.push("probe_t".into());
    out.push_str(
        "\nprobe_t : Body {\n    form = Element\n    element = probe_t_el\n}\n\nprobe_t_el : Element {\n    id = \"run\"\n    kind = Text\n    text = probe_t_runs\n}\n\nprobe_t_runs : TextRuns {\n    runs = [probe_t_r0]\n}\n\nprobe_t_r0 : Run {\n    form = Literal\n    literal = \"go\"\n    inline = Link\n    destination = probe_t_d\n}\n\nprobe_t_d : Destination {\n    href = probe_t_href\n}\n",
    );
    literal_runs("probe_t_href", hrefs[0], &mut out);
    format!(
        "spec 0.1

use ui::{{Body, Component, Destination, Element, Page, Run, Semantics, TextRuns}}

probePage : Page {{
    file = {file:?}
    title = \"Probe\"
    entry = probe
}}

probe : Component {{
    symbol = \"Probe\"
    body = probe_n0
}}

probe_n0 : Body {{
    form = Element
    element = probe_root
}}

probe_root : Element {{
    id = \"page\"
    kind = Column
    children = [{}]
}}

probe_sem : Semantics {{
    role = Link
}}
{out}",
        kids.join(", ")
    )
}

#[test]
fn a_page_below_the_site_root_goes_up_to_the_style_sheet_runtime_and_documents() {
    let unit = links_page(
        "docs/guide/start.html",
        &["index.html", "docs/next.html#top", "#top"],
    );
    let files = render(&unit).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["docs/guide/start.html", "app.css", "app.js"]);
    let page = file(&files, "docs/guide/start.html");
    assert!(
        page.contains(
            "<link rel=\"stylesheet\" href=\"../../app.css\">\n<script type=\"module\" \
             src=\"../../app.js\"></script>"
        ),
        "{page}"
    );
    assert_eq!(
        body(page),
        "<div id=\"page\" class=\"Column\"><a id=\"page.l0\" href=\"../../index.html\">Go</a><a \
         id=\"page.l1\" href=\"../../docs/next.html#top\">Go</a><a id=\"page.l2\" \
         href=\"#top\">Go</a><p id=\"page.run\"><a href=\"../../index.html\">go</a></p></div>"
    );
    assert_eq!(live(page)["root"], serde_json::json!("../../"));
    let at_root = render(&links_page("index.html", &["docs/next.html"]))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let index = file(&at_root, "index.html");
    assert!(index.contains("href=\"app.css\"") && index.contains("src=\"app.js\""));
    assert!(body(index).contains("<a id=\"page.l0\" href=\"docs/next.html\">Go</a>"));
    assert_eq!(live(index).get("root"), None);
}

#[test]
fn a_page_file_that_is_no_document_of_the_site_is_refused_by_name() {
    for file_name in [
        "a.b/c.html",
        "a/.html",
        "a b/c.html",
        "a/b.c.html",
        "a//b.html",
    ] {
        // The checker decides the rule pageFile since spec batch 2b.
        let errors = model_or_errors(
            &[],
            &[("probe.spec", &links_page(file_name, &["index.html"]))],
        )
        .expect_err("refused by the checker");
        assert_eq!(errors.len(), 1, "{file_name}: {errors:#?}");
        assert!(
            errors[0].starts_with("check-failed: `probePage` fails the check `matches(file, "),
            "{file_name}: {}",
            errors[0]
        );
        // The writer holds it too, on an IR no checker gave.
        let mut m = model(
            &[],
            &[("probe.spec", &links_page("index.html", &["index.html"]))],
        );
        let page = m
            .instances
            .iter_mut()
            .find(|i| i.name == "probePage")
            .expect("the page");
        for a in page.values.iter_mut().filter(|a| a.field == "file") {
            a.value = spec_model::Value::Text {
                value: file_name.into(),
            };
        }
        let r = match ui_web::render(&m) {
            Ok(_) => panic!("{file_name}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, "ui-web-invalid", "{file_name}: {}", r.message);
        assert!(
            r.message.contains(&format!("the file `{file_name}`")),
            "{file_name}: {}",
            r.message
        );
    }
}

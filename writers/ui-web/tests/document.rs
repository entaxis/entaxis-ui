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
use spec_protocol::File;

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

/// The checked model of `.model/`, the files `rel` and the units `inline`
/// (name, text).
fn model(rel: &[String], inline: &[(&str, &str)]) -> Model {
    let mut names = spec_files(".model");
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
        .map(|d| format!("{}: {} {:?}", d.code, d.message, d.span))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    checked.model.expect("a model")
}

fn render_guide() -> Vec<File> {
    let mut rel = spec_files("writers/fixtures/document");
    rel.extend(spec_files("writers/fixtures/jsx/document"));
    rel.extend(spec_files("writers/fixtures/kit"));
    let m = model(&rel, &[]);
    ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn file<'f>(files: &'f [File], path: &str) -> &'f str {
    &files
        .iter()
        .find(|f| f.path == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text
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

const GUIDE: &str = "guide.html";

#[test]
fn the_guide_page_renders_its_document_kinds() {
    let files = render_guide();
    let paths: Vec<&str> = files.iter().map(|f| f.path.as_str()).collect();
    assert_eq!(paths, [GUIDE, "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/document-page");
    for f in &files {
        let path = out.join(&f.path);
        std::fs::create_dir_all(path.parent().expect("a directory")).expect("the review directory");
        std::fs::write(path, &f.text).expect("a file written for review");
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

fn render(unit: &str) -> Result<Vec<File>, ui_web::Refusal> {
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

//! The writer over the synthetic trace page (records/console-design.md
//! D50): the screen writers/fixtures/jsx/trace/Trace.jsx as the reader writes
//! it (writers/fixtures/trace, captured from the reader), the kit's units of
//! writers/fixtures/kit, and the screen's page and transport beside the
//! screen. It covers entry arguments, query parameters and a list keyed by
//! position (`writers/fixtures/model-01/ir.spec`, RepeatKey). The output is held byte for byte
//! to tests/golden/trace-page/ and also written to
//! build/writers/ui-web/trace-page/ for review; the browser test serves it
//! beside the console. `UI_WEB_BLESS=1` writes the golden file anew.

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

/// The checked model of `writers/fixtures/model-01/` and the files `rel`.
fn model(rel: &[String]) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(rel.iter().cloned());
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name,
        })
        .collect();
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

fn render() -> Vec<WrittenFile> {
    let mut rel = spec_files("writers/fixtures/trace");
    rel.extend(spec_files("writers/fixtures/jsx/trace"));
    rel.extend(spec_files("writers/fixtures/kit"));
    let m = model(&rel);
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

/// The live program the page holds.
fn live(page: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

#[test]
fn the_trace_page_renders_its_list_keyed_by_position() {
    let files = render();
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["trace.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/trace-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/trace-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("trace.html"), file(&files, "trace.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("trace.html"))
        .unwrap_or_else(|e| panic!("golden trace.html: {e}"));
    assert!(
        file(&files, "trace.html") == expected,
        "trace.html differs from tests/golden/trace-page; see build/writers/ui-web/trace-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// A repetition keyed by position binds each item's index to `pos`, which
/// is its key and the segment of its instance path.
#[test]
fn a_list_keyed_by_position_binds_the_index_as_its_key() {
    let files = render();
    let page = file(&files, "trace.html");
    let bindings = live(page)["bindings"].clone();
    let each = bindings
        .as_array()
        .expect("the bindings")
        .iter()
        .find(|b| b.get("each").is_some())
        .expect("a live repetition");
    let pos = each["pos"].as_str().expect("the position variable");
    assert_eq!(each["key"], serde_json::json!({ "p": [pos] }));
    assert_eq!(
        each["path"],
        serde_json::json!(["trace.lines.", { "sx": [{ "x": { "p": [pos] } }] }])
    );
    assert!(
        page.contains("<h1 id=\"trace.title\" class=\"kit-heading\">Session trace</h1>"),
        "{page}"
    );
}

/// The page's arguments are shown as they are, and the Query reads its
/// lines with the query parameter `limit`, a field the page's argument
/// gives, and `initial`, a constant of the use.
#[test]
fn the_trace_page_reads_with_its_query_parameters() {
    let files = render();
    let page = file(&files, "trace.html");
    assert!(
        page.contains("<p id=\"trace.note\" class=\"kit-paragraph\">The last 50 steps</p>"),
        "{page}"
    );
    let p = live(page);
    assert_eq!(
        p["uses"]["lines"]["query"],
        serde_json::json!([["limit", "nat", { "f": "limit" }], ["initial", "bool", { "v": true }]])
    );
    assert_eq!(
        p["bindings"][0],
        serde_json::json!({ "query": "lines", "args": { "limit": { "n": "50" } }, "as": "v1" })
    );
}

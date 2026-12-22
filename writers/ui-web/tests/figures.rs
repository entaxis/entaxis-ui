//! Key figures and toned badges (records/console-design.md D100): the
//! synthetic screen writers/fixtures/jsx/figures/Figures.jsx as the reader
//! writes it (writers/fixtures/figures, captured from the reader), the kit's
//! units of writers/fixtures/kit and the screen's page, rendered to
//! tests/golden/figures-page/figures.html (`UI_WEB_BLESS=1` writes it anew)
//! and to build/writers/ui-web/figures-page/ for review and the browser
//! test. A figure is a row of its number, unit, label and trend, each with
//! its kit variant; a badge and a trend carry their tone as `data-tone`; a
//! tone the IR does not know, and one known only at run time, are refused
//! by name.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{WriterRequest, WrittenFile};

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

/// The checked model of `writers/fixtures/model-01/`, the read screen, its page and the kit's
/// units, each text through `edit` (name, text).
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/figures"));
    names.extend(spec_files("writers/fixtures/jsx/figures"));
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

fn page(files: &[WrittenFile]) -> &str {
    files
        .iter()
        .find(|f| f.path() == "figures.html")
        .expect("figures.html")
        .text()
        .expect("a text file")
}

fn render() -> Vec<WrittenFile> {
    ui_web::render(&model(&|_, t| t)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

#[test]
fn the_figures_page_is_its_golden_page() {
    let files = render();
    let out = root().join("build/writers/ui-web/figures-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/figures-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("figures.html"), page(&files)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("figures.html"))
        .unwrap_or_else(|e| panic!("golden figures.html: {e}"));
    assert!(
        page(&files) == expected,
        "figures.html differs from tests/golden/figures-page; see build/writers/ui-web/figures-page"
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

/// The text of `page` between `open` and the next `close`.
fn between<'t>(page: &'t str, open: &str, close: &str) -> &'t str {
    let start = page.find(open).unwrap_or_else(|| panic!("no {open}")) + open.len();
    let end = start + page[start..].find(close).expect("its end");
    &page[start..end]
}

/// A single file (records/console-design.md D104) of a page without live
/// bindings, a static report opened from file:// with no API (org adr-0028
/// and adr-0029): the page alone, no app.css and no app.js; its `<style>`
/// is the site's app.css and its module script the runtime, byte for byte,
/// and its HTML and live program are the site page's. The output is held
/// byte for byte to tests/golden/single-file/figures.html, which the browser
/// test opens from a file:// URL; `UI_WEB_BLESS=1` writes it anew. A page
/// with live bindings is refused (tests/console.rs).
#[test]
fn the_figures_page_as_a_single_file_holds_the_style_sheet_and_the_runtime() {
    let mut request = WriterRequest::new("ui-web", model(&|_, t| t));
    request
        .options
        .insert("output".into(), "single-file".into());
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["figures.html"]);
    let single = answer.files[0].text().expect("a text file");
    let site = render();
    let css = site
        .iter()
        .find(|f| f.path() == "app.css")
        .expect("app.css")
        .text()
        .expect("a text file");
    assert!(single.contains(&format!("<style>\n{css}</style>\n")));
    assert!(single.contains(&format!(
        "<script type=\"module\">\n{}</script>\n",
        ui_web::RUNTIME
    )));
    assert!(!single.contains("<link ") && !single.contains("<script type=\"module\" src="));
    let site_page = page(&site);
    for (open, close) in [
        ("<main id=\"ui-root\">", "</main>"),
        (
            "<script type=\"application/json\" id=\"ui-live\">",
            "</script>",
        ),
    ] {
        assert_eq!(
            between(single, open, close),
            between(site_page, open, close)
        );
    }
    assert!(single.contains("\"bindings\":[]"));
    let out = root().join("build/writers/ui-web/single-file");
    std::fs::create_dir_all(&out).expect("the review directory");
    std::fs::write(out.join("figures.html"), single).expect("a file written for review");
    let golden = root().join("writers/ui-web/tests/golden/single-file/figures.html");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("the directory");
        std::fs::write(&golden, single).expect("the golden file");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden single file");
    assert!(
        *single == expected,
        "the single file differs from tests/golden/single-file; see build/writers/ui-web/single-file"
    );
}

/// Each figure is a row of the kit's variants in its order, its trend with
/// its tone; each badge carries its tone, the one without a tone neutral.
#[test]
fn figures_and_badges_carry_their_variants_and_tones() {
    let files = render();
    let html = page(&files);
    for fragment in [
        "<div id=\"figures.kpis\" class=\"Row kit-kpi-row\">",
        "<div id=\"figures.kpis.latency\" class=\"Row kit-kpi\">",
        "<p id=\"figures.kpis.latency.value\" class=\"kit-kpi-value\">42</p>",
        "<p id=\"figures.kpis.latency.unit\" class=\"kit-kpi-unit\">ms</p>",
        "<p id=\"figures.kpis.latency.label\" class=\"kit-kpi-label\">Median latency</p>",
        "<p id=\"figures.kpis.latency.trend\" class=\"kit-kpi-trend\" data-tone=\"warn\">up 8 ms</p>",
        "<p id=\"figures.kpis.requests.trend\" class=\"kit-kpi-trend\" data-tone=\"ok\">",
        "<p id=\"figures.kpis.errors.trend\" class=\"kit-kpi-trend\" data-tone=\"error\">",
        "<p id=\"figures.badges.draft\" class=\"kit-badge\" data-tone=\"neutral\">Draft</p>",
        "<p id=\"figures.badges.passed\" class=\"kit-badge\" data-tone=\"ok\">Passed</p>",
        "<p id=\"figures.badges.slow\" class=\"kit-badge\" data-tone=\"warn\">Slow</p>",
        "<p id=\"figures.badges.failed\" class=\"kit-badge\" data-tone=\"error\">Failed</p>",
        "<p id=\"figures.period\" class=\"kit-paragraph\">This week</p>",
    ] {
        assert!(html.contains(fragment), "{fragment}\n{html}");
    }
}

/// A Badge's tone goes through the kit's mapping, which gives a tone its own
/// tone and any other value the default: the read unit's argument `ok` set
/// to `loud` shows the neutral tone.
#[test]
fn a_tone_that_is_none_of_the_four_takes_the_kits_default() {
    let edit = |n: &str, t: String| {
        if n.ends_with("Figures.spec") {
            t.replacen("literal = \"ok\"", "literal = \"loud\"", 1)
        } else {
            t
        }
    };
    let files = ui_web::render(&model(&edit)).unwrap_or_else(|r| panic!("{}", r.message));
    let html = page(&files);
    assert!(
        html.contains(
            "<p id=\"figures.kpis.requests.trend\" class=\"kit-kpi-trend\" data-tone=\"neutral\">"
        ),
        "{html}"
    );
}

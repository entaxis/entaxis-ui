//! The synthetic workbench screen (records/console-design.md D140), a
//! workbench as entaxis-studio shows one: writers/fixtures/jsx/workbench/
//! Workbench.jsx as the reader writes it (writers/fixtures/workbench), the
//! kit's units, its transport and its page, built with the service of
//! writers/fixtures/console-kinds as the model's, rendered to
//! tests/golden/workbench-page/workbench.html (`UI_WEB_BLESS=1` writes it
//! anew) and to build/writers/ui-web/workbench-page/ for review and the
//! browser test. A count of a list known when the page is built is folded
//! into the page's HTML; a count of live data is the expression `count` of
//! the live program, which the runtime evaluates (D140). A comparison of
//! values known when the page is built is folded into the tone its mapping
//! gives; a live one is the ordering of the live program, whose Boolean the
//! mapping maps (D141).

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::File;

const SERVICE: &str = "writers/fixtures/console-kinds/kinds.spec";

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

/// The checked model of `.model/`, the read screen, its page and transport,
/// the kit's units and the service, each text through `edit`.
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/workbench"));
    names.extend(spec_files("writers/fixtures/jsx/workbench"));
    names.extend(spec_files("writers/fixtures/kit"));
    names.push(SERVICE.into());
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

fn render(edit: &dyn Fn(&str, String) -> String) -> Result<Vec<File>, ui_web::Refusal> {
    ui_web::render(&model(edit))
}

fn rendered() -> Vec<File> {
    render(&|_, t| t).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn page(files: &[File]) -> &str {
    &files
        .iter()
        .find(|f| f.path == "workbench.html")
        .expect("workbench.html")
        .text
}

fn live(html: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let at = html.find(open).expect("the live program") + open.len();
    let end = at + html[at..].find("</script>").expect("its end");
    serde_json::from_str(&html[at..end]).expect("JSON")
}

/// Every expression of the live program whose operator is `op`.
fn operations<'v>(v: &'v serde_json::Value, op: &str, out: &mut Vec<&'v serde_json::Value>) {
    match v {
        serde_json::Value::Object(map) => {
            if let Some(e) = map.get(op) {
                out.push(e);
            }
            for e in map.values() {
                operations(e, op, out);
            }
        }
        serde_json::Value::Array(items) => {
            for e in items {
                operations(e, op, out);
            }
        }
        _ => {}
    }
}

#[test]
fn the_workbench_page_is_its_golden_page() {
    let files = rendered();
    let out = root().join("build/writers/ui-web/workbench-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(&f.path), &f.text).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/workbench-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("workbench.html"), page(&files)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("workbench.html"))
        .unwrap_or_else(|e| panic!("golden workbench.html: {e}"));
    assert!(
        page(&files) == expected,
        "workbench.html differs from tests/golden/workbench-page; see \
         build/writers/ui-web/workbench-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css = &files
        .iter()
        .find(|f| f.path == "app.css")
        .expect("app.css")
        .text;
    assert!(*css == text("writers/ui-web/tests/golden/console-kinds/app.css"));
}

/// The number of the model's types is known when the page is built: the
/// page shows it without script, and the live program counts nothing of
/// the service view.
#[test]
fn a_count_known_when_built_is_folded() {
    let files = rendered();
    let html = page(&files);
    assert!(
        html.contains(
            "<p id=\"workbench.model.types\" class=\"kit-badge\" data-tone=\"info\">4 types</p>"
        ),
        "{html}"
    );
    let program = live(html);
    let mut counts = Vec::new();
    operations(&program, "count", &mut counts);
    assert!(
        counts.iter().all(|c| !c.to_string().contains("types")),
        "{program}"
    );
}

/// A count of live data is the expression `count` of its path in the live
/// program: the diagnostics' lists and map, and the scenarios.
#[test]
fn a_count_of_live_data_is_the_runtime_s() {
    let files = rendered();
    let program = live(page(&files));
    let mut counts = Vec::new();
    operations(&program, "count", &mut counts);
    let mut fields: Vec<String> = counts
        .iter()
        .map(|c| {
            let path = c["p"].as_array().expect("a path");
            path[1..]
                .iter()
                .map(|s| s.as_str().expect("a field"))
                .collect::<Vec<_>>()
                .join(".")
        })
        .collect();
    fields.sort();
    // The chips count each list twice: in their text and in their tone.
    fields.dedup();
    assert_eq!(
        fields,
        ["data", "data.errors", "data.obligations", "data.warnings"]
    );
}

/// Every comparison of values known when the page is built is folded into
/// the tone its mapping gives: the model has 4 types, and the types' badge
/// is `info` where the comparison holds and `warn` where it does not.
#[test]
fn a_comparison_known_when_built_is_folded_into_its_tone() {
    for (comparison, tone) in [
        ("count(service.types) > 0", "info"),
        ("count(service.types) > 4", "warn"),
        ("count(service.types) >= 4", "info"),
        ("count(service.types) < 4", "warn"),
        ("count(service.types) <= 4", "info"),
        ("count(service.types) == 4", "info"),
        ("count(service.types) != 4", "warn"),
        ("3 < 2", "warn"),
    ] {
        let edit = |n: &str, t: String| {
            if n.ends_with("Workbench.spec") {
                t.replacen(
                    "expression = \"count(service.types) > 0\"",
                    &format!("expression = \"{}\"", comparison.replace('"', "\\\"")),
                    1,
                )
            } else {
                t
            }
        };
        let files = render(&edit).unwrap_or_else(|r| panic!("{comparison}: {}", r.message));
        let html = page(&files);
        assert!(
            html.contains(&format!(
                "<p id=\"workbench.model.types\" class=\"kit-badge\" data-tone=\"{tone}\">4 types</p>"
            )),
            "{comparison}: {html}"
        );
    }
}

/// A comparison of live data is the runtime's: each chip's tone binding
/// holds the ordering of the count and a natural, and the mapping of its
/// Boolean, an unknown one taking the default.
#[test]
fn a_live_comparison_carries_its_ordering_and_the_mapping_of_its_boolean() {
    let files = rendered();
    let program = live(page(&files));
    let tones: Vec<&serde_json::Value> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter_map(|b| b.get("tone"))
        .collect();
    assert_eq!(tones.len(), 3, "{program}");
    let field = |path: &serde_json::Value| path["count"]["p"][2].as_str().map(String::from);
    for (tone, (op, of, n, yes)) in tones.iter().zip([
        ("gt", "errors", "0", "error"),
        ("gt", "warnings", "0", "warn"),
        ("ge", "obligations", "1", "warn"),
    ]) {
        let test = &tone["of"][0]["x"][op];
        assert_eq!(field(&test[0]).as_deref(), Some(of), "{tone}");
        assert_eq!(test[1], serde_json::json!({ "n": n }), "{tone}");
        assert_eq!(
            tone["cases"],
            serde_json::json!({ "true": yes, "false": "ok" }),
            "{tone}"
        );
        assert_eq!(tone["default"], "neutral");
    }
}

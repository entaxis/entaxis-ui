//! Tones a mapping gives a value (records/console-design.md D101): the
//! synthetic screen writers/fixtures/jsx/tones/Tones.jsx as the reader writes
//! it (writers/fixtures/tones), the kit's units, its transport and its page,
//! rendered to tests/golden/tones-page/tones.html (`UI_WEB_BLESS=1` writes it
//! anew) and to build/writers/ui-web/tones-page/ for review and the browser
//! test. A badge whose value is known when the page is built takes the tone
//! of its case there; a live badge carries the mapping in the live program,
//! which the runtime reads; a mapping that is no mapping of tones is refused
//! by name, and a value no case names takes the default.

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

/// The checked model of `writers/fixtures/model-01/`, the read screen, its page and transport
/// and the kit's units, each text through `edit`.
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/tones"));
    names.extend(spec_files("writers/fixtures/jsx/tones"));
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
        .find(|f| f.path() == "tones.html")
        .expect("tones.html")
        .text()
        .expect("a text file")
}

fn render(edit: &dyn Fn(&str, String) -> String) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    ui_web::render(&model(edit))
}

fn live(html: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let at = html.find(open).expect("the live program") + open.len();
    let end = at + html[at..].find("</script>").expect("its end");
    serde_json::from_str(&html[at..end]).expect("JSON")
}

#[test]
fn the_tones_page_is_its_golden_page() {
    let files = render(&|_, t| t).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let out = root().join("build/writers/ui-web/tones-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/tones-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("tones.html"), page(&files)).expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("tones.html"))
        .unwrap_or_else(|e| panic!("golden tones.html: {e}"));
    assert!(
        page(&files) == expected,
        "tones.html differs from tests/golden/tones-page; see build/writers/ui-web/tones-page"
    );
}

/// The badge whose value is known when the page is built takes the tone of
/// its case in the page's HTML; the live badge's binding holds the value's
/// parts and the mapping, its cases and its default.
#[test]
fn a_known_value_takes_its_tone_when_built_and_a_live_one_carries_the_mapping() {
    let files = render(&|_, t| t).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    assert!(
        html.contains("<p id=\"tones.fixed\" class=\"kit-badge\" data-tone=\"error\">Closed</p>"),
        "{html}"
    );
    let program = live(html);
    let tones: Vec<&serde_json::Value> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter_map(|b| b.get("tone"))
        .collect();
    assert_eq!(tones.len(), 1, "{program}");
    assert_eq!(
        tones[0]["cases"],
        serde_json::json!({ "Absent": "warn", "Open": "ok", "Closed": "error" })
    );
    assert_eq!(tones[0]["default"], "neutral");
    assert!(tones[0]["of"].to_string().contains("state"), "{}", tones[0]);
}

/// A value no case names takes the default, built or live alike: the kit's
/// own mapping makes a tone name its tone and any other value neutral.
#[test]
fn a_value_no_case_names_takes_the_default() {
    let edit = |n: &str, t: String| {
        if n.ends_with("Tones.spec") {
            t.replacen("literal = \"Closed\"", "literal = \"Paused\"", 1)
        } else {
            t
        }
    };
    let files = render(&edit).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert!(
        page(&files).contains("<p id=\"tones.fixed\" class=\"kit-badge\" data-tone=\"neutral\">"),
        "{}",
        page(&files)
    );
}

/// A mapping that names a tone that is none of the four, a value twice, no
/// default, or an entry without its `=` is refused by name.
#[test]
fn a_mapping_that_is_no_mapping_of_tones_is_refused_by_name() {
    for (mapping, why) in [
        (
            "Absent=warn, Open=loud, *=neutral",
            "the tone `loud` of `Open`: a tone is neutral, ok, info, warn or error",
        ),
        ("Open=ok, Open=warn, *=neutral", "the value `Open` twice"),
        (
            "Open=ok, Closed=error",
            "no default, `*=tone`, the tone of any other value",
        ),
        ("Open, *=neutral", "the entry `Open` is no `value=tone`"),
        ("Open=ok, *=neutral, *=warn", "a second default, `*`"),
    ] {
        let edit = |n: &str, t: String| {
            if n.ends_with("Tones.spec") {
                t.replacen(
                    "literal = \"Absent=warn, Open=ok, Closed=error, *=neutral\"",
                    &format!("literal = \"{mapping}\""),
                    1,
                )
            } else {
                t
            }
        };
        let r = match render(&edit) {
            Ok(_) => panic!("written: {mapping}"),
            Err(r) => r,
        };
        assert_eq!(r.code, "ui-web-invalid", "{mapping}: {}", r.message);
        assert!(
            r.message
                .contains(&format!("the mapping of tones `{mapping}`: {why}")),
            "{mapping}: {}",
            r.message
        );
    }
}

//! End-to-end Markdown rendering through `ui_web::render_with` for a `Text`
//! element with `role = Markdown` referencing a `std::core::Resource` `.md` file.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{BinaryFile, WrittenFile};
use ui_web::Options;

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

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

fn markdown_model() -> (Model, String) {
    let mut sources: Vec<SourceFile> = spec_files("writers/fixtures/model-01")
        .into_iter()
        .map(|name| {
            let mut text = std::fs::read_to_string(root().join(&name)).expect("a source");
            if name.ends_with("semantics.spec") {
                text = text.replace("| Brand | Log", "| Brand | Log | Markdown");
            }
            SourceFile { text, name }
        })
        .collect();

    let dir = std::env::temp_dir().join(format!("ui-web-md-test-{}", std::process::id()));
    std::fs::create_dir_all(&dir).expect("temp dir");
    let doc_file = dir.join("guide.md");
    std::fs::write(&doc_file, "# Guide\n").expect("write guide.md");
    let page_path = dir.join("markdown_test.spec");
    let page_spec = r#"spec 0.1

package docs

use ui::{Body, Component, Element, Page, Run, Semantics, TextRuns}

guide : Resource {
    path = "guide.md"
    media = "text/markdown"
}

docsPage : Page {
    file = "docs.html"
    title = "Docs"
    language = "en"
    entry = docs_view
}

docs_view : Component {
    symbol = "DocsView"
    body = docs_b
}

docs_b : Body {
    form = Element
    element = docs_el
}

docs_el : Element {
    id = "docs"
    kind = Column
    children = [md_b]
}

md_b : Body {
    form = Element
    element = md_el
}

md_el : Element {
    id = "guide"
    kind = Text
    value = md_val
    semantics = md_s
}

md_s : Semantics {
    role = Markdown
}

md_val : TextRuns {
    runs = [md_r]
}

md_r : Run {
    form = Literal
    literal = "docs::guide"
}
"#;
    sources.push(SourceFile {
        text: page_spec.to_string(),
        name: page_path.display().to_string(),
    });
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    (
        checked.model.expect("a model"),
        doc_file.display().to_string(),
    )
}

#[test]
fn markdown_text_role_renders_resource_html() {
    let (model, _) = markdown_model();
    let options = Options {
        resources: vec![BinaryFile {
            path: "guide.md".into(),
            bytes: b"# Guide Title\n\nSafe **bold** and <script>alert(1)</script> text.\n".to_vec(),
        }],
        ..Options::default()
    };
    let files = ui_web::render_with(&model, &options)
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = files
        .iter()
        .find_map(|f| match f {
            WrittenFile::Text(t) if t.path == "docs.html" => Some(t.text.as_str()),
            _ => None,
        })
        .expect("docs.html");
    assert!(html.contains("<div class=\"ui-markdown\">"), "{html}");
    assert!(
        html.contains("<h1 id=\"guide-title\">Guide Title</h1>"),
        "{html}"
    );
    assert!(html.contains("<strong>bold</strong>"), "{html}");
    assert!(!html.contains("<script>"), "{html}");
    assert!(html.contains("&lt;script&gt;"), "{html}");
}

#[test]
fn markdown_text_role_refuses_missing_resource() {
    let (model, _) = markdown_model();
    let err = ui_web::render_with(&model, &Options::default()).expect_err("must fail closed");
    assert!(err.message.contains("guide"), "{}", err.message);
}

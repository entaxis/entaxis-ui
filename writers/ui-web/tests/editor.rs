//! The writer over the synthetic editor page (records/console-design.md
//! D105 to D109): the screen writers/fixtures/jsx/editor/Editor.jsx as the
//! reader writes it (writers/fixtures/editor, captured from the reader), the
//! kit's units of writers/fixtures/kit, and the screen's page and transport
//! beside the screen. Its form holds two CodeEditors: the source, whose
//! markers are a list of ui::Marker and whose Tab key indents, and the
//! notes, whose markers are findings of the same fields and a code of their
//! own, and whose Tab key moves on. The output is held byte for byte to
//! tests/golden/editor-page/, which the runtime's node tests and the browser
//! test read; it is also written to build/writers/ui-web/editor-page/ for
//! review. `UI_WEB_BLESS=1` writes the golden file anew.
//!
//! A CodeEditor is a field: its textarea holds the draft under its form key
//! as a text field's input does, and the parts the runtime fills (the
//! overlay, the gutter, the list of the markers) are the writer's elements
//! and templates. Its texts are the IR's; its markers fit ui::Marker or are
//! refused by name.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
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

/// The checked model of the editor page, each text through `edit` (name,
/// text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/editor"));
    names.extend(spec_files("writers/fixtures/jsx/editor"));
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

/// The page's model with `from` replaced by `to` in the file ending in
/// `file`, which must hold it.
fn edited(file: &str, from: &str, to: &str) -> Model {
    checked(&|name, t| {
        if name.ends_with(file) {
            assert!(t.contains(from), "{file} holds no {from}");
            t.replace(from, to)
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

fn render(m: &Model) -> Vec<File> {
    ui_web::render(m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The refusal of the model `m`: its code and message.
fn refusal(m: &Model) -> (String, String) {
    match ui_web::render(m) {
        Ok(_) => panic!("the page renders"),
        Err(r) => (r.code.to_string(), r.message),
    }
}

fn file<'f>(files: &'f [File], path: &str) -> &'f str {
    &files
        .iter()
        .find(|f| f.path == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text
}

/// The live program the page holds.
fn live(page: &str) -> Json {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

/// The bindings of the program's code editors, in order.
fn editors(program: &Json) -> Vec<&Json> {
    program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("editor").is_some())
        .collect()
}

#[test]
fn the_editor_page_renders_as_its_golden_file() {
    let files = render(&checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}")));
    let paths: Vec<&str> = files.iter().map(|f| f.path.as_str()).collect();
    assert_eq!(paths, ["editor.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/editor-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(&f.path), &f.text).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/editor-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("editor.html"), file(&files, "editor.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("editor.html"))
        .unwrap_or_else(|e| panic!("golden editor.html: {e}"));
    assert!(
        file(&files, "editor.html") == expected,
        "editor.html differs from tests/golden/editor-page; see build/writers/ui-web/editor-page"
    );
}

#[test]
fn a_code_editor_is_a_textarea_under_its_overlay_beside_its_gutter_above_its_list() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let found = editors(&program);
    assert_eq!(found.len(), 2, "the source and the notes");
    // The editors lie in the Query's template, its markup the template's.
    let markup = page.as_str();
    for part in [
        "<div aria-hidden=\"true\" class=\"ui-editor-gutter\">",
        "<div class=\"ui-editor-sizer\" data-editor=\"sizer\"></div>",
        "<div class=\"ui-editor-numbers\" data-editor=\"numbers\"></div>",
        "<template data-editor=\"gutter\"><div class=\"ui-editor-gutter-line\">\
         <span class=\"ui-editor-number\" data-editor=\"number\"></span>\
         <span class=\"ui-editor-icon\" data-editor=\"icon\"></span></div></template>",
        "<div aria-hidden=\"true\" class=\"ui-editor-overlay\" data-editor=\"overlay\"></div>",
        "<template data-editor=\"line\"><div class=\"ui-editor-line\"></div></template>",
        "<template data-editor=\"mark\"><mark class=\"ui-editor-mark\"></mark></template>",
        "<template data-editor=\"marker\"><li class=\"ui-editor-item\">\
         <span class=\"ui-editor-icon\" data-editor=\"icon\"></span>\
         <button class=\"ui-editor-marker\" data-editor=\"button\" type=\"button\"></button>\
         </li></template>",
    ] {
        assert_eq!(markup.matches(part).count(), 2, "{part}");
    }
    // The textarea holds the draft as a text field's input does, described
    // by its hint and the list of its markers' messages, which its heading
    // names.
    assert!(markup.contains(
        "<textarea aria-describedby=\"editor.live.form.source-hint \
         editor.live.form.source-markers\" autocapitalize=\"off\" autocomplete=\"off\" \
         class=\"ui-editor-input\" data-editor=\"input\" data-value=\"text\" \
         id=\"editor.live.form.source-input\" name=\"source\" spellcheck=\"false\" \
         wrap=\"off\"></textarea>"
    ));
    assert!(markup.contains("name=\"notes\""), "the form key notes");
    assert_eq!(markup.matches("<textarea ").count(), 2);
    assert!(markup.contains("<label for=\"editor.live.form.notes-input\">Notes</label>"));
    assert!(markup.contains(
        "<div aria-labelledby=\"editor.live.form.source-markers-heading\" \
         class=\"ui-editor-markers\" role=\"group\">\
         <p class=\"ui-editor-heading\" id=\"editor.live.form.source-markers-heading\">Problems</p>\
         <ol class=\"ui-editor-list\" data-editor=\"list\" id=\"editor.live.form.source-markers\"></ol>"
    ));
}

#[test]
fn the_editors_bind_their_markers_live_and_their_tab_key_when_the_page_is_built() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let found = editors(&program);
    let source = found[0]["editor"].clone();
    let notes = found[1]["editor"].clone();
    assert_eq!(source["tab"], json!(true));
    assert_eq!(notes["tab"], json!(false));
    let path = |e: &Json| e["markers"]["p"].as_array().expect("a path").clone();
    assert_eq!(path(&source)[1..], [json!("data"), json!("markers")]);
    assert_eq!(path(&notes)[1..], [json!("data"), json!("findings")]);
    // The kit's texts: the list's heading, the severities and a marker.
    assert_eq!(
        found[0]["messages"],
        json!({
            "heading": ["Problems"],
            "error": ["Error"],
            "warning": ["Warning"],
            "note": ["Note"],
            "marker": [
                { "ph": "severity" }, " at line ", { "ph": "line" }, ", column ",
                { "ph": "column" }, ": ", { "ph": "message" },
            ],
        })
    );
    assert!(page.contains(">Problems</p>"), "the heading");
    // The answer's types reach the markers of both editors, ui::Marker's and
    // the findings' of the same fields.
    for t in [
        "ui::Marker",
        "ui::TextPosition",
        "ui::MarkerSeverity",
        "Finding",
        "FindingPlace",
        "FindingLevel",
    ] {
        assert!(program["types"].get(t).is_some(), "the type {t}");
    }
}

#[test]
fn the_editors_texts_are_the_irs() {
    let m = edited(
        "kit/CodeEditor.spec",
        "default = \"Problems\"",
        "default = \"Probleme\"",
    );
    let page = file(&render(&m), "editor.html").to_string();
    assert!(page.contains(">Probleme</p>"), "the IR's heading");
    assert!(!page.contains("Problems"), "no other heading");
    let m = edited(
        "kit/CodeEditor.spec",
        "default = \"{severity} at line {line}, column {column}: {message}\"",
        "default = \"{message} ({severity}, {line}:{column})\"",
    );
    let page = file(&render(&m), "editor.html").to_string();
    let program = live(&page);
    assert_eq!(
        editors(&program)[0]["messages"]["marker"],
        json!([
            { "ph": "message" }, " (", { "ph": "severity" }, ", ", { "ph": "line" }, ":",
            { "ph": "column" }, ")",
        ])
    );
}

#[test]
fn markers_of_another_shape_are_refused_by_the_place_that_does_not_fit() {
    let transport = "jsx/editor/transport.spec";
    for (from, to, why) in [
        (
            "    severity : FindingLevel\n",
            "    severity : Text\n",
            "argument `markers` of CodeEditor: an item: the field `severity` of Finding: a Text \
             is no ui::MarkerSeverity",
        ),
        (
            "type FindingLevel = Error | Warning\n",
            "type FindingLevel = Error | Info\n",
            "the field `severity` of Finding: a FindingLevel is no ui::MarkerSeverity: the member \
             Info is none of Error, Warning, Note",
        ),
        (
            "    message : Text\n}\n\n# The check",
            "    text : Text\n}\n\n# The check",
            "an item: Finding declares no field `message` of ui::Marker",
        ),
        (
            "    column : Natural\n}\n\n# A finding",
            "    column : Text\n}\n\n# A finding",
            "the field `from` of Finding: the field `column` of FindingPlace: a Text is no Natural",
        ),
        (
            "    to : FindingPlace\n",
            "    to : Option<FindingPlace>\n",
            "the field `to` of Finding: a Option<FindingPlace> is no ui::TextPosition",
        ),
        (
            "    findings : List<Finding> = []\n",
            "    findings : Text = \"\"\n",
            "argument `markers` of CodeEditor: a Text is no List<ui::Marker>",
        ),
    ] {
        let (code, message) = refusal(&edited(transport, from, to));
        assert_eq!(code, "ui-web-invalid", "{to}: {message}");
        assert!(message.contains(why), "{to}: {message}");
    }
}

#[test]
fn the_tab_key_is_the_authors_choice_when_the_page_is_built() {
    let (code, message) = refusal(&edited(
        "fixtures/editor/Editor.spec",
        "editor_n7_a_tabIndents_v : Binding {\n    expression = \"true\"\n}",
        "editor_n7_a_tabIndents_v : Binding {\n    expression = \"check.phase == Ready\"\n    \
         dependencies = [\"check.phase\"]\n}",
    ));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.contains("the Tab key's indentation of a CodeEditor known only at run time"),
        "{message}"
    );
}

#[test]
fn a_code_editor_names_each_text_it_shows_and_its_attributes_belong_to_it() {
    let kit = "kit/CodeEditor.spec";
    // The checker decides that a CodeEditor names each of its texts.
    let errors = checked(&|name, t| {
        if name.ends_with(kit) {
            t.replace(
                "messages = [kitCodeEditor_n0_headingMessage, ",
                "messages = [",
            )
        } else {
            t
        }
    })
    .expect_err("a CodeEditor without its heading");
    assert!(
        errors[0].contains("`ui::kit::kitCodeEditor_n0_sem` fails the check `control == CodeEditor implies contains(messages.code, \"heading\")"),
        "{errors:?}"
    );
    let (code, message) = refusal(&edited(
        kit,
        "default = \"Problems\"",
        "default = \"Problems of {label}\"",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("the message `heading` of a CodeEditor: the placeholder `{label}`, which the case does not give; it gives none"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        kit,
        "default = \"{severity} at line {line}, column {column}: {message}\"",
        "default = \"{severity} in {file}\"",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(message.contains("the placeholder `{file}`"), "{message}");
    // The markers and the Tab key belong to a CodeEditor alone.
    let (code, message) = refusal(&edited(
        kit,
        "    control = CodeEditor\n    label = kitCodeEditor_n0_label\n    messages = \
         [kitCodeEditor_n0_headingMessage, kitCodeEditor_n0_errorMessage, \
         kitCodeEditor_n0_warningMessage, kitCodeEditor_n0_noteMessage, \
         kitCodeEditor_n0_markerMessage]\n",
        "    control = TextField\n    label = kitCodeEditor_n0_label\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("the markers and the Tab key's indentation (`markers`, `tabIndents`) belong to a CodeEditor"),
        "{message}"
    );
    // A CodeEditor takes no `required`: its text may be empty.
    let (code, message) = refusal(&edited(
        kit,
        "    markers = kitCodeEditor_n0_markers\n",
        "    required = kitCodeEditor_n0_tabIndents\n    markers = kitCodeEditor_n0_markers\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("`required` belongs to a control that may lack a value"),
        "{message}"
    );
}

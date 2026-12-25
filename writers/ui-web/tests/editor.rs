//! The writer over the synthetic editor page (records/console-design.md
//! D129 to D136): the screen writers/fixtures/jsx/editor/Editor.jsx as the
//! reader writes it (writers/fixtures/editor, captured from the reader), the
//! kit's units of writers/fixtures/kit, and the screen's page and transport
//! beside the screen. Its form holds a TextField and two CodeEditors: the
//! caption and the source take their first text from the data; the source's
//! markers are studio's diagnostics, its lines studio's lines of classed
//! runs, and its Tab key indents; the notes' markers are of ui::Marker and
//! their Tab key moves on. A CodeView beside the form shows the source's
//! lines and markers. The output is held byte for byte to
//! tests/golden/editor-page/, which the runtime's node tests and the browser
//! test read; it is also written to build/writers/ui-web/editor-page/ for
//! review. `UI_WEB_BLESS=1` writes the golden file anew.
//!
//! A CodeEditor is a field: its textarea holds the draft under its form key
//! as a text field's input does, and the parts the runtime fills (the
//! overlay, the gutter, the list of the markers) are the writer's elements
//! and templates. Its texts are the IR's; its markers fit ui::Marker and its
//! lines ui::CodeLine, or are refused by name.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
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

/// The checked model of the editor page, each text through `edit` (name,
/// text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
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

fn render(m: &Model) -> Vec<WrittenFile> {
    ui_web::render(m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The refusal of the model `m`: its code and message.
fn refusal(m: &Model) -> (String, String) {
    match ui_web::render(m) {
        Ok(_) => panic!("the page renders"),
        Err(r) => (r.code.to_string(), r.message),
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
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["editor.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/editor-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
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
    assert_eq!(found.len(), 3, "the source, the notes and the view");
    // The editors and the view lie in the Query's template, its markup the
    // template's; each has the writer's parts and templates.
    let markup = page.as_str();
    for part in [
        "<div aria-hidden=\"true\" class=\"ui-editor-gutter\">",
        "<div class=\"ui-editor-sizer\" data-editor=\"sizer\"></div>",
        "<div class=\"ui-editor-numbers\" data-editor=\"numbers\"></div>",
        "<template data-editor=\"gutter\"><div class=\"ui-editor-gutter-line\">\
         <span class=\"ui-editor-number\" data-editor=\"number\"></span>\
         <span class=\"ui-editor-icon\" data-editor=\"icon\"></span></div></template>",
        "<template data-editor=\"line\"><div class=\"ui-editor-line\"></div></template>",
        "<template data-editor=\"run\"><span class=\"ui-editor-run\"></span></template>",
        "<template data-editor=\"mark\"><mark class=\"ui-editor-mark\"></mark></template>",
        "<template data-editor=\"marker\"><li class=\"ui-editor-item\">\
         <span class=\"ui-editor-icon\" data-editor=\"icon\"></span>\
         <button class=\"ui-editor-marker\" data-editor=\"button\" type=\"button\"></button>\
         </li></template>",
    ] {
        assert_eq!(markup.matches(part).count(), 3, "{part}");
    }
    assert_eq!(
        markup
            .matches(
                "<div aria-hidden=\"true\" class=\"ui-editor-overlay\" data-editor=\"overlay\"></div>"
            )
            .count(),
        2,
        "an overlay in each editor"
    );
    // The textarea holds the draft as a text field's input does, described
    // by its hint and the list of its markers' messages, which its heading
    // names.
    assert!(markup.contains(
        "<textarea aria-describedby=\"editor.live.form.source-hint \
         editor.live.form.source-markers\" autocapitalize=\"off\" autocomplete=\"off\" \
         class=\"ui-editor-input\" data-editor=\"input\" data-value=\"text\" \
         id=\"editor.live.form.source-input\" name=\"source\" spellcheck=\"false\" \
         wrap=\"off\""
    ));
    assert!(markup.contains("name=\"notes\""), "the form key notes");
    // The remark is a text field of three lines (D240), no code editor.
    assert_eq!(markup.matches("<textarea ").count(), 3);
    let remark = markup
        .split("<textarea ")
        .find(|t| t.contains("id=\"editor.live.form.remark-input\""))
        .expect("the remark's textarea");
    let remark = &remark[..remark.find('>').expect("its end")];
    assert!(remark.contains("rows=\"3\""), "{remark}");
    assert!(remark.contains("data-value=\"text\""), "{remark}");
    assert!(!remark.contains("data-editor"), "{remark}");
    assert!(markup.contains("<label for=\"editor.live.form.notes-input\">Notes</label>"));
    assert!(markup.contains(
        "<div aria-labelledby=\"editor.live.form.source-markers-heading\" \
         class=\"ui-editor-markers\" role=\"group\">\
         <p class=\"ui-editor-heading\" id=\"editor.live.form.source-markers-heading\">Problems</p>\
         <ol class=\"ui-editor-list\" data-editor=\"list\" id=\"editor.live.form.source-markers\"></ol>"
    ));
    // The source's editor highlights: its overlay draws the text, the notes'
    // only the marks.
    assert_eq!(
        markup
            .matches("<div class=\"ui-editor-code\" data-highlight=\"\">")
            .count(),
        1
    );
}

#[test]
fn a_code_view_shows_its_lines_in_a_named_frame_described_by_its_markers() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let markup = page.as_str();
    assert!(markup.contains(
        "<p class=\"ui-code-label\" id=\"editor.live.view-label\">Checked source</p>\
         <div aria-labelledby=\"editor.live.view-label\" class=\"ui-editor-frame\" role=\"group\">"
    ));
    assert!(markup.contains(
        "<div aria-describedby=\"editor.live.view-hint editor.live.view-markers\" \
         class=\"ui-code-lines\" data-editor=\"overlay\" tabindex=\"0\"></div>"
    ));
    assert!(markup.contains(
        "<ol class=\"ui-editor-list\" data-editor=\"list\" id=\"editor.live.view-markers\"></ol>"
    ));
    let program = live(&page);
    let view = editors(&program)[2];
    assert_eq!(view["editor"]["view"], json!(true));
    assert_eq!(view["editor"].get("tab"), None, "a view takes no Tab key");
    assert_eq!(
        view["messages"].get("changed"),
        None,
        "a view holds no draft"
    );
}

#[test]
fn the_editors_bind_their_markers_lines_and_file_live_and_their_tab_key_when_the_page_is_built() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let found = editors(&program);
    let source = found[0]["editor"].clone();
    let notes = found[1]["editor"].clone();
    let view = found[2]["editor"].clone();
    assert_eq!(source["tab"], json!(true));
    assert_eq!(notes["tab"], json!(false));
    let path = |e: &Json| e["p"].as_array().expect("a path")[1..].to_vec();
    for e in [&source, &view] {
        assert_eq!(path(&e["markers"]), [json!("data"), json!("diagnostics")]);
        assert_eq!(
            path(&e["lines"]),
            [json!("data"), json!("source"), json!("lines")]
        );
        assert_eq!(
            path(&e["file"]),
            [json!("data"), json!("source"), json!("path")]
        );
    }
    assert_eq!(path(&notes["markers"]), [json!("data"), json!("notes")]);
    // The notes leave their lines and file out: absent, not bound (D134).
    assert_eq!(notes.get("lines"), None);
    assert_eq!(notes.get("file"), None);
    // The kit's texts: the list's heading, the severities, a marker and the
    // note of a change under the draft.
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
            "changed": [
                { "ph": "label" },
                ": the text changed on the server since you began editing; your draft is kept",
            ],
        })
    );
    assert!(page.contains(">Problems</p>"), "the heading");
    // The answer's types reach the markers and the lines: studio's
    // diagnostics, places and lines, and ui::Marker's for the notes.
    for t in [
        "ui::Marker",
        "ui::MarkerSpan",
        "ui::MarkerRange",
        "Diagnostic",
        "Place",
        "Position",
        "SourceLine",
        "SourceRun",
    ] {
        assert!(program["types"].get(t).is_some(), "the type {t}");
    }
}

/// The bindings of the program's fields that take a first text from the
/// data, in order.
fn drafts(program: &Json) -> Vec<&Json> {
    program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("initial").is_some())
        .collect()
}

#[test]
fn a_text_field_and_a_code_editor_take_their_first_text_from_the_data() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let found = drafts(&program);
    assert_eq!(
        found.len(),
        4,
        "the caption, the source, the verdict and the part"
    );
    let path = |b: &Json| b["initial"]["p"].as_array().expect("a path")[1..].to_vec();
    assert_eq!(path(found[0]), [json!("data"), json!("caption")]);
    assert_eq!(
        path(found[1]),
        [json!("data"), json!("source"), json!("text")]
    );
    let changed = json!({
        "changed": [
            { "ph": "label" },
            ": the text changed on the server since you began editing; your draft is kept",
        ],
    });
    assert_eq!(found[0]["messages"], changed);
    assert_eq!(found[0]["label"], json!("Caption"));
    assert_eq!(found[1]["messages"], changed);
    assert_eq!(found[1]["label"], json!("Source"));
    // Each wrapper holds the note the runtime fills, empty until then.
    let note = "<p class=\"ui-changed\" data-changed=\"\" role=\"status\"></p>";
    assert_eq!(page.matches(note).count(), 4);
    assert!(page.contains(
        "<div id=\"editor.live.form.caption\" class=\"ui-field kit-field\" data-draft=\"\">"
    ));
    assert_eq!(page.matches("data-draft=\"\"").count(), 4);
}

/// A Choice takes its first option from the data as a field its first text
/// (D244): the binding and the note stand on its fieldset.
#[test]
fn a_choice_takes_its_first_option_from_the_data() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let verdict = drafts(&program)[2].clone();
    assert_eq!(
        verdict["initial"]["p"].as_array().expect("a path")[1..],
        [json!("data"), json!("verdict")]
    );
    assert_eq!(verdict["label"], json!("Verdict"));
    assert_eq!(
        verdict["messages"],
        json!({ "changed": [
            { "ph": "label" },
            ": the answer changed on the server since you chose; your choice is kept",
        ] })
    );
    let choice = page
        .split("<fieldset ")
        .find(|t| t.contains("id=\"editor.live.form.verdict\""))
        .expect("the verdict's fieldset");
    let choice = &choice[..choice.find("</fieldset>").expect("its end")];
    assert!(choice.contains("data-draft=\"\""), "{choice}");
    assert_eq!(choice.matches("type=\"radio\"").count(), 2);
    assert!(
        !choice.contains(" checked"),
        "the runtime chooses: {choice}"
    );
    assert!(
        choice.ends_with("<p class=\"ui-changed\" data-changed=\"\" role=\"status\"></p>"),
        "{choice}"
    );
}

/// A form that binds Change in place of Submit sends itself (D246): its
/// binding says so beside the action, which reads its draft; the form that
/// binds Submit says nothing of it.
#[test]
fn a_form_that_binds_change_sends_itself() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let forms: Vec<&Json> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("submit").is_some())
        .collect();
    assert_eq!(forms.len(), 2, "the form that saves and the one that finds");
    assert_eq!(forms[0].get("changes"), None);
    assert_eq!(forms[1]["changes"], json!(true));
    assert_eq!(forms[1]["submit"]["use"], json!("find"));
    assert_eq!(forms[1]["submit"]["exclusive"], json!(true));

    let unit = "editor/Editor.spec";
    let bound = "    event = Change\n    action = findWord\n    arguments = [editor_n20_x_args]\n    \
                 concurrency = Exclusive\n";
    let (code, message) = refusal(&edited(
        unit,
        bound,
        &bound.replace("Exclusive", "Concurrent"),
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("sends one request at a time: Exclusive"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        unit,
        "events = [editor_n20_change]",
        "events = [editor_n20_change, editor_n6_submit]",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("a form binds one event: Submit, or Change in its place"),
        "{message}"
    );
    // A control alone has no scope for the phase, the answer and the error.
    let (code, message) = refusal(&edited(
        "kit/TextField.spec",
        "    field = kitTextField_n0_name\n",
        "    field = kitTextField_n0_name\n    events = [editor::editor_n20_change]\n",
    ));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message
            .contains("the event Change on a TextField: the page binds Submit or Change on a form"),
        "{message}"
    );
}

/// A Choice of one line is the browser's own list (D247), which holds the
/// form key, the closed set, the first option from the data and, before the
/// entries, the hidden one that stands for no answer.
#[test]
fn a_choice_of_one_line_is_a_list_that_opens() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let part = drafts(&program)[3].clone();
    assert_eq!(
        part["initial"]["p"].as_array().expect("a path")[1..],
        [json!("data"), json!("part")]
    );
    assert_eq!(part["label"], json!("Look in"));
    let list = page.split("<select ").nth(1).expect("the list");
    assert_eq!(page.matches("<select ").count(), 1);
    let (tag, entries) = list.split_once('>').expect("its start");
    for has in [
        "id=\"editor.live.find.part-input\"",
        "name=\"part\"",
        "data-value=\"member\"",
        " required",
    ] {
        assert!(tag.contains(has), "{has}: {tag}");
    }
    assert!(page.contains("<label for=\"editor.live.find.part-input\">Look in</label><select "));
    assert!(
        entries.starts_with("<option value=\"\" hidden>\u{2013}</option><option "),
        "{}",
        &entries[..120]
    );
    let entries = &entries[..entries.find("</select>").expect("its end")];
    assert!(entries.contains("value=\"all\""), "{entries}");
    assert!(
        entries.contains("<template data-ui="),
        "the parts: {entries}"
    );
    assert!(!entries.contains("type=\"radio\""), "{entries}");

    let unit = "editor/Editor.spec";
    let (code, message) = refusal(&edited(
        unit,
        "editor_n22_a_rows_v : Binding {\n    expression = \"1\"\n",
        "editor_n22_a_rows_v : Binding {\n    expression = \"2\"\n",
    ));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.contains("a Choice of 2 lines (`rows`)"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        unit,
        "    form = Literal\n    literal = \"The whole source\"\n",
        "    form = Literal\n    literal = \"The whole source\"\n    inline = Strong\n",
    ));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(
        message.contains("an Option with more than plain text in a Choice of one line"),
        "{message}"
    );
}

/// A button says whether what it chose holds (D245), `false` too, and no
/// other button says anything of it.
#[test]
fn a_button_says_whether_what_it_chose_holds() {
    let page = text("writers/ui-web/tests/golden/editor-page/editor.html");
    let program = live(&page);
    let held: Vec<&Json> = program["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b["a"].get("aria-pressed").is_some())
        .collect();
    assert_eq!(held.len(), 1, "the button that holds the source");
    let of = &held[0]["a"]["aria-pressed"][0]["x"]["istrue"]["p"];
    assert_eq!(
        of.as_array().expect("a path")[1..],
        [json!("data"), json!("held")]
    );

    let (code, message) = refusal(&edited(
        "kit/ActionButton.spec",
        "    expression = \"pressed\"\n    dependencies = [\"pressed\"]\n",
        "    expression = \"id\"\n    dependencies = [\"id\"]\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("whether an ActionButton is pressed (`pressed`) is"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        "kit/TextField.spec",
        "    required = kitTextField_n0_required\n",
        "    required = kitTextField_n0_required\n    pressed = kitTextField_n0_required\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("staying pressed (`pressed`) belongs to an ActionButton"),
        "{message}"
    );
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
    let m = edited(
        "kit/TextField.spec",
        "default = \"{label}: the text changed on the server since you began editing; your draft \
         is kept\"",
        "default = \"Neu auf dem Server: {label}\"",
    );
    let page = file(&render(&m), "editor.html").to_string();
    assert_eq!(
        drafts(&live(&page))[0]["messages"]["changed"],
        json!(["Neu auf dem Server: ", { "ph": "label" }])
    );
}

#[test]
fn markers_and_lines_of_another_shape_are_refused_by_the_place_that_does_not_fit() {
    let transport = "jsx/editor/transport.spec";
    for (from, to, why) in [
        (
            "    severity : Text\n    code : Text\n",
            "    severity : Natural\n    code : Text\n",
            "argument `markers` of CodeEditor: an item: the field `severity` of Diagnostic: a \
             Natural is no Text",
        ),
        (
            "    message : Text\n    rendered",
            "    text : Text\n    rendered",
            "an item: Diagnostic declares no field `message` of ui::Marker",
        ),
        (
            "    column : Natural\n    endLine",
            "    column : Text\n    endLine",
            "the field `span` of Diagnostic: the field `at` of Place: the field `column` of \
             Position: a Text is no Natural",
        ),
        (
            "    at : Option<Position>\n",
            "    at : Position\n",
            "the field `at` of Place: a Position is no Option<ui::MarkerRange>",
        ),
        (
            "    diagnostics : List<Diagnostic> = []\n",
            "    diagnostics : Text = \"\"\n",
            "argument `markers` of CodeEditor: a Text is no List<ui::Marker>",
        ),
        (
            "    class : Option<Text>\n",
            "    class : Natural\n",
            "argument `lines` of CodeEditor: an item: the field `runs` of SourceLine: an item: the \
             field `class` of SourceRun: a Natural is no Option<Text>",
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
        "editor_n8_a_tabIndents_v : Binding {\n    expression = \"true\"\n}",
        "editor_n8_a_tabIndents_v : Binding {\n    expression = \"check.phase == Ready\"\n    \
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
    // The markers, the lines and the file belong to a CodeEditor or a
    // CodeView alone.
    let (code, message) = refusal(&edited(
        kit,
        "    control = CodeEditor\n    label = kitCodeEditor_n0_label\n    messages = \
         [kitCodeEditor_n0_headingMessage, kitCodeEditor_n0_errorMessage, \
         kitCodeEditor_n0_warningMessage, kitCodeEditor_n0_noteMessage, \
         kitCodeEditor_n0_markerMessage, kitCodeEditor_n0_changedMessage]\n",
        "    control = TextField\n    label = kitCodeEditor_n0_label\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains(
            "the markers, the lines and the file (`markers`, `lines`, `file`) belong to a \
             CodeEditor or a CodeView"
        ),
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

#[test]
fn a_code_view_needs_its_lines_and_takes_no_tab_key_and_no_first_text() {
    let kit = "kit/CodeView.spec";
    let (code, message) = refusal(&edited(kit, "    lines = kitCodeView_n0_lines\n", ""));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("a CodeView needs the lines it shows (`lines`)"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        kit,
        "    file = kitCodeView_n0_file\n",
        "    file = kitCodeView_n0_file\n    tabIndents = kitCodeView_n0_file\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("the Tab key's indentation (`tabIndents`) belongs to a CodeEditor"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        kit,
        "    file = kitCodeView_n0_file\n",
        "    file = kitCodeView_n0_file\n    initial = kitCodeView_n0_file\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains(
            "a draft's first text from the data (`initial`) belongs to a TextField, a CodeEditor or a Choice"
        ),
        "{message}"
    );
}

#[test]
fn the_lines_of_a_text_field_are_a_natural_of_at_least_one() {
    let screen = "editor/Editor.spec";
    let (code, message) = refusal(&edited(
        screen,
        "editor_n10_a_rows_v : Binding {\n    expression = \"3\"\n",
        "editor_n10_a_rows_v : Binding {\n    expression = \"0\"\n",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(
        message.contains("the lines of a TextField (`rows`) are"),
        "{message}"
    );
    let (code, message) = refusal(&edited(
        "kit/CodeView.spec",
        "    file = kitCodeView_n0_file\n",
        "    file = kitCodeView_n0_file\n    rows = kitCodeView_n0_file\n",
    ));
    assert_eq!(code, "ui-web-unsupported", "{message}");
    assert!(message.contains("known only at run time"), "{message}");
}

#[test]
fn a_text_field_that_takes_its_first_text_from_the_data_names_its_note() {
    let (code, message) = refusal(&edited(
        "kit/TextField.spec",
        "    messages = [kitTextField_n0_changedMessage]\n",
        "",
    ));
    assert_eq!(code, "ui-web-invalid", "{message}");
    assert!(message.contains("a TextField"), "{message}");
    assert!(message.contains("changed"), "{message}");
}

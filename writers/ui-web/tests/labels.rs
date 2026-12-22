//! The texts of the buttons of a list and a map (records/console-design.md
//! D80, IR-10): the screen writers/fixtures/jsx/labels/Steps.jsx as the
//! reader writes it (writers/fixtures/labels, captured from the reader), the
//! kit's units of writers/fixtures/kit and the screen's page. A list and a
//! map whose calls name their buttons' texts show those texts; a list whose
//! call names none shows the kit's defaults, which the kit's parameters
//! hold; the entry's `title` without an argument shows its default. The
//! writer has no text of its own for the buttons: with other defaults in the
//! kit the page shows those, and a list whose semantics names no text of a
//! button is refused by name.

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

/// The checked model of `writers/fixtures/model-01/`, the read screen, its page and the kit's
/// units, each text through `edit` (name, text).
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/labels"));
    names.extend(spec_files("writers/fixtures/jsx/labels"));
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
        .find(|f| f.path() == "labels.html")
        .expect("labels.html")
        .text()
        .expect("a text file")
}

/// The text of the button that follows `open` in `html`, and the part of
/// `html` after that button.
fn button<'h>(html: &'h str, open: &str) -> (&'h str, &'h str) {
    let at = html.find(open).unwrap_or_else(|| panic!("no {open}"));
    let rest = &html[at..];
    let start = rest.find("<button").expect("a button");
    let rest = &rest[start..];
    let text = &rest[rest.find('>').expect("the tag's end") + 1..];
    let end = text.find("</button>").expect("the button's end");
    (&text[..end], &text[end..])
}

/// The texts of the Remove button in the entry's template and of the Add
/// button after the list, of the list or map whose fieldset is named `name`.
fn buttons<'h>(html: &'h str, name: &str) -> (&'h str, &'h str) {
    let open = format!(
        "data-value=\"{}\" name=\"{name}\"",
        if name == "stock" { "map" } else { "list" }
    );
    let (remove, after) = button(html, &open);
    let (add, _) = button(after, "</ol>");
    (remove, add)
}

#[test]
fn the_buttons_show_the_texts_of_the_ir_or_the_kits_defaults() {
    let files =
        ui_web::render(&model(&|_, t| t)).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    assert_eq!(
        buttons(html, "steps"),
        ("Schritt entfernen", "Schritt hinzufügen")
    );
    assert_eq!(
        buttons(html, "stock"),
        ("Artikel entfernen", "Artikel hinzufügen")
    );
    assert_eq!(buttons(html, "notes"), ("Remove", "Add"));
    assert!(html.contains(">Labels</h1>"), "the title's default");
}

/// The writer has no text of its own: with other defaults in the kit's
/// parameters, a call that names no text shows those.
#[test]
fn the_kits_defaults_are_the_only_source_of_the_texts_a_call_leaves() {
    let m = model(&|name, t| {
        if name.ends_with("kit/ListField.spec") {
            assert!(t.contains("default = \"Add\"") && t.contains("default = \"Remove\""));
            t.replace("default = \"Add\"", "default = \"Neu\"")
                .replace("default = \"Remove\"", "default = \"Weg\"")
        } else {
            t
        }
    });
    let files = ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = page(&files);
    assert_eq!(buttons(html, "notes"), ("Weg", "Neu"));
    assert_eq!(
        buttons(html, "steps"),
        ("Schritt entfernen", "Schritt hinzufügen")
    );
    assert!(
        !html.contains(">Add<") && !html.contains(">Remove<"),
        "{html}"
    );
}

/// A list whose semantics names no text of its Add button is refused by
/// name, never shown with a text of the writer's.
#[test]
fn a_list_without_the_text_of_a_button_is_refused_by_name() {
    for (field, what) in [("addLabel", "adds"), ("removeLabel", "removes")] {
        let m = model(&|name, t| {
            if name.ends_with("kit/ListField.spec") {
                let line = format!("    {field} = kitListField_n0_{field}\n");
                assert!(t.contains(&line), "{line}");
                t.replace(&line, "")
            } else {
                t
            }
        });
        let r = ui_web::render(&m).expect_err("a refusal");
        assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
        assert!(
            r.message.contains(&format!(
                "a ListField needs the text of its button that {what} an entry (`{field}`)"
            )),
            "{}",
            r.message
        );
    }
}

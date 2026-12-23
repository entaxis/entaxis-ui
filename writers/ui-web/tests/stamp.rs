//! The digest of the model a page is built from, as a value the page shows
//! (records/page-values-design.md §4.1, §5.4; records/console-design.md
//! D171): the synthetic screen writers/fixtures/jsx/stamp/Stamp.jsx as the
//! reader writes it (writers/fixtures/stamp, captured from the reader), the
//! model it is built from (model.spec, package `notes`), the kit's units of
//! writers/fixtures/kit and the screen's page. The entry's parameter of
//! type `ui::Model` takes no argument, and its `digest` is the digest of
//! the writer's request (spec-plugin/3 `WriterRequest.digest`): `sha256:`
//! and 64 hexadecimal digits, `Model::digest` of the request's model. A
//! changed value of a record changes it; the same source written with other
//! spaces, lines and comments does not. The writer shows the digest its
//! request carries and computes none beside it; one that is no SHA-256
//! digest is refused by the page that takes the model. No golden page holds
//! the digest: it changes with every unit of the model, the IR's and the
//! kit's among them.

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::{Model, Value};
use spec_protocol::{Severity, WriterAnswer, WriterRequest};

const UNITS: &str = "writers/fixtures/stamp";
const MODEL: &str = "writers/fixtures/jsx/stamp/model.spec";
const PAGE: &str = "writers/fixtures/jsx/stamp/page.spec";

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

/// The model of `writers/fixtures/model-01/`, the read unit, the model the screen is built
/// from, its page and the kit's units, each text through `edit` (name,
/// text), or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files(UNITS));
    names.push(MODEL.into());
    names.push(PAGE.into());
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

/// The checked model of the screen and its page.
fn model(edit: &dyn Fn(&str, String) -> String) -> Model {
    checked(edit).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The request spec sends the writer for `model`: the model and its digest.
fn request(model: Model) -> WriterRequest {
    WriterRequest::new("ui-web", model)
}

/// The page `stamp.html` of the writer's answer to `request`.
fn page(request: &WriterRequest) -> String {
    let answer = ui_web::write(request);
    let errors: Vec<String> = errors(&answer);
    assert_eq!(errors, Vec::<String>::new());
    answer
        .files
        .iter()
        .find(|f| f.path() == "stamp.html")
        .expect("stamp.html")
        .text()
        .expect("a text file")
        .to_string()
}

fn errors(answer: &WriterAnswer) -> Vec<String> {
    answer
        .diagnostics
        .iter()
        .filter(|d| d.severity == Severity::Error)
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect()
}

/// The digest the page shows: the text of its paragraph after the words
/// the screen writes before it.
fn shown(html: &str) -> &str {
    let open = "<p id=\"stamp.digest\" class=\"kit-paragraph\">Built from the model ";
    let start = html
        .find(open)
        .unwrap_or_else(|| panic!("no digest paragraph\n{html}"))
        + open.len();
    let end = html[start..].find("</p>").expect("the paragraph's end");
    &html[start..start + end]
}

/// Whether `digest` is `sha256:` and 64 lowercase hexadecimal digits.
fn is_sha256(digest: &str) -> bool {
    digest.strip_prefix("sha256:").is_some_and(|hex| {
        hex.len() == 64 && hex.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f'))
    })
}

/// The closing test's first clause: the page shows `sha256:` and 64
/// hexadecimal digits, equal to the digest of the request, which is
/// `Model::digest` of the request's model. The value of the record beside
/// it is the model's.
#[test]
fn the_page_shows_the_digest_of_its_request() {
    let request = request(model(&|_, t| t));
    let html = page(&request);
    let digest = shown(&html);
    assert!(is_sha256(digest), "{digest}");
    assert_eq!(digest, request.digest);
    assert_eq!(digest, request.model.digest());
    assert!(
        html.contains("<h1 id=\"stamp.title\" class=\"kit-heading\">First note</h1>"),
        "{html}"
    );
    // Nothing of it is live: the digest is written when the page is built.
    assert!(html.contains("\"bindings\":[]"), "{html}");
}

/// The second clause: another value of a record is another digest, the one
/// of that request.
#[test]
fn changing_a_records_value_changes_the_digest() {
    let first = request(model(&|_, t| t));
    let changed = request(model(&|name, t| {
        if name == MODEL {
            let edited = t.replace("title = \"First note\"", "title = \"Second note\"");
            assert_ne!(edited, t);
            edited
        } else {
            t
        }
    }));
    let (a, b) = (page(&first), page(&changed));
    assert!(is_sha256(shown(&b)), "{}", shown(&b));
    assert_ne!(shown(&a), shown(&b));
    assert_eq!(shown(&b), changed.digest);
    assert!(
        b.contains("<h1 id=\"stamp.title\" class=\"kit-heading\">Second note</h1>"),
        "{b}"
    );
}

/// The third clause: the same source written with other spaces, lines and
/// comments is the same model, so the page shows the same digest, and the
/// page is the same byte for byte.
#[test]
fn reformatting_the_source_does_not_change_the_digest() {
    let first = request(model(&|_, t| t));
    let reformatted = request(model(&|name, t| {
        if name == MODEL {
            "spec 0.1\n\n\n# Written anew.\npackage notes\n\ntype Note {\n\n        title : Text\n\n\n        # The same rule.\n        check title != \"\"\n}\n\n\n\nfirst : Note {\n  title   =   \"First note\"\n}\n"
                .to_string()
        } else {
            t
        }
    }));
    let (a, b) = (page(&first), page(&reformatted));
    assert_eq!(shown(&a), shown(&b));
    assert_eq!(shown(&b), reformatted.digest);
    assert_eq!(a, b);
}

/// The writer shows the digest its request carries: spec computes it, and
/// the writer computes none beside it.
#[test]
fn the_page_shows_the_digest_the_request_carries() {
    let mut request = request(model(&|_, t| t));
    let carried = format!("sha256:{}", "0123456789abcdef".repeat(4));
    assert_ne!(carried, request.digest);
    request.digest = carried.clone();
    assert_eq!(shown(&page(&request)), carried);
}

/// Without a request, as a test or another program calls the writer on a
/// model, the digest is the model's own.
#[test]
fn a_model_rendered_without_a_request_shows_its_own_digest() {
    let model = model(&|_, t| t);
    let files = ui_web::render(&model).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let html = files
        .iter()
        .find(|f| f.path() == "stamp.html")
        .expect("stamp.html")
        .text()
        .expect("a text file");
    assert_eq!(shown(html), model.digest());
}

/// A digest that is no `sha256:` and 64 hexadecimal digits is refused by
/// the page that shows it and by the digest, and nothing is written.
#[test]
fn a_request_whose_digest_is_no_sha256_digest_is_refused_where_a_page_shows_it() {
    for bad in [
        "sha256:00",
        "",
        "sha512:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
        "sha256:0123456789ABCDEF0123456789abcdef0123456789abcdef0123456789abcdef",
    ] {
        let mut request = request(model(&|_, t| t));
        request.digest = bad.to_string();
        let answer = ui_web::write(&request);
        assert!(answer.files.is_empty(), "{bad}: nothing is written");
        assert_eq!(
            errors(&answer),
            vec![format!(
                "ui-web-invalid: ui::Page `stamp::stampPage`: the parameter `model` of its entry \
                 Stamp takes the model the page is built from, and the request's digest `{bad}` \
                 is not `sha256:` and 64 hexadecimal digits"
            )],
            "{bad}"
        );
    }
}

/// The parameter takes the model the page is built from and no argument:
/// the rule of `ui::Page`, which the checker decides, refuses a page that
/// gives it one before the writer reads it.
#[test]
fn an_argument_for_the_parameter_of_the_model_is_refused() {
    let errors = checked(&|name, t| {
        if name == PAGE {
            let edited = t.replace(
                "arguments = [stampPage_note]",
                "arguments = [stampPage_note, stampPage_model]",
            ) + "\nstampPage_model : Argument {\n    parameter = \"model\"\n    form = Literal\n    literal = \"sha256:00\"\n}\n";
            assert_ne!(edited, t);
            edited
        } else {
            t
        }
    })
    .expect_err("a page that breaks the rule of its arguments");
    assert_eq!(
        errors,
        vec![
            "check-failed: `stamp::stampPage` fails the check `all p in entry.parameters : \
             p.valueType == \"ui::Service\" or p.valueType == \"ui::Model\" implies not \
             contains(arguments.parameter, p.name)` of `ui::Page`"
                .to_string()
        ]
    );
}

/// The writer holds that rule itself for a model that reaches it without
/// spec's check: the page's one argument is given the parameter `model`
/// after the check, and the writer refuses it by the argument, the page
/// and the parameter.
#[test]
fn the_writer_refuses_an_argument_for_the_parameter_of_the_model_itself() {
    let mut model = model(&|_, t| t);
    let argument = model
        .instances
        .iter_mut()
        .find(|i| i.name == "stamp::stampPage_note")
        .expect("the page's argument");
    let parameter = argument
        .values
        .iter_mut()
        .find(|a| a.field == "parameter")
        .expect("its parameter");
    parameter.value = Value::Text {
        value: "model".into(),
    };
    let answer = ui_web::write(&request(model));
    assert!(answer.files.is_empty());
    assert_eq!(
        errors(&answer),
        vec![
            "ui-web-invalid: ui::Argument `stamp::stampPage_note`: argument `model` of the page \
             `stamp::stampPage`: the parameter `model` of type ui::Model takes the model the \
             page is built from, no argument"
                .to_string()
        ]
    );
}

/// A field a transition's update sets changes in a run and has no value on
/// a page: the page is refused by the page, the path and the field. The
/// note's type is given a machine whose one transition sets its title.
#[test]
fn a_field_a_transition_sets_is_refused_by_name() {
    let model = model(&|name, t| {
        if name == MODEL {
            let edited = t.replacen(
                "    title : Text\n",
                "    title : Text\n    finish : () -> ()\n    state : Draft | Final = Draft\n\n    \
                 Draft -> Final on finish set title = \"Final note\"\n",
                1,
            );
            assert_ne!(edited, t);
            edited
        } else {
            t
        }
    });
    let answer = ui_web::write(&request(model));
    assert!(answer.files.is_empty());
    let errors = errors(&answer);
    assert_eq!(errors.len(), 1, "{errors:?}");
    assert!(
        errors[0].starts_with("ui-web-unsupported: ui::Binding `stamp::stamp_")
            && errors[0].ends_with(
                "`note.title` on the page `stamp::stampPage`: the field `title` of notes::Note \
                 changes in a run, as its machine's state or by an update, and a page shows \
                 only the values a model stores: a request of spec-plugin/3 carries no evaluated \
                 state of the model, so `notes::first` has no value for `title` here \
                 (spec-plugin/4 carries it)"
            ),
        "{errors:?}"
    );
}

/// The model has its digest alone: a path to another field of it is
/// refused by name.
#[test]
fn a_path_to_another_field_of_the_model_is_refused_by_name() {
    let model = model(&|name, t| {
        if name.starts_with(UNITS) {
            let edited = t.replace("model.digest", "model.source");
            assert_ne!(edited, t);
            edited
        } else {
            t
        }
    });
    let answer = ui_web::write(&request(model));
    assert!(answer.files.is_empty());
    let errors = errors(&answer);
    assert_eq!(errors.len(), 1, "{errors:?}");
    assert!(
        errors[0].starts_with("ui-web-invalid: ui::Binding `stamp::stamp_")
            && errors[0].ends_with("`model.source`: `model` has no field `source`"),
        "{errors:?}"
    );
}

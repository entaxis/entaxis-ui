//! The writer's reading of `spec-model/2` (records/spec-0.3.md): a writer
//! request of the draft `spec-plugin/4` that the schema `writer-request`
//! holds valid (`spec_protocol::v4::schemas`), and the console over the todo
//! and kinds fixtures rendered with the service view of their models
//! embedded into `spec-model/2` by spec's own `embed`. The IR is still read
//! from `spec-model/1`.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::{Model, v2};
use spec_protocol::File;
use ui_model::lifecycle::Lifecycle;
use ui_model::{ModelVersion, service_view_v2};
use ui_web::v4;

const TODO: &str = "writers/fixtures/todo-docker/todo.spec";
const KINDS: &str = "writers/fixtures/console-kinds/kinds.spec";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn spec_files(dir: &str) -> Vec<String> {
    let mut out: Vec<String> = std::fs::read_dir(root().join(dir))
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
    out.sort();
    out
}

fn checked(rel: &[String]) -> Model {
    let sources: Vec<SourceFile> = rel
        .iter()
        .map(|name| SourceFile {
            name: name.clone(),
            text: std::fs::read_to_string(root().join(name)).expect("a source"),
        })
        .collect();
    let checked = check_sources(&sources);
    checked
        .model
        .unwrap_or_else(|| panic!("{:#?}", checked.diagnostics))
}

fn schema(stem: &str) -> Json {
    spec_protocol::v4::schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem}"))
        .1
}

fn assert_valid(stem: &str, doc: &Json) {
    let s = schema(stem);
    let validator = jsonschema::draft202012::new(&s).expect("a valid JSON Schema");
    let errors: Vec<String> = validator
        .iter_errors(doc)
        .map(|e| format!("{} at {}", e, e.instance_path()))
        .collect();
    assert!(errors.is_empty(), "{stem}: {errors:#?}");
}

fn index(files: &[File]) -> &str {
    &files
        .iter()
        .find(|f| f.path == "index.html")
        .expect("index.html")
        .text
}

/// Each `<input …>` tag's `name` and `data-value`, in order: what an event's
/// form edits.
fn inputs(html: &str) -> Vec<(String, String)> {
    let attr = |tag: &str, key: &str| {
        let at = tag.find(&format!("{key}=\""))? + key.len() + 2;
        Some(tag[at..at + tag[at..].find('"')?].to_string())
    };
    html.match_indices("<input ")
        .filter_map(|(i, _)| {
            let tag = &html[i..i + html[i..].find('>')?];
            Some((
                attr(tag, "name")?,
                attr(tag, "data-value").unwrap_or_default(),
            ))
        })
        .collect()
}

#[test]
fn a_minimal_writer_request_reads_the_service_of_model2() {
    let model = json!({
        "version": "spec-model/2",
        "types": [{"name": "Phase", "kind": "enum", "members": [{"name": "Open"}, {"name": "Shut"}]}],
        "systems": [{
            "name": "Door", "collection": "doors", "lifecycle": "phase",
            "state": [{"name": "phase", "type": {"kind": "named", "name": "Phase"}, "level": "Door",
                       "default": {"kind": "lit",
                                   "value": {"kind": "member", "type": "Phase", "name": "Open"}}}],
            "operations": [{"name": "shut", "kind": "command", "level": "Door",
                            "input": [{"name": "note", "type": {"kind": "named", "name": "String"}}]}]
        }]
    });
    let digest = serde_json::from_value::<v2::Model>(model.clone())
        .expect("spec-model/2")
        .digest();
    let request = json!({
        "protocol": "spec-plugin/4", "contribution": "writer", "plugin": "ui-web",
        "options": {}, "model": model, "digest": digest, "schemas": {}
    });
    assert_valid("writer-request", &request);
    let request = v4::WriterRequest::from_json(&request.to_string()).expect("a /4 request");
    let lifecycle = json!({"systems": [{"system": "Door", "field": "phase",
        "states": ["Open", "Shut"], "initial": "Open",
        "transitions": [{"from": "Open", "to": "Shut", "operation": "system:Door/operation:shut",
                         "outcome": "system:Door/operation:shut/outcome:0"}]}]});
    assert_valid("lifecycle", &lifecycle);
    let lifecycle = Lifecycle::from_json(&lifecycle.to_string()).expect("a lifecycle");
    let view = v4::service_view(&request, &lifecycle).expect("a service view");
    assert_eq!(view.version, ModelVersion::V2);
    let door = view.service_type("Door").expect("Door");
    assert_eq!(door.events[0].inputs[0].name, "note");

    let mut other = serde_json::to_value(&request.model).expect("JSON");
    other["version"] = json!("spec-model/1");
    let wrong = json!({
        "protocol": "spec-plugin/4", "contribution": "writer", "plugin": "ui-web",
        "options": {}, "model": other, "digest": "", "schemas": {}
    });
    assert!(v4::WriterRequest::from_json(&wrong.to_string()).is_err());
}

/// The page without the items of its state graphs (`…transitions.<i>.transition`)
/// and the paragraph texts of those items that are moves and refusals.
fn graph(html: &str) -> (String, Vec<String>, Vec<String>) {
    const OPEN: &str = "<li><div id=\"";
    let (mut rest, mut out) = (html, String::new());
    let (mut moves, mut refused) = (Vec::new(), Vec::new());
    while let Some(at) = rest.find(OPEN) {
        let item = &rest[at..];
        let id_end = OPEN.len() + item[OPEN.len()..].find('"').expect("an id's end");
        out.push_str(&rest[..at]);
        if !item[OPEN.len()..id_end].contains(".transitions.") {
            out.push_str(&item[..id_end]);
            rest = &item[id_end..];
            continue;
        }
        // An item of a state graph holds one paragraph and no list.
        let end = item.find("</li>").expect("an item's end") + "</li>".len();
        let text = |kind: &str| {
            let p = item[..end].find(&format!(".transition.{kind}\""))?;
            let from = p + item[p..].find('>')? + 1;
            Some(item[from..from + item[from..].find("</p>")?].to_string())
        };
        moves.extend(text("move"));
        refused.extend(text("refused"));
        rest = &item[end..];
    }
    out.push_str(rest);
    (out, moves, refused)
}

/// The console over each service of the browser and golden tests, its
/// `ui::Service` read from `spec-model/2`: the service's unit alone, and the
/// console's build (the IR, the kit, the console and the service) as one
/// model, each embedded by spec's own `embed` (what `spec model --v2`
/// prints, the same digest), with the lifecycle document of spec's
/// `lifecycles` (what `spec model --lifecycle` prints). In the one model
/// the records the service's `std::build::Api` serves are structs that keep
/// their collection (`compat.collection`), the IR's among them; the console
/// lists only the served types outside the IR's package, as with
/// `spec-model/1`. Every event's form edits the same inputs as with the
/// `spec-model/1` view, and the page is the `spec-model/1` page but for two
/// things. A type is named as `spec-model/2` names it (`Text` is `String`,
/// `Decimal` `decimal`). The state graph shows the moves alone:
/// `spec-model/2` has no refusal transitions (a refusal is an operation's,
/// not a state's).
#[test]
fn the_console_renders_with_the_service_view_of_model2() {
    for (service, refusals) in [(TODO, 13), (KINDS, 9)] {
        let mut rel = spec_files(".model");
        rel.extend(spec_files("writers/fixtures/console"));
        rel.push("console/page.spec".into());
        rel.push("console/console.spec".into());
        rel.extend(spec_files("writers/fixtures/kit"));
        rel.push(service.into());
        let ir = checked(&rel);
        let v1 = ui_web::render(&ir).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
        let served = |view: &ui_model::ServiceView| -> Vec<String> {
            view.types
                .iter()
                .filter(|t| t.collection.is_some() && t.package.as_deref() != Some("ui"))
                .map(|t| t.name.clone())
                .collect()
        };
        let mut alone = Vec::new();
        for (what, model) in [
            ("alone", checked(&[service.into()])),
            ("one model", ir.clone()),
        ] {
            let embedded =
                v2::embed(&model).unwrap_or_else(|e| panic!("{service} {what} embeds: {e:#?}"));
            let document = serde_json::to_value(v2::lifecycles(&embedded)).expect("JSON");
            assert_valid("lifecycle", &document);
            let lifecycle = Lifecycle::from_json(&document.to_string()).expect("a lifecycle");
            let view = service_view_v2(&embedded, &lifecycle)
                .unwrap_or_else(|e| panic!("{service} {what}: {e}"));
            assert_eq!(view.version, ModelVersion::V2);
            if what == "alone" {
                alone = served(&view);
            } else {
                assert_eq!(served(&view), alone, "{service}: the served types");
                let compat = embedded
                    .types
                    .iter()
                    .filter(|t| t.compat.is_some() && t.package.as_deref() == Some("ui"))
                    .count();
                assert!(
                    compat > 0,
                    "{service}: the IR's served records keep a collection"
                );
            }
            let v2 = ui_web::render_with_service(&ir, &view, &ui_web::Options::default())
                .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
            let what = format!("{service} {what}");
            let (old, new) = (index(&v1), index(&v2));
            assert_eq!(inputs(new), inputs(old), "{what}");
            let (old_page, old_moves, old_refused) = graph(old);
            let (new_page, new_moves, new_refused) = graph(new);
            assert_eq!(new_moves, old_moves, "{what}");
            assert_eq!(old_refused.len(), refusals, "{what}");
            assert_eq!(new_refused, Vec::<String>::new(), "{what}");
            let renamed = old_page
                .replace(": Text</p>", ": String</p>")
                .replace("&lt;Text&gt;", "&lt;String&gt;")
                .replace(": Decimal</p>", ": decimal</p>");
            assert_ne!(renamed, old_page, "{what}: a type to rename");
            assert!(
                new_page == renamed,
                "{what}: the page differs beyond names and refusals"
            );
        }
    }
}

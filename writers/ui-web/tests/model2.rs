//! The writer's reading of `spec-model/2` (records/spec-0.3.md): a writer
//! request of the draft `spec-plugin/4` that the schema `writer-request`
//! holds valid (`spec_protocol::v4::schemas`), and the console of the todo
//! fixture rendered with the service view of its model embedded into
//! `spec-model/2` by spec's own `embed`. The IR is still read from
//! `spec-model/1`.

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::{Model, v2};
use spec_protocol::File;
use ui_model::lifecycle::Lifecycle;
use ui_model::{ModelVersion, service_view, service_view_v2};
use ui_web::v4;

const TODO: &str = "writers/fixtures/todo-docker/todo.spec";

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

/// The console's build over the todo service, as tests/console.rs makes it.
fn console() -> Model {
    let mut rel = spec_files(".model");
    rel.extend(spec_files("writers/fixtures/console"));
    rel.push("console/page.spec".into());
    rel.push("console/console.spec".into());
    rel.extend(spec_files("writers/fixtures/kit"));
    rel.push(TODO.into());
    checked(&rel)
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

/// The console over the todo service, its `ui::Service` from the service's
/// model embedded into `spec-model/2`: every event's form edits the same
/// inputs as with the `spec-model/1` view, a `String` input edited as a
/// text, and the state graph shows the transitions the lifecycle document
/// gives, a move per outcome and no refusal transition. `spec model
/// --lifecycle` is not built yet: the document here takes the moves of the
/// `spec-model/1` machine, each the outcome it is in `embed`'s order.
#[test]
fn the_console_renders_with_the_service_view_of_model2() {
    let ir = console();
    let v1 = ui_web::render(&ir).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));

    let service = checked(&[TODO.into()]);
    let embedded = v2::embed(&service).expect("the todo unit embeds");
    let machine = service_view(&service)
        .expect("a v1 view")
        .service_type("TodoTask")
        .and_then(|t| t.machine.clone())
        .expect("a machine");
    let mut outcomes: std::collections::BTreeMap<&str, usize> = Default::default();
    let transitions: Vec<Json> = machine
        .transitions
        .iter()
        .filter(|t| t.refusal.is_none())
        .map(|t| {
            let i = outcomes.entry(t.event.as_str()).or_default();
            let node = format!("system:TodoTask/operation:{}", t.event);
            let line = json!({"from": t.from, "to": t.to, "operation": node,
                              "outcome": format!("{node}/outcome:{i}")});
            *i += 1;
            line
        })
        .collect();
    let lifecycle = json!({"systems": [{"system": "TodoTask", "field": machine.field,
        "states": machine.states, "initial": machine.initial, "transitions": transitions}]});
    assert_valid("lifecycle", &lifecycle);
    let lifecycle = Lifecycle::from_json(&lifecycle.to_string()).expect("a lifecycle");
    let view = service_view_v2(&embedded, &lifecycle).expect("a v2 view");
    let v2 = ui_web::render_with_service(&ir, &view, &ui_web::Options::default())
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));

    let (old, new) = (index(&v1), index(&v2));
    assert_eq!(inputs(new), inputs(old));
    assert!(inputs(new).iter().any(|(n, v)| n == "title" && v == "text"));
    let count = |html: &str, kind: &str| html.matches(&format!("transition.{kind}\"")).count();
    assert_eq!(count(new, "move"), count(old, "move"));
    assert_eq!(count(old, "refused"), 13);
    assert_eq!(count(new, "refused"), 0);
    assert!(
        new.contains("title: String</p>"),
        "the type as spec-model/2 names it"
    );
}

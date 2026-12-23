//! The writer's reading of `spec-model/2` (records/spec-0.3.md): a writer
//! request of the draft `spec-plugin/4` that the schema `writer-request`
//! holds valid (`spec_protocol::v4::schemas`), and the console over the todo
//! and kinds fixtures rendered with the service view of their models
//! embedded into `spec-model/2` by spec's own `embed`, then written by the
//! writer of `spec-plugin/4` from that model alone, its coverage held to the
//! model's spans. The IR is read from `spec-model/1`: the checked model
//! here, the projection of the request's model over `/4`. A request of `/4`
//! without a route table is a build's that declares no `Route`: the console on
//! `spec-service/4` calls the paths of the default table
//! (`v4::default_table`), which is the table spec's default gives each service
//! (`common::table` of the fixtures' routes).

mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::{Model, v2};
use spec_protocol::WrittenFile;
use spec_protocol::routes::RouteTable;
use ui_model::lifecycle::Lifecycle;
use ui_model::{ModelVersion, service_view_v2};
use ui_web::{Options, v4};

const TODO: &str = "writers/fixtures/todo-docker/todo.spec";
const KINDS: &str = "writers/fixtures/console-kinds/kinds.spec";

/// The route table of the service `service` that a console's request of
/// spec-plugin/3 carries: the default table of its build, as the fixtures
/// declare it (records/console-design.md D160).
fn table_of(service: &str) -> RouteTable {
    if service == TODO {
        common::table(
            &[
                "writers/fixtures/todo-docker/build.spec",
                "writers/fixtures/todo-docker/routes.spec",
            ],
            "todo",
            &[],
        )
    } else {
        common::table(
            &["writers/fixtures/console-kinds/routes/build.spec"],
            "kinds",
            &[],
        )
    }
}

/// The routes of `table` as the console calls them: name, method, path and
/// target, without the build's name and the table's digest.
fn routes(table: &RouteTable) -> Vec<(String, String, String, String)> {
    table
        .routes
        .iter()
        .map(|r| {
            (
                r.route.clone(),
                r.method.name().to_string(),
                r.path.clone(),
                r.target.clone(),
            )
        })
        .collect()
}

/// The types a route table serves, in its order: the targets of its `list`
/// routes.
fn served(table: &RouteTable) -> Vec<String> {
    table
        .routes
        .iter()
        .filter_map(|r| r.target.strip_prefix("list ").map(str::to_string))
        .collect()
}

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

fn index(files: &[WrittenFile]) -> &str {
    files
        .iter()
        .find(|f| f.path() == "index.html")
        .and_then(WrittenFile::text)
        .expect("index.html")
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
        "options": {}, "model": model, "digest": digest, "schemas": {},
        "state": {}, "resources": []
    });
    assert_valid("writer-request", &request);
    let request = writer_request(&request.to_string());
    let lifecycle = json!({"systems": [{"system": "Door", "field": "phase",
        "states": ["Open", "Shut"], "initial": "Open",
        "transitions": [{"from": "Open", "to": "Shut", "operation": "system:Door/operation:shut",
                         "outcome": "system:Door/operation:shut/outcome:0"}]}]});
    assert_valid("lifecycle", &lifecycle);
    let lifecycle = Lifecycle::from_json(&lifecycle.to_string()).expect("a lifecycle");
    let view = service_view_v2(&request.model, &lifecycle).expect("a service view");
    assert_eq!(view.version, ModelVersion::V2);
    let door = view.service_type("Door").expect("Door");
    assert_eq!(door.events[0].inputs[0].name, "note");

    // The writer answers /4. It reads the IR from the projection of the
    // model to spec-model/1. Door has none, as a system outside the image of
    // `embed`, and is read by its shape: what is left to refuse is that the
    // model holds no page. A form of the IR itself is refused by name.
    let answer = v4::write(&request);
    assert_eq!(answer.protocol, "spec-plugin/4");
    assert!(answer.files.is_empty());
    assert_eq!(
        codes(&answer),
        ["ui-web-invalid"],
        "{:?}",
        answer.diagnostics
    );
    let mut own = serde_json::to_value(&request.model).expect("JSON");
    own["systems"][0]["name"] = json!("ui::Door");
    own["systems"][0]["package"] = json!("ui");
    let own = serde_json::from_value(own).expect("spec-model/2");
    let answer = v4::write(&spec_protocol::v4::WriterRequest::new("ui-web", own));
    assert!(answer.files.is_empty());
    assert_eq!(
        codes(&answer),
        ["ui-web-unsupported"],
        "{:?}",
        answer.diagnostics
    );
    let message = &answer.diagnostics[0].message;
    assert!(
        message.contains("spec_model::v2::project")
            && message.contains("ui::Door/operation:shut: an operation that no field declares"),
        "{message}"
    );

    let mut other = serde_json::to_value(&request.model).expect("JSON");
    other["version"] = json!("spec-model/1");
    let wrong = json!({
        "protocol": "spec-plugin/4", "contribution": "writer", "plugin": "ui-web",
        "options": {}, "model": other, "digest": "", "schemas": {}
    });
    let answer = v4::write(&writer_request(&wrong.to_string()));
    assert!(
        answer.diagnostics[0]
            .message
            .contains("a model of spec-model/1"),
        "{:?}",
        answer.diagnostics
    );

    // An embedded spec 0.1 unit projects; without a ui::Page there is
    // nothing to write.
    let todo = v2::embed(&checked(&[TODO.into()])).expect("todo-docker embeds");
    let answer = v4::write(&spec_protocol::v4::WriterRequest::new("ui-web", todo));
    assert!(answer.files.is_empty());
    assert_eq!(
        codes(&answer),
        ["ui-web-invalid"],
        "{:?}",
        answer.diagnostics
    );
    assert!(
        answer.diagnostics[0].message.contains("no ui::Page"),
        "{:?}",
        answer.diagnostics
    );
}

/// The writer request of `/4` in `text`, read by spec's own types.
fn writer_request(text: &str) -> spec_protocol::v4::WriterRequest {
    match spec_protocol::v4::Request::from_json(text).expect("a request of /4") {
        spec_protocol::v4::Request::Writer(r) => r,
        other => panic!("a writer request, not {:?}", other.contribution()),
    }
}

fn codes(answer: &spec_protocol::WriterAnswer) -> Vec<&str> {
    answer.diagnostics.iter().map(|d| d.code.as_str()).collect()
}

/// `page` with the type name `from` as `to` wherever it stands in a type as
/// the page shows it: a field's type in its own paragraph (`>Text</p>`), an
/// input's after its name (`actor: Text</p>`), or an argument of a type
/// (`Option&lt;Decimal&gt;`, `Map&lt;Text, Natural&gt;`). A name that only
/// begins or ends a longer word, such as `TextField`, stays.
fn rename_type(page: &str, from: &str, to: &str) -> String {
    const BEFORE: [&str; 4] = [">", ": ", "&lt;", ", "];
    const AFTER: [&str; 3] = ["</p>", "&gt;", ","];
    let mut out = String::with_capacity(page.len());
    let mut rest = page;
    while let Some(at) = rest.find(from) {
        let (head, tail) = (&rest[..at], &rest[at + from.len()..]);
        let typed =
            BEFORE.iter().any(|b| head.ends_with(b)) && AFTER.iter().any(|a| tail.starts_with(a));
        out.push_str(head);
        out.push_str(if typed { to } else { from });
        rest = tail;
    }
    out.push_str(rest);
    out
}

/// The page without the rows of its tables of transitions
/// (`…transitions.<i>.transition`), without the indices of those rows that
/// the edges of its machine graph name (`data-transitions`), and the rows'
/// cells as texts, those of the moves (`from event to`) and those of the
/// refusals (`from event to refused R`).
fn graph(html: &str) -> (String, Vec<String>, Vec<String>) {
    const OPEN: &str = "<tr id=\"";
    let (mut rest, mut out) = (html, String::new());
    let (mut moves, mut refused) = (Vec::new(), Vec::new());
    while let Some(at) = rest.find(OPEN) {
        let row = &rest[at..];
        let id_end = OPEN.len() + row[OPEN.len()..].find('"').expect("an id's end");
        let id = &row[OPEN.len()..id_end];
        out.push_str(&rest[..at]);
        if !(id.contains(".transitions.") && id.ends_with(".transition")) {
            out.push_str(&row[..id_end]);
            rest = &row[id_end..];
            continue;
        }
        let end = row.find("</tr>").expect("a row's end") + "</tr>".len();
        let cell = |name: &str| -> String {
            let key = format!("{id}.{name}\">");
            let from = row[..end].find(&key).expect("a cell") + key.len();
            row[from..from + row[from..].find("</td>").expect("a cell's end")].to_string()
        };
        let (from, event, to, refusal) = (cell("from"), cell("event"), cell("to"), cell("refusal"));
        if refusal.is_empty() {
            moves.push(format!("{from} {event} {to}"));
        } else {
            refused.push(format!("{from} {event} {to} refused {refusal}"));
        }
        rest = &row[end..];
    }
    out.push_str(rest);
    let mut page = String::new();
    for (i, piece) in out.split(" data-transitions=\"").enumerate() {
        page.push_str(if i == 0 {
            piece
        } else {
            &piece[piece.find('"').expect("the attribute's end") + 1..]
        });
    }
    (page, moves, refused)
}

/// The console over each service of the browser and golden tests, its
/// `ui::Service` read from `spec-model/2`: the service's unit alone, and the
/// console's build (the IR, the kit, the console and the service) as one
/// model, each embedded by spec's own `embed` (what `spec model --v2`
/// prints, the same digest), with the lifecycle document of spec's
/// `lifecycles` (what `spec model --lifecycle` prints). In the one model
/// the records the service's `std::build::Api` serves are structs that keep
/// their collection (`compat.collection`), the IR's among them; the default
/// table serves only the types outside the IR's package, and it is the
/// default table of the service's build that the console of `spec-model/1`
/// is given. Every event's form edits the same inputs as with the
/// `spec-model/1` view, and the declaration is the `spec-model/1` one but
/// for two things. A type is named as `spec-model/2` names it (`Text` is
/// `String`, `Decimal` `decimal`). The table of transitions holds the moves
/// alone: `spec-model/2` has no refusal transitions (a refusal is an
/// operation's, not a state's), so the edges of the graph of moves name
/// other rows.
#[test]
fn the_console_renders_with_the_service_view_of_model2() {
    for (service, refusals) in [(TODO, 13), (KINDS, 9)] {
        let mut rel = spec_files("writers/fixtures/model-01");
        rel.extend(spec_files("writers/fixtures/console"));
        rel.push("writers/fixtures/console-01/page.spec".into());
        rel.push("writers/fixtures/console-01/console.spec".into());
        rel.extend(spec_files("writers/fixtures/kit"));
        rel.push(service.into());
        let ir = checked(&rel);
        let table = table_of(service);
        let v1 = ui_web::render_with(
            &ir,
            &Options {
                routes: Some(table.clone()),
                ..Options::default()
            },
        )
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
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
            let default = v4::default_table(&view, &embedded)
                .unwrap_or_else(|r| panic!("{service} {what}: {}", r.message));
            assert_eq!(
                routes(&default),
                routes(&table),
                "{service} {what}: the default table"
            );
            if what == "alone" {
                alone = served(&default);
            } else {
                assert_eq!(served(&default), alone, "{service}: the served types");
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
            let v2 = ui_web::render_with_service(&ir, &view, &default, &Options::default())
                .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
            let what = format!("{service} {what}");
            let (old, new) = (index(&v1), index(&v2));
            // The declaration, read from the model at build time, is the
            // spec-model/1 one but for the names and the refusal transitions.
            // A template's number counts the templates before it, so it is
            // left out.
            let declarations = |html: &str| -> String {
                let parts: String = html
                    .split(".type.screen.live\"")
                    .filter_map(|part| {
                        part.rfind(".type.screen.declaration\"")
                            .map(|at| part[at..].to_string())
                    })
                    .collect();
                let mut out = String::new();
                for (i, piece) in parts.split("data-ui=\"").enumerate() {
                    if i > 0 {
                        out.push_str("data-ui=\"");
                    }
                    out.push_str(piece.trim_start_matches(|c: char| c.is_ascii_digit()));
                }
                out
            };
            let (old_page, old_moves, old_refused) = graph(&declarations(old));
            let (new_page, new_moves, new_refused) = graph(&declarations(new));
            assert!(!old_page.is_empty(), "{what}: a declaration");
            assert_eq!(new_moves, old_moves, "{what}");
            assert_eq!(old_refused.len(), refusals, "{what}");
            assert_eq!(new_refused, Vec::<String>::new(), "{what}");
            let renamed = rename_type(
                &rename_type(&old_page, "Text", "String"),
                "Decimal",
                "decimal",
            );
            assert_ne!(renamed, old_page, "{what}: a type to rename");
            if new_page != renamed {
                let out = root().join("build/writers/ui-web/model2-declarations");
                std::fs::create_dir_all(&out).expect("a directory");
                std::fs::write(out.join("v1.html"), &renamed).expect("v1");
                std::fs::write(out.join("v2.html"), &new_page).expect("v2");
            }
            assert!(
                new_page == renamed,
                "{what}: the declaration differs beyond names and refusals; see build/writers/ui-web/model2-declarations"
            );
            // The instances come from spec-service/4: the uses on
            // spec-model/2, and each operation's form, once among the
            // commands an instance admits and once among its queries, with
            // the inputs of its spec-model/1 form.
            let (p1, p2) = (live(old), live(new));
            let uses = |p: &Json| -> Vec<String> {
                p["uses"]
                    .as_object()
                    .expect("uses")
                    .keys()
                    .cloned()
                    .collect()
            };
            assert_eq!(uses(&p1), ["fire", "instances"], "{what}");
            assert_eq!(uses(&p2), ["fire4", "instances4"], "{what}");
            for name in ["fire4", "instances4"] {
                assert_eq!(p2["uses"][name]["values"], "spec-model/2", "{what} {name}");
            }
            assert_eq!(
                p2["uses"]["instances4"]["answer"],
                "List<ui::ServiceInstance4>"
            );
            assert_eq!(p2["unknown"], "unknown", "{what}");
            assert!(p1.get("unknown").is_none(), "{what}");
            // Per type: the inputs after its instances' query, the tabs' own
            // radios left out.
            let per_type = |html: &str| -> Vec<Vec<(String, String)>> {
                html.split(".type.screen.live\"")
                    .skip(1)
                    .map(|part| {
                        inputs(part)
                            .into_iter()
                            .filter(|(name, _)| name != "console.main.types")
                            .collect()
                    })
                    .collect()
            };
            let (t1, t2) = (per_type(old), per_type(new));
            assert_eq!(t1.len(), t2.len(), "{what}: the types");
            for (forms, forms4) in t1.iter().zip(&t2) {
                assert!(!forms.is_empty(), "{what}: a form");
                let twice: Vec<_> = forms.iter().chain(forms).cloned().collect();
                assert_eq!(forms4, &twice, "{what}");
            }
            // A Choice names its closed set on spec-model/2 only, as a member
            // of spec-model/2 carries it (records/spec-0.3.md).
            assert!(!old.contains("data-closed-set"), "{what}");
            if service == KINDS {
                assert!(new.contains("data-closed-set=\"Priority\""), "{what}");
            }
            if what.ends_with("one model") {
                golden(
                    if service == TODO {
                        "todo-docker-v2"
                    } else {
                        "console-kinds-v2"
                    },
                    new,
                );
                writes_over_plugin_4(&what, embedded, &v2);
            }
        }
    }
}

/// The writer of `/4` given the embedded model alone, as `spec build
/// --target ui-web` sends it to a plugin of `protocol = 4`: the files are
/// `expected`, those of the IR with the service view of `spec-model/2`, and
/// the coverage holds to the model's spans (`v4::coverage_problems`, which
/// spec applies): each page, and each served system with its fields and
/// operations; nothing at a type `embed` adds (`Natural`) or lifts (the
/// lifecycle enum).
fn writes_over_plugin_4(what: &str, model: v2::Model, expected: &[WrittenFile]) {
    let request = spec_protocol::v4::WriterRequest::new("ui-web", model);
    let answer = v4::write(&request);
    assert_eq!(answer.protocol, "spec-plugin/4");
    assert!(
        answer.diagnostics.is_empty(),
        "{what}: {:?}",
        answer.diagnostics
    );
    let paths: Vec<&str> = answer.files.iter().map(WrittenFile::path).collect();
    assert_eq!(
        paths,
        ["index.html", "app.css", "app.js"],
        "{what}: no routes.json"
    );
    assert!(answer.files == expected, "{what}: the files of /4");
    let problems = spec_protocol::v4::coverage_problems(&answer, &request.model);
    assert!(problems.is_empty(), "{what}: {problems:#?}");
    let count = |kind: &str| {
        answer
            .coverage
            .entries
            .iter()
            .filter(|c| c.kind.as_deref() == Some(kind))
            .count()
    };
    let view = v4::service_view(&request.model).expect("the service view");
    let table = v4::default_table(&view, &request.model).expect("the default table");
    let served: Vec<_> = served(&table)
        .iter()
        .map(|name| view.service_type(name).expect("a served type"))
        .collect();
    let events: usize = served.iter().map(|t| t.events.len()).sum();
    let fields: usize = served.iter().map(|t| t.fields.len()).sum();
    assert_eq!(count("instance"), 1, "{what}: the console's page");
    assert_eq!(count("system"), served.len(), "{what}");
    assert_eq!(count("operation"), events, "{what}");
    assert_eq!(
        count("param") + count("state") + count("let") + count("field"),
        fields,
        "{what}"
    );
    assert_eq!(
        answer.coverage.entries.len(),
        1 + served.len() + events + fields,
        "{what}: {:#?}",
        answer.coverage.entries
    );
    let natural = request.model.types.iter().any(|t| t.name == "Natural");
    assert!(natural, "{what}: embed adds the alias Natural");
}

/// The page `html` held byte for byte to tests/golden/<name>/index.html,
/// written there with UI_WEB_BLESS, and to build/writers/ui-web/<name> for
/// review.
fn golden(name: &str, html: &str) {
    let out = root().join(format!("build/writers/ui-web/{name}"));
    std::fs::create_dir_all(&out).expect("the review directory");
    std::fs::write(out.join("index.html"), html).expect("a page written for review");
    let dir = root().join(format!("writers/ui-web/tests/golden/{name}"));
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&dir).expect("the golden directory");
        std::fs::write(dir.join("index.html"), html).expect("a golden page");
    }
    let expected = std::fs::read_to_string(dir.join("index.html"))
        .unwrap_or_else(|e| panic!("golden {name}: {e}"));
    assert!(
        html == expected,
        "index.html differs from tests/golden/{name}; see build/writers/ui-web/{name}"
    );
}

/// The live program of a page: the JSON of its `ui-live` script.
fn live(html: &str) -> Json {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let at = html.find(open).expect("the live program") + open.len();
    let end = at + html[at..].find("</script>").expect("its end");
    serde_json::from_str(&html[at..end]).expect("JSON")
}

//! The writer over the console (records/console-design.md §5.3): the ten
//! console units of writers/fixtures/console, the kit's units as the reader
//! writes them from kit/ (writers/fixtures/kit), `writers/fixtures/model-01/`,
//! `writers/fixtures/console-01/page.spec`, `writers/fixtures/console-01/console.spec` and the synthetic service
//! model of writers/fixtures/console-kinds. The output is held byte for byte
//! to tests/golden/console-kinds/ (`app.js` to the runtime itself) and also
//! written to build/writers/ui-web/console-kinds/ for review and for the
//! browser test. `UI_WEB_BLESS=1` writes the golden files anew.
//!
//! Each service model declares its `std::build::Api`, and the writer's
//! request carries the route table of the service's build
//! (records/console-design.md D160): `writers/fixtures/console-kinds/routes/build.spec`
//! for the synthetic service, the default table, and spec's
//! `writers/fixtures/todo-docker/routes.spec` for todo-docker, read as spec
//! reads them (`common::table`).

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::routes::RouteTable;
use spec_protocol::{WriterRequest, WrittenFile};
use ui_web::Options;

const KINDS: &str = "writers/fixtures/console-kinds/kinds.spec";

/// The route table of the synthetic service's build `kinds`, the default
/// table.
fn kinds_table() -> RouteTable {
    common::table(
        &["writers/fixtures/console-kinds/routes/build.spec"],
        "kinds",
        &[],
    )
}

/// The route table of todo-docker's build `todo` with the profiles
/// `profiles` active: spec's default table, or with `moved` the table moved
/// to /api/todos.
fn todo_table(profiles: &[&str]) -> RouteTable {
    common::table(
        &[
            "writers/fixtures/todo-docker/build.spec",
            "writers/fixtures/todo-docker/routes.spec",
        ],
        "todo",
        profiles,
    )
}

/// The table a console's request over the model `m` carries: the routes the
/// model declares itself, of its first Build, else the table of the
/// fixture service it holds, else none.
fn table_for(m: &Model) -> Option<RouteTable> {
    if let Some(build) = m.instances.iter().find(|i| i.ty == "std::build::Build") {
        return Some(common::table_in(m, &build.name));
    }
    if m.type_decl("Ticket").is_some() {
        Some(kinds_table())
    } else if m.type_decl("TodoTask").is_some() {
        Some(todo_table(&[]))
    } else {
        None
    }
}

/// The files of the model's pages on the route table of its service.
fn render(m: &Model) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    let options = Options {
        routes: table_for(m),
        ..Options::default()
    };
    ui_web::render_with(m, &options)
}

/// A writer request of the model, with the route table of its service.
fn request(m: Model) -> WriterRequest {
    let routes = table_for(&m);
    let mut request = WriterRequest::new("ui-web", m);
    request.routes = routes;
    request
}

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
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

/// The checked model of `writers/fixtures/model-01/` and the files `rel`, then the units
/// `inline` (name, text).
fn model(rel: &[&str], inline: &[(&str, &str)]) -> Model {
    model_or_errors(rel, inline).unwrap_or_else(|errors| panic!("{errors:#?}"))
}

/// The model of [`model`], or the errors of its check: since spec batch
/// 2b the checker decides some rules of the IR the writer holds too
/// (quantifiers, projections, patterns), and refuses an IR that breaks one
/// before any writer reads it.
fn model_or_errors(rel: &[&str], inline: &[(&str, &str)]) -> Result<Model, Vec<String>> {
    let mut sources: Vec<SourceFile> = spec_files("writers/fixtures/model-01")
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name,
        })
        .collect();
    for name in rel {
        sources.push(SourceFile {
            name: (*name).into(),
            text: text(name),
        });
    }
    for (name, t) in inline {
        sources.push(SourceFile {
            name: (*name).into(),
            text: (*t).into(),
        });
    }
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

/// `model` with the field `field` of its instance `name` set to `value`:
/// an IR no checker gave, to hold the writer's own refusal of a rule the
/// checker decides.
fn with_value(mut model: Model, name: &str, field: &str, value: spec_model::Value) -> Model {
    let i = model
        .instances
        .iter_mut()
        .find(|i| i.name == name)
        .unwrap_or_else(|| panic!("no instance {name}"));
    i.values.retain(|a| a.field != field);
    i.values.push(spec_model::Assignment {
        field: field.into(),
        value,
    });
    model
}

/// The checker refuses an IR that breaks the decided `rule`: one error,
/// `check-failed`, naming it.
fn assert_check_failed(errors: &[String], rule: &str, what: &str) {
    assert_eq!(errors.len(), 1, "{what}: {errors:#?}");
    assert!(
        errors[0].starts_with("check-failed: ") && errors[0].contains(rule),
        "{what}: {}",
        errors[0]
    );
}

/// The console's build: its page, transport and units, the kit's units and
/// a service.
fn console(service: &[&str], inline: &[(&str, &str)]) -> Model {
    let mut rel: Vec<String> = spec_files("writers/fixtures/console");
    rel.push("writers/fixtures/console-01/page.spec".into());
    rel.push("writers/fixtures/console-01/console.spec".into());
    rel.extend(spec_files("writers/fixtures/kit"));
    rel.extend(service.iter().map(|s| s.to_string()));
    let rel: Vec<&str> = rel.iter().map(String::as_str).collect();
    model(&rel, inline)
}

fn render_kinds() -> Vec<WrittenFile> {
    let m = console(&[KINDS], &[]);
    render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The text of `index` between `open` and the next `close`.
fn between<'t>(index: &'t str, open: &str, close: &str) -> &'t str {
    let start = index.find(open).unwrap_or_else(|| panic!("no {open}")) + open.len();
    let end = start + index[start..].find(close).expect("its end");
    &index[start..end]
}

/// The live program `index.html` holds.
fn live(index: &str) -> serde_json::Value {
    let json = between(
        index,
        "<script type=\"application/json\" id=\"ui-live\">",
        "</script>",
    );
    serde_json::from_str(json).expect("the live program is JSON")
}

/// The page's HTML in `index.html`, in its root: a `main`, or a `div` when
/// the page holds its own Main (records/console-design.md D106), as the
/// console does since D118.
fn body(index: &str) -> &str {
    if index.contains("<div id=\"ui-root\">") {
        between(
            index,
            "<div id=\"ui-root\">",
            "</div>\n<script type=\"application/json\"",
        )
    } else {
        between(index, "<main id=\"ui-root\">", "</main>")
    }
}

/// What the browser shows of `html` without script: `html` without its
/// templates, nested ones included.
fn production(html: &str) -> String {
    let mut out = String::new();
    let mut depth = 0usize;
    let mut rest = html;
    while !rest.is_empty() {
        let open = rest.find("<template");
        let close = rest.find("</template>");
        match (open, close) {
            (Some(o), c) if c.is_none_or(|c| o < c) => {
                if depth == 0 {
                    out.push_str(&rest[..o]);
                }
                depth += 1;
                rest = &rest[o + "<template".len()..];
            }
            (_, Some(c)) => {
                assert!(depth > 0, "a </template> without its template");
                depth -= 1;
                rest = &rest[c + "</template>".len()..];
            }
            _ => {
                assert_eq!(depth, 0, "a template without its end");
                out.push_str(rest);
                rest = "";
            }
        }
    }
    out
}

#[test]
fn the_console_renders_over_the_synthetic_service() {
    let files = render_kinds();
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js", "routes.json"]);
    // The table the page was built with (spec docs/routes.md §7.1, §8.4).
    let table = serde_json::to_string_pretty(&kinds_table()).expect("JSON") + "\n";
    assert_eq!(file(&files, "routes.json"), table);
    let out = root().join("build/writers/ui-web/console-kinds");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let pretty = serde_json::to_string_pretty(&live(file(&files, "index.html"))).expect("JSON");
    std::fs::write(out.join("live.json"), pretty).expect("the live program written for review");
    let golden = root().join("writers/ui-web/tests/golden/console-kinds");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        for name in ["index.html", "app.css"] {
            std::fs::write(golden.join(name), file(&files, name)).expect("a golden file");
        }
    }
    for name in ["index.html", "app.css"] {
        let expected = std::fs::read_to_string(golden.join(name))
            .unwrap_or_else(|e| panic!("golden {name}: {e}"));
        assert!(
            file(&files, name) == expected,
            "{name} differs from tests/golden/console-kinds; see build/writers/ui-web/console-kinds"
        );
    }
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// The route table may sit in the unit of the service and the IR (spec S-15
/// closed at d458bb2, records/console-design.md §6.2): the console, the kit,
/// the synthetic service with its `Api` and the `std::build::Route`s of its
/// build check as one unit beside the IR's own `ui::Route`, and the console
/// on the table read from that model is the console on the table read apart.
#[test]
fn the_route_table_checks_in_the_unit_of_the_service_and_the_ir() {
    let m = console(
        &[KINDS, "writers/fixtures/console-kinds/routes/build.spec"],
        &[],
    );
    assert!(m.type_decl("ui::Route").is_some());
    assert_eq!(table_for(&m), Some(kinds_table()));
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let apart = render_kinds();
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js", "routes.json"]);
    for name in paths {
        assert!(file(&files, name) == file(&apart, name), "{name}");
    }
}

/// The console of spec's example todo-docker at the pin
/// (writers/fixtures/todo-docker, records/console-design.md D68, D160) on
/// spec's default table of its routes.spec, held byte for byte to
/// tests/golden/todo-docker/: `index.html` and `routes.json`, which
/// `task writers:service` holds to the files a real `spec build --target
/// ui-web` of the same project writes. Its app.css is the console's, its
/// app.js the runtime.
#[test]
fn the_console_of_the_todo_docker_service_is_its_golden_page() {
    let m = console(&["writers/fixtures/todo-docker/todo.spec"], &[]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let out = root().join("build/writers/ui-web/todo-docker");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/todo-docker");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        for name in ["index.html", "routes.json"] {
            std::fs::write(golden.join(name), file(&files, name)).expect("a golden file");
        }
    }
    for name in ["index.html", "routes.json"] {
        let expected = std::fs::read_to_string(golden.join(name))
            .unwrap_or_else(|e| panic!("golden {name}: {e}"));
        assert!(
            file(&files, name) == expected,
            "{name} differs from tests/golden/todo-docker; see build/writers/ui-web/todo-docker"
        );
    }
    let css = std::fs::read_to_string(golden.join("../console-kinds/app.css"))
        .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
    let p = live(file(&files, "index.html"));
    let reads: Vec<&serde_json::Value> = p["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("query").is_some())
        .collect();
    assert_eq!(reads.len(), 1);
    assert_eq!(
        reads[0]["args"],
        serde_json::json!({ "path": { "v": "api/todotasks" } })
    );
    assert_eq!(reads[0]["path"], "api/todotasks");
}

#[test]
fn the_output_is_deterministic_and_the_runtime_is_the_same_bytes() {
    let a = render_kinds();
    let b = render_kinds();
    assert_eq!(a, b);
    let m = console(&["writers/fixtures/todo-docker/todo.spec"], &[]);
    let other = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert_eq!(file(&other, "app.js"), file(&a, "app.js"));
    assert_eq!(file(&other, "app.css"), file(&a, "app.css"));
    assert_ne!(file(&other, "index.html"), file(&a, "index.html"));
}

#[test]
fn the_page_holds_the_model_but_none_of_its_instances() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    assert!(index.contains("<title>Service console</title>"), "{index}");
    for instance in ["\"t1\"", "\"t2\"", "\"n1\"", "first"] {
        assert!(!index.contains(instance), "{instance} in index.html");
    }
    let p = live(index);
    assert_eq!(p["schema"], "ui-web/12");
    // The use names no path: each Query gives its type's list path, the
    // first `list` route of the table (records/console-design.md D160).
    assert_eq!(p["uses"]["instances"].get("path"), None);
    assert_eq!(p["uses"]["fire"].get("path"), None);
    let queries: Vec<&serde_json::Value> = p["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("query").is_some())
        .map(|b| &b["path"])
        .collect();
    assert_eq!(
        queries,
        [
            &serde_json::json!("api/tickets"),
            &serde_json::json!("api/notes")
        ]
    );
    assert_eq!(p["uses"]["instances"]["refresh"], 2000);
    assert_eq!(p["uses"]["instances"]["after"], serde_json::json!(["fire"]));
    assert_eq!(p["uses"]["fire"]["timeout"], 10000);
    for name in [
        "tickets",
        "notes",
        "estimate",
        "prioritize",
        "AlreadyClosed",
        "Decimal",
    ] {
        assert!(index.contains(name), "{name} is not in the page");
    }
    for absolute in ["http://", "https://", "\"/api"] {
        assert!(!index.contains(absolute), "{absolute} in index.html");
    }
}

/// The field names of the record type `ty` in the live program `p`.
fn field_names(p: &serde_json::Value, ty: &str) -> Vec<String> {
    p["types"][ty]["fields"]
        .as_array()
        .unwrap_or_else(|| panic!("no record type {ty}"))
        .iter()
        .map(|f| f["name"].as_str().expect("a field name").to_string())
        .collect()
}

/// The live program declares the answer types of its uses by their fields
/// from the model (records/console-design.md D42), and every record type and
/// closed set they reach; the runtime decodes the answers by them.
#[test]
fn the_live_program_declares_the_answer_types_by_their_fields() {
    let files = render_kinds();
    let p = live(file(&files, "index.html"));
    let types: Vec<&String> = p["types"].as_object().expect("types").keys().collect();
    assert_eq!(
        types,
        [
            "ui::RunErrorEntry",
            "ui::ServiceInstance",
            "ui::StepOutcome",
            "ui::TraceLine",
            "ui::ValueEntry"
        ]
    );
    assert_eq!(
        field_names(&p, "ui::ServiceInstance"),
        ["name", "state", "values", "runErrors"]
    );
    assert_eq!(field_names(&p, "ui::ValueEntry"), ["field", "value"]);
    // A value of any kind, the built-in type Value (S-2), required.
    assert_eq!(
        p["types"]["ui::ValueEntry"]["fields"][1],
        serde_json::json!({ "name": "value", "type": { "kind": "named", "name": "Value" }, "required": true })
    );
    assert_eq!(field_names(&p, "ui::RunErrorEntry"), ["field", "runError"]);
    assert_eq!(
        field_names(&p, "ui::TraceLine"),
        [
            "step",
            "instance",
            "event",
            "from",
            "to",
            "outcome",
            "node",
            "refusal",
            "set",
            "answer",
            "violations"
        ]
    );
    // The list's records may carry the key `type` unread, which no field
    // can name (D109); the event's trace line carries no key its type does
    // not name.
    assert_eq!(
        p["uses"]["instances"]["unread"],
        serde_json::json!(["type"])
    );
    assert!(p["uses"]["fire"].get("unread").is_none());
    let text = serde_json::json!({ "kind": "named", "name": "Text" });
    let instance = &p["types"]["ui::ServiceInstance"]["fields"];
    assert_eq!(
        instance[0],
        serde_json::json!({ "name": "name", "type": text, "required": true })
    );
    assert_eq!(
        instance[1],
        serde_json::json!({ "name": "state", "type": text, "required": false, "default": "" })
    );
    assert_eq!(
        instance[2]["type"],
        serde_json::json!({ "kind": "named", "name": "List", "args": [{ "kind": "named", "name": "ui::ValueEntry" }] })
    );
    assert_eq!(instance[2]["default"], serde_json::json!([]));
    assert_eq!(
        instance[3],
        serde_json::json!({
            "name": "runErrors",
            "type": { "kind": "named", "name": "List", "args": [{ "kind": "named", "name": "ui::RunErrorEntry" }] },
            "required": false,
            "default": [],
        })
    );
    let line = &p["types"]["ui::TraceLine"]["fields"];
    assert_eq!(
        line[6],
        serde_json::json!({ "name": "node", "type": { "kind": "named", "name": "Option", "args": [text] }, "required": false })
    );
    assert_eq!(
        line[7],
        serde_json::json!({ "name": "refusal", "type": { "kind": "named", "name": "Option", "args": [text] }, "required": false })
    );
    assert_eq!(line[8]["default"], serde_json::json!({}));
    assert_eq!(
        p["types"]["ui::StepOutcome"],
        serde_json::json!({ "members": ["Moved", "Refused", "Unknown", "Ambiguous", "Initial"] })
    );
}

/// The clauses of `key` (`checks`, by their text, or `unchecked`) of the
/// record type `ty` in the live program `p`.
fn clauses(p: &serde_json::Value, ty: &str, key: &str) -> Vec<String> {
    p["types"][ty][key]
        .as_array()
        .unwrap_or_else(|| panic!("no {key} of {ty}"))
        .iter()
        .map(|c| {
            c.get("clause")
                .unwrap_or(c)
                .as_str()
                .expect("a clause")
                .to_string()
        })
        .collect()
}

/// Each answer type's check clauses within the expressions the runtime
/// evaluates are compiled into the live program, `present`, `absent`,
/// `unique` and `identity` among them; the others are listed as unchecked
/// (records/console-design.md D42). Every clause of the console's answer
/// types is compiled.
#[test]
fn the_check_clauses_of_the_answer_types_are_compiled_or_listed_unchecked() {
    let files = render_kinds();
    let p = live(file(&files, "index.html"));
    assert_eq!(
        clauses(&p, "ui::ServiceInstance", "checks"),
        [
            "name != \"\"",
            "unique(values)",
            "unique(runErrors)",
            "identity(name)"
        ]
    );
    let instance = &p["types"]["ui::ServiceInstance"]["checks"];
    assert_eq!(
        instance[0]["test"],
        serde_json::json!({ "ne": [{ "p": ["name"] }, { "v": "" }] })
    );
    assert_eq!(
        instance[1]["test"],
        serde_json::json!({ "unique": { "p": ["values"] } })
    );
    assert_eq!(
        instance[3]["test"],
        serde_json::json!({ "identity": { "p": ["name"] } })
    );
    assert_eq!(
        clauses(&p, "ui::ValueEntry", "checks"),
        ["field != \"\"", "identity(field)"]
    );
    assert_eq!(
        clauses(&p, "ui::RunErrorEntry", "checks"),
        ["field != \"\"", "runError != \"\"", "identity(field)"]
    );
    assert_eq!(
        clauses(&p, "ui::TraceLine", "checks"),
        [
            "instance != \"\"",
            "refusal != \"\"",
            "unique(violations)",
            "outcome != Moved implies to == from",
            "outcome == Initial implies step == 0 and event == \"\"",
            "step == 0 implies outcome == Initial",
            "present(refusal) implies outcome == Moved",
            "present(node) implies outcome == Moved",
            "node != \"\"",
        ]
    );
    assert_eq!(
        p["types"]["ui::TraceLine"]["checks"][6]["test"],
        serde_json::json!({ "implies": [
            { "present": { "p": ["refusal"] } },
            { "eq": [{ "p": ["outcome"] }, { "m": "Moved" }] },
        ] })
    );
    for ty in [
        "ui::ServiceInstance",
        "ui::ValueEntry",
        "ui::RunErrorEntry",
        "ui::TraceLine",
        "ui::StepOutcome",
    ] {
        assert!(p["types"][ty].get("unchecked").is_none(), "{ty}");
    }
    assert!(p["types"]["ui::StepOutcome"].get("checks").is_none());
}

/// A page whose Query reads the use `orders`, answering `answer`, beside the
/// type declarations `types`.
fn query_page(answer: &str, types: &str) -> String {
    probe(
        "Body, Component, Element, HttpRoutePlan, HttpUse, Page, Query",
        &format!(
            "probe_n0 : Body {{\n    form = Query\n    query = probe_q\n}}\n\nprobe_q : Query {{\n    source = probe_use\n    as = \"list\"\n    body = probe_n1\n}}\n\nprobe_route : HttpRoutePlan {{\n    name = \"orders\"\n    method = \"GET\"\n    path = \"api/orders\"\n}}\n\nprobe_use : HttpUse {{\n    name = \"orders\"\n    query = true\n    fields = []\n    opening = false\n    route = probe_route\n    answer = \"{answer}\"\n}}\n\nprobe_n1 : Body {{\n    form = Element\n    element = probe_el\n}}\n\nprobe_el : Element {{\n    id = \"root\"\n    kind = Column\n}}\n\n{types}"
        ),
    )
}

const ORDER: &str = "# Why an order waits.
type Hold = Stock | Payment

type Line {
    sku : Text
    count : Natural
}

type Order {
    id : Text
    total : Natural
    paid : Bool = false
    status : Open | Shipped = Open
    hold : Option<Hold>
    lines : List<Line> = []
    stock : Map<Text, Natural> = []

    check id != \"\"
    check paid implies status == Shipped or hold != Payment
    check unique(lines) and absent(hold) implies present(stock)
    check total > 0
    check count(lines) <= 9
}
";

/// Any record type of the model is an answer type, also one outside the IR.
#[test]
fn a_record_type_outside_the_ir_is_an_answer_type() {
    let m = model(&[], &[("probe.spec", &query_page("List<Order>", ORDER))]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let p = live(file(&files, "index.html"));
    assert_eq!(p["uses"]["orders"]["answer"], "List<Order>");
    let types: Vec<&String> = p["types"].as_object().expect("types").keys().collect();
    assert_eq!(types, ["Hold", "Line", "Order"]);
    assert_eq!(
        field_names(&p, "Order"),
        ["id", "total", "paid", "status", "hold", "lines", "stock"]
    );
    assert_eq!(field_names(&p, "Line"), ["sku", "count"]);
    assert_eq!(
        p["types"]["Hold"],
        serde_json::json!({ "members": ["Stock", "Payment"] })
    );
    let order = &p["types"]["Order"]["fields"];
    assert_eq!(
        order[3],
        serde_json::json!({ "name": "status", "type": { "kind": "enum", "members": ["Open", "Shipped"] }, "required": false, "default": "Open" })
    );
    assert_eq!(order[4]["required"], false);
    assert!(order[4].get("default").is_none());
    assert_eq!(order[6]["default"], serde_json::json!({}));
    assert_eq!(
        clauses(&p, "Order", "checks"),
        [
            "id != \"\"",
            "paid implies status == Shipped or hold != Payment",
            "unique(lines) and absent(hold) implies present(stock)",
        ]
    );
    assert_eq!(
        p["types"]["Order"]["checks"][1]["test"],
        serde_json::json!({ "implies": [
            { "p": ["paid"] },
            { "or": [
                { "eq": [{ "p": ["status"] }, { "m": "Shipped" }] },
                { "ne": [{ "p": ["hold"] }, { "m": "Payment" }] },
            ] },
        ] })
    );
    assert_eq!(
        clauses(&p, "Order", "unchecked"),
        ["total > 0", "count(lines) <= 9"]
    );
    assert!(p["types"]["Line"].get("checks").is_none());
    assert!(p["types"]["Line"].get("unchecked").is_none());
}

/// An answer type the runtime cannot decode by its fields is refused by
/// name, never decoded in part.
#[test]
fn an_answer_type_the_runtime_does_not_decode_is_refused_by_name() {
    let cases: [(&str, &str, &str); 5] = [
        ("Text", "", "the answer type Text"),
        (
            "Hold",
            "type Hold = Stock | Payment\n",
            "the answer type Hold",
        ),
        (
            "Price",
            "type Price {\n    amount : Decimal\n}\n",
            "the field `amount` of Price: its type Decimal is none the runtime decodes",
        ),
        (
            "List<Timer>",
            "type Timer {\n    span : Duration = 5ms\n}\n",
            "the field `span` of Timer: its type Duration",
        ),
        (
            "Account",
            "type Account {\n    balance : Natural\n    close : () -> ()\n}\n",
            "the field `close` of Account: an event",
        ),
    ];
    for (answer, types, part) in cases {
        let m = model(&[], &[("probe.spec", &query_page(answer, types))]);
        let r = match render(&m) {
            Ok(_) => panic!("{answer}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, "ui-web-unsupported", "{answer}: {}", r.message);
        assert!(
            r.message.contains("HttpUse `probe_use`"),
            "{answer}: {}",
            r.message
        );
        assert!(r.message.contains(part), "{answer}: {}", r.message);
        assert!(r.span.is_some(), "{answer}: no span");
    }
}

/// The production content is HTML the browser shows without script, and
/// each live node a template (records/console-design.md §4.1, D33).
#[test]
fn the_production_content_is_html_and_each_live_node_a_template() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let html = body(index);
    let shown = production(html);
    for part in [
        "<h1 id=\"console.header.title\" class=\"kit-brand\">Service console</h1>",
        "<legend>Service types</legend>",
        "<input id=\"console.main.types.Ticket.type-tab\" name=\"console.main.types\" type=\"radio\" \
         checked><label for=\"console.main.types.Ticket.type-tab\">Ticket</label>",
        "<label for=\"console.main.types.Note.type-tab\">Note</label>",
        "fields.owners.field.name\" class=\"kit-paragraph\">owners</p>",
        "fields.owners.field.type.type-text\" class=\"kit-paragraph\">List&lt;Text&gt;</p>",
        "class=\"Column ui-disclosure kit-disclosure\"><summary>Transitions</summary>",
        "transitions.0.transition.to\">Open</td>",
        "transitions.16.transition.refusal\">AlreadyClosed</td>",
        "fields.pinned.field.name\" class=\"kit-paragraph\">pinned</p>",
    ] {
        assert!(shown.contains(part), "{part} is not shown without script");
    }
    assert!(
        !shown.contains("data-ui") && !shown.contains("<!--ui:"),
        "the console's production content binds nothing"
    );
    for live in ["<form", "aria-label=\"api/tickets\"", ".read-error\""] {
        assert!(!shown.contains(live), "{live} is shown without script");
        assert!(html.contains(live), "{live} is in no template");
    }
    let bindings = live(index)["bindings"]
        .as_array()
        .expect("the bindings")
        .len();
    for n in 0..bindings {
        let named = html.matches(&format!(" data-ui=\"{n}\"")).count()
            + html.matches(&format!("<!--ui:{n}-->")).count();
        assert_eq!(named, 1, "binding {n} is named {named} times");
    }
    assert_eq!(
        html.matches("<template").count(),
        html.matches("</template>").count()
    );
}

/// The console's page sets no mode: it shows the dark mode of its theme
/// whatever the reader's system prefers (records/console-design.md D114).
#[test]
fn app_css_holds_the_dark_theme_alone() {
    let files = render_kinds();
    let css = file(&files, "app.css");
    assert!(css.contains("color-scheme: dark;"), "{css}");
    assert!(css.contains("--ui-background: rgb(9 15 26);"), "{css}");
    assert!(!css.contains("prefers-color-scheme"), "{css}");
    assert!(!css.contains("--ui-background: rgb(243 246 250);"), "{css}");
    assert!(css.ends_with(&common::fixed_style()));
}

/// The writer request carries the route table of the service's build
/// (records/console-design.md D160): the writer answers the console's
/// files, the same as `render_with` gives them on that table.
#[test]
fn the_writer_request_writes_the_console_on_its_route_table() {
    let m = console(&[KINDS], &[]);
    let answer = ui_web::write(&request(m));
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(answer.files, render_kinds());
}

const NO_API: &str = "spec 0.1

type Note {
    text : Text = \"\"

    write : (text : Text) -> ()
}
";

/// A ui::Service binds the types the service serves on the paths of its
/// route table (records/console-design.md D160): a request without a table,
/// a unit without an `Api` or a build of a model, is refused by name.
#[test]
fn a_console_without_a_route_table_is_refused() {
    let m = console(&[], &[("service.spec", NO_API)]);
    let r = refusal(&m);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    for part in ["ui::Service", "carries none", "routesOf"] {
        assert!(r.message.contains(part), "{part}: {}", r.message);
    }
}

/// The table of the build `service` the unit `routes` declares.
fn service_table(routes: &str) -> RouteTable {
    common::table_of(&[("routes.spec".into(), routes.into())], "service", &[])
}

/// The source of a route of the build `todo`.
fn route(name: &str, method: &str, path: &str, target: &str) -> String {
    format!(
        "{name} : Route {{\n    build = todo\n    method = {method}\n    path = \"{path}\"\n    \
         target = \"{target}\"\n}}\n\n"
    )
}

/// The table of the build `todo` of todo-docker whose routes are `routes`.
fn todo_routes(routes: &[String]) -> RouteTable {
    let unit = format!(
        "spec 0.1\n\ntodo : Build {{\n    sources = [\"todo.spec\"]\n}}\n\n{}",
        routes.concat()
    );
    common::table_of(&[("routes.spec".into(), unit)], "todo", &[])
}

/// The console of todo-docker on the table `table`.
fn todo_console(table: RouteTable) -> Result<Vec<WrittenFile>, ui_web::Refusal> {
    let m = console(&["writers/fixtures/todo-docker/todo.spec"], &[]);
    let options = Options {
        routes: Some(table),
        ..Options::default()
    };
    ui_web::render_with(&m, &options)
}

/// The paths of the calls of a page's live program: each Query's and each
/// action's, the use's own when the call gives none.
fn called_paths(p: &serde_json::Value) -> Vec<String> {
    let text = |path: &serde_json::Value| match path {
        serde_json::Value::String(s) => s.clone(),
        serde_json::Value::Array(parts) => parts
            .iter()
            .map(|part| match part {
                serde_json::Value::String(s) => s.clone(),
                other => format!("{{{}}}", other["f"].as_str().expect("a field")),
            })
            .collect(),
        other => panic!("a path {other}"),
    };
    let mut out = Vec::new();
    for b in p["bindings"].as_array().expect("the bindings") {
        if b.get("query").is_some() {
            out.push(text(&b["path"]));
        }
        if let Some(submit) = b.get("submit") {
            out.push(text(&submit["path"]));
        }
    }
    out
}

/// The console calls the paths of the route table its request carries
/// (spec docs/routes.md §8.4, records/console-design.md D160), and nothing
/// composed from a type's collection: a table moved to /todos, whose
/// collection stays `todotasks` in the model, with the event `complete` on
/// a route of its own. A type's instances come from its first `list`
/// route; an event goes to its first `fire T.e` route, else to the first
/// `fire T` route, whose `{event}` the call fills.
#[test]
fn the_console_calls_the_paths_of_its_route_table() {
    let table = todo_routes(&[
        route("todos", "GET", "/todos", "list TodoTask"),
        route("todosAgain", "GET", "/v2/todos", "list TodoTask"),
        route(
            "done",
            "POST",
            "/todos/{id}/actions/done",
            "fire TodoTask.complete",
        ),
        route("fire", "POST", "/todos/{id}/{event}", "fire TodoTask"),
        route("show", "GET", "/todos/{id}", "show TodoTask"),
    ]);
    let files = todo_console(table.clone()).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let index = file(&files, "index.html");
    assert!(!index.contains("todotasks"), "{index}");
    let p = live(index);
    let mut paths = called_paths(&p);
    paths.sort();
    paths.dedup();
    assert_eq!(
        paths,
        ["todos", "todos/{id}/actions/done", "todos/{id}/{event}"]
    );
    let submits: Vec<(&str, &serde_json::Value)> = p["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter_map(|b| b.get("submit"))
        .map(|s| {
            (
                s["args"]["event"]["v"].as_str().expect("an event"),
                &s["path"],
            )
        })
        .collect();
    for (event, path) in &submits {
        let expected = if *event == "complete" {
            serde_json::json!(["todos/", { "f": "id" }, "/actions/done"])
        } else {
            serde_json::json!(["todos/", { "f": "id" }, "/", { "f": "event" }])
        };
        assert_eq!(*path, &expected, "{event}");
    }
    assert_eq!(submits.len(), 5);
    let table_json = serde_json::to_string_pretty(&table).expect("JSON") + "\n";
    assert_eq!(file(&files, "routes.json"), table_json);
}

/// A table without what the console calls is refused by name: a served
/// type without a `list` route, an event no route fires, a route that names
/// no type of the model, and a route on a file of the front end
/// (`front-end-route`, spec docs/routes.md §3.1, §8.4).
#[test]
fn a_table_without_the_routes_the_console_calls_is_refused_by_name() {
    let list = route("todos", "GET", "/todos", "list TodoTask");
    let fire = route("fire", "POST", "/todos/{id}/{event}", "fire TodoTask");
    for (routes, code, parts) in [
        (
            vec![
                fire.clone(),
                route("show", "GET", "/todos/{id}", "show TodoTask"),
            ],
            "ui-web-invalid",
            &["TodoTask has no `list` route in the table of build todo"][..],
        ),
        (
            vec![
                list.clone(),
                route("done", "POST", "/todos/{id}/done", "fire TodoTask.complete"),
            ],
            "ui-web-invalid",
            &[
                "the event add of TodoTask has no route in the table of build todo",
                "neither `fire TodoTask.add` nor `fire TodoTask`",
            ][..],
        ),
        (
            vec![
                list.clone(),
                fire.clone(),
                route("other", "GET", "/things", "list Thing"),
            ],
            "ui-web-invalid",
            &["the route other of the table of build todo names Thing, which is no type"][..],
        ),
        (
            vec![
                route("page", "GET", "/index.html", "list TodoTask"),
                fire.clone(),
            ],
            "front-end-route",
            &[
                "the route page (GET /index.html list TodoTask)",
                "is the path of the file index.html of the front end ui-web writes",
            ][..],
        ),
        (
            vec![
                list.clone(),
                fire.clone(),
                route("table", "GET", "/routes.json", "list TodoTask"),
            ],
            "front-end-route",
            &["is the path of the file routes.json"][..],
        ),
    ] {
        let r = match todo_console(todo_routes(&routes)) {
            Ok(_) => panic!("{parts:?}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{}", r.message);
        for part in parts {
            assert!(r.message.contains(part), "{part}: {}", r.message);
        }
    }
}

/// The served build of a front end gets the writer too (spec
/// docs/plugins.md §6.3): its model holds the service and no page, and the
/// writer writes nothing, with a note, where a model without a page and
/// without a route table is refused (records/console-design.md D160).
#[test]
fn the_served_build_beside_its_front_end_is_written_as_nothing_with_a_note() {
    let service = model(&["writers/fixtures/todo-docker/todo.spec"], &[]);
    let mut request = WriterRequest::new("ui-web", service.clone());
    request.routes = Some(todo_table(&[]));
    let answer = ui_web::write(&request);
    assert!(answer.files.is_empty(), "{:?}", answer.files);
    assert_eq!(answer.diagnostics.len(), 1);
    let d = &answer.diagnostics[0];
    assert_eq!(d.severity, spec_protocol::Severity::Note);
    assert_eq!(d.code, ui_web::NOTHING);
    assert!(d.message.contains("routesOf"), "{}", d.message);
    let answer = ui_web::write(&WriterRequest::new("ui-web", service));
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "ui-web-invalid");
}

/// An unread key is a key (D109): an empty one is refused by name.
#[test]
fn an_empty_unread_key_is_refused() {
    let m = with_value(
        console(&[KINDS], &[]),
        "ui::console::instances",
        "unread",
        spec_model::Value::List {
            items: vec![spec_model::Value::Text { value: "".into() }],
        },
    );
    let r = refusal(&m);
    assert_eq!(r.code, "ui-web-invalid");
    assert!(
        r.message.contains("an unread key `` that is empty"),
        "{}",
        r.message
    );
}

#[test]
fn an_option_is_refused() {
    let m = console(&[KINDS], &[]);
    let mut request = request(m);
    request.options.insert("theme".into(), "dark".into());
    let answer = ui_web::write(&request);
    assert!(answer.files.is_empty());
    assert_eq!(answer.diagnostics[0].code, "ui-web-invalid");
    assert!(answer.diagnostics[0].message.contains("theme"));
}

/// The answer to the console's request with the options `options`.
fn write_with(options: &[(&str, &str)]) -> spec_protocol::WriterAnswer {
    let mut request = request(console(&[KINDS], &[]));
    for (k, v) in options {
        request.options.insert((*k).into(), (*v).into());
    }
    ui_web::write(&request)
}

/// The option `output` (records/console-design.md D104): `site`, the
/// default, writes what a request without it writes; any other value is
/// refused by name, and so is any other option beside it.
#[test]
fn the_option_output_is_site_or_single_file() {
    let site = write_with(&[("output", "site")]);
    assert_eq!(site.diagnostics, vec![]);
    assert_eq!(site.files, write_with(&[]).files);
    assert_eq!(site.files, render_kinds());
    for (options, named) in [
        (vec![("output", "one-file")], "`one-file`"),
        (vec![("output", "")], "is ``"),
        (
            vec![("output", "single-file"), ("inline", "true")],
            "`inline`",
        ),
    ] {
        let answer = write_with(&options);
        assert!(answer.files.is_empty(), "{options:?}");
        assert_eq!(answer.diagnostics.len(), 1, "{options:?}");
        assert_eq!(answer.diagnostics[0].code, "ui-web-invalid");
        assert!(
            answer.diagnostics[0].message.contains(named),
            "{options:?}: {}",
            answer.diagnostics[0].message
        );
    }
}

/// A single file opened from file:// is a static report with no API
/// (records/console-design.md D104, org adr-0028 and adr-0029): the console,
/// whose page reads and fires through live bindings, is refused by name; it
/// is served same-origin by the service at `/`. The single file of a page
/// without live bindings is tests/figures.rs's.
#[test]
fn a_single_file_of_a_page_with_live_bindings_is_refused_by_name() {
    let answer = write_with(&[("output", "single-file")]);
    assert!(answer.files.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "ui-web-unsupported");
    let message = &answer.diagnostics[0].message;
    for part in [
        "ui::Page `ui::console::consolePage`: the page `index.html` has ",
        " live bindings, which call ",
        "instances",
        "output = single-file writes a static report, opened from file:// with no API",
        "served same-origin by the service at `/` (output = site), or shows the answers the option \
         `recorded` names",
    ] {
        assert!(message.contains(part), "{part}: {message}");
    }
}

fn refusal(m: &Model) -> ui_web::Refusal {
    refusal_with(m, table_for(m))
}

/// The refusal of the model `m` on the route table `routes`.
fn refusal_with(m: &Model, routes: Option<RouteTable>) -> ui_web::Refusal {
    let options = Options {
        routes,
        ..Options::default()
    };
    match ui_web::render_with(m, &options) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => r,
    }
}

/// A call of a Stack that declares no parameter `id`, as the deleted check
/// stubs of writers/fixtures/kit-stubs were.
#[test]
fn an_argument_the_called_component_does_not_declare_is_refused() {
    let unit = probe(
        "Argument, Body, Call, Component, Element, Page, Parameter",
        "probe_n0 : Body {\n    form = Call\n    call = probe_call\n}\n\nprobe_call : Call {\n    component = probeStack\n    arguments = [probe_a_id]\n}\n\nprobe_a_id : Argument {\n    parameter = \"id\"\n    form = Literal\n    literal = \"console\"\n}\n\nprobeStack : Component {\n    symbol = \"Stack\"\n    parameters = [probeStack_p_id]\n    body = probeStack_n0\n}\n\nprobeStack_p_id : Parameter {\n    name = \"id\"\n    valueType = \"Text\"\n}\n\nprobeStack_n0 : Body {\n    form = Element\n    element = probeStack_el\n}\n\nprobeStack_el : Element {\n    id = \"root\"\n    kind = Column\n}\n",
    );
    // The checker decides the rule since spec batch 2b (Call: one argument
    // per parameter of the component called).
    let without = unit.replace("    parameters = [probeStack_p_id]\n", "");
    let errors = model_or_errors(&[], &[("probe.spec", &without)]).expect_err("refused");
    assert_check_failed(
        &errors,
        "`all a in arguments : contains(component.parameters.name, a.parameter)` of `ui::Call`",
        "an undeclared argument",
    );
    // The writer holds it too, on an IR no checker gave.
    let m = with_value(
        model(&[], &[("probe.spec", &unit)]),
        "probeStack",
        "parameters",
        spec_model::Value::List { items: vec![] },
    );
    let r = match render(&m) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid");
    assert!(
        r.message.contains("argument `id`") && r.message.contains("Stack declares no parameter"),
        "{}",
        r.message
    );
    assert!(r.span.is_some());
}

const SET: &str = "spec 0.1

type Stock {
    count : (levels : Set<Text>) -> ()
}

stockApi : Api {}
";

/// The route table of the service of SET.
const SET_ROUTES: &str = "spec 0.1

service : Build {
    sources = [\"stock.spec\"]
}

stockList : Route {
    build = service
    method = GET
    path = \"/stocks\"
    target = \"list Stock\"
}

stockFire : Route {
    build = service
    method = POST
    path = \"/stocks/{id}/{event}\"
    target = \"fire Stock\"
}
";

#[test]
fn an_input_of_another_type_is_refused_by_type_event_input_and_type() {
    let m = console(&[], &[("stock.spec", SET)]);
    let r = refusal_with(&m, Some(service_table(SET_ROUTES)));
    assert_eq!(r.code, "ui-web-unsupported");
    for part in ["`Stock`", "`count`", "`levels`", "Set<Text>", "D7"] {
        assert!(r.message.contains(part), "{part}: {}", r.message);
    }
}

/// A Decimal input is a decimal field and a Duration input a duration field
/// (records/console-design.md D76): a text input whose `data-value` tells
/// the runtime how to read its entry, which needs a value, and names the
/// element of its error message, empty until the runtime checks the entry;
/// no native pattern or requirement checks it first.
#[test]
fn decimal_and_duration_inputs_are_fields_whose_entries_the_runtime_checks() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let p = live(index);
    let bindings = p["bindings"].as_array().expect("bindings");
    for (name, kind, hint) in [
        ("cost", "decimal", "A decimal number, such as 12.5"),
        (
            "effort",
            "duration",
            "A duration with its unit ms, s, m or h, such as 90m",
        ),
    ] {
        let open = format!("<input aria-required=\"true\" data-value=\"{kind}\" ");
        let at = index
            .find(&open)
            .unwrap_or_else(|| panic!("no {kind} input"));
        let input = &index[at..at + index[at..].find('>').expect("its end")];
        assert!(input.contains(&format!("name=\"{name}\"")), "{input}");
        assert!(input.contains("type=\"text\""), "{input}");
        assert_eq!(
            input.contains("inputmode=\"decimal\""),
            kind == "decimal",
            "{input}"
        );
        for absent in ["pattern=", " required"] {
            assert!(!input.contains(absent), "{absent} in {input}");
        }
        // The input, its hint and the empty element of its error message, in
        // this order, each with its live ID inside the instances' template.
        let binding = |html: &str| -> usize {
            let at = html.rfind("data-ui=\"").expect("a binding") + "data-ui=\"".len();
            html[at..html[at..].find('"').expect("its end") + at]
                .parse()
                .expect("a binding's index")
        };
        let field = &index[at..at + index[at..].find("</div>").expect("the field's end")];
        let hint = format!(">{hint}</p>");
        let hint_at = field
            .find(&hint)
            .unwrap_or_else(|| panic!("no hint of {name}"));
        let error = &field[hint_at + hint.len()..];
        assert!(
            error.starts_with("<p class=\"ui-error\" role=\"alert\" data-ui=\"")
                && error.ends_with("\"></p>"),
            "the empty message of {name}: {error}"
        );
        let id = |html: &str| bindings[binding(html)]["a"]["id"].clone();
        let input_ids = &bindings[binding(input)]["a"];
        let (hint_id, error_id) = (id(&field[..hint_at]), id(error));
        assert_eq!(input_ids["aria-errormessage"], error_id, "{name}");
        // aria-describedby names the hint, then the message: the parts of
        // both IDs, the space joined to the hint's last text.
        let mut described = hint_id.as_array().expect("live parts").clone();
        let last = described.pop().expect("a suffix");
        described.push(serde_json::json!(format!(
            "{} ",
            last.as_str().expect("a text")
        )));
        described.extend(error_id.as_array().expect("live parts").iter().cloned());
        assert_eq!(
            input_ids["aria-describedby"],
            serde_json::Value::Array(described),
            "{name}"
        );
        assert!(
            error_id.to_string().ends_with(&format!(".{kind}-error\"]")),
            "{error_id}"
        );
    }
}

/// An Option input is an optional field (records/console-design.md D77): a
/// fieldset keyed by the input's name, whose legend's checkbox, labelled by
/// the input, sets the writer's local state `present`, and a template shown
/// while it is true that holds the entry, the control of the input's value
/// keyed `value` and labelled `<input> value`, a decimal field for an
/// `Option<Decimal>`. Nothing of the entry is production: an option is
/// absent until it is given.
#[test]
fn an_option_input_is_a_fieldset_whose_entry_shows_while_its_checkbox_is_checked() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let p = live(index);
    let bindings = p["bindings"].as_array().expect("bindings");
    let binding = |html: &str| -> usize {
        let at = html.rfind("data-ui=\"").expect("a binding") + "data-ui=\"".len();
        html[at..html[at..].find('"').expect("its end") + at]
            .parse()
            .expect("a binding's index")
    };
    for (name, field) in [
        (
            "remark",
            "<input data-value=\"text\" name=\"value\" type=\"text\" data-ui=\"",
        ),
        (
            "budget",
            "<input aria-required=\"true\" data-value=\"decimal\" inputmode=\"decimal\" \
             name=\"value\" type=\"text\" data-ui=\"",
        ),
    ] {
        let open = format!(
            "<fieldset class=\"Column ui-optional kit-optional\" data-value=\"option\" \
             name=\"{name}\" data-ui=\""
        );
        let at = index
            .find(&open)
            .unwrap_or_else(|| panic!("no optional field {name}"));
        let set = &index[at..at + index[at..].find("</fieldset>").expect("its end")];
        let fieldset = &set[..set.find('>').expect("the tag's end")];
        let local = &bindings[binding(fieldset)];
        let var = local["local"].as_str().expect("the local state");
        assert!(
            local["a"]["id"]
                .to_string()
                .ends_with(&format!(".{name}.input.optional\"]")),
            "{local}"
        );
        let legend = between(
            set,
            "<legend><label><input type=\"checkbox\" data-ui=\"",
            "</legend>",
        );
        let checkbox = &bindings[binding(&format!("data-ui=\"{legend}"))];
        assert_eq!(checkbox["present"], var, "{name}");
        assert!(legend.ends_with(&format!("\">{name}</label>")), "{legend}");
        let template = between(set, "</legend><template data-ui=\"", "\">");
        assert_eq!(
            bindings[template.parse::<usize>().expect("an index")],
            serde_json::json!({ "if": { "p": [var, "present"] } })
        );
        let entry = between(
            set,
            "<div class=\"ui-entry\" data-entry=\"\">",
            "</template>",
        );
        assert!(entry.contains(field), "{name}: {entry}");
        assert!(entry.contains(&format!(">{name} value</label>")), "{entry}");
        assert!(
            !production(set).contains("data-entry"),
            "{name}: an entry is production"
        );
    }
}

/// A List input is a list field (records/console-design.md D78): a fieldset
/// keyed by the input's name, whose ordered list holds the template of one
/// entry per key of the writer's local state `items`, keyed by that key,
/// each entry the control of an item, keyed `item` and labelled `<input>
/// item`, and the entry's Remove button, which takes its key out; then the
/// list's Add button. A list of lists nests the same inside an entry, and a
/// Choice in an entry is its fieldset, keyed `item`, whose radios are a
/// group named by the Choice's instance path in that entry, as a Choice's
/// radios are everywhere. Nothing of an entry is production: a list is
/// empty until an item is added.
#[test]
fn a_list_input_is_a_fieldset_of_entries_added_and_removed_from_its_template() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let p = live(index);
    let bindings = p["bindings"].as_array().expect("bindings");
    // The binding of the last `data-ui` marker in `html`, its digits up to
    // the closing quote or the end of `html`.
    let binding = |html: &str| -> &serde_json::Value {
        let at = html.rfind("data-ui=\"").expect("a binding") + "data-ui=\"".len();
        let digits: String = html[at..]
            .chars()
            .take_while(char::is_ascii_digit)
            .collect();
        &bindings[digits.parse::<usize>().expect("a binding's index")]
    };
    let list = |name: &str| -> &str {
        let open = format!(
            "<fieldset class=\"Column ui-list kit-list\" data-value=\"list\" name=\"{name}\" \
             data-ui=\""
        );
        let at = index
            .find(&open)
            .unwrap_or_else(|| panic!("no list field {name}"));
        &index[at..]
    };
    let set = list("steps");
    let local = binding(&set[..set.find('>').expect("the tag's end")]);
    let var = local["local"].as_str().expect("the local state");
    assert!(
        local["a"]["id"]
            .to_string()
            .ends_with(".steps.input.list\"]"),
        "{local}"
    );
    assert!(set.contains("<legend>steps</legend><ol class=\"ui-entries\"><template data-ui=\""));
    let each = binding(
        &set[..set
            .find("\"><li class=\"ui-entry\" data-entry=\"\">")
            .expect("the entry")],
    );
    let item = each["as"].as_str().expect("the item");
    assert_eq!(each["each"], serde_json::json!({ "p": [var, "items"] }));
    assert_eq!(each["key"], serde_json::json!({ "p": [item] }));
    let path = each["path"].as_array().expect("the item's path");
    assert!(
        path[path.len() - 2]
            .as_str()
            .is_some_and(|s| s.ends_with(".steps.input.list.")),
        "{each}"
    );
    let entry = between(set, "<li class=\"ui-entry\" data-entry=\"\">", "</li>");
    assert!(
        entry.contains(
            ">steps item</label><input data-value=\"text\" name=\"item\" type=\"text\" data-ui=\""
        ),
        "{entry}"
    );
    let remove = binding(&entry[..entry.rfind(">Remove</button>").expect("the Remove button")]);
    assert_eq!(
        remove["remove"],
        serde_json::json!({ "of": var, "key": { "p": [item] } })
    );
    assert_eq!(
        remove["a"]["id"],
        serde_json::json!([{ "x": { "p": [each["at"]] } }, ".remove"])
    );
    let after = &set[set.find("</ol>").expect("the list's end")..];
    assert!(
        after.starts_with("</ol><button type=\"button\" data-ui=\""),
        "{after}"
    );
    let add = binding(&after[..after.find(">Add</button>").expect("the Add button")]);
    assert_eq!(add["add"], var);
    assert!(
        add["a"]["id"]
            .to_string()
            .ends_with(".steps.input.list-add\"]"),
        "{add}"
    );

    // A list of lists of decimals: the inner list lies in the outer entry,
    // its entries' paths below the outer entry's.
    let costs = list("costs");
    let outer = binding(&costs[..costs.find("\"><li class=\"ui-entry\"").expect("an entry")]);
    let inner_open =
        "<fieldset class=\"Column ui-list kit-list\" data-value=\"list\" name=\"item\" data-ui=\"";
    let inner = &costs[costs.find(inner_open).expect("the inner list")..];
    let inner_each = binding(
        &inner[..inner
            .find("\"><li class=\"ui-entry\"")
            .expect("an inner entry")],
    );
    assert_eq!(
        inner_each["path"][0],
        serde_json::json!({ "x": { "p": [outer["at"]] } })
    );
    assert!(
        inner.contains(
            ">costs item item</label><input aria-required=\"true\" data-value=\"decimal\""
        )
    );

    // A Choice in an entry: its fieldset keyed `item`, its radios named by its path.
    let levels = list("levels");
    let choice_open = "<fieldset class=\"Column ui-choice kit-choice\" data-value=\"member\" name=\"item\" data-ui=\"";
    let choice = &levels[levels.find(choice_open).expect("the entry's choice")..];
    let choice_id = binding(&choice[..choice.find('>').expect("the tag's end")])["a"]["id"].clone();
    let radio = &choice[choice
        .find("<input type=\"radio\" value=\"Low\" required data-ui=\"")
        .expect("a radio")..];
    assert_eq!(
        binding(&radio[..radio.find('>').expect("its end")])["a"]["name"],
        choice_id
    );
    assert!(
        !production(body(index)).contains("data-entry"),
        "an entry is production"
    );

    // The same holds for a Choice outside any list.
    let top = "<fieldset class=\"Column ui-choice kit-choice\" data-value=\"member\" name=\"priority\" data-ui=\"";
    let choice = &index[index.find(top).expect("the priority choice")..];
    let choice_id = binding(&choice[..choice.find('>').expect("the tag's end")])["a"]["id"].clone();
    for member in ["Low", "High"] {
        let open = format!("<input type=\"radio\" value=\"{member}\" required data-ui=\"");
        let radio = &choice[choice.find(&open).expect("a radio")..];
        assert_eq!(
            binding(&radio[..radio.find('>').expect("its end")])["a"]["name"],
            choice_id
        );
    }
}

/// A Map input is a map field (records/console-design.md D79): a list field
/// whose entries hold the control of a key, keyed `key` and labelled
/// `<input> key`, and of a value, keyed `value` and labelled `<input>
/// value`, in this order, and whose fieldset names the empty element of its
/// error message after the Add button, where the runtime names a key two
/// entries hold. A closed-set key is a Choice, its radios a group of the
/// entry's own.
#[test]
fn a_map_input_is_a_list_field_of_keys_and_values_with_its_error_message() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let p = live(index);
    let bindings = p["bindings"].as_array().expect("bindings");
    let binding = |html: &str| -> &serde_json::Value {
        let at = html.rfind("data-ui=\"").expect("a binding") + "data-ui=\"".len();
        let digits: String = html[at..]
            .chars()
            .take_while(char::is_ascii_digit)
            .collect();
        &bindings[digits.parse::<usize>().expect("a binding's index")]
    };
    for (name, key, value) in [
        (
            "counts",
            "<input data-value=\"text\" name=\"key\" type=\"text\" data-ui=\"",
            "<input data-value=\"nat\" inputmode=\"numeric\" name=\"value\" pattern=\"[0-9]+\" \
             type=\"text\" required data-ui=\"",
        ),
        (
            "rates",
            "<fieldset class=\"Column ui-choice kit-choice\" data-value=\"member\" name=\"key\" \
             data-ui=\"",
            "<input aria-required=\"true\" data-value=\"decimal\" inputmode=\"decimal\" \
             name=\"value\" type=\"text\" data-ui=\"",
        ),
    ] {
        let open = format!(
            "<fieldset class=\"Column ui-map kit-map\" data-value=\"map\" name=\"{name}\" \
             data-ui=\""
        );
        let at = index
            .find(&open)
            .unwrap_or_else(|| panic!("no map field {name}"));
        let set = &index[at..];
        let fieldset = binding(&set[..set.find('>').expect("the tag's end")]);
        let var = fieldset["local"].as_str().expect("the local state");
        let entry = between(set, "<li class=\"ui-entry\" data-entry=\"\">", "</li>");
        let (key_at, value_at) = (
            entry
                .find(key)
                .unwrap_or_else(|| panic!("{name}: no key in {entry}")),
            entry
                .find(value)
                .unwrap_or_else(|| panic!("{name}: no value in {entry}")),
        );
        assert!(key_at < value_at, "{name}: the key comes first");
        assert!(entry.contains(&format!(">{name} key</")), "{entry}");
        assert!(entry.contains(&format!(">{name} value</label>")), "{entry}");
        let remove = binding(&entry[..entry.rfind(">Remove</button>").expect("Remove")]);
        assert_eq!(remove["remove"]["of"], var);
        let tail = between(set, "</ol>", "</fieldset>");
        let add = binding(&tail[..tail.find(">Add</button>").expect("Add")]);
        assert_eq!(add["add"], var);
        let message = &tail[tail.find("</button>").expect("Add's end") + "</button>".len()..];
        assert!(
            message.starts_with("<p class=\"ui-error\" role=\"alert\" data-ui=\"")
                && message.ends_with("\"></p>"),
            "{name}: {message}"
        );
        let error_id = binding(message)["a"]["id"].clone();
        assert!(
            error_id
                .to_string()
                .ends_with(&format!(".{name}.input.map-error\"]")),
            "{error_id}"
        );
        assert_eq!(fieldset["a"]["aria-errormessage"], error_id);
        assert_eq!(fieldset["a"]["aria-describedby"], error_id);
    }
}

const NESTED_OPTION: &str = "spec 0.1

type Shelf {
    label : (text : Option<Option<Text>>) -> ()
}

shelfApi : Api {}
";

/// The route table of the service of NESTED_OPTION.
const NESTED_ROUTES: &str = "spec 0.1

service : Build {
    sources = [\"shelf.spec\"]
}

shelfList : Route {
    build = service
    method = GET
    path = \"/shelves\"
    target = \"list Shelf\"
}

shelfFire : Route {
    build = service
    method = POST
    path = \"/shelves/{id}/{event}\"
    target = \"fire Shelf\"
}
";

const OPTION_OF_A_RECORD: &str = "spec 0.1

type Tag {
    text : Text = \"\"
}

type Shelf {
    label : (tag : Option<Tag>) -> ()
}

shelfApi : Api {}
";

/// The route table of the service of OPTION_OF_A_RECORD.
const RECORD_ROUTES: &str = "spec 0.1

service : Build {
    sources = [\"shelf.spec\"]
}

shelfList : Route {
    build = service
    method = GET
    path = \"/shelves\"
    target = \"list Shelf\"
}

shelfFire : Route {
    build = service
    method = POST
    path = \"/shelves/{id}/{event}\"
    target = \"fire Shelf\"
}

tagList : Route {
    build = service
    method = GET
    path = \"/tags\"
    target = \"list Tag\"
}
";

/// An Option inside an Option has no tagged value when it is absent
/// (contracts.md §1: absent is no kind), and an Option of a type the page
/// does not edit is refused by its part: each by type, event, input, type
/// and the part (records/console-design.md D77).
#[test]
fn an_option_of_an_option_or_of_a_record_is_refused_by_its_part() {
    for (file, unit, routes, parts) in [
        (
            "nested.spec",
            NESTED_OPTION,
            NESTED_ROUTES,
            &[
                "`Shelf`",
                "`label`",
                "`text`",
                "Option<Option<Text>>",
                "its part `value` of type Option<Text>",
                "absent is no kind",
                "D77",
            ][..],
        ),
        (
            "record.spec",
            OPTION_OF_A_RECORD,
            RECORD_ROUTES,
            &[
                "`Shelf`",
                "`label`",
                "`tag`",
                "Option<Tag>",
                "its part `value` of type Tag",
                "D7, D76 to D79",
            ][..],
        ),
    ] {
        let m = console(&[], &[(file, unit)]);
        let r = refusal_with(&m, Some(service_table(routes)));
        assert_eq!(r.code, "ui-web-unsupported", "{file}");
        for part in parts {
            assert!(r.message.contains(part), "{file}: {part}: {}", r.message);
        }
    }
}

/// A page whose entry is the body `body` (the instances after the Body
/// `probe_n0`).
fn probe(uses: &str, body: &str) -> String {
    format!(
        "spec 0.1

use ui::{{{uses}}}

probePage : Page {{
    file = \"index.html\"
    title = \"Probe\"
    entry = probe
}}

probe : Component {{
    symbol = \"Probe\"
    body = probe_n0
}}

{body}"
    )
}

const ELEMENT: &str = "probe_n0 : Body {
    form = Element
    element = probe_el
}
";

#[test]
fn forms_the_writer_does_not_render_are_refused_by_name() {
    let cases: [(&str, String, &str, &str); 8] = [
        (
            "a layout request",
            probe(
                "Body, Component, Element, Layout, Page",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Column\n    layout = probe_layout\n}}\n\nprobe_layout : Layout {{\n}}\n"
                ),
            ),
            "ui-web-unsupported",
            "adr-0040",
        ),
        (
            "a host leaf",
            probe(
                "Body, Component, Element, Page",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Host\n    capability = \"map\"\n}}\n"
                ),
            ),
            "ui-web-unsupported",
            "the kind Host",
        ),
        (
            "a message whose text no Text in scope holds",
            probe(
                "Body, Component, Element, Message, Page, Run, TextRuns",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    text = probe_runs\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Message\n    message = probe_m\n}}\n\nprobe_m : Message {{\n    key = \"hello\"\n}}\n"
                ),
            ),
            "ui-web-invalid",
            "no Text `hello` in scope",
        ),
        (
            "an event Change",
            probe(
                "Action, Body, Component, Element, EventBinding, Page, Semantics",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    semantics = probe_sem\n    events = [probe_change]\n}}\n\nprobe_sem : Semantics {{\n    role = Checkbox\n    control = Checkbox\n}}\n\nprobe_change : EventBinding {{\n    event = Change\n    action = probe_a\n}}\n\nprobe_a : Action {{\n    name = \"toggle\"\n}}\n"
                ),
            ),
            "ui-web-unsupported",
            "the event Change",
        ),
        (
            "a Dialog",
            probe(
                "Body, Component, Element, Page, Run, Semantics, TextRuns",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Column\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = Dialog\n    control = Dialog\n    label = probe_label\n}}\n\nprobe_label : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Literal\n    literal = \"Ask\"\n}}\n"
                ),
            ),
            "ui-web-unsupported",
            "the control Dialog",
        ),
        (
            "an expression outside the evaluated forms",
            probe(
                "Binding, Body, Component, Element, Page, Run, TextRuns",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    text = probe_runs\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Binding\n    binding = probe_v\n}}\n\nprobe_v : Binding {{\n    expression = \"length(items)\"\n    dependencies = [\"items\"]\n}}\n"
                ),
            ),
            "ui-web-unsupported",
            "length(...)",
        ),
        (
            "a binding whose root nothing binds",
            probe(
                "Binding, Body, Component, Element, Page, Run, TextRuns",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    text = probe_runs\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Binding\n    binding = probe_v\n}}\n\nprobe_v : Binding {{\n    expression = \"nothing.here\"\n    dependencies = [\"nothing.here\"]\n}}\n"
                ),
            ),
            "ui-web-invalid",
            "`nothing` names nothing in scope",
        ),
        (
            "a query use without a route",
            probe(
                "Body, Component, Element, HttpUse, Page, Query",
                "probe_n0 : Body {\n    form = Query\n    query = probe_q\n}\n\nprobe_q : Query {\n    source = probe_use\n    as = \"list\"\n    body = probe_n1\n}\n\nprobe_use : HttpUse {\n    name = \"list\"\n    query = true\n    fields = []\n    opening = false\n    answer = \"List<ui::ServiceInstance>\"\n}\n\nprobe_n1 : Body {\n    form = Element\n    element = probe_el\n}\n\nprobe_el : Element {\n    id = \"root\"\n    kind = Column\n}\n",
            ),
            "ui-web-unsupported",
            "without a route of its own",
        ),
    ];
    for (what, unit, code, part) in cases {
        let m = model(&[], &[("probe.spec", &unit)]);
        let r = match render(&m) {
            Ok(_) => panic!("{what}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
        assert!(r.span.is_some(), "{what}: no span");
    }
}

/// `ui::Element.rows` (`.model/ir.spec`), which writers/fixtures/model-01
/// does not have: the first text of a field takes its name in the checked
/// model.
#[test]
fn a_field_with_several_lines_is_refused_by_name() {
    let mut m = model(
        &[],
        &[(
            "probe.spec",
            &probe(
                "Binding, Body, Component, Element, Page, Semantics",
                &format!(
                    "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    initial = probe_b\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = Field\n    control = TextField\n}}\n\nprobe_b : Binding {{\n    expression = \"7\"\n    resultType = \"Natural\"\n}}\n"
                ),
            ),
        )],
    );
    let field = m
        .instances
        .iter_mut()
        .flat_map(|i| i.values.iter_mut())
        .find(|a| a.field == "initial")
        .expect("the first text of the field");
    field.field = "rows".into();
    let r = refusal(&m);
    assert_eq!(r.code, "ui-web-unsupported", "{}", r.message);
    assert!(r.message.contains("`rows`"), "{}", r.message);
}

/// A page whose one element is a Link to `href`, a literal.
fn link(href: &str) -> String {
    probe(
        "Body, Component, Destination, Element, Page, Run, Semantics, TextRuns",
        &format!(
            "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Link\n    text = probe_runs\n    destination = probe_d\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = Link\n}}\n\nprobe_d : Destination {{\n    href = probe_href\n}}\n\nprobe_href : TextRuns {{\n    runs = [probe_h0]\n}}\n\nprobe_h0 : Run {{\n    form = Literal\n    literal = \"{href}\"\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Literal\n    literal = \"Guide\"\n}}\n"
        ),
    )
}

#[test]
fn a_link_to_a_document_of_the_site_or_an_anchor_is_written_with_its_href() {
    for href in ["guide.html", "guide.html#start", "#top"] {
        let m = model(&[], &[("probe.spec", &link(href))]);
        let files = render(&m).unwrap_or_else(|r| panic!("{href}: {}: {}", r.code, r.message));
        assert_eq!(
            body(file(&files, "index.html")),
            format!("<a id=\"root\" href=\"{href}\">Guide</a>")
        );
    }
}

/// An href is a document of the site or an anchor of the page (the
/// Destination rule `localPageLink`): one outside the site is refused by name,
/// never left out of the page; an address outside the site is an external
/// destination (tests/document.rs).
#[test]
fn a_link_outside_the_site_is_refused_by_name() {
    for href in [
        "https://example.org/guide.html",
        "//example.org",
        "/index.html",
        "../guide.html",
        "mailto:someone@example.org",
    ] {
        let m = model(&[], &[("probe.spec", &link(href))]);
        let r = match render(&m) {
            Ok(_) => panic!("{href}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, "ui-web-invalid", "{href}: {}", r.message);
        for part in [
            "ui::Destination `probe_d`",
            &format!("`{href}`"),
            "localPageLink",
        ] {
            assert!(r.message.contains(part), "{href}: {part}: {}", r.message);
        }
        assert!(r.span.is_some(), "{href}: no span");
    }
}

#[test]
fn a_page_without_a_service_argument_needs_no_collection() {
    let unit = probe(
        "Body, Component, Element, Page, Run, Semantics, TextRuns",
        &format!(
            "{ELEMENT}\nprobe_el : Element {{\n    id = \"root\"\n    kind = Text\n    text = probe_runs\n    semantics = probe_sem\n}}\n\nprobe_sem : Semantics {{\n    role = Heading\n}}\n\nprobe_runs : TextRuns {{\n    runs = [probe_r0]\n}}\n\nprobe_r0 : Run {{\n    form = Literal\n    literal = \"Hello\"\n}}\n"
        ),
    );
    let m = model(&[KINDS], &[("probe.spec", &unit)]);
    let answer = ui_web::write(&request(m));
    assert_eq!(answer.diagnostics, vec![]);
    let index = file(&answer.files, "index.html");
    assert_eq!(body(index), "<h1 id=\"root\">Hello</h1>");
    assert_eq!(live(index)["bindings"], serde_json::json!([]));
}

/// How a probe's Repeat keys its items: `keyBy`, when given, and the path of
/// its `key`, when given.
struct Key<'k> {
    by: Option<&'k str>,
    path: Option<&'k str>,
}

const BY_INDEX: Key = Key {
    by: Some("Index"),
    path: None,
};

const fn by_path(path: &str) -> Key<'_> {
    Key {
        by: None,
        path: Some(path),
    }
}

/// A page whose Query lists the instances of `api/items` under `list`, each
/// `instance` repeated by `key` as the element `probe_el`, whose fields and
/// further instances are `item` (the text after `probe_el : Element {`).
fn keyed_list(key: &Key, item: &str) -> String {
    let mut fields = String::new();
    let mut binding = String::new();
    if let Some(by) = key.by {
        fields.push_str(&format!("    keyBy = {by}\n"));
    }
    if let Some(path) = key.path {
        fields.push_str("    key = probe_key\n");
        binding = format!(
            "\nprobe_key : Binding {{\n    expression = \"{path}\"\n    dependencies = [\"{path}\"]\n}}\n"
        );
    }
    probe(
        "Binding, Body, Component, Element, HttpRoutePlan, HttpUse, Page, Query, Repeat, Run, Semantics, TextRuns",
        &format!(
            "probe_n0 : Body {{\n    form = Query\n    query = probe_q\n}}\n\nprobe_q : Query {{\n    source = probe_use\n    as = \"list\"\n    body = probe_n1\n}}\n\nprobe_route : HttpRoutePlan {{\n    name = \"items\"\n    method = \"GET\"\n    path = \"api/items\"\n}}\n\nprobe_use : HttpUse {{\n    name = \"items\"\n    query = true\n    fields = []\n    opening = false\n    route = probe_route\n    answer = \"List<ui::ServiceInstance>\"\n}}\n\nprobe_n1 : Body {{\n    form = Repeat\n    repeat = probe_repeat\n}}\n\nprobe_repeat : Repeat {{\n    collection = probe_of\n    item = \"instance\"\n{fields}    body = probe_n2\n}}\n{binding}\nprobe_of : Binding {{\n    expression = \"list.data\"\n    dependencies = [\"list.data\"]\n}}\n\nprobe_n2 : Body {{\n    form = Element\n    element = probe_el\n}}\n\nprobe_el : Element {{\n{item}"
        ),
    )
}

const COLUMN: &str = "    id = \"item\"\n    kind = Column\n}\n";

/// A key is a declared identity of the item or its position; a key that
/// may repeat is refused by name (`writers/fixtures/model-01/ir.spec`, RepeatKey).
#[test]
fn a_key_that_is_no_declared_identity_is_refused_by_name() {
    let cases: [(&str, Key, &str); 6] = [
        (
            "a field the item's type does not declare its identity",
            by_path("instance.state"),
            "ui::ServiceInstance declares no `check identity(state)`",
        ),
        (
            "the item in a list no type declares distinct",
            by_path("instance"),
            "ui::Loaded declares no `check unique(data)`",
        ),
        (
            "a path of another name",
            by_path("list.error"),
            "it is neither the item `instance` nor a field of it",
        ),
        (
            "a path below a field",
            by_path("instance.name.more"),
            "it is neither the item `instance` nor a field of it",
        ),
        (
            "a key by position with a key path",
            Key {
                by: Some("Index"),
                path: Some("instance.name"),
            },
            "a key by position (keyBy = Index) names no key path",
        ),
        (
            "a key by identity without a key path",
            Key {
                by: None,
                path: None,
            },
            "a key by identity (keyBy = Identity) names its path in `key`",
        ),
    ];
    for (what, key, part) in cases {
        let m = model(&[], &[("probe.spec", &keyed_list(&key, COLUMN))]);
        let r = match render(&m) {
            Ok(_) => panic!("{what}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, "ui-web-invalid", "{what}: {}", r.message);
        assert!(
            r.message.contains("ui::Repeat `probe_repeat`"),
            "{what}: {}",
            r.message
        );
        assert!(r.message.contains(part), "{what}: {}", r.message);
        assert!(r.span.is_some(), "{what}: no span");
    }
}

/// A declared identity is a key, and a live list keyed by position binds
/// each item's index as its key.
#[test]
fn a_declared_identity_and_a_position_are_keys() {
    let by_name = model(
        &[],
        &[("probe.spec", &keyed_list(&by_path("instance.name"), COLUMN))],
    );
    let files = render(&by_name).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let each = &live(file(&files, "index.html"))["bindings"][1];
    assert_eq!(each["key"], serde_json::json!({ "p": ["v2", "name"] }));
    assert!(each.get("pos").is_none());

    let by_position = model(&[], &[("probe.spec", &keyed_list(&BY_INDEX, COLUMN))]);
    let files = render(&by_position).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let each = &live(file(&files, "index.html"))["bindings"][1];
    assert_eq!(each["pos"], "v3");
    assert_eq!(each["key"], serde_json::json!({ "p": ["v3"] }));
}

/// A production list keyed by position takes each item's index as the
/// segment of its instance path.
#[test]
fn a_production_list_keyed_by_position_is_expanded_by_index() {
    let unit = "spec 0.1

use ui::{Binding, Body, Component, Element, Page, Parameter, Repeat, Run, TextRuns}

probePage : Page {
    file = \"index.html\"
    title = \"Probe\"
    entry = probe
}

probe : Component {
    symbol = \"Probe\"
    parameters = [probe_p_service]
    body = probe_n0
}

probe_p_service : Parameter {
    name = \"service\"
    valueType = \"ui::Service\"
}

probe_n0 : Body {
    form = Element
    element = probe_el
}

probe_el : Element {
    id = \"types\"
    kind = Column
    children = [probe_n1]
}

probe_n1 : Body {
    form = Repeat
    repeat = probe_repeat
}

probe_repeat : Repeat {
    collection = probe_of
    item = \"type\"
    keyBy = Index
    body = probe_n2
}

probe_of : Binding {
    expression = \"service.types\"
    dependencies = [\"service.types\"]
}

probe_n2 : Body {
    form = Element
    element = probe_name
}

probe_name : Element {
    id = \"name\"
    kind = Text
    text = probe_runs
}

probe_runs : TextRuns {
    runs = [probe_r0]
}

probe_r0 : Run {
    form = Binding
    binding = probe_v
}

probe_v : Binding {
    expression = \"type.name\"
    dependencies = [\"type.name\"]
}
";
    let m = model(&[KINDS], &[("probe.spec", unit)]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert_eq!(
        body(file(&files, "index.html")),
        "<div id=\"types\" class=\"Column\"><p id=\"types.0.name\">Ticket</p>\
         <p id=\"types.1.name\">Note</p></div>"
    );
}

/// A position is no stable key: a stateful or actionable node in a live
/// list keyed by position is refused by name, and kept by an identity.
#[test]
fn a_stateful_node_in_a_live_list_keyed_by_position_is_refused() {
    let checkbox = "    id = \"done\"\n    kind = Text\n    semantics = probe_sem\n    field = probe_field\n    text = probe_field\n}\n\nprobe_sem : Semantics {\n    role = Checkbox\n    control = Checkbox\n}\n\nprobe_field : TextRuns {\n    runs = [probe_f0]\n}\n\nprobe_f0 : Run {\n    form = Literal\n    literal = \"done\"\n}\n";
    let m = model(&[], &[("probe.spec", &keyed_list(&BY_INDEX, checkbox))]);
    let r = match render(&m) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    for part in [
        "ui::Element `probe_el`",
        "the control Checkbox",
        "`probe_repeat`, which is keyed by position",
    ] {
        assert!(r.message.contains(part), "{part}: {}", r.message);
    }
    assert!(r.span.is_some());
    let m = model(
        &[],
        &[(
            "probe.spec",
            &keyed_list(&by_path("instance.name"), checkbox),
        )],
    );
    render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
}

/// A page whose entry declares the parameters `params` (name, type) and
/// shows the bindings `shown`, and whose page gives the arguments `args`
/// (parameter, form `Literal` or `Binding`, the literal text or the
/// binding's expression).
fn entry_page(params: &[(&str, &str)], args: &[(&str, &str, &str)], shown: &[&str]) -> String {
    let mut units = String::new();
    let list = |names: Vec<String>| {
        if names.is_empty() {
            String::new()
        } else {
            format!("[{}]", names.join(", "))
        }
    };
    let param_names: Vec<String> = params
        .iter()
        .map(|(name, _)| format!("probe_p_{name}"))
        .collect();
    let arg_names: Vec<String> = (0..args.len()).map(|i| format!("probe_x{i}")).collect();
    for (name, ty) in params {
        units.push_str(&format!(
            "probe_p_{name} : Parameter {{\n    name = \"{name}\"\n    valueType = \"{ty}\"\n}}\n\n"
        ));
    }
    for (i, (parameter, form, value)) in args.iter().enumerate() {
        if *form == "Literal" {
            units.push_str(&format!(
                "probe_x{i} : Argument {{\n    parameter = \"{parameter}\"\n    form = Literal\n    literal = \"{value}\"\n}}\n\n"
            ));
        } else {
            let escaped = value.replace('"', "\\\"");
            units.push_str(&format!(
                "probe_x{i} : Argument {{\n    parameter = \"{parameter}\"\n    form = Binding\n    value = probe_x{i}_v\n}}\n\nprobe_x{i}_v : Binding {{\n    expression = \"{escaped}\"\n}}\n\n"
            ));
        }
    }
    let mut runs = Vec::new();
    for (i, path) in shown.iter().enumerate() {
        if i > 0 {
            runs.push(format!("probe_s{i}"));
            units.push_str(&format!(
                "probe_s{i} : Run {{\n    form = Literal\n    literal = \" | \"\n}}\n\n"
            ));
        }
        runs.push(format!("probe_r{i}"));
        units.push_str(&format!(
            "probe_r{i} : Run {{\n    form = Binding\n    binding = probe_r{i}_v\n}}\n\nprobe_r{i}_v : Binding {{\n    expression = \"{path}\"\n    dependencies = [\"{path}\"]\n}}\n\n"
        ));
    }
    if runs.is_empty() {
        runs.push("probe_r".into());
        units.push_str("probe_r : Run {\n    form = Literal\n    literal = \"Probe\"\n}\n\n");
    }
    let field = |name: &str, value: String| {
        if value.is_empty() {
            String::new()
        } else {
            format!("    {name} = {value}\n")
        }
    };
    format!(
        "spec 0.1

use ui::{{Argument, Binding, Body, Component, Element, Page, Parameter, Run, TextRuns}}

probePage : Page {{
    file = \"index.html\"
    title = \"Probe\"
    entry = probe
{}}}

probe : Component {{
    symbol = \"Probe\"
{}    body = probe_n0
}}

{units}probe_n0 : Body {{
    form = Element
    element = probe_el
}}

probe_el : Element {{
    id = \"root\"
    kind = Text
    text = probe_runs
}}

probe_runs : TextRuns {{
    runs = [{}]
}}
",
        field("arguments", list(arg_names)),
        field("parameters", list(param_names)),
        runs.join(", ")
    )
}

/// The page's arguments bind its entry's parameters of plain values, which
/// the page shows as they are, without script (records/console-design.md
/// D47).
#[test]
fn plain_entry_arguments_are_bound_and_shown_as_they_are() {
    let unit = entry_page(
        &[("title", "Text"), ("limit", "Natural"), ("verbose", "Bool")],
        &[
            ("title", "Literal", "Session trace"),
            ("limit", "Binding", "50"),
            ("verbose", "Binding", "true"),
        ],
        &["title", "limit", "verbose"],
    );
    let m = model(&[], &[("probe.spec", &unit)]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let index = file(&files, "index.html");
    assert_eq!(body(index), "<p id=\"root\">Session trace | 50 | true</p>");
    assert_eq!(live(index)["bindings"], serde_json::json!([]));
}

#[test]
fn an_entry_without_parameters_takes_no_arguments() {
    let m = model(&[], &[("probe.spec", &entry_page(&[], &[], &[]))]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert_eq!(body(file(&files, "index.html")), "<p id=\"root\">Probe</p>");
}

/// An argument that names no parameter, or whose value is not of the
/// parameter's type, is refused by name; so are a missing argument, one
/// given twice, one for the service view, one for the model the page is
/// built from and a parameter of another type.
#[test]
fn unknown_mistyped_and_missing_entry_arguments_are_refused_by_name() {
    type Case<'c> = (
        &'c str,
        &'c [(&'c str, &'c str)],
        &'c [(&'c str, &'c str, &'c str)],
        &'c str,
        &'c str,
    );
    let cases: [Case; 10] = [
        (
            "an argument that names no parameter",
            &[("title", "Text")],
            &[("title", "Literal", "T"), ("colour", "Literal", "red")],
            "check-failed",
            "`all a in arguments : contains(entry.parameters.name, a.parameter)` of `ui::Page`",
        ),
        (
            "a text for a Natural",
            &[("limit", "Natural")],
            &[("limit", "Literal", "50")],
            "ui-web-invalid",
            "ui::Argument `probe_x0`: argument `limit` of the page `probePage`: the text \"50\" is \
             no Natural, the type of the parameter `limit`",
        ),
        (
            "a Boolean for a Text",
            &[("title", "Text")],
            &[("title", "Binding", "true")],
            "ui-web-invalid",
            "the Boolean true is no Text, the type of the parameter `title`",
        ),
        (
            "a natural for a Bool",
            &[("verbose", "Bool")],
            &[("verbose", "Binding", "1")],
            "ui-web-invalid",
            "the natural 1 is no Bool, the type of the parameter `verbose`",
        ),
        (
            "a binding of a name",
            &[("title", "Text")],
            &[("title", "Binding", "other")],
            "ui-web-invalid",
            "`other` names nothing in scope in the arguments of the page `probePage`",
        ),
        (
            "a missing argument",
            &[("title", "Text")],
            &[],
            "check-failed",
            "`all p in entry.parameters : p.valueType != \"ui::Service\" and p.valueType != \
             \"ui::Model\" implies count(arguments.parameter, p.name) == 1 or p.default != \"\" \
             and count(arguments.parameter, p.name) == 0` of `ui::Page`",
        ),
        (
            "an argument given twice",
            &[("title", "Text")],
            &[("title", "Literal", "A"), ("title", "Literal", "B")],
            "check-failed",
            "`all p in entry.parameters : p.valueType != \"ui::Service\" and p.valueType != \
             \"ui::Model\" implies count(arguments.parameter, p.name) == 1 or p.default != \"\" \
             and count(arguments.parameter, p.name) == 0` of `ui::Page`",
        ),
        (
            "an argument for the service view",
            &[("service", "ui::Service")],
            &[("service", "Literal", "x")],
            "check-failed",
            "`all p in entry.parameters : p.valueType == \"ui::Service\" or p.valueType == \
             \"ui::Model\" implies not contains(arguments.parameter, p.name)` of `ui::Page`",
        ),
        (
            "an argument for the model the page is built from",
            &[("model", "ui::Model")],
            &[("model", "Literal", "x")],
            "check-failed",
            "`all p in entry.parameters : p.valueType == \"ui::Service\" or p.valueType == \
             \"ui::Model\" implies not contains(arguments.parameter, p.name)` of `ui::Page`",
        ),
        (
            "a parameter of another type",
            &[("type", "ui::ServiceType")],
            &[("type", "Literal", "Ticket")],
            "ui-web-unsupported",
            "the parameter `type` of type ui::ServiceType: an entry's parameter takes a plain \
             value (Text, Natural, Bool)",
        ),
    ];
    for (what, params, args, code, part) in cases {
        // A rule the checker decides since spec batch 2b refuses the IR
        // before the writer reads it.
        let m = match model_or_errors(&[], &[("probe.spec", &entry_page(params, args, &[]))]) {
            Ok(m) => m,
            Err(errors) => {
                assert_eq!(code, "check-failed", "{what}: {errors:#?}");
                assert_check_failed(&errors, part, what);
                continue;
            }
        };
        let r = match render(&m) {
            Ok(_) => panic!("{what}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
        assert!(r.span.is_some(), "{what}: no span");
    }
}

/// A page whose Query reads `GET api/trace` with the query parameters
/// `params` (name, type) of the route, bound by the use's arguments `args`
/// (parameter, form `Literal` or `Binding`, text or expression), the use's
/// fields `fields` given by the Query's arguments `given` (field, constant
/// expression).
fn trace_query_page(
    params: &[(&str, &str)],
    args: &[(&str, &str, &str)],
    fields: &[&str],
    given: &[(&str, &str)],
) -> String {
    let mut units = String::new();
    let names = |prefix: &str, n: usize| {
        (0..n)
            .map(|i| format!("{prefix}{i}"))
            .collect::<Vec<_>>()
            .join(", ")
    };
    for (i, (name, ty)) in params.iter().enumerate() {
        units.push_str(&format!(
            "probe_qp{i} : Parameter {{\n    name = \"{name}\"\n    valueType = \"{ty}\"\n}}\n\n"
        ));
    }
    for (i, (parameter, form, value)) in args.iter().enumerate() {
        if *form == "Literal" {
            units.push_str(&format!(
                "probe_qa{i} : Argument {{\n    parameter = \"{parameter}\"\n    form = Literal\n    literal = \"{value}\"\n}}\n\n"
            ));
        } else {
            units.push_str(&format!(
                "probe_qa{i} : Argument {{\n    parameter = \"{parameter}\"\n    form = Binding\n    value = probe_qa{i}_v\n}}\n\nprobe_qa{i}_v : Binding {{\n    expression = \"{value}\"\n    dependencies = [\"{value}\"]\n}}\n\n"
            ));
        }
    }
    for (i, (field, value)) in given.iter().enumerate() {
        units.push_str(&format!(
            "probe_g{i} : Argument {{\n    parameter = \"{field}\"\n    form = Binding\n    value = probe_g{i}_v\n}}\n\nprobe_g{i}_v : Binding {{\n    expression = \"{value}\"\n}}\n\n"
        ));
    }
    let fields = fields
        .iter()
        .map(|f| format!("\"{f}\""))
        .collect::<Vec<_>>()
        .join(", ");
    probe(
        "Argument, Binding, Body, Component, Element, HttpRoutePlan, HttpUse, Page, Parameter, Query",
        &format!(
            "probe_n0 : Body {{\n    form = Query\n    query = probe_q\n}}\n\nprobe_q : Query {{\n    source = probe_use\n    arguments = [{}]\n    as = \"list\"\n    body = probe_n1\n}}\n\nprobe_route : HttpRoutePlan {{\n    name = \"trace\"\n    method = \"GET\"\n    path = \"api/trace\"\n    queryParameters = [{}]\n}}\n\nprobe_use : HttpUse {{\n    name = \"trace\"\n    query = true\n    fields = [{fields}]\n    opening = false\n    route = probe_route\n    answer = \"List<ui::TraceLine>\"\n    queryArguments = [{}]\n}}\n\n{units}probe_n1 : Body {{\n    form = Element\n    element = probe_el\n}}\n\nprobe_el : Element {{\n    id = \"root\"\n    kind = Column\n}}\n",
            names("probe_g", given.len()),
            names("probe_qp", params.len()),
            names("probe_qa", args.len()),
        ),
    )
}

/// A GET's query parameters, in the route's order, each bound to a
/// constant or to a field of the use, which the Query gives
/// (records/console-design.md D48).
#[test]
fn a_query_parameter_is_bound_to_a_constant_or_a_field_of_its_use() {
    let unit = trace_query_page(
        &[
            ("limit", "Natural"),
            ("initial", "Bool"),
            ("instance", "Text"),
        ],
        &[
            ("instance", "Literal", "alice"),
            ("initial", "Binding", "true"),
            ("limit", "Binding", "limit"),
        ],
        &["limit"],
        &[("limit", "50")],
    );
    let m = model(&[], &[("probe.spec", &unit)]);
    let files = render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let p = live(file(&files, "index.html"));
    assert_eq!(
        p["uses"]["trace"]["query"],
        serde_json::json!([
            ["limit", "nat", { "f": "limit" }],
            ["initial", "bool", { "v": true }],
            ["instance", "text", { "v": "alice" }],
        ])
    );
    assert_eq!(
        p["bindings"][0]["args"],
        serde_json::json!({ "limit": { "n": "50" } })
    );
}

/// A use names the model of its tagged values (`ui::HttpUse.values`,
/// records/console-design.md D144): a use on spec-model/2 says so in the
/// live program, which then holds the page's text for an unknown value; a
/// use on spec-model/1 leaves both out.
#[test]
fn a_use_on_spec_model_2_names_its_model_and_the_page_its_unknown_text() {
    let unit = trace_query_page(
        &[("limit", "Natural")],
        &[("limit", "Binding", "limit")],
        &["limit"],
        &[("limit", "50")],
    );
    let m = model(&[], &[("probe.spec", &unit)]);
    let files = ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let p = live(file(&files, "index.html"));
    assert!(p["uses"]["trace"].get("values").is_none());
    assert!(p.get("unknown").is_none());

    let v2 = unit.replacen(
        "    queryArguments = [",
        "    values = SpecModel2\n    queryArguments = [",
        1,
    );
    assert_ne!(v2, unit);
    let m = model(&[], &[("probe.spec", &v2)]);
    let files = ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let p = live(file(&files, "index.html"));
    assert_eq!(p["uses"]["trace"]["values"], "spec-model/2");
    assert_eq!(p["unknown"], "unknown");
}

/// A query parameter of another type, an argument that names no
/// parameter, is given twice, is missing or is not of the parameter's
/// type, and a field the Query does not give, are refused by name.
#[test]
fn a_query_parameter_that_is_not_bound_once_by_its_type_is_refused_by_name() {
    type Case<'c> = (
        &'c str,
        &'c [(&'c str, &'c str)],
        &'c [(&'c str, &'c str, &'c str)],
        &'c [(&'c str, &'c str)],
        &'c str,
        &'c str,
    );
    let limit: &[(&str, &str)] = &[("limit", "Natural")];
    let cases: [Case; 9] = [
        (
            "a name the service reads as a fact",
            &[("fact.done", "Bool")],
            &[("fact.done", "Binding", "true")],
            &[("limit", "1")],
            "ui-web-invalid",
            "ui::HttpRoutePlan `probe_route`: the query parameter `fact.done` is no parameter \
             name ^[A-Za-z_][A-Za-z0-9_]*$",
        ),
        (
            "a parameter of another type",
            &[("since", "Duration")],
            &[("since", "Binding", "limit")],
            &[("limit", "1")],
            "ui-web-unsupported",
            "ui::HttpRoutePlan `probe_route`: the query parameter `since` of type Duration: a \
             query parameter is a Text, a Natural or a Bool",
        ),
        (
            "an argument that names no parameter",
            limit,
            &[
                ("limit", "Binding", "limit"),
                ("offset", "Binding", "limit"),
            ],
            &[("limit", "1")],
            "ui-web-invalid",
            "ui::Argument `probe_qa1`: query argument `offset` of the use `trace`: its route \
             `probe_route` declares no query parameter `offset`",
        ),
        (
            "an argument given twice",
            limit,
            &[("limit", "Binding", "limit"), ("limit", "Binding", "limit")],
            &[("limit", "1")],
            "ui-web-invalid",
            "ui::HttpUse `probe_use`: query argument `limit` is given twice; a parameter given \
             twice is bad-input",
        ),
        (
            "a missing argument",
            &[("limit", "Natural"), ("initial", "Bool")],
            &[("limit", "Binding", "limit")],
            &[("limit", "1")],
            "ui-web-invalid",
            "no argument for the query parameter `initial` of type Bool of its route \
             `probe_route`",
        ),
        (
            "a text for a Natural",
            limit,
            &[("limit", "Literal", "50")],
            &[("limit", "1")],
            "ui-web-invalid",
            "query argument `limit` of the use `trace`: the text \"50\" is no Natural",
        ),
        (
            "a Boolean for a Natural",
            limit,
            &[("limit", "Binding", "true")],
            &[("limit", "1")],
            "ui-web-invalid",
            "query argument `limit` of the use `trace`: `true` is no Natural",
        ),
        (
            "a name that is no field of the use",
            limit,
            &[("limit", "Binding", "count")],
            &[("limit", "1")],
            "ui-web-invalid",
            "query argument `limit` of the use `trace`: `count` is no field of the use and no \
             constant",
        ),
        (
            "a field the Query does not give",
            limit,
            &[("limit", "Binding", "limit")],
            &[],
            "check-failed",
            "`all f in source.fields : count(arguments.parameter, f) == 1` of `ui::Query`",
        ),
    ];
    for (what, params, args, given, code, part) in cases {
        let unit = trace_query_page(params, args, &["limit"], given);
        // A rule the checker decides since spec batch 2b refuses the IR
        // before the writer reads it.
        let m = match model_or_errors(&[], &[("probe.spec", &unit)]) {
            Ok(m) => m,
            Err(errors) => {
                assert_eq!(code, "check-failed", "{what}: {errors:#?}");
                assert_check_failed(&errors, part, what);
                continue;
            }
        };
        let r = match render(&m) {
            Ok(_) => panic!("{what}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{what}: {}", r.message);
        assert!(r.message.contains(part), "{what}: {}", r.message);
        assert!(r.span.is_some(), "{what}: no span");
    }
}

/// Each event's disclosure in an instance card is named by its event and
/// its instance (D152): EventForm gives the kit's Disclosure the message
/// `disclosureName`, `{event} {instance}`, whose event is known when the
/// page is built and whose instance is the row's. The `details` and its
/// `summary` take the live `aria-label` `["<event> ", <the instance's
/// name>]`, and the summary still shows the event alone; the Transitions
/// disclosure, which gives none, has none.
#[test]
fn each_event_disclosure_is_named_by_its_event_and_its_instance() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let html = body(index);
    assert!(
        html.contains("<summary>Transitions</summary>"),
        "the Transitions disclosure has no name of its own"
    );
    let program = live(index);
    let bindings = program["bindings"].as_array().expect("bindings");
    let mut named = Vec::new();
    for (i, b) in bindings.iter().enumerate() {
        let Some(id) = b["a"]["id"].as_array() else {
            continue;
        };
        let Some(path) = id.last().and_then(|p| p.as_str()) else {
            continue;
        };
        let Some(event) = path
            .strip_prefix(".instance.events.")
            .and_then(|p| p.strip_suffix(".event"))
        else {
            continue;
        };
        let name = &b["a"]["aria-label"];
        let parts = name.as_array().unwrap_or_else(|| panic!("{event}: {b}"));
        assert_eq!(parts[0], format!("{event} "), "{b}");
        assert_eq!(parts.len(), 2, "{b}");
        assert_eq!(parts[1]["x"]["p"][1], "name", "{b}");
        // The summary's binding follows its details': the same name.
        assert_eq!(
            bindings[i + 1],
            serde_json::json!({ "a": { "aria-label": name } }),
            "{event}"
        );
        named.push(event.to_string());
    }
    assert_eq!(
        named,
        [
            "open",
            "estimate",
            "quote",
            "comment",
            "plan",
            "stock",
            "prioritize",
            "close",
            "write"
        ]
    );
    assert_eq!(html.matches("<summary data-ui=").count(), named.len());
}

/// A name apart from the label belongs to a Disclosure (D152): the rule is
/// open in the IR (`present` is not evaluated at check time), so the
/// checker takes a Form that gives one, and the writer refuses it by name.
#[test]
fn an_accessible_name_on_another_control_is_refused() {
    let mut rel: Vec<String> = spec_files("writers/fixtures/console");
    rel.push("writers/fixtures/console-01/page.spec".into());
    rel.push("writers/fixtures/console-01/console.spec".into());
    rel.push(KINDS.into());
    let kit: Vec<(String, String)> = spec_files("writers/fixtures/kit")
        .into_iter()
        .map(|name| {
            let t = text(&name);
            let t = if name.ends_with("kit/Form.spec") {
                t.replace(
                    "    label = kitForm_n0_label\n    messages",
                    "    label = kitForm_n0_label\n    accessibleName = kitForm_n0_label\n    messages",
                )
            } else {
                t
            };
            (name, t)
        })
        .collect();
    assert!(
        kit.iter()
            .any(|(_, t)| t.contains("accessibleName = kitForm_n0_label"))
    );
    let inline: Vec<(&str, &str)> = kit.iter().map(|(n, t)| (n.as_str(), t.as_str())).collect();
    let rel: Vec<&str> = rel.iter().map(String::as_str).collect();
    let r = refusal(&model(&rel, &inline));
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("an accessible name apart from the label belongs to a Disclosure"),
        "{}",
        r.message
    );
}

/// An event of a type without a machine is available without a note
/// (records/console-design.md D173): EventForm gives the kit's Disclosure
/// `available={count(type.states) == 0}`, known when the page is built, so
/// the Note's `write` disclosure carries the state `data-available` in the
/// page and holds no Available note, where it said `Available in every
/// state` until D173; the eight events of the Ticket, whose type has a
/// machine, carry none and say it by their notes (D116). The live program
/// binds no availability.
#[test]
fn an_event_of_a_type_without_a_machine_is_available_without_a_note() {
    let files = render_kinds();
    let index = file(&files, "index.html");
    let html = body(index);
    let available =
        "<details class=\"Column ui-disclosure kit-disclosure\" data-available data-ui=";
    assert_eq!(html.matches(available).count(), 1, "{html}");
    let at = html.find(available).expect("the available disclosure");
    let write = &html[at..at + html[at..].find("</details>").expect("its end")];
    assert!(write.contains(">write</summary>"), "{write}");
    assert!(!write.contains("kit-available"), "{write}");
    assert!(!write.contains("kit-unavailable"), "{write}");
    assert!(!html.contains("Available in every state"), "{html}");
    assert_eq!(
        html.matches("<details class=\"Column ui-disclosure kit-disclosure\" data-ui=")
            .count(),
        8,
        "{html}"
    );
    assert!(!index.contains("\"data-available\""), "{index}");
}

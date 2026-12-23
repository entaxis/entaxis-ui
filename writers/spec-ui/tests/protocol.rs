//! The program `spec-ui` over `spec-plugin/3`, the version it pins
//! (`spec_ui::PROTOCOL`): a writer request built from a fixture's checked
//! model, or a reader request of the console screens or the kit, goes to its
//! stdin, and its stdout is held to the JSON Schema of the answer
//! (`spec_protocol::schemas`, which spec keeps equal to
//! `crates/protocol/schemas/3/`) and to the protocol's rules
//! (`WriterAnswer::from_json_as`, `ReaderAnswer::from_json`). A request of
//! `spec-plugin/1` or `spec-plugin/2` is refused. A writer request of the
//! draft `spec-plugin/4` is answered in `/4`, held to its schemas.

#[path = "../../ui-web/tests/common/mod.rs"]
mod common;

use std::io::Write;
use std::process::{Command, Output, Stdio};

use serde_json::Value;
use spec_check::{SourceFile, check_sources};
use spec_protocol::{
    File, Model, ReaderAnswer, ReaderRequest, Severity, Version, WriterAnswer, WriterRequest,
    schemas, to_json,
};
use spec_ui::PROTOCOL;

/// A writer request of the version the program reads.
fn writer_request(plugin: &str, model: Model) -> WriterRequest {
    WriterRequest::of_version(PROTOCOL, plugin, model)
}

/// A reader request of the version the program reads, without a model, with
/// the option `package` of the units (records/console-design.md D73).
fn reader_request(plugin: &str, inputs: Vec<File>, package: &str) -> ReaderRequest {
    let mut request = ReaderRequest::of_version(PROTOCOL, plugin, inputs);
    request.options.insert("package".into(), package.into());
    request
}

/// The model `spec read` sends with a reader's request for the `--with`
/// sources `with` (files, and directories as their `.spec` files): those
/// sources checked by themselves (docs/plugins.md §6.5).
fn with_model(with: &[&str]) -> Model {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut names: Vec<String> = Vec::new();
    for w in with {
        if w.ends_with(".spec") {
            names.push(w.to_string());
            continue;
        }
        let mut files: Vec<String> = std::fs::read_dir(root.join(w))
            .unwrap_or_else(|e| panic!("{w}: {e}"))
            .map(|e| {
                e.expect("an entry")
                    .file_name()
                    .into_string()
                    .expect("UTF-8")
            })
            .filter(|n| n.ends_with(".spec") && n != ".spec")
            .map(|n| format!("{w}/{n}"))
            .collect();
        files.sort();
        names.extend(files);
    }
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: std::fs::read_to_string(root.join(&name))
                .unwrap_or_else(|e| panic!("{name}: {e}")),
            name,
        })
        .collect();
    let checked = check_sources(&sources);
    checked
        .model
        .unwrap_or_else(|| panic!("the --with sources check: {:#?}", checked.diagnostics))
}

const FIXTURES: [(&str, &str, &str); 2] = [
    (
        "todo-docker",
        include_str!("../../fixtures/todo-docker/todo.spec"),
        "TodoTask",
    ),
    (
        "todo-demo",
        include_str!("../../fixtures/todo-demo/todo.spec"),
        "Todo",
    ),
];

fn model(text: &str) -> Model {
    let checked = check_sources(&[SourceFile {
        name: "todo.spec".into(),
        text: text.into(),
    }]);
    checked
        .model
        .unwrap_or_else(|| panic!("the fixture checks: {:#?}", checked.diagnostics))
}

fn schema(stem: &str) -> Value {
    schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem}"))
        .1
}

fn assert_valid(stem: &str, text: &str, what: &str) {
    let value: Value = serde_json::from_str(text).unwrap_or_else(|e| panic!("{what}: {e}"));
    let s = schema(stem);
    let validator = jsonschema::draft202012::new(&s).expect("a valid JSON Schema");
    let errors: Vec<String> = validator
        .iter_errors(&value)
        .map(|e| format!("{} at {}", e, e.instance_path()))
        .collect();
    assert!(errors.is_empty(), "{what} against {stem}: {errors:#?}");
}

fn run(input: &str) -> Output {
    let mut child = Command::new(env!("CARGO_BIN_EXE_spec-ui"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .expect("spec-ui starts");
    child
        .stdin
        .take()
        .expect("a stdin")
        .write_all(input.as_bytes())
        .expect("the request is written");
    child.wait_with_output().expect("spec-ui exits")
}

/// The answer of `spec-ui` to `request`: exit 0, valid against the schema
/// and the protocol's rules.
fn answer_of(request: &WriterRequest, what: &str) -> WriterAnswer {
    let input = to_json(request);
    assert_valid("writer-request", &input, what);
    let out = run(&input);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(out.status.success(), "{what}: {:?}: {stderr}", out.status);
    let stdout = String::from_utf8(out.stdout).expect("UTF-8");
    assert_valid("writer-answer", &stdout, what);
    WriterAnswer::from_json_as(&stdout, PROTOCOL)
        .unwrap_or_else(|e| panic!("{what}: {}: {e}", e.code()))
}

#[test]
fn serves_the_writer_ui_web_and_the_reader_jsx() {
    assert_eq!(spec_ui::WRITERS, ["ui-web"]);
    assert_eq!(spec_ui::READERS, ["jsx"]);
}

/// The model of the console's build (records/console-design.md §2.5):
/// `writers/fixtures/model-01/`, `writers/fixtures/console-01/page.spec`, `writers/fixtures/console-01/console.spec`, the console's
/// units, the kit's units as the reader writes them from kit/
/// (writers/fixtures/kit) and a service.
fn console_model(service: &str) -> Model {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut names: Vec<String> = Vec::new();
    for dir in [
        "writers/fixtures/model-01",
        "writers/fixtures/console",
        "writers/fixtures/kit",
    ] {
        let mut files: Vec<String> = std::fs::read_dir(root.join(dir))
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
        files.sort();
        names.extend(files);
    }
    names.push("writers/fixtures/console-01/page.spec".into());
    names.push("writers/fixtures/console-01/console.spec".into());
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: std::fs::read_to_string(root.join(&name))
                .unwrap_or_else(|e| panic!("{name}: {e}")),
            name,
        })
        .collect();
    sources.push(SourceFile {
        name: "service.spec".into(),
        text: service.into(),
    });
    let checked = check_sources(&sources);
    checked
        .model
        .unwrap_or_else(|| panic!("the console's build checks: {:#?}", checked.diagnostics))
}

#[test]
fn ui_web_without_a_page_writes_nothing() {
    for (fixture, text, _) in FIXTURES {
        let request = writer_request("ui-web", model(text));
        let answer = answer_of(&request, fixture);
        assert!(answer.files.is_empty(), "{fixture}: {:?}", answer.files);
        assert_eq!(answer.diagnostics.len(), 1, "{fixture}");
        let d = &answer.diagnostics[0];
        assert_eq!(d.severity, Severity::Error, "{fixture}");
        assert_eq!(d.code, "ui-web-invalid", "{fixture}");
        assert!(
            d.message.contains("no ui::Page"),
            "{fixture}: {}",
            d.message
        );
    }
}

/// The console's build over each service fixture (records/console-design.md
/// D160): todo-docker's request carries the route table of its build, spec's
/// routes.spec, moved to /api/todos by the profile `moved`, and the writer
/// answers the console's files on that table's paths with the table as
/// routes.json; todo-demo declares no `Api` and serves nothing, its request
/// carries no table, and the writer refuses it.
#[test]
fn ui_web_writes_the_console_on_the_route_table_of_its_request() {
    let mut request = writer_request("ui-web", console_model(FIXTURES[0].1));
    request.routes = Some(common::table(
        &[
            "writers/fixtures/todo-docker/build.spec",
            "writers/fixtures/todo-docker/routes.spec",
        ],
        "todo",
        &["moved"],
    ));
    let answer = answer_of(&request, "todo-docker");
    assert_eq!(answer.diagnostics, vec![]);
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js", "routes.json"]);
    let index = answer.files[0].text().expect("a text file");
    assert!(index.contains("\"api/todos\""), "{index}");
    assert!(!index.contains("todotasks"), "{index}");
    let table = answer.files[3].text().expect("a text file");
    assert!(
        table.contains("\"path\": \"/api/todos/{id}/{event}\""),
        "{table}"
    );

    let answer = answer_of(
        &writer_request("ui-web", console_model(FIXTURES[1].1)),
        "todo-demo",
    );
    assert!(answer.files.is_empty(), "{:?}", answer.files);
    assert_eq!(answer.diagnostics.len(), 1);
    let d = &answer.diagnostics[0];
    assert_eq!(d.severity, Severity::Error);
    assert_eq!(d.code, "ui-web-invalid");
    assert!(d.message.contains("carries none"), "{}", d.message);
}

/// A unit with a query and a quantifier: forms of batch 2b that
/// `spec-plugin/1` has none of.
const BATCH_2B: &str = "spec 0.1

type Item {
    done : Bool = false
}

type Shelf {
    items : List<Item> = []

    query open : () -> (count : Natural)

    on open answer count = 0

    check all i in items : not i.done
}
";

/// A query and a quantifier, forms of batch 2b that `spec-plugin/1` cannot
/// carry, reach the writer over `spec-plugin/3`, which answers them: spec
/// calls no writer of `protocol = 1` on such a model (`unsupported-protocol`,
/// `Version::model_problems`, `docs/plugins.md` §6.1).
#[test]
fn a_query_and_a_quantifier_reach_the_writer() {
    let model = model(BATCH_2B);
    let problems = Version::V1.model_problems(&model);
    assert!(
        problems.iter().any(|p| p.contains("the query `open`"))
            && problems.iter().any(|p| p.contains("`quant`")),
        "{problems:#?}"
    );
    assert_eq!(PROTOCOL.model_problems(&model), Vec::<String>::new());
    let answer = answer_of(&writer_request("ui-web", model), "batch 2b");
    assert_eq!(answer.diagnostics.len(), 1);
    assert!(
        answer.diagnostics[0].message.contains("no ui::Page"),
        "{}",
        answer.diagnostics[0].message
    );
}

/// The index of a list, a form of `spec-plugin/3` only.
const LIST_INDEX: &str = "spec 0.1

type Shelf {
    items : List<Natural> = [1]
    derived first : Natural = items[0]
}
";

/// Why the plugin declares `protocol = 3`: spec carries a model that holds
/// the index of a list to no plugin of `protocol = 1` or `2`
/// (`unsupported-protocol`, `Version::model_problems`, `docs/plugins.md`
/// §6.2), while a request of `spec-plugin/3` carries it to the writer, which
/// answers it.
#[test]
fn the_index_of_a_list_reaches_the_writer_over_spec_plugin_3_only() {
    let model = model(LIST_INDEX);
    for old in [Version::V1, Version::V2] {
        let problems = old.model_problems(&model);
        assert!(
            problems.iter().any(|p| p.contains("the index of a list")),
            "{old:?}: {problems:#?}"
        );
    }
    assert_eq!(PROTOCOL.model_problems(&model), Vec::<String>::new());
    let answer = answer_of(&writer_request("ui-web", model), "list index");
    assert_eq!(answer.diagnostics.len(), 1);
    assert!(
        answer.diagnostics[0].message.contains("no ui::Page"),
        "{}",
        answer.diagnostics[0].message
    );
}

/// The pictures page of writers/fixtures/images over spec-plugin/3
/// (records/console-design.md D161): the request carries the bytes of its
/// resources, a PNG and an SVG, each by its path, and the answer holds the
/// PNG as a binary file, base64 on the wire, valid against the
/// writer-answer schema of `/3`, and the SVG in the page.
#[test]
fn a_picture_reaches_the_writer_as_a_resource_and_comes_back_as_a_binary_file() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut names: Vec<String> = std::fs::read_dir(root.join("writers/fixtures/model-01"))
        .expect("writers/fixtures/model-01")
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(".spec") && n != ".spec")
        .map(|n| format!("writers/fixtures/model-01/{n}"))
        .collect();
    names.sort();
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: std::fs::read_to_string(root.join(&name)).expect("a source"),
            name,
        })
        .collect();
    let page = root.join("writers/fixtures/images/page.spec");
    sources.push(SourceFile {
        text: std::fs::read_to_string(&page).expect("the page"),
        name: page.display().to_string(),
    });
    let checked = check_sources(&sources);
    let model = checked
        .model
        .unwrap_or_else(|| panic!("the page checks: {:#?}", checked.diagnostics));
    let mut request = writer_request("ui-web", model.clone());
    request.resources = common::resources(&model);
    let paths: Vec<&str> = request.resources.iter().map(|f| f.path.as_str()).collect();
    assert_eq!(paths, ["mark.svg", "photo.png"]);
    let answer = answer_of(&request, "pictures");
    assert_eq!(answer.diagnostics, vec![]);
    let png = std::fs::read(root.join("writers/fixtures/images/photo.png")).expect("the png");
    let photo = answer
        .files
        .iter()
        .find(|f| f.path() == "photo.png")
        .expect("the png");
    assert_eq!(photo.text(), None);
    assert_eq!(photo.bytes(), png.as_slice());
    let page = answer.files[0].text().expect("the page");
    assert!(page.contains("role=\"img\"><svg"), "{page}");
}

/// The stamped page of writers/fixtures/jsx/stamp over spec-plugin/3
/// (records/console-design.md D171): the program gives the writer the
/// `digest` of its request, and the page whose entry takes the model it is
/// built from shows that digest, `sha256:` and 64 hexadecimal digits.
#[test]
fn the_digest_of_a_request_reaches_the_page_that_shows_it() {
    let model = with_model(&[
        "writers/fixtures/model-01",
        "writers/fixtures/kit",
        "writers/fixtures/stamp",
        "writers/fixtures/jsx/stamp/model.spec",
        "writers/fixtures/jsx/stamp/page.spec",
    ]);
    let request = writer_request("ui-web", model);
    let hex = request
        .digest
        .strip_prefix("sha256:")
        .unwrap_or_else(|| panic!("{}", request.digest));
    assert!(
        hex.len() == 64 && hex.bytes().all(|b| matches!(b, b'0'..=b'9' | b'a'..=b'f')),
        "{}",
        request.digest
    );
    let answer = answer_of(&request, "the stamped page");
    assert_eq!(answer.diagnostics, vec![]);
    let page = answer
        .files
        .iter()
        .find(|f| f.path() == "stamp.html")
        .expect("stamp.html")
        .text()
        .expect("the page");
    assert!(
        page.contains(&format!(
            "<p id=\"stamp.digest\" class=\"kit-paragraph\">Built from the model {}</p>",
            request.digest
        )),
        "{page}"
    );
}

/// The live graph pages of writers/fixtures/jsx/livegraph over spec-plugin/3
/// (records/console-design.md D125, D165, D166, D167): the program answers the
/// pages and, beside them once, ui-layout's wasm module it carries, a
/// binary file, base64 on the wire, valid against the writer-answer schema
/// of `/3`, and its glue, each byte for byte what `task layout:wasm` wrote
/// when the program was built. Over the draft `/4` it answers the same files. The console draws no graph known at run
/// time alone and gets neither
/// (`ui_web_writes_the_console_on_the_route_table_of_its_request`).
#[test]
fn a_live_graph_comes_back_with_the_layout_module_the_program_carries() {
    let mut with = vec![
        "writers/fixtures/model-01",
        "writers/fixtures/kit",
        "writers/fixtures/livegraph",
    ];
    with.extend([
        "writers/fixtures/jsx/livegraph/page.spec",
        "writers/fixtures/jsx/livegraph/transport.spec",
    ]);
    let model = with_model(&with);
    let answer = answer_of(&writer_request("ui-web", model.clone()), "live graph");
    assert_eq!(answer.diagnostics, vec![]);
    let embedded = spec_model::v2::embed(&model).expect("it embeds");
    let drafted = answer_4(&spec_protocol::v4::WriterRequest::new("ui-web", embedded));
    assert!(drafted.files == answer.files, "the files of /4");
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "live.html",
            "current.html",
            "hidden.html",
            "app.css",
            "app.js",
            "graph.mjs",
            "graph.wasm"
        ]
    );
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let wasm = std::fs::read(root.join("writers/spec-ui/layout/graph.wasm")).expect("the module");
    let glue =
        std::fs::read_to_string(root.join("writers/spec-ui/layout/graph.mjs")).expect("the glue");
    assert_eq!(spec_ui::LAYOUT.wasm, wasm.as_slice());
    assert_eq!(spec_ui::LAYOUT.glue, glue);
    assert!(
        wasm.starts_with(b"\0asm\x01\0\0\0"),
        "a wasm module of version 1"
    );
    let module = &answer.files[6];
    assert_eq!(module.text(), None);
    assert_eq!(module.bytes(), wasm.as_slice());
    assert_eq!(answer.files[5].text(), Some(glue.as_str()));
}

/// The schema `stem` of the draft `spec-plugin/4`.
fn schema_4(stem: &str) -> Value {
    spec_protocol::v4::schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem} of /4"))
        .1
}

/// The writer over the draft `spec-plugin/4`, which spec speaks to a writer
/// of `protocol = 4` (docs/plugins.md §6.7): the console's build over
/// todo-docker, embedded as `spec build` embeds a spec 0.1 unit, answered in
/// `/4`, valid against its schema, its coverage at spans of the request's
/// model (`v4::coverage_problems`, `bad-answer` otherwise). The console reads
/// its instances from `spec-service/4` on the default table's paths. The
/// program still answers `/3` beside it.
#[test]
fn ui_web_answers_a_writer_request_of_spec_plugin_4() {
    assert_eq!(spec_ui::PROTOCOL_4, Version::V4);
    let model = spec_model::v2::embed(&console_model(FIXTURES[0].1)).expect("it embeds");
    let mut request = spec_protocol::v4::WriterRequest::new("ui-web", model);
    let answer = answer_4(&request);
    assert!(!answer.coverage.entries.is_empty());
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js"]);
    let index = answer.files[0].text().expect("a text file");
    assert!(index.contains("instances4"), "{index}");
    // A build without a `Route` hands no table: the console calls the default
    // table's paths, which spec builds the service on spec-service/4 with.
    assert!(index.contains("\"api/todotasks\""), "{index}");

    // The table of the build the console calls moves its paths alone.
    let table = |profiles: &[&str]| {
        let units = [
            "writers/fixtures/todo-docker/build.spec",
            "writers/fixtures/todo-docker/routes.spec",
        ];
        common::table(&units, "todo", profiles)
    };
    request.routes = Some(table(&["moved"]));
    let moved = answer_4(&request);
    let paths: Vec<&str> = moved.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js", "routes.json"]);
    let expected = index.replace("api/todotasks", "api/todos");
    assert_eq!(moved.files[0].text(), Some(expected.as_str()));

    let mut request = writer_request("ui-web", console_model(FIXTURES[0].1));
    request.routes = Some(table(&[]));
    let answer = answer_of(&request, "todo-docker over /3");
    assert_eq!(answer.diagnostics, vec![]);
    assert!(
        answer.files[0]
            .text()
            .is_some_and(|t| !t.contains("instances4"))
    );
}

/// The answer of the program to a request of `/4`, both valid against their
/// schemas and without a diagnostic.
fn answer_4(request: &spec_protocol::v4::WriterRequest) -> WriterAnswer {
    let input = to_json(request);
    let validator =
        jsonschema::draft202012::new(&schema_4("writer-request")).expect("a valid JSON Schema");
    assert!(validator.is_valid(&serde_json::from_str(&input).expect("JSON")));
    let out = run(&input);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(out.status.success(), "{:?}: {stderr}", out.status);
    let stdout = String::from_utf8(out.stdout).expect("UTF-8");
    let validator =
        jsonschema::draft202012::new(&schema_4("writer-answer")).expect("a valid JSON Schema");
    let value: Value = serde_json::from_str(&stdout).expect("JSON");
    let errors: Vec<String> = validator
        .iter_errors(&value)
        .map(|e| e.to_string())
        .collect();
    assert!(errors.is_empty(), "{errors:#?}");
    let answer = WriterAnswer::from_json_as(&stdout, Version::V4)
        .unwrap_or_else(|e| panic!("{}: {e}", e.code()));
    assert_eq!(answer.diagnostics, vec![]);
    assert_eq!(
        spec_protocol::v4::coverage_problems(&answer, &request.model),
        Vec::<String>::new()
    );
    answer
}

#[test]
fn an_unknown_writer_is_refused() {
    let request = writer_request("ui-swift", model(FIXTURES[0].1));
    let answer = answer_of(&request, "ui-swift");
    assert!(answer.files.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    let d = &answer.diagnostics[0];
    assert_eq!(d.severity, Severity::Error);
    assert_eq!(d.code, "unknown-plugin");
    assert!(d.message.contains("`ui-swift`"), "{}", d.message);
}

#[test]
fn another_protocol_is_refused() {
    let out = run(r#"{"protocol": "spec-plugin/0", "contribution": "writer"}"#);
    assert!(!out.status.success());
    assert!(out.stdout.is_empty());
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(stderr.contains("protocol-mismatch"), "{stderr}");
}

/// The program reads `spec-plugin/3` only: a request of the frozen
/// `spec-plugin/1` or `spec-plugin/2`, which spec writes to a declaration of
/// `protocol = 1` or `2`, is refused before anything else of it is read.
#[test]
fn a_request_of_an_earlier_version_is_refused() {
    assert_eq!(PROTOCOL, Version::V3);
    for old in [Version::V1, Version::V2] {
        let writer = WriterRequest::of_version(old, "ui-web", model(FIXTURES[1].1));
        let reader = ReaderRequest::of_version(old, "jsx", Vec::new());
        for (what, input) in [("writer", to_json(&writer)), ("reader", to_json(&reader))] {
            let out = run(&input);
            assert!(!out.status.success(), "{old:?} {what}");
            assert!(out.stdout.is_empty(), "{old:?} {what}");
            let stderr = String::from_utf8_lossy(&out.stderr);
            assert!(
                stderr.contains("protocol-mismatch") && stderr.contains("spec-plugin/3"),
                "{old:?} {what}: {stderr}"
            );
        }
    }
}

const SCREENS: [(&str, &str); 10] = [
    (
        "Console",
        include_str!("../../fixtures/jsx/console/Console.jsx"),
    ),
    (
        "EventForm",
        include_str!("../../fixtures/jsx/console/EventForm.jsx"),
    ),
    (
        "EventForm4",
        include_str!("../../fixtures/jsx/console/EventForm4.jsx"),
    ),
    (
        "InputControl",
        include_str!("../../fixtures/jsx/console/InputControl.jsx"),
    ),
    (
        "InstanceView",
        include_str!("../../fixtures/jsx/console/InstanceView.jsx"),
    ),
    (
        "InstanceView4",
        include_str!("../../fixtures/jsx/console/InstanceView4.jsx"),
    ),
    (
        "TraceLine",
        include_str!("../../fixtures/jsx/console/TraceLine.jsx"),
    ),
    (
        "TraceLine4",
        include_str!("../../fixtures/jsx/console/TraceLine4.jsx"),
    ),
    (
        "TypeScreen",
        include_str!("../../fixtures/jsx/console/TypeScreen.jsx"),
    ),
    (
        "TypeView",
        include_str!("../../fixtures/jsx/console/TypeView.jsx"),
    ),
];

/// Send the same files through the executable in both supported versions.
/// The package, units and locations survive the change of source grammar.
fn draft_units(request: &ReaderRequest, published: &ReaderAnswer, package: &str) {
    use spec_protocol::v4;
    let mut draft = v4::ReaderRequest::new("jsx", request.inputs.clone());
    draft.options = request.options.clone();
    draft.model =
        Some(spec_model::v2::embed(request.model.as_ref().unwrap()).expect("context embeds"));
    let out = run(&to_json(&draft));
    assert!(
        out.status.success(),
        "{}",
        String::from_utf8_lossy(&out.stderr)
    );
    let answer = v4::ReaderAnswer::from_json(std::str::from_utf8(&out.stdout).unwrap(), &draft)
        .expect("draft reply");
    assert!(answer.diagnostics.is_empty(), "{:?}", answer.diagnostics);
    assert!(answer.manifest.is_none() && answer.scenarios.is_empty());
    assert_eq!(answer.provenance, published.provenance);
    assert_eq!(answer.coverage, published.coverage);
    assert_eq!(answer.units.len(), published.units.len());
    for (unit, before) in answer.units.iter().zip(&published.units) {
        assert_eq!(unit.path, before.path);
        assert!(
            unit.text
                .starts_with(&format!("spec 0.3\n\npackage {package};\n")),
            "{}",
            unit.path
        );
    }
}

fn reader_answer(request: &ReaderRequest, what: &str) -> ReaderAnswer {
    let input = to_json(request);
    assert_valid("reader-request", &input, what);
    let out = run(&input);
    let stderr = String::from_utf8_lossy(&out.stderr);
    assert!(out.status.success(), "{what}: {:?}: {stderr}", out.status);
    let stdout = String::from_utf8(out.stdout).expect("UTF-8");
    assert_valid("reader-answer", &stdout, what);
    ReaderAnswer::from_json(&stdout, request)
        .unwrap_or_else(|e| panic!("{what}: {}: {e}", e.code()))
}

#[test]
fn the_reader_jsx_reads_the_console_screens() {
    let inputs = SCREENS
        .iter()
        .map(|(name, text)| File {
            path: format!("console/screens/{name}.jsx"),
            text: (*text).into(),
        })
        .collect();
    let mut request = reader_request("jsx", inputs, "ui::console");
    request.model = Some(with_model(&[
        "writers/fixtures/model-01",
        "writers/fixtures/console-01/console.spec",
        "writers/fixtures/kit",
    ]));
    let answer = reader_answer(&request, "jsx");
    assert_eq!(answer.diagnostics, vec![]);
    draft_units(&request, &answer, "ui::console");
    let units: Vec<&str> = answer.units.iter().map(|u| u.path.as_str()).collect();
    assert_eq!(
        units,
        [
            "Console.spec",
            "EventForm.spec",
            "EventForm4.spec",
            "InputControl.spec",
            "InstanceView.spec",
            "InstanceView4.spec",
            "TraceLine.spec",
            "TraceLine4.spec",
            "TypeScreen.spec",
            "TypeView.spec"
        ]
    );
    assert!(
        answer
            .units
            .iter()
            .all(|u| u.text.starts_with("spec 0.1\n\npackage ui::console\n"))
    );
}

/// A request without a model (`spec read` without `--with`, or sources
/// that do not check alone) reaches the reader as `model: null`, and the
/// reader refuses the screens with its own diagnostic (S-4).
#[test]
fn the_reader_jsx_refuses_the_screens_without_a_model() {
    let inputs = SCREENS
        .iter()
        .map(|(name, text)| File {
            path: format!("console/screens/{name}.jsx"),
            text: (*text).into(),
        })
        .collect();
    let request = reader_request("jsx", inputs, "ui::console");
    assert!(to_json(&request).contains("\"model\":null"));
    let answer = reader_answer(&request, "jsx without a model");
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), SCREENS.len());
    assert!(answer.diagnostics.iter().all(|d| d.code == "jsx-model"));
}

#[test]
fn an_unknown_reader_is_refused() {
    let request = reader_request("tsx", Vec::new(), "ui::console");
    let answer = reader_answer(&request, "tsx");
    assert!(answer.units.is_empty());
    assert_eq!(answer.diagnostics.len(), 1);
    assert_eq!(answer.diagnostics[0].code, "unknown-plugin");
    assert!(
        answer.diagnostics[0].message.contains("`tsx`"),
        "{}",
        answer.diagnostics[0].message
    );
}

#[test]
fn the_reader_jsx_reads_the_kit() {
    let dir = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("../fixtures/jsx/kit");
    let mut names: Vec<String> = std::fs::read_dir(&dir)
        .expect("the published kit")
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .collect();
    names.sort();
    let inputs = names
        .iter()
        .map(|name| File {
            path: format!("kit/{name}"),
            text: std::fs::read_to_string(dir.join(name)).expect("a kit component"),
        })
        .collect();
    let mut request = reader_request("jsx", inputs, "ui::kit");
    request.model = Some(with_model(&["writers/fixtures/model-01"]));
    let answer = reader_answer(&request, "jsx kit");
    draft_units(&request, &answer, "ui::kit");
    assert_eq!(answer.diagnostics, vec![]);
    let units: Vec<String> = answer.units.iter().map(|u| u.path.clone()).collect();
    let expected: Vec<String> = names.iter().map(|n| n.replace(".jsx", ".spec")).collect();
    assert_eq!(units, expected);
    assert!(
        answer
            .units
            .iter()
            .all(|u| u.text.starts_with("spec 0.1\n\npackage ui::kit\n"))
    );
}

#[test]
fn version_needs_no_plugin_request() {
    let output = Command::new(env!("CARGO_BIN_EXE_spec-ui"))
        .args(["--version", "--json"])
        .stdin(Stdio::null())
        .output()
        .unwrap();
    assert!(output.status.success());
    assert!(output.stderr.is_empty());
    let report: Value = serde_json::from_slice(&output.stdout).unwrap();
    assert_eq!(report["version"], env!("CARGO_PKG_VERSION"));
    assert!(report["commit"].is_string());
    assert!(report["dirty"].is_boolean());
}

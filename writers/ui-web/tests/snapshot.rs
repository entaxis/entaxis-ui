//! A snapshot (records/console-design.md §4.5, D171): the writer's option
//! `snapshot` names a `std::core::Resource` whose file holds recorded
//! answers of the format `recorded-answers/1` (runtime/recorded.schema.json),
//! and the writer puts them into the live program of every page that calls a
//! use, whose runtime answers each request from them and sends none. The
//! console of spec's example todo-docker over the recorded answers of
//! writers/fixtures/snapshot, written as a single file, is held byte for
//! byte to tests/golden/snapshot/index.html (`UI_WEB_BLESS=1` writes it
//! anew), which the browser test opens from disk and `task writers:service`
//! holds a real `spec build` to; it is also written to
//! build/writers/ui-web/snapshot/ for review. A document that breaks the
//! format is refused by name, and the published schema refuses it too.

mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{WriterRequest, WrittenFile};
use ui_web::{Options, Output, Refusal};

/// The resource of the fixture's recorded answers.
const ANSWERS: &str = "snapshot::answers";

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

/// The checked model of the units `names` and `inline` (name, text), each
/// named by its path, against whose directory the checker resolves a
/// resource (spec docs/resources.md §2).
fn checked(names: Vec<String>, inline: &[(&str, String)]) -> Model {
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name: root().join(&name).display().to_string(),
        })
        .collect();
    for (name, t) in inline {
        sources.push(SourceFile {
            name: root().join(name).display().to_string(),
            text: t.clone(),
        });
    }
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

/// The console of todo-docker beside the fixture's recorded answers.
fn console() -> Model {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/console"));
    names.push("console/page.spec".into());
    names.push("console/console.spec".into());
    names.extend(spec_files("writers/fixtures/kit"));
    names.push("writers/fixtures/todo-docker/todo.spec".into());
    names.push("writers/fixtures/snapshot/snapshot.spec".into());
    checked(names, &[])
}

/// The synthetic studio page of writers/fixtures/jsx/studio beside the
/// fixture's recorded answers: its Query shows its error and names no
/// message of the case `unrecorded`.
fn studio() -> Model {
    let mut names = spec_files(".model");
    names.extend(spec_files("writers/fixtures/studio"));
    names.extend(spec_files("writers/fixtures/jsx/studio"));
    names.extend(spec_files("writers/fixtures/kit"));
    names.push("writers/fixtures/snapshot/snapshot.spec".into());
    checked(names, &[])
}

/// The route table of todo-docker's build `todo`, spec's default table.
fn todo_table() -> spec_protocol::routes::RouteTable {
    common::table(
        &[
            "writers/fixtures/todo-docker/build.spec",
            "writers/fixtures/todo-docker/routes.spec",
        ],
        "todo",
        &[],
    )
}

/// The options of a snapshot of the console written as `output`.
fn options(m: &Model, output: Output) -> Options {
    Options {
        output,
        snapshot: Some(ANSWERS.into()),
        resources: common::resources(m),
        routes: Some(todo_table()),
        ..Options::default()
    }
}

/// The options of [`options`] with the recorded answers' bytes `bytes`.
fn with_bytes(m: &Model, bytes: &[u8]) -> Options {
    let mut o = options(m, Output::SingleFile);
    let file = o
        .resources
        .iter_mut()
        .find(|f| f.path == "answers.json")
        .expect("the recorded answers' bytes");
    file.bytes = bytes.to_vec();
    o
}

fn render(m: &Model, options: &Options) -> Vec<WrittenFile> {
    ui_web::render_with(m, options).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn refusal(m: &Model, options: &Options) -> Refusal {
    match ui_web::render_with(m, options) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => r,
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

/// The live program of a page.
fn live(page: &str) -> Json {
    let start = "<script type=\"application/json\" id=\"ui-live\">";
    let at = page.find(start).expect("the live program") + start.len();
    let end = page[at..].find("</script>").expect("its end");
    serde_json::from_str(&page[at..at + end]).expect("the live program is JSON")
}

/// The fixture's document of recorded answers.
fn recorded() -> Json {
    serde_json::from_str(&text("writers/fixtures/snapshot/answers.json"))
        .expect("the recorded answers are JSON")
}

/// The single file of the console over the recorded answers is the golden
/// page: the page alone, its style sheet and its runtime inline, and its
/// live program holds the recorded answers as the document gives them, with
/// the uses and bindings of the console's page.
#[test]
fn the_snapshot_of_the_console_is_its_golden_single_file() {
    let m = console();
    let files = render(&m, &options(&m, Output::SingleFile));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html"]);
    let page = file(&files, "index.html");
    let out = root().join("build/writers/ui-web/snapshot");
    std::fs::create_dir_all(&out).expect("the review directory");
    std::fs::write(out.join("index.html"), page).expect("a file written for review");
    let golden = root().join("writers/ui-web/tests/golden/snapshot/index.html");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory"))
            .expect("the golden directory");
        std::fs::write(&golden, page).expect("the golden page");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(
        page == expected,
        "index.html differs from tests/golden/snapshot; see build/writers/ui-web/snapshot"
    );
    assert!(page.contains("<style>\n"), "the style sheet inline");
    assert!(
        page.contains("<script type=\"module\">\n"),
        "the runtime inline"
    );
    assert!(!page.contains("src=\"app.js\"") && !page.contains("href=\"app.css\""));
    let p = live(page);
    assert_eq!(p["schema"], "ui-web/10");
    assert_eq!(p["snapshot"], recorded()["answers"]);
    assert!(p["uses"]["instances"].is_object() && p["uses"]["fire"].is_object());
    // The console's Query names the case of a request the answers do not
    // record, which a snapshot's page meets.
    let reads: Vec<&Json> = p["bindings"]
        .as_array()
        .expect("the bindings")
        .iter()
        .filter(|b| b.get("query").is_some())
        .collect();
    assert_eq!(reads.len(), 1);
    assert_eq!(
        reads[0]["messages"]["unrecorded"],
        json!(["not recorded: ", {"ph": "method"}, " ", {"ph": "path"}])
    );
}

/// A site holds the recorded answers in its page beside app.css and app.js,
/// for a static host that serves no API.
#[test]
fn a_site_of_a_snapshot_holds_the_answers_in_its_page() {
    let m = console();
    let files = render(&m, &options(&m, Output::Site));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html", "app.css", "app.js", "routes.json"]);
    let p = live(file(&files, "index.html"));
    assert_eq!(p["snapshot"], recorded()["answers"]);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// Without the option the page holds no answers; a single file of the
/// console, whose page has live bindings, is refused and the refusal names
/// the option that answers them.
#[test]
fn without_the_option_a_single_file_of_a_live_page_is_refused_naming_it() {
    let m = console();
    let site = Options {
        snapshot: None,
        ..options(&m, Output::Site)
    };
    let p = live(file(&render(&m, &site), "index.html"));
    assert!(p.get("snapshot").is_none(), "{p}");
    let single = Options {
        snapshot: None,
        ..options(&m, Output::SingleFile)
    };
    let r = refusal(&m, &single);
    assert_eq!(r.code, "ui-web-unsupported");
    assert!(
        r.message
            .contains("or answered from recorded answers that the option `snapshot` names"),
        "{}",
        r.message
    );
}

/// The writer's request names the resource in the option `snapshot`; the
/// option is listed among those the writer reads.
#[test]
fn the_writer_reads_the_option_snapshot() {
    let m = console();
    let mut request = WriterRequest::new("ui-web", m.clone());
    request.routes = Some(todo_table());
    request.resources = common::resources(&m);
    request
        .options
        .insert("output".into(), "single-file".into());
    request.options.insert("snapshot".into(), ANSWERS.into());
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    let paths: Vec<&str> = answer.files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["index.html"]);
    assert_eq!(
        live(answer.files[0].text().expect("a text"))["snapshot"],
        recorded()["answers"]
    );
    request.options.insert("recorded".into(), "x".into());
    let answer = ui_web::write(&request);
    assert!(answer.files.is_empty());
    assert!(
        answer.diagnostics[0].message.contains(
            "reads the options `output` (`site` or `single-file`), `overlay` and `snapshot` \
             alone; given: `recorded`"
        ),
        "{}",
        answer.diagnostics[0].message
    );
}

/// The case `unrecorded` is one a snapshot's page meets: a Query that shows
/// its error and names no message of it is refused in a snapshot by the
/// case and its attribute, and written without one.
#[test]
fn a_query_that_shows_its_error_names_the_case_unrecorded_in_a_snapshot() {
    let m = studio();
    ui_web::render(&m).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let snapshot = Options {
        snapshot: Some(ANSWERS.into()),
        resources: common::resources(&m),
        ..Options::default()
    };
    let r = refusal(&m, &snapshot);
    assert_eq!(r.code, "ui-web-invalid");
    assert!(
        r.message.contains(
            "needs the IR's message of each case it meets, and names none for `unrecorded` \
             (`unrecordedMessage`)"
        ),
        "{}",
        r.message
    );
}

/// The option names a resource of placement Product: another instance, a
/// resource the model lacks, one of placement Host and one whose bytes the
/// request lacks are refused by name.
#[test]
fn the_option_names_a_product_resource_with_its_bytes() {
    let m = console();
    for (name, said) in [
        (
            "snapshot::missing",
            "the option `snapshot` names `snapshot::missing`, the resource of the recorded \
             answers: no instance `snapshot::missing`, which a std::core::Resource is expected to \
             be",
        ),
        (
            "ui::console::consolePage",
            "the option `snapshot` names `ui::console::consolePage`, the resource of the recorded \
             answers: `ui::console::consolePage` is a ui::Page, where a std::core::Resource is \
             expected",
        ),
    ] {
        let o = Options {
            snapshot: Some(name.into()),
            ..options(&m, Output::SingleFile)
        };
        let r = refusal(&m, &o);
        assert_eq!(r.code, "ui-web-invalid");
        assert_eq!(r.message, said);
    }
    let r = refusal(
        &m,
        &Options {
            resources: Vec::new(),
            ..options(&m, Output::SingleFile)
        },
    );
    assert!(
        r.message.starts_with(
            "std::core::Resource `snapshot::answers`: the recorded answers (`answers.json`) have \
             no bytes in the writer's request"
        ),
        "{}",
        r.message
    );
    let host = checked(
        {
            let mut names = spec_files(".model");
            names.extend(spec_files("writers/fixtures/console"));
            names.push("console/page.spec".into());
            names.push("console/console.spec".into());
            names.extend(spec_files("writers/fixtures/kit"));
            names.push("writers/fixtures/todo-docker/todo.spec".into());
            names
        },
        &[(
            "writers/fixtures/snapshot/host.spec",
            "spec 0.1\n\npackage snapshot\n\nanswers : Resource {\n    path = \"/srv/answers.json\"\n    placement = Host\n}\n".into(),
        )],
    );
    let r = refusal(&host, &options(&host, Output::SingleFile));
    assert!(
        r.message.contains(
            "the recorded answers of the option `snapshot` are a resource of placement Host"
        ),
        "{}",
        r.message
    );
}

/// The published schema of the format.
fn schema() -> jsonschema::Validator {
    let s: Json = serde_json::from_str(ui_web::snapshot::SCHEMA).expect("the schema is JSON");
    assert_eq!(s["$id"], ui_web::snapshot::FORMAT);
    jsonschema::draft202012::new(&s).expect("a valid JSON Schema")
}

/// The fixture's document, and the README's example, hold to the published
/// schema and to the writer's rules.
#[test]
fn the_fixture_holds_to_the_schema_and_the_writer_s_rules() {
    let validator = schema();
    let doc = recorded();
    assert_eq!(doc["format"], "recorded-answers/1");
    assert!(validator.is_valid(&doc));
    assert_eq!(ui_web::snapshot::check(&doc), Ok(()));
    let readme = text("README.md");
    let start = readme
        .find("```json\n{\n  \"format\": \"recorded-answers/1\"")
        .expect("the README's example")
        + "```json\n".len();
    let end = readme[start..].find("```").expect("its end");
    let example: Json = serde_json::from_str(&readme[start..start + end]).expect("JSON");
    assert!(validator.is_valid(&example));
    assert_eq!(ui_web::snapshot::check(&example), Ok(()));
    let empty = json!({"format": "recorded-answers/1", "answers": []});
    assert!(validator.is_valid(&empty));
    assert_eq!(ui_web::snapshot::check(&empty), Ok(()));
    let error = json!({"format": "recorded-answers/1", "answers": [
        {"method": "POST", "path": "api/x/y/z", "status": 404},
        {"method": "GET", "path": "api/x", "status": 200, "body": null},
        {"method": "GET", "path": "_/studio/runs?limit=%7B%22kind%22%3A%22nat%22%7D", "status": 200, "body": []},
    ]});
    assert!(validator.is_valid(&error));
    assert_eq!(ui_web::snapshot::check(&error), Ok(()));
}

/// Each document that breaks the format is refused by the writer by name,
/// and by the published schema too, but the two rules a schema does not
/// state: one answer per method and path, and no segment `.` or `..`.
#[test]
fn a_document_that_breaks_the_format_is_refused_by_name() {
    let validator = schema();
    let answer = |a: Json| json!({"format": "recorded-answers/1", "answers": [a]});
    let get = |path: &str| json!({"method": "GET", "path": path, "status": 200, "body": []});
    let cases: Vec<(Json, &str, bool)> = vec![
        (
            json!([]),
            "the document is a list, not an object of `format` and `answers`",
            true,
        ),
        (
            json!({"answers": []}),
            "the document names no `format`, its version: ui-web reads `recorded-answers/1`",
            true,
        ),
        (
            json!({"format": "recorded-answers/2", "answers": []}),
            "the document's `format` is \"recorded-answers/2\": ui-web reads `recorded-answers/1`",
            true,
        ),
        (
            json!({"format": "recorded-answers/1"}),
            "the document holds no `answers`",
            true,
        ),
        (
            json!({"format": "recorded-answers/1", "answers": {}}),
            "the document's `answers` is an object, not a list",
            true,
        ),
        (
            json!({"format": "recorded-answers/1", "answers": [], "recorder": "studio"}),
            "the document holds `recorder`, which recorded-answers/1 does not name; it holds \
             `format`, `answers`",
            true,
        ),
        (
            answer(json!("GET api/x")),
            "answer 1 is a text, not an object of `method`, `path`, `status` and `body`",
            true,
        ),
        (
            answer(
                json!({"method": "GET", "path": "api/x", "status": 200, "body": [], "request": {}}),
            ),
            "answer 1 holds `request`, which recorded-answers/1 does not name; it holds \
             `method`, `path`, `status`, `body`",
            true,
        ),
        (
            answer(json!({"method": "PUT", "path": "api/x", "status": 200, "body": []})),
            "answer 1: the method \"PUT\" is neither GET nor POST",
            true,
        ),
        (
            answer(json!({"path": "api/x", "status": 200, "body": []})),
            "answer 1 names no `method`",
            true,
        ),
        (
            answer(json!({"method": "GET", "status": 200, "body": []})),
            "answer 1 names no `path`",
            true,
        ),
        (
            answer(json!({"method": "GET", "path": 3, "status": 200, "body": []})),
            "answer 1: the path is a number, not a text",
            true,
        ),
        (answer(get("")), "answer 1: the path `` is empty", true),
        (
            answer(get("/api/x")),
            "answer 1: the path `/api/x` begins with `/`: a path is relative to the site's root \
             directory, as `api/todotasks`",
            true,
        ),
        (
            answer(get("https://example.org/api")),
            "answer 1: the path `https://example.org/api` names a scheme: a page calls its own \
             origin alone",
            true,
        ),
        (
            answer(get("api//x")),
            "answer 1: the path `api//x` has the segment ``: a segment is neither empty, `.` nor \
             `..`",
            true,
        ),
        (
            answer(get("api/../x")),
            "answer 1: the path `api/../x` has the segment `..`: a segment is neither empty, `.` \
             nor `..`",
            false,
        ),
        (
            answer(get("api/x#top")),
            "answer 1: the path `api/x#top` holds `#` at byte 6, which a page sends \
             percent-encoded; a fragment is never sent",
            true,
        ),
        (
            answer(get("api/a b")),
            "answer 1: the path `api/a b` holds ` ` at byte 6, which a page sends percent-encoded",
            true,
        ),
        (
            answer(get("api/%zz")),
            "answer 1: the path `api/%zz` has a `%` at byte 5 without two hexadecimal digits",
            true,
        ),
        (
            answer(json!({"method": "GET", "path": "api/x", "body": []})),
            "answer 1 (GET api/x) names no `status`",
            true,
        ),
        (
            answer(json!({"method": "GET", "path": "api/x", "status": 101, "body": []})),
            "answer 1 (GET api/x): the status 101 is no whole number from 200 to 599",
            true,
        ),
        (
            answer(json!({"method": "GET", "path": "api/x", "status": "200", "body": []})),
            "answer 1 (GET api/x): the status \"200\" is no whole number from 200 to 599",
            true,
        ),
        (
            answer(json!({"method": "GET", "path": "api/x", "status": 204})),
            "answer 1 (GET api/x) of status 204 holds no `body`, which the page decodes",
            true,
        ),
        (
            json!({"format": "recorded-answers/1", "answers": [get("api/x"), get("api/y"), get("api/x")]}),
            "answer 3 answers GET api/x a second time: one answer per method and path",
            false,
        ),
    ];
    for (doc, said, by_schema) in cases {
        assert_eq!(
            ui_web::snapshot::check(&doc),
            Err(said.to_string()),
            "{doc}"
        );
        assert_eq!(validator.is_valid(&doc), !by_schema, "the schema on {doc}");
    }
}

/// A document of the resource that breaks the format refuses the build at
/// the resource, by its path and the problem; bytes that are no UTF-8 text
/// or no JSON too.
#[test]
fn the_build_is_refused_at_the_resource_of_a_broken_document() {
    let m = console();
    for (bytes, said) in [
        (
            b"{\"format\": \"recorded-answers/2\", \"answers\": []}".to_vec(),
            "std::core::Resource `snapshot::answers`: the recorded answers (`answers.json`): the \
             document's `format` is \"recorded-answers/2\": ui-web reads `recorded-answers/1`",
        ),
        (
            b"{\"format\": ".to_vec(),
            "std::core::Resource `snapshot::answers`: the recorded answers (`answers.json`): no \
             JSON document: EOF while parsing a value at line 1 column 11",
        ),
        (
            vec![0xff, 0xfe],
            "std::core::Resource `snapshot::answers`: the recorded answers (`answers.json`): no \
             UTF-8 text: invalid utf-8 sequence of 1 bytes from index 0",
        ),
    ] {
        let r = refusal(&m, &with_bytes(&m, &bytes));
        assert_eq!(r.code, "ui-web-invalid");
        assert_eq!(r.message, said);
        assert!(r.span.is_some(), "the refusal stands at the resource");
    }
}

/// A recorded document is read as it is: the order of its answers and the
/// bytes of a big natural are kept in the live program.
#[test]
fn the_answers_are_kept_as_recorded() {
    let m = console();
    let doc = json!({"format": "recorded-answers/1", "answers": [
        {"method": "POST", "path": "api/todotasks/milk/complete", "status": 200, "body": {"step": 9223372036854775807u64}},
        {"method": "GET", "path": "api/todotasks", "status": 200, "body": []},
    ]});
    let bytes = serde_json::to_vec(&doc).expect("JSON");
    let files = render(&m, &with_bytes(&m, &bytes));
    let page = file(&files, "index.html");
    assert!(
        page.contains("{\"step\":9223372036854775807}"),
        "the natural exact"
    );
    assert_eq!(live(page)["snapshot"], doc["answers"]);
}

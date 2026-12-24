//! The writer over the synthetic page of a program run in the page
//! (records/run-host-design.md §4, §5, §6): the screen
//! writers/fixtures/jsx/run/Echo.jsx as the reader writes it
//! (writers/fixtures/run, captured from the reader), the kit's units of
//! writers/fixtures/kit, and the screen's page and transport beside them. Its
//! program is writers/fixtures/jsx/run/echo-api.wasm, the boundary module
//! echo-api.wat beside it compiled with the `wat` crate, which the first test
//! holds to its source (`UI_WEB_BLESS=1` writes it anew).
//!
//! For a writer that carries the run host (`ui_web::RunHost`, a stand-in
//! here; spec-ui's test holds the one spec-ui builds in) and a site served
//! isolated, the page holds the live program's `runs` and the digests of the
//! host's files, its uses `items` and `add` name their base, the Program
//! scope and the buttons bind the run, and the module, the host and the
//! program lie beside it. The page is held byte for byte to
//! tests/golden/run-page/echo.html and also written to
//! build/writers/ui-web/run-page/ for review; the browser test serves it.
//! Each refusal of §6 and §7 has its case.

mod common;

use std::path::{Path, PathBuf};

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;
use ui_web::{Options, Output, RunHost, Serving};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

const PROGRAM: &str = "writers/fixtures/jsx/run/echo-api.wasm";
const SOURCE: &str = "writers/fixtures/jsx/run/echo-api.wat";

/// The committed program is its text compiled: the binary is no source of
/// its own, and a change to the text that is not compiled fails here.
#[test]
fn the_program_is_its_text_compiled() {
    let compiled = wat::parse_file(root().join(SOURCE)).unwrap_or_else(|e| panic!("{SOURCE}: {e}"));
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(root().join(PROGRAM), &compiled).expect("the program written");
    }
    let committed =
        std::fs::read(root().join(PROGRAM)).unwrap_or_else(|e| panic!("{PROGRAM}: {e}"));
    assert!(
        committed == compiled,
        "{PROGRAM} is not {SOURCE} compiled: UI_WEB_BLESS=1 writes it"
    );
    assert_eq!(&committed[..8], b"\0asm\x01\0\0\0");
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

/// The checked model of the run page's sources, each named by its path, the
/// transport's text through `edit`, or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/run"));
    names.extend(spec_files("writers/fixtures/jsx/run"));
    names.extend(spec_files("writers/fixtures/kit"));
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(
                &name,
                std::fs::read_to_string(root().join(&name)).expect("a source"),
            ),
            name: root().join(&name).display().to_string(),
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

fn model() -> Model {
    checked(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}"))
}

/// The sources with each `from` of `edits` replaced by its `to` in the file
/// whose name ends with `file`, which holds each.
fn edited(file: &str, edits: &[(&str, &str)]) -> Model {
    checked(&|name, t| {
        if name.ends_with(file) {
            edits.iter().fold(t, |t, (from, to)| {
                assert!(t.contains(from), "{file} holds {from}");
                t.replace(from, to)
            })
        } else {
            t
        }
    })
    .unwrap_or_else(|e| panic!("{e:#?}"))
}

/// A run host of short texts, so that the golden pages hold the digests of
/// no build: the browser test puts those of `task run-host` in their place.
fn host() -> RunHost {
    RunHost {
        module: "// entaxis-host-web.js",
        host_glue: "// entaxis_host_web.js",
        host_wasm: b"entaxis_host_web_bg.wasm",
        interpreter_glue: "// cir_run_web.js",
        interpreter_wasm: b"cir_run_web_bg.wasm",
    }
}

/// `sha256:<hex>` of `bytes`.
fn digest(bytes: &[u8]) -> String {
    use sha2::{Digest, Sha256};
    let hex: String = Sha256::digest(bytes)
        .iter()
        .map(|x| format!("{x:02x}"))
        .collect();
    format!("sha256:{hex}")
}

/// The options of a writer that carries [`host`], for a site served
/// isolated, with the program's bytes from the request.
fn carrying(model: &Model) -> Options {
    Options {
        serving: Serving::Isolated,
        run_host: Some(host()),
        resources: common::resources(model),
        ..Options::default()
    }
}

fn render(model: &Model, options: &Options) -> Vec<WrittenFile> {
    ui_web::render_with(model, options).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn refusal(model: &Model, options: &Options) -> (String, String) {
    match ui_web::render_with(model, options) {
        Ok(_) => panic!("the page is written"),
        Err(r) => (r.code.to_string(), r.message),
    }
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f WrittenFile {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
}

/// The live program the page holds.
fn live(page: &str) -> Json {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

/// The pages of the run fixtures, in the order the writer answers them.
const PAGES: [&str; 5] = [
    "echo.html",
    "actors.html",
    "pair.html",
    "narrow.html",
    "mirror.html",
];

/// The pages, the style sheet and the runtime, the run host's module, the
/// host's and the interpreter's glue and wasm, and the programs, each once; each page is its golden
/// one, which the browser test serves.
#[test]
fn the_pages_are_written_with_the_run_host_and_the_program_beside_them() {
    let m = model();
    let files = render(&m, &carrying(&m));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    let mut expected = PAGES.to_vec();
    expected.extend([
        "app.css",
        "app.js",
        ui_web::RUN_MODULE,
        ui_web::RUN_HOST_GLUE,
        ui_web::RUN_HOST_WASM,
        ui_web::RUN_INTERPRETER_GLUE,
        ui_web::RUN_INTERPRETER_WASM,
        "echo-api.wasm",
        "mirror.json",
    ]);
    assert_eq!(paths, expected);
    let host = host();
    assert_eq!(file(&files, ui_web::RUN_MODULE).text(), Some(host.module));
    assert_eq!(
        file(&files, ui_web::RUN_HOST_GLUE).text(),
        Some(host.host_glue)
    );
    assert!(matches!(
        file(&files, ui_web::RUN_HOST_WASM),
        WrittenFile::Bytes(_)
    ));
    assert_eq!(file(&files, ui_web::RUN_HOST_WASM).bytes(), host.host_wasm);
    assert_eq!(
        file(&files, ui_web::RUN_INTERPRETER_GLUE).text(),
        Some(host.interpreter_glue)
    );
    assert_eq!(
        file(&files, ui_web::RUN_INTERPRETER_WASM).bytes(),
        host.interpreter_wasm
    );
    let program = file(&files, "echo-api.wasm");
    assert!(matches!(program, WrittenFile::Bytes(_)), "a binary file");
    assert_eq!(
        program.bytes(),
        std::fs::read(root().join(PROGRAM)).expect("the program")
    );
    let out = root().join("build/writers/ui-web/run-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/run-page");
    for name in PAGES {
        let page = file(&files, name).text().expect("a page");
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::create_dir_all(&golden).expect("the golden directory");
            std::fs::write(golden.join(name), page).expect("a golden file");
        }
        let expected = std::fs::read_to_string(golden.join(name))
            .unwrap_or_else(|e| panic!("golden {name}: {e}"));
        assert!(
            page == expected,
            "{name} differs from its golden file; see build/writers/ui-web/run-page"
        );
    }
}

/// The live program's `runs`: the run as the transport declares it, its
/// program's digest the SHA-256 of its bytes, its grant entaxis-host's grant
/// JSON; the digests of the host's files; each use's base; the Program
/// scope's run and messages; the buttons' commands.
#[test]
fn the_live_program_names_the_run_its_digests_and_the_bases() {
    let m = model();
    let files = render(&m, &carrying(&m));
    let program = live(file(&files, "echo.html").text().expect("a page"));
    assert_eq!(program["schema"], "ui-web/12");
    let bytes = std::fs::read(root().join(PROGRAM)).expect("the program");
    let host = host();
    assert_eq!(
        program["runs"],
        json!([{
            "name": "echo",
            "form": "compiled",
            "program": {"path": "echo-api.wasm", "digest": digest(&bytes)},
            "grant": {"stdio": {}, "process": {"envNames": ["NAME"]}, "httpIn": {"listeners": ["api"]}},
            "args": [],
            "env": {"NAME": "page"},
            "stdin": "",
            "routes": {"api": []},
            "listeners": ["api"],
            "autostart": true,
            "keep": 1000,
            "stopGrace": 10000,
        }])
    );
    assert_eq!(
        program["host"],
        json!({
            ui_web::RUN_MODULE: digest(host.module.as_bytes()),
            ui_web::RUN_HOST_GLUE: digest(host.host_glue.as_bytes()),
            ui_web::RUN_HOST_WASM: digest(host.host_wasm),
        })
    );
    assert_eq!(
        program["uses"]["items"]["base"],
        json!({"run": 0, "listener": "api"})
    );
    assert_eq!(
        program["uses"]["add"]["base"],
        json!({"run": 0, "listener": "api"})
    );
    let bindings = program["bindings"].as_array().expect("bindings");
    let scope = bindings
        .iter()
        .find(|b| b.get("program").is_some())
        .expect("the Program scope");
    assert_eq!(scope["program"], 0);
    let codes: Vec<&str> = scope["messages"]
        .as_object()
        .expect("messages")
        .keys()
        .map(String::as_str)
        .collect();
    assert_eq!(codes, ["isolation", "load", "refused", "start", "trap"]);
    let mut commands: Vec<String> = bindings
        .iter()
        .filter_map(|b| b.get("press"))
        .map(|p| format!("{} {}", p["run"], p["command"].as_str().expect("a command")))
        .collect();
    commands.sort();
    assert_eq!(commands, ["0 start", "0 stop"]);
}

/// A page names its runs in the order it meets them, each once: the pair's
/// two runs, the second through its scope and its base; the actors' one run
/// through two calls' bases alone; the narrow page's run on its own grant.
#[test]
fn each_page_names_the_runs_it_holds() {
    let m = model();
    let files = render(&m, &carrying(&m));
    let names = |page: &str| -> Vec<String> {
        let program = live(file(&files, page).text().expect("a page"));
        program["runs"]
            .as_array()
            .expect("runs")
            .iter()
            .map(|r| r["name"].as_str().expect("a name").to_string())
            .collect()
    };
    assert_eq!(names("pair.html"), ["echo", "other"]);
    assert_eq!(names("actors.html"), ["echo"]);
    assert_eq!(names("narrow.html"), ["narrow"]);
    let pair = live(file(&files, "pair.html").text().expect("a page"));
    assert_eq!(
        pair["uses"]["items"]["base"],
        json!({"run": 0, "listener": "api"})
    );
    assert_eq!(
        pair["uses"]["otherItems"]["base"],
        json!({"run": 1, "listener": "api"})
    );
    assert_eq!(pair["runs"][1]["env"], json!({"NAME": "other"}));
    let narrow = live(file(&files, "narrow.html").text().expect("a page"));
    assert_eq!(
        narrow["runs"][0]["grant"],
        json!({"stdio": {}, "httpIn": {"listeners": ["api"]}})
    );
    assert_eq!(narrow["uses"], json!({}));
    // A page names the files of the forms it runs alone.
    let mirror = live(file(&files, "mirror.html").text().expect("a page"));
    assert_eq!(mirror["runs"][0]["form"], "interpreted");
    assert_eq!(mirror["runs"][0]["program"]["path"], "mirror.json");
    let host = host();
    assert_eq!(
        mirror["host"],
        json!({
            ui_web::RUN_MODULE: digest(host.module.as_bytes()),
            ui_web::RUN_INTERPRETER_GLUE: digest(host.interpreter_glue.as_bytes()),
            ui_web::RUN_INTERPRETER_WASM: digest(host.interpreter_wasm),
        })
    );
}

/// The log is a polite live region named by its label. It scrolls as one box,
/// so it has a place in the tab order, and a line in it has none (D228).
#[test]
fn the_log_is_a_live_region_named_by_its_label() {
    let m = model();
    let files = render(&m, &carrying(&m));
    let page = file(&files, "echo.html").text().expect("a page");
    for tag in [
        "<div id=\"echo.program.log.log\" aria-label=\"Output\" class=\"Column kit-run-log\" \
         role=\"log\" tabindex=\"0\">",
        "<pre class=\"kit-run-line\" data-ui=",
    ] {
        assert!(page.contains(tag), "{tag}\n{page}");
    }
}

/// A page that runs a program needs a cross-origin isolated page: a single
/// file and a site of a static host are refused by name (§6).
#[test]
fn a_page_no_server_isolates_is_refused_by_name() {
    let m = model();
    let single = Options {
        output: Output::SingleFile,
        ..carrying(&m)
    };
    let (code, message) = refusal(&m, &single);
    assert_eq!(code, ui_web::UNSUPPORTED);
    assert!(
        message.contains(
            "the page echo.html runs the program echo (ui::ProgramRun echoRun), which needs a \
             cross-origin isolated page; output = single-file writes a file that no server sends \
             Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy: \
             require-corp with"
        ),
        "{message}"
    );
    let static_host = Options {
        serving: Serving::Static,
        ..carrying(&m)
    };
    let (code, message) = refusal(&m, &static_host);
    assert_eq!(code, ui_web::UNSUPPORTED);
    assert!(
        message.contains(
            "serving = static is a host that sends no headers: build with serving = isolated"
        ),
        "{message}"
    );
}

/// A writer without the run host refuses the page by name.
#[test]
fn a_page_without_its_host_is_refused_by_name() {
    let m = model();
    let bare = Options {
        run_host: None,
        ..carrying(&m)
    };
    let (_, message) = refusal(&m, &bare);
    assert!(
        message
            .contains("this writer carries no run host: build spec-ui with the feature `run-host`"),
        "{message}"
    );
}

/// The refusals of the run's declaration (§5.1, §7): bytes that are not
/// their form's, a program that is a file of the host's machine (which the
/// model leaves open, `runProgram`), a grant of records, a listener that serves a table the
/// build lacks, a base on a use the page does not call.
#[test]
fn a_run_the_page_cannot_start_is_refused_by_name() {
    let transport = "writers/fixtures/jsx/run/transport.spec";
    let cases: [(&[(&str, &str)], &str); 4] = [
        (
            &[("form = Compiled", "form = Interpreted")],
            "its program `echo-api.wasm` is no cir/1 document, one JSON object whose first key is \
             `format` with the value `cir/1`",
        ),
        (
            &[(
                "    media = \"application/wasm\"\n}",
                "    media = \"application/wasm\"\n    placement = Host\n}",
            )],
            "its program `echoModule` is a resource of placement Host",
        ),
        (
            &[(
                "    listeners = [\"api\"]\n}",
                "    listeners = [\"api\"]\n    records = [\"instances\"]\n}",
            )],
            "is granted the record collections instances: no host in a page provides a RecordStore",
        ),
        (
            &[(
                "    name = \"api\"\n}",
                "    name = \"api\"\n    table = Served\n}",
            )],
            "the listener `api` serves the route table of the build the page calls, and this build \
             has none",
        ),
    ];
    for (edits, expected) in cases {
        let m = edited(transport, edits);
        let (_, message) = refusal(&m, &carrying(&m));
        assert!(message.contains(expected), "{message}");
    }
}

/// The program's bytes are a WebAssembly module of version 1 for the form
/// Compiled: other bytes at its path are refused by name.
#[test]
fn bytes_that_are_no_module_are_refused_by_name() {
    let m = model();
    let mut options = carrying(&m);
    for f in &mut options.resources {
        if f.path == "echo-api.wasm" {
            f.bytes = b"not a module".to_vec();
        }
    }
    let (_, message) = refusal(&m, &options);
    assert!(
        message.contains("its program `echo-api.wasm` is no WebAssembly module of version 1"),
        "{message}"
    );
}

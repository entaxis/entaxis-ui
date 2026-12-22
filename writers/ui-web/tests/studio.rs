//! The writer over the synthetic studio page (records/console-design.md
//! D67): the screen writers/fixtures/jsx/studio/Studio.jsx as the reader
//! writes it (writers/fixtures/studio, captured from the reader), the kit's
//! units of writers/fixtures/kit, and the screen's page and transport beside
//! the screen, whose routes lie under `_/studio`: `GET _/studio/types` and
//! the parameterized `GET _/studio/sim/{type}`. The page calls any relative
//! path of spec docs/routes.md §3's grammar, none assumed under `api/`, and
//! refuses by name a path routes.md holds or that is no template. The output
//! is held byte for byte to tests/golden/studio-page/ and also written to
//! build/writers/ui-web/studio-page/ for review; the browser test serves it
//! beside the console. `UI_WEB_BLESS=1` writes the golden file anew.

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

/// The sources of the studio page: `writers/fixtures/model-01/`, the read screen, the kit's
/// units and the screen's page and transport, each text through `edit`
/// (name, text).
fn sources(edit: &dyn Fn(&str, String) -> String) -> Vec<SourceFile> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/studio"));
    names.extend(spec_files("writers/fixtures/jsx/studio"));
    names.extend(spec_files("writers/fixtures/kit"));
    names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(&name, text(&name)),
            name,
        })
        .collect()
}

/// The checked model of the sources, or the errors of its check.
fn checked(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let checked = check_sources(&sources(edit));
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

/// The studio's sources with the path of the route `route` (`types` or
/// `sim`) set to `path`, and the page written to `file`.
fn moved(route: &str, path: &str, file: &str) -> Result<Model, Vec<String>> {
    let from = match route {
        "types" => "path = \"_/studio/types\"",
        "sim" => "path = \"_/studio/sim/{type}\"",
        _ => panic!("no route {route}"),
    };
    let to = format!("path = \"{path}\"");
    let file = format!("file = \"{file}\"");
    checked(&|name, t| {
        if name.ends_with("jsx/studio/transport.spec") {
            assert!(t.contains(from), "{from}");
            t.replace(from, &to)
        } else if name.ends_with("jsx/studio/page.spec") {
            t.replace("file = \"studio.html\"", &file)
        } else {
            t
        }
    })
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
fn live(page: &str) -> serde_json::Value {
    let open = "<script type=\"application/json\" id=\"ui-live\">";
    let start = page.find(open).expect("the live program") + open.len();
    let end = start + page[start..].find("</script>").expect("its end");
    serde_json::from_str(&page[start..end]).expect("the live program is JSON")
}

#[test]
fn the_studio_page_renders_with_its_routes_under_the_studio() {
    let files = ui_web::render(&model()).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["studio.html", "app.css", "app.js"]);
    let out = root().join("build/writers/ui-web/studio-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/studio-page");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        std::fs::write(golden.join("studio.html"), file(&files, "studio.html"))
            .expect("a golden file");
    }
    let expected = std::fs::read_to_string(golden.join("studio.html"))
        .unwrap_or_else(|e| panic!("golden studio.html: {e}"));
    assert!(
        file(&files, "studio.html") == expected,
        "studio.html differs from tests/golden/studio-page; see build/writers/ui-web/studio-page"
    );
    // The browser test serves the console's app.css beside this page.
    let css =
        std::fs::read_to_string(root().join("writers/ui-web/tests/golden/console-kinds/app.css"))
            .expect("the console's app.css");
    assert_eq!(file(&files, "app.css"), css);
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
}

/// The uses call the routes' paths as the plans name them, the
/// placeholder `{type}` a field the nested Query gives from each type.
#[test]
fn the_uses_call_the_paths_their_routes_name() {
    let files = ui_web::render(&model()).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let p = live(file(&files, "studio.html"));
    assert_eq!(p["uses"]["types"]["method"], "GET");
    assert_eq!(p["uses"]["types"]["path"], "_/studio/types");
    assert_eq!(p["uses"]["sim"]["method"], "GET");
    assert_eq!(
        p["uses"]["sim"]["path"],
        serde_json::json!(["_/studio/sim/", { "f": "type" }])
    );
}

/// A path the IR takes but spec docs/routes.md §3.1 holds is refused by
/// name at its route, also when a placeholder known only at run time may
/// take the held path: health (`reserved-route`), the dev controls
/// (`dev-route`) and the front end's files and directories
/// (`front-end-route`), the page's own included.
#[test]
fn a_path_on_a_held_path_is_refused_by_its_class() {
    let cases = [
        (
            "types",
            "health",
            "studio.html",
            "reserved-route",
            "takes /health",
        ),
        (
            "types",
            "livez/now",
            "studio.html",
            "reserved-route",
            "takes /livez",
        ),
        (
            "types",
            "readyz",
            "studio.html",
            "reserved-route",
            "takes /readyz",
        ),
        (
            "sim",
            "{type}/sim",
            "studio.html",
            "reserved-route",
            "begins with a segment known only at run time",
        ),
        (
            "types",
            "api/_dev",
            "studio.html",
            "dev-route",
            "takes /api/_dev",
        ),
        (
            "types",
            "api/_dev/reset",
            "studio.html",
            "dev-route",
            "takes /api/_dev",
        ),
        (
            "sim",
            "api/{type}",
            "studio.html",
            "dev-route",
            "by its second segment, known only at run time",
        ),
        (
            "types",
            "app.css",
            "studio.html",
            "front-end-route",
            "is the path of the file app.css",
        ),
        (
            "types",
            "studio.html",
            "studio.html",
            "front-end-route",
            "is the path of the file studio.html",
        ),
        (
            "types",
            "_",
            "_/studio.html",
            "front-end-route",
            "is the path of the directory _",
        ),
        (
            "sim",
            "_/{type}",
            "_/studio.html",
            "front-end-route",
            "matches _/studio.html, a file",
        ),
    ];
    for (route, path, page, code, part) in cases {
        let what = format!("{route} at {path}, the page at {page}");
        let m = moved(route, path, page).unwrap_or_else(|e| panic!("{what}: {e:#?}"));
        let r = match ui_web::render(&m) {
            Ok(_) => panic!("{what}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, code, "{what}: {}", r.message);
        let at = if route == "types" {
            "ui::HttpRoutePlan `studioTypesRoute`: "
        } else {
            "ui::HttpRoutePlan `studioSimRoute`: "
        };
        assert!(
            r.message.starts_with(at) && r.message.contains(part),
            "{what}: {}",
            r.message
        );
        assert!(
            r.message.contains("spec docs/routes.md §3.1"),
            "{what}: {}",
            r.message
        );
        assert!(r.span.is_some(), "{what}: no span");
    }
    // Beside them, any other path is the studio's to take.
    for (route, path) in [
        ("types", "types"),
        ("types", "api"),
        ("types", "api/types"),
        ("types", "healthy"),
        ("types", "v2/_/types"),
        ("sim", "_/{type}/sim"),
    ] {
        let m = moved(route, path, "studio.html").unwrap_or_else(|e| panic!("{path}: {e:#?}"));
        if let Err(r) = ui_web::render(&m) {
            panic!("{route} at {path}: {}: {}", r.code, r.message);
        }
    }
}

/// A path that is no template of routes.md §3: the IR refuses most
/// (`writers/fixtures/model-01/http.spec`, check-failed), and the writer refuses each with
/// `invalid-route`, also in a model no checker gave. A rooted path, which
/// the IR takes for other targets, is the writer's alone.
#[test]
fn a_path_that_is_no_template_is_an_invalid_route() {
    let cases = [
        ("https://elsewhere/types", true, "an absolute URL"),
        ("//elsewhere/types", true, "another host"),
        ("_/studio//types", true, "an empty segment"),
        ("_/studio/types/", true, "an empty segment"),
        ("_/studio/../types", true, "no segment"),
        ("_/studio/types?all=1", true, "a query or a fragment"),
        ("_/studio/types#top", true, "a query or a fragment"),
        ("_/studio/all types", true, "a character outside"),
        ("_/studio/t{type}", true, "a character outside"),
        ("/_/studio/types", false, "it is rooted"),
    ];
    for (path, by_ir, part) in cases {
        let m =
            match moved("types", path, "studio.html") {
                Ok(m) => {
                    assert!(!by_ir, "{path}: the IR takes it");
                    m
                }
                Err(errors) => {
                    assert!(by_ir, "{path}: {errors:#?}");
                    assert!(
                        !errors.is_empty()
                            && errors.iter().all(|e| e
                                .starts_with("check-failed: `studioTypesRoute` fails the check ")),
                        "{path}: {errors:#?}"
                    );
                    let mut m = model();
                    let plan = m
                        .instances
                        .iter_mut()
                        .find(|i| i.name == "studioTypesRoute")
                        .expect("the route");
                    for a in plan.values.iter_mut().filter(|a| a.field == "path") {
                        a.value = spec_model::Value::Text { value: path.into() };
                    }
                    m
                }
            };
        let r = match ui_web::render(&m) {
            Ok(_) => panic!("{path}: written"),
            Err(r) => r,
        };
        assert_eq!(r.code, "invalid-route", "{path}: {}", r.message);
        assert!(
            r.message.starts_with(&format!(
                "ui::HttpRoutePlan `studioTypesRoute`: the path `{path}`: "
            )) && r.message.contains(part),
            "{path}: {}",
            r.message
        );
    }
}

//! The route table of a build as spec writes it into a writer's request of
//! spec-plugin/3 (`WriterRequest.routes`, spec docs/routes.md §7.1, §7.4):
//! the `std::build::Route` instances that name the build, in declaration
//! order, read from the checked unit that declares them, and the table's
//! digest, `sha256:` and the hex SHA-256 of its routes written compactly.
//! `task writers:service` holds a table of this reading to the one a real
//! `spec build` writes into `routes.json` (records/console-design.md D160).
//! And the bytes of a model's resources, as a writer's request carries them
//! (`WriterRequest.resources`, spec docs/resources.md §6, D161). And the one
//! style sheet of the pages of a theme.

#![allow(dead_code)]

use std::path::Path;

use sha2::{Digest, Sha256};
use spec_check::{Options, SourceFile, check_sources_with};
use spec_protocol::routes::{FORMAT, Method, Route, RouteTable};
use spec_protocol::{BinaryFile, Model, WrittenFile};

/// The table of the build `build` that the unit of the files `rel`
/// (relative to the repository's root) declares, with the profiles
/// `profiles` active (spec docs/routes.md §2: a profile block may amend a
/// route).
pub fn table(rel: &[&str], build: &str, profiles: &[&str]) -> RouteTable {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let sources: Vec<(String, String)> = rel
        .iter()
        .map(|name| {
            let text =
                std::fs::read_to_string(root.join(name)).unwrap_or_else(|e| panic!("{name}: {e}"));
            (name.to_string(), text)
        })
        .collect();
    table_of(&sources, build, profiles)
}

/// The table of the build `build` that the unit of the sources `units`
/// (name, text) declares, with the profiles `profiles` active.
pub fn table_of(units: &[(String, String)], build: &str, profiles: &[&str]) -> RouteTable {
    let sources: Vec<SourceFile> = units
        .iter()
        .map(|(name, text)| SourceFile {
            name: name.clone(),
            text: text.clone(),
        })
        .collect();
    let options = Options::active(std::iter::empty(), profiles.iter().copied());
    let checked = check_sources_with(&sources, &options);
    let model = checked
        .model
        .unwrap_or_else(|| panic!("the routes check: {:#?}", checked.diagnostics));
    table_in(&model, build)
}

/// The table of the build `build` whose routes the model `model` declares.
pub fn table_in(model: &Model, build: &str) -> RouteTable {
    let instances = serde_json::to_value(model).expect("a model serializes")["instances"].clone();
    let routes: Vec<Route> = instances
        .as_array()
        .into_iter()
        .flatten()
        .filter(|i| i["type"] == "std::build::Route")
        .filter(|i| value(i, "build") == serde_json::json!({"kind": "ref", "name": build}))
        .map(|i| {
            let name = i["name"].as_str().expect("a name");
            let text = |field: &str| {
                let v = value(i, field);
                match (v["kind"].as_str(), v["value"].as_str(), v["name"].as_str()) {
                    (Some("text"), Some(text), _) | (Some("member"), _, Some(text)) => {
                        text.to_string()
                    }
                    _ => panic!("route {name}: {field} is {v}"),
                }
            };
            Route {
                route: name.to_string(),
                method: Method::from_name(&text("method")).expect("a method"),
                path: text("path"),
                target: text("target"),
                ..Route::default()
            }
        })
        .collect();
    let hash = Sha256::digest(serde_json::to_vec(&routes).expect("routes serialize"));
    let digest: String = hash.iter().map(|b| format!("{b:02x}")).collect();
    RouteTable {
        format: FORMAT.into(),
        build: build.into(),
        digest: format!("sha256:{digest}"),
        routes,
    }
}

/// The value of the field `field` of the instance `instance` (JSON).
fn value(instance: &serde_json::Value, field: &str) -> serde_json::Value {
    instance["values"]
        .as_array()
        .into_iter()
        .flatten()
        .find(|a| a["field"] == field)
        .map(|a| a["value"].clone())
        .unwrap_or_default()
}

/// The bytes of the files of the model's Product resources, as a writer's
/// request of spec-plugin/3 carries them: each by its path, read where the
/// checker resolves it, beside the unit that declares the resource
/// (`spec_check::resource_files`).
pub fn resources(model: &Model) -> Vec<BinaryFile> {
    spec_check::resource_files(model)
        .unwrap_or_else(|e| panic!("the resources: {e:#?}"))
        .into_iter()
        .map(|f| BinaryFile {
            bytes: std::fs::read(&f.file).unwrap_or_else(|e| panic!("{}: {e}", f.file.display())),
            path: f.path,
        })
        .collect()
}

/// The fixed style sheet as `app.css` holds it: its one media query of a
/// measure with the measure's value (records/console-design.md D184).
pub fn fixed_style() -> String {
    ui_web::STYLE.replace("(width < var(--ui-measure-narrow))", "(width < 720px)")
}

/// The style sheet of `files` is the golden one of the page `of`, whose own
/// test writes it. While golden files are written (`UI_WEB_BLESS`) nothing is
/// compared here, for that test may run after this one or beside it.
pub fn holds_style(files: &[WrittenFile], of: &str) {
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        return;
    }
    let golden = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("tests/golden")
        .join(of)
        .join("app.css");
    let golden = std::fs::read_to_string(golden).unwrap_or_else(|e| panic!("{of}/app.css: {e}"));
    let css = files.iter().find(|f| f.path() == "app.css");
    let css = css.and_then(|f| f.text()).expect("app.css");
    assert!(css == golden, "app.css differs from tests/golden/{of}");
}

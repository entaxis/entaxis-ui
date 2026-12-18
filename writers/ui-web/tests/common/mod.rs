//! The route table of a build as spec writes it into a writer's request of
//! spec-plugin/3 (`WriterRequest.routes`, spec docs/routes.md §7.1, §7.4):
//! the `std::build::Route` instances that name the build, in declaration
//! order, read from the checked unit that declares them, and the table's
//! digest, `sha256:` and the hex SHA-256 of its routes written compactly.
//! `task writers:service` holds a table of this reading to the one a real
//! `spec build` writes into `routes.json` (records/console-design.md D160).
//! And the bytes of a model's resources, as a writer's request carries them
//! (`WriterRequest.resources`, spec docs/resources.md §6, D161).

#![allow(dead_code)]

use std::path::Path;

use sha2::{Digest, Sha256};
use spec_check::{Options, SourceFile, check_sources_with};
use spec_protocol::routes::{FORMAT, Method, Route, RouteTable};
use spec_protocol::{BinaryFile, Model};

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

/// The published schema of a page's source map
/// (writers/ui-web/runtime/sourcemap.schema.json, records/console-design.md
/// D180).
pub fn sourcemap_schema() -> serde_json::Value {
    serde_json::from_str(include_str!("../../runtime/sourcemap.schema.json"))
        .expect("the source map's schema is JSON")
}

/// The values of the attribute `id` in `html`, in its order.
pub fn html_ids(html: &str) -> Vec<&str> {
    html.match_indices(" id=\"")
        .map(|(at, open)| {
            let rest = &html[at + open.len()..];
            &rest[..rest.find('"').expect("the attribute's end")]
        })
        .collect()
}

/// The source maps of the pages of `files`, each by its page (D180 to
/// D184), held to what they map: each page has its map beside it, valid
/// against the published schema; every element of a map whose stable ID
/// knows every segment is an element of its page, and every ID of the page
/// is an element's, or a part the writer adds to one (`<id>-<part>`,
/// `<id>.remove`), or the writer's own (`ui-root`, `ui-live`); every node
/// is an instance of `model`, every span the model's span of its node; the
/// map's nodes are its elements' nodes, each once, and their components and
/// the calls of every element are components and uses the map lists; and
/// the map's actions are the submissions and presses of the page's live
/// program, one each.
pub fn assert_sourcemaps(
    files: &[spec_protocol::WrittenFile],
    model: &Model,
) -> Vec<(String, serde_json::Value)> {
    use std::collections::BTreeSet;
    let schema = sourcemap_schema();
    let validator = jsonschema::draft202012::new(&schema).expect("a valid JSON Schema");
    let text = |path: &str| -> &str {
        files
            .iter()
            .find(|f| f.path() == path)
            .unwrap_or_else(|| panic!("no {path}"))
            .text()
            .expect("a text file")
    };
    let mut out = Vec::new();
    for page in files
        .iter()
        .map(|f| f.path())
        .filter(|p| p.ends_with(".html"))
    {
        let file = ui_web::sourcemap::file_of(page);
        let map: serde_json::Value =
            serde_json::from_str(text(&file)).unwrap_or_else(|e| panic!("{file} is JSON: {e}"));
        let errors: Vec<String> = validator
            .iter_errors(&map)
            .map(|e| format!("{e} at {}", e.instance_path()))
            .collect();
        assert!(errors.is_empty(), "{file} against its schema: {errors:#?}");
        assert_eq!(map["page"]["file"], page, "{file}");
        let html = text(page);
        let ids: BTreeSet<&str> = html_ids(html).into_iter().collect();
        let elements = map["elements"].as_array().expect("the elements");
        let known: BTreeSet<&str> = elements
            .iter()
            .map(|e| e["id"].as_str().expect("an ID"))
            .filter(|id| !id.split('.').any(|s| s == "*"))
            .collect();
        for id in &known {
            assert!(
                ids.contains(id),
                "{file}: the element {id} is no element of {page}"
            );
        }
        for id in &ids {
            let part = known.iter().any(|k| {
                id.strip_prefix(k)
                    .is_some_and(|rest| rest.starts_with('-') || rest == ".remove")
            });
            assert!(
                known.contains(id) || part || ["ui-root", "ui-live"].contains(id),
                "{file}: the ID {id} of {page} is no element of its map and no part of one"
            );
        }
        let mut nodes: Vec<&serde_json::Value> = Vec::new();
        let components = map["components"].as_array().expect("the components");
        let declared: BTreeSet<&str> = components
            .iter()
            .filter_map(|c| c["node"].as_str())
            .collect();
        let uses: BTreeSet<&str> = components
            .iter()
            .flat_map(|c| c["uses"].as_array().expect("the uses"))
            .filter_map(|u| u["node"].as_str())
            .collect();
        for c in components {
            nodes.push(c);
            nodes.extend(c["uses"].as_array().expect("the uses"));
        }
        let table = map["nodes"].as_array().expect("the nodes");
        let written: BTreeSet<&str> = table
            .iter()
            .map(|n| n["node"].as_str().expect("a node"))
            .collect();
        assert_eq!(written.len(), table.len(), "{file}: each node once");
        for n in table {
            nodes.push(n);
            nodes.extend(n["bindings"].as_array().expect("the bindings"));
            if let Some(c) = n["component"].as_str() {
                assert!(
                    declared.contains(c),
                    "{file}: {c} is no component of the map"
                );
            }
        }
        for e in elements {
            match e["node"].as_str() {
                Some(node) => {
                    assert!(
                        written.contains(node),
                        "{file}: {node} is no node of the map"
                    );
                    assert!(e.get("span").is_none() && e.get("control").is_none(), "{e}");
                }
                None => assert!(e.get("control").is_some(), "{file}: {e}"),
            }
            for call in e["calls"].as_array().expect("the calls") {
                let call = call.as_str().expect("a node");
                assert!(
                    uses.contains(call),
                    "{file}: the call {call} is no use of the map"
                );
            }
        }
        assert_eq!(
            written,
            elements.iter().filter_map(|e| e["node"].as_str()).collect(),
            "{file}: the nodes are those of the elements"
        );
        nodes.extend(map["actions"].as_array().expect("the actions"));
        nodes.push(&map["page"]);
        for n in nodes {
            let Some(node) = n["node"].as_str() else {
                continue;
            };
            let name = node.strip_prefix("instance:").expect("an instance");
            assert!(
                model.instances.iter().any(|i| i.name == name),
                "{file}: {node} is no instance of the model"
            );
            if let Some(span) = n.get("span") {
                let s = &model.spans[node];
                assert_eq!(
                    span,
                    &serde_json::json!({ "file": s.file, "start": s.start, "end": s.end }),
                    "{file}: the span of {node}"
                );
            }
        }
        let live: serde_json::Value = html
            .split("<script type=\"application/json\" id=\"ui-live\">")
            .nth(1)
            .and_then(|r| r.split("</script>").next())
            .map(|l| serde_json::from_str(l).expect("the live program is JSON"))
            .unwrap_or_default();
        let sent = live["bindings"]
            .as_array()
            .into_iter()
            .flatten()
            .map(|b| usize::from(b.get("submit").is_some()) + usize::from(b.get("press").is_some()))
            .sum::<usize>();
        assert_eq!(
            map["actions"].as_array().expect("the actions").len(),
            sent,
            "{file}: one action per submission and press"
        );
        out.push((page.to_string(), map));
    }
    out
}

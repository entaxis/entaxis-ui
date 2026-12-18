//! The source map of a page read from JSX (records/console-design.md D180 to
//! D184), from the reader `jsx` to the writer `ui-web` as `spec read` and
//! `spec build` chain them: the console's screens and the kit read into
//! units, checked with `.model/`, the console's page and transport and
//! spec's todo-docker service, and written on that service's route table.
//!
//! - The map of the screens as read is the golden map of todo-docker's
//!   console (writers/ui-web/tests/golden/todo-docker/index.sourcemap.json).
//! - Every node of the map has the reader's provenance: the bytes of the
//!   JSX it was read from, an element's from its start tag on, a call's
//!   from the tag of the component it calls.
//! - An edit of one screen leaves the stable ID of every element as it was
//!   (D181), while the reader's names of the nodes after it in that screen
//!   and the indices of the live program's bindings move.

#[path = "../../ui-web/tests/common/mod.rs"]
mod common;

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use serde_json::Value;
use spec_check::{SourceFile, check_sources};
use spec_protocol::{File, Model, ReaderAnswer, ReaderRequest, WrittenFile};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The files of `dir` that end with `ext`, sorted, as `dir/<name>`.
fn files(dir: &str, ext: &str) -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(root().join(dir))
        .unwrap_or_else(|e| panic!("{dir}: {e}"))
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(ext) && n != ".spec")
        .map(|n| format!("{dir}/{n}"))
        .collect();
    names.sort();
    names
}

/// The checked model of the sources `names`, then the units `units`, each
/// named `<dir>/<path>`.
fn checked(names: &[String], units: &[(&str, &[File])]) -> Model {
    let mut sources: Vec<SourceFile> = names
        .iter()
        .map(|name| SourceFile {
            text: text(name),
            name: name.clone(),
        })
        .collect();
    for (dir, files) in units {
        sources.extend(files.iter().map(|u| SourceFile {
            name: format!("{dir}/{}", u.path),
            text: u.text.clone(),
        }));
    }
    let checked = check_sources(&sources);
    checked
        .model
        .unwrap_or_else(|| panic!("the sources check: {:#?}", checked.diagnostics))
}

/// The answer of the reader `jsx` to the `.jsx` files of `dir`, each text
/// through `edit`, read into `package` with the model of the `--with`
/// sources `with` (spec docs/plugins.md §6.5): no diagnostic.
fn read(
    dir: &str,
    package: &str,
    with: &[&str],
    edit: &dyn Fn(&str, String) -> String,
) -> ReaderAnswer {
    let inputs = files(dir, ".jsx")
        .into_iter()
        .map(|path| File {
            text: edit(&path, text(&path)),
            path,
        })
        .collect();
    let mut request = ReaderRequest::of_version(spec_ui::PROTOCOL, "jsx", inputs);
    request.options.insert("package".into(), package.into());
    let mut names = Vec::new();
    for w in with {
        if w.ends_with(".spec") {
            names.push(w.to_string());
        } else {
            names.extend(files(w, ".spec"));
        }
    }
    request.model = Some(checked(&names, &[]));
    let answer = ui_reader::read(&request);
    assert_eq!(answer.diagnostics, vec![], "{dir}");
    answer
}

/// The kit as the reader reads it from `kit/` (records/console-design.md
/// §3.6).
fn kit() -> ReaderAnswer {
    read("kit", "ui::kit", &[".model"], &|_, t| t)
}

/// The console's screens as the reader reads them, each text through
/// `edit`.
fn screens(edit: &dyn Fn(&str, String) -> String) -> ReaderAnswer {
    read(
        "console/screens",
        "ui::console",
        &[".model", "console/console.spec", "writers/fixtures/kit"],
        edit,
    )
}

/// The console's build over spec's todo-docker service from the read
/// screens and kit, the units named where the fixtures hold them, written on
/// the service's default route table: the model and the files.
fn console(screens: &ReaderAnswer, kit: &ReaderAnswer) -> (Model, Vec<WrittenFile>) {
    let mut names = files(".model", ".spec");
    names.extend([
        "console/page.spec".to_string(),
        "console/console.spec".to_string(),
        "writers/fixtures/todo-docker/todo.spec".to_string(),
    ]);
    let model = checked(
        &names,
        &[
            ("writers/fixtures/console", &screens.units),
            ("writers/fixtures/kit", &kit.units),
        ],
    );
    let options = ui_web::Options {
        routes: Some(common::table(
            &[
                "writers/fixtures/todo-docker/build.spec",
                "writers/fixtures/todo-docker/routes.spec",
            ],
            "todo",
            &[],
        )),
        ..ui_web::Options::default()
    };
    let files = ui_web::render_with(&model, &options)
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    (model, files)
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The live program's bindings of `index.html`.
fn bindings(files: &[WrittenFile]) -> Vec<Value> {
    let html = file(files, "index.html");
    let live = html
        .split("<script type=\"application/json\" id=\"ui-live\">")
        .nth(1)
        .and_then(|r| r.split("</script>").next())
        .expect("the live program");
    let live: Value = serde_json::from_str(live).expect("JSON");
    live["bindings"].as_array().expect("the bindings").clone()
}

/// The elements of a map: each stable ID with its node and the calls it is
/// written through, the innermost first, joined by spaces.
fn elements(map: &Value) -> Vec<(String, String)> {
    map["elements"]
        .as_array()
        .expect("the elements")
        .iter()
        .map(|e| {
            let mut nodes = vec![e["node"].as_str().expect("a node")];
            nodes.extend(
                e["calls"]
                    .as_array()
                    .expect("the calls")
                    .iter()
                    .map(|c| c.as_str().expect("a call")),
            );
            (
                e["id"].as_str().expect("an ID").to_string(),
                nodes.join(" "),
            )
        })
        .collect()
}

#[test]
fn the_map_of_the_read_screens_is_the_golden_map_of_the_console() {
    let (model, files) = console(&screens(&|_, t| t), &kit());
    common::assert_sourcemaps(&files, &model);
    let golden = text("writers/ui-web/tests/golden/todo-docker/index.sourcemap.json");
    assert!(
        file(&files, "index.sourcemap.json") == golden,
        "the map of the read screens differs from the golden map of todo-docker's console"
    );
}

/// Every node of the map has the reader's provenance, by its node id, and
/// the input's bytes there are what the node was read from: an element's
/// and a call's start with `<`, a call's with the tag of the component it
/// calls; and every input lies in `console/screens/` or `kit/`.
#[test]
fn every_node_of_the_map_has_the_reader_s_provenance() {
    let (screens, kit) = (screens(&|_, t| t), kit());
    let (model, files) = console(&screens, &kit);
    let maps = common::assert_sourcemaps(&files, &model);
    let map = &maps[0].1;
    let provenance: BTreeMap<&str, &spec_protocol::Location> = screens
        .provenance
        .iter()
        .chain(&kit.provenance)
        .map(|p| (p.node.as_str(), &p.source))
        .collect();
    let read = |node: &str| -> String {
        let at = provenance
            .get(node)
            .unwrap_or_else(|| panic!("no provenance of {node}"));
        assert!(
            at.file.starts_with("console/screens/") || at.file.starts_with("kit/"),
            "{node}: {}",
            at.file
        );
        let bytes = text(&at.file).into_bytes();
        let (start, end) = (at.start.expect("a start"), at.end.expect("an end"));
        String::from_utf8(bytes[start as usize..end as usize].to_vec()).expect("UTF-8")
    };
    let components: BTreeMap<&str, &str> = map["components"]
        .as_array()
        .expect("the components")
        .iter()
        .flat_map(|c| {
            let symbol = c["symbol"].as_str().expect("a symbol");
            c["uses"]
                .as_array()
                .expect("the uses")
                .iter()
                .filter_map(move |u| {
                    u["in"]
                        .as_str()
                        .map(|_| (u["node"].as_str().expect("a node"), symbol))
                })
        })
        .collect();
    let mut calls = 0;
    for e in map["elements"].as_array().expect("the elements") {
        let node = e["node"].as_str().expect("a node");
        assert!(read(node).starts_with('<'), "{node}: {}", read(node));
        for call in e["calls"].as_array().expect("the calls") {
            let call = call.as_str().expect("a call");
            let symbol = components[call];
            let source = read(call);
            assert!(
                source.starts_with(&format!("<{symbol}")),
                "{call} calls {symbol}: {source}"
            );
            calls += 1;
        }
    }
    // A binding's provenance is its expression between the braces.
    for n in map["nodes"].as_array().expect("the nodes") {
        for b in n["bindings"].as_array().expect("the bindings") {
            let source = read(b["node"].as_str().expect("a binding's node"));
            assert_eq!(Some(source.as_str()), b["expression"].as_str(), "{b}");
        }
    }
    assert!(calls > 0);
    for a in map["actions"].as_array().expect("the actions") {
        let source = read(a["node"].as_str().expect("the event binding"));
        assert!(source.starts_with("onSubmit="), "{source}");
    }
}

/// An edit of one screen leaves every element's stable ID as it was (D181):
/// a paragraph more at the top of an instance's card moves the reader's
/// names of every later node of InstanceView (`instanceView_n<k>`), here
/// the calls of kit components the card's elements are written through,
/// and the indices of every later binding of the live program, whose
/// `data-ui` the page's elements carry; the map holds every ID it held,
/// each with the same element, and the new paragraph's alone besides.
#[test]
fn an_edit_of_one_screen_leaves_every_stable_id_as_it_was() {
    let kit = kit();
    let (_, before) = console(&screens(&|_, t| t), &kit);
    let edited = screens(&|path, t| {
        if path.ends_with("/InstanceView.jsx") {
            let from = "<Card id=\"instance\">\n";
            assert!(t.contains(from), "{path} holds {from}");
            t.replacen(
                from,
                "<Card id=\"instance\">\n  <Paragraph id=\"note\">{instance.name}</Paragraph>\n",
                1,
            )
        } else {
            t
        }
    });
    let (model, after) = console(&edited, &kit);
    common::assert_sourcemaps(&after, &model);
    let map = |files: &[WrittenFile]| -> Value {
        serde_json::from_str(file(files, "index.sourcemap.json")).expect("JSON")
    };
    let (a, b) = (elements(&map(&before)), elements(&map(&after)));
    let kept: BTreeMap<&str, &str> = b.iter().map(|(id, n)| (id.as_str(), n.as_str())).collect();
    let mut moved = 0;
    for (id, node) in &a {
        let now = kept
            .get(id.as_str())
            .unwrap_or_else(|| panic!("the edit lost the stable ID {id}"));
        if now != node {
            let (n, m) = (node.split(' '), now.split(' '));
            assert_eq!(node.split(' ').count(), now.split(' ').count(), "{id}");
            for (n, m) in n.zip(m).filter(|(n, m)| n != m) {
                assert!(n.contains("::instanceView_n"), "{id}: {n} became {m}");
            }
            moved += 1;
        }
    }
    assert!(moved > 0, "the reader's names after the edit move");
    let added: Vec<&str> = b
        .iter()
        .map(|(id, _)| id.as_str())
        .filter(|id| !a.iter().any(|(k, _)| k == id))
        .collect();
    assert!(!added.is_empty());
    assert!(
        added.iter().all(|id| id.ends_with(".instance.note")),
        "{added:?}"
    );
    let (x, y) = (bindings(&before), bindings(&after));
    assert!(x.len() < y.len());
    assert!(
        x.iter().zip(&y).any(|(p, q)| p != q),
        "the bindings after the edit take other indices"
    );
}

/// A page the writer refuses is written with no map: nothing is written.
#[test]
fn a_refused_page_writes_no_map() {
    let (screens, kit) = (screens(&|_, t| t), kit());
    let mut names = files(".model", ".spec");
    names.extend([
        "console/page.spec".to_string(),
        "console/console.spec".to_string(),
        "writers/fixtures/todo-demo/todo.spec".to_string(),
    ]);
    let model = checked(
        &names,
        &[
            ("writers/fixtures/console", &screens.units),
            ("writers/fixtures/kit", &kit.units),
        ],
    );
    let answer = ui_web::write(&spec_protocol::WriterRequest::new("ui-web", model));
    assert!(answer.files.is_empty(), "{:?}", answer.files);
    assert_eq!(answer.diagnostics.len(), 1);
}

//! The reader's names resolved against a `spec-model/2` model
//! (records/spec-0.3.md): a request of the draft `spec-plugin/4` that the
//! schema `reader-request` holds valid (`spec_protocol::v4::schemas`), read
//! by `ui_reader::v4`; and the same component against a `spec 0.1` model and
//! against its embedding into `spec-model/2` by spec's own `embed`, which
//! must answer alike.

mod common;

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::{TypeRef, Value, v2};
use spec_protocol::{File, ReaderAnswer, ReaderRequest, Severity};
use ui_reader::v4;

const SHELF: &str = "---
summary: A part while the shelf is open, one while its label is empty, one while its count is its total.
args:
  shelf: Shelf
---
<Column id=\"shelf\">
  <If test={shelf.state == Open}>
    <Column id=\"open\" />
  </If>
  <If test={shelf.label == \"\"}>
    <Column id=\"unlabelled\" />
  </If>
  <If test={shelf.count == shelf.total}>
    <Column id=\"full\" />
  </If>
</Column>
";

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

fn named(name: &str) -> Json {
    json!({"kind": "named", "name": name})
}

/// A shelf with a label, a state of an enum and a count of the alias
/// `Natural` of `Int`, as `spec-model/2` declares them.
fn shelf_model() -> Json {
    json!({
        "version": "spec-model/2",
        "types": [
            {"name": "Natural", "kind": "alias", "base": named("Int"), "natural": true},
            {"name": "ShelfState", "kind": "enum", "members": [{"name": "Open"}, {"name": "Closed"}]},
            {"name": "Shelf", "kind": "struct", "fields": [
                {"name": "label", "type": named("String")},
                {"name": "state", "type": named("ShelfState")},
                {"name": "count", "type": named("Natural")},
                {"name": "total", "type": named("Int")}
            ]}
        ]
    })
}

fn request(text: &str, model: Json) -> Json {
    json!({
        "protocol": "spec-plugin/4",
        "contribution": "reader",
        "plugin": "jsx",
        "options": {"package": "app"},
        "inputs": [{"path": "screens/Shelf.jsx", "text": text}],
        "model": model
    })
}

fn errors(answer: &ReaderAnswer) -> Vec<String> {
    answer
        .diagnostics
        .iter()
        .filter(|d| d.severity == Severity::Error)
        .map(|d| d.message.clone())
        .collect()
}

fn read4(doc: &Json) -> ReaderAnswer {
    assert_valid("reader-request", doc);
    let request = v4::ReaderRequest::from_json(&doc.to_string()).expect("a /4 reader request");
    v4::read(&request)
}

#[test]
fn a_minimal_request_resolves_against_model2() {
    let answer = read4(&request(SHELF, shelf_model()));
    assert_eq!(answer.protocol, "spec-plugin/4");
    assert_eq!(errors(&answer), Vec::<String>::new());
    assert_eq!(answer.units.len(), 1);
}

#[test]
fn model2_names_are_held_as_in_model1() {
    let cases = [
        (
            "shelf.state == Open",
            "shelf.state == Ajar",
            "`Ajar` is no member of ShelfState",
        ),
        (
            "shelf.label ==",
            "shelf.title ==",
            "`Shelf` has no field `title`",
        ),
        (
            "shelf.count == shelf.total",
            "shelf.count == shelf.label",
            "values of different kinds are unequal",
        ),
    ];
    for (from, to, expected) in cases {
        let answer = read4(&request(&SHELF.replace(from, to), shelf_model()));
        let found = errors(&answer);
        assert!(
            found.iter().any(|m| m.contains(expected)),
            "{to}: expected `{expected}` in {found:#?}"
        );
        assert!(answer.units.is_empty(), "{to}: an error writes nothing");
    }
}

#[test]
fn requests_of_another_form_are_refused() {
    let mut other = request(SHELF, shelf_model());
    other["protocol"] = json!("spec-plugin/2");
    assert!(v4::ReaderRequest::from_json(&other.to_string()).is_err());
    let mut extra = request(SHELF, shelf_model());
    extra["schemas"] = json!({});
    assert!(v4::ReaderRequest::from_json(&extra.to_string()).is_err());
    let mut v1 = request(SHELF, shelf_model());
    v1["model"]["version"] = json!("spec-model/1");
    assert!(v4::ReaderRequest::from_json(&v1.to_string()).is_err());
}

/// The type, the name and the fields of an instance as written.
type DraftInstance = (String, String, Vec<(String, String)>);

/// The instances of a `spec 0.3` unit, in its order.
fn draft_instances(unit: &str) -> Vec<DraftInstance> {
    let mut out: Vec<DraftInstance> = Vec::new();
    for line in unit.lines() {
        if let Some((ty, name)) = line.strip_suffix(" {").and_then(|l| l.split_once(' ')) {
            out.push((ty.into(), name.into(), Vec::new()));
        } else if let Some((k, v)) = line
            .strip_prefix("    ")
            .and_then(|l| l.strip_suffix(';'))
            .and_then(|l| l.split_once(": "))
        {
            let (_, _, fields) = out.last_mut().expect("an open instance");
            fields.push((k.into(), v.into()));
        }
    }
    out
}

/// A `spec 0.3` value names an enum member by its declaring type, and only
/// a field of an enum holds one. The declared types of `model` decide which
/// fields those are, so a field the reader writes cannot be left out.
/// Counts the members held.
fn hold_enum_members(model: &v2::Model, answer: &ReaderAnswer) -> usize {
    let enums = || model.types.iter().filter(|t| t.kind == v2::TypeKind::Enum);
    let mut members = 0;
    for unit in &answer.units {
        for (ty, name, fields) in draft_instances(&unit.text) {
            let declared = model
                .types
                .iter()
                .find(|t| t.name == format!("ui::{ty}"))
                .unwrap_or_else(|| panic!("{name}: no type ui::{ty}"));
            for (field, value) in fields {
                let at = format!("{}: {name}.{field}: {value}", unit.path);
                let kind = declared
                    .fields
                    .iter()
                    .find(|f| f.name == field)
                    .unwrap_or_else(|| panic!("{at}: no such field"));
                let mut named = vec![&kind.ty];
                while let Some(TypeRef::Named { args, .. }) = named.last()
                    && let [arg] = &args[..]
                {
                    named.push(arg);
                }
                let closed = named.iter().find_map(|t| match t {
                    TypeRef::Named { name, .. } => enums().find(|e| &e.name == name),
                    _ => None,
                });
                match closed {
                    Some(closed) => {
                        let member = value
                            .strip_prefix(&format!("{}.", closed.name))
                            .unwrap_or_else(|| panic!("{at}: names no member of {}", closed.name));
                        assert!(closed.members.iter().any(|m| m.name == member), "{at}");
                        members += 1;
                    }
                    None => assert!(
                        !enums().any(|e| value.starts_with(&format!("{}.", e.name))),
                        "{at}"
                    ),
                }
            }
        }
    }
    members
}

/// A draft answer names its package and all uses in the target grammar.
/// Preserve each declaration's identity and every coverage range.
fn same_units(old: &ReaderAnswer, draft: &ReaderAnswer, package: &str) {
    assert_eq!(draft.units.len(), old.units.len());
    assert_eq!(draft.provenance, old.provenance);
    assert_eq!(draft.coverage, old.coverage);
    for (before, after) in old.units.iter().zip(&draft.units) {
        assert_eq!(after.path, before.path);
        assert!(before.text.starts_with("spec 0.1\n"));
        assert!(
            after
                .text
                .starts_with(&format!("spec 0.3\n\npackage {package};\n\nuse ui;")),
            "{}",
            after.path
        );
        assert!(after.text.contains("Component "), "{}", after.path);
        for at in draft
            .provenance
            .iter()
            .filter(|at| at.unit == after.path && !at.node.contains('/'))
        {
            let name = at.node.rsplit("::").next().unwrap();
            assert!(
                after
                    .text
                    .lines()
                    .any(|l| l.ends_with(&format!(" {name} {{"))),
                "{}",
                at.node
            );
        }
    }
}

/// The same component and type in `spec 0.1`, read over `/2` with the
/// checked model and over `/4` with its embedding: the same answer. The
/// inline enum becomes the lifted enum `Shelf.state` (G6) and `Text`
/// becomes `String`; the names resolve alike.
#[test]
fn an_embedded_model_answers_as_its_model1() {
    let source = "spec 0.1\n\ntype Shelf {\n    label : Text = \"\"\n    state : Open | Closed = Open\n    count : Natural = 0\n    total : Natural = 0\n}\n";
    let checked = check_sources(&[SourceFile {
        name: "shelf.spec".into(),
        text: source.into(),
    }]);
    let m1 = checked.model.expect("the unit checks");
    let m2 = v2::embed(&m1).expect("the unit embeds");
    for (text, refused) in [
        (SHELF.to_string(), false),
        (SHELF.replace("== Open", "== Ajar"), true),
    ] {
        let v1_request: ReaderRequest = serde_json::from_value(json!({
            "protocol": "spec-plugin/2",
            "contribution": "reader",
            "plugin": "jsx",
            "options": {"package": "app"},
            "inputs": [{"path": "screens/Shelf.jsx", "text": text}],
            "model": serde_json::to_value(&m1).expect("JSON")
        }))
        .expect("a /2 reader request");
        let v1 = ui_reader::read(&v1_request);
        let v2 = read4(&request(&text, serde_json::to_value(&m2).expect("JSON")));
        // A message names the lifted enum where spec-model/1 wrote the inline one.
        // The coverage refusal carries the same message as its diagnostic.
        let mut v2 = v2;
        if refused {
            assert_eq!(v2.coverage.entries.len(), 1);
            let reason = v2.coverage.entries[0].reason.as_ref().unwrap();
            assert_eq!(errors(&v2), [format!("member: {reason}")]);
            v2.coverage.entries[0].reason = Some(reason.replace("Shelf.state", "Open | Closed"));
        }
        same_units(&v1, &v2, "app");
        let lifted: Vec<String> = errors(&v2)
            .iter()
            .map(|m| m.replace("Shelf.state", "Open | Closed"))
            .collect();
        assert_eq!(lifted, errors(&v1));
        assert_eq!(errors(&v1).is_empty(), !refused, "{:#?}", errors(&v1));
        assert_eq!(v1.units.is_empty(), refused);
    }
}

/// A list a use leaves out has the default its type declares, in either
/// version of the model (records/console-design.md D198): the empty list of
/// the IR, or another. A type that declares none is refused by the use and
/// the list.
#[test]
fn a_list_left_out_has_the_default_of_its_type() {
    let dir = "writers/fixtures/jsx/rings";
    let screen = common::text(&format!("{dir}/Rings.jsx"));
    let query = "<Query source=\"visitList\"";
    let text = screen.replace(query, &format!("{query} day={{count(parts)}}"));
    assert_ne!(text, screen);
    let (model, transport) = (format!("{dir}/model.spec"), format!("{dir}/transport.spec"));
    let mut request = common::request_with(
        vec![File {
            path: "screens/Rings.jsx".into(),
            text,
        }],
        &[
            "writers/fixtures/model-01",
            "writers/fixtures/kit",
            &model,
            &transport,
        ],
        "rings",
    );
    let day = Value::Text {
        value: "day".into(),
    };
    for (default, expected) in [
        (
            Some(vec![]),
            Some("argument: the use `visitList` has no field `day`; its fields are none"),
        ),
        (Some(vec![day]), None),
        (
            None,
            Some(
                "source: the ui::HttpUse `visitList` has neither a value nor a default for its \
                 list `fields`",
            ),
        ),
    ] {
        let model = request.model.as_mut().expect("a model");
        let fields = model
            .types
            .iter_mut()
            .find(|t| t.name == "ui::HttpUse")
            .and_then(|t| t.fields.iter_mut().find(|f| f.name == "fields"))
            .expect("the field");
        fields.default = default.map(|items| Value::List { items });
        let embedded = v4::ReaderRequest {
            protocol: v4::PROTOCOL.into(),
            contribution: "reader".into(),
            plugin: "jsx".into(),
            options: request.options.clone(),
            inputs: request.inputs.clone(),
            model: Some(v2::embed(model).expect("the sources embed")),
        };
        for answer in [ui_reader::read(&request), v4::read(&embedded)] {
            let found = errors(&answer);
            assert_eq!(found.first().map(String::as_str), expected, "{found:#?}");
        }
    }
}

/// A use of a `spec 0.3` unit has the default the active `ui` declares for the
/// list it leaves out (D198): the checker of `spec 0.3` gives the reader a
/// literal, as `embed` does.
#[test]
fn a_list_left_out_of_a_spec_0_3_use_has_the_default_of_its_type() {
    let screen = "---\n\
summary: The visits of a day.\n\
---\n\
<Stack id=\"days\">\n  \
<Query source=\"visitList\" as=\"visits\" day=\"monday\" httpMessage=\"HTTP {status}\" \
networkMessage=\"network: {reason}\" answerMessage=\"bad answer: {detail}\" \
inputMessage=\"bad input: {detail}\">\n    \
<Paragraph id=\"visits\">visits</Paragraph>\n  \
</Query>\n\
</Stack>\n";
    let transport = "spec 0.3\n\nuse ui;\n\nHttpUse visitList {\n    name: \"visits\";\n    \
                     query: true;\n    opening: false;\n    answer: \"String\";\n}\n";
    let request = v4::ReaderRequest {
        protocol: v4::PROTOCOL.into(),
        contribution: "reader".into(),
        plugin: "jsx".into(),
        options: [("package".into(), "visits".into())].into(),
        inputs: vec![File {
            path: "screens/Visits.jsx".into(),
            text: screen.into(),
        }],
        model: Some(checked_draft_and(
            &[".model", "writers/fixtures/kit-03"],
            Some(SourceFile {
                name: "transport.spec".into(),
                text: transport.into(),
            }),
        )),
    };
    assert_eq!(
        errors(&v4::read(&request)),
        ["argument: the use `visitList` has no field `day`; its fields are none"]
    );
}

/// Every directory the reader's tests read (the kit, the console's screens
/// and the JSX fixtures), read over `/4` with its `--with` sources
/// checked and embedded into `spec-model/2` by spec's own `embed` (what
/// `spec model --v2` prints for them, the same digest), answers the
/// corresponding 0.3 units with identical component names and provenance in
/// an answer the schema `reader-answer` holds valid: every name the reader
/// resolves is found in the embedded model.
#[test]
fn every_reader_directory_reads_its_expected_units_over_an_embedded_model() {
    let dirs = [
        ("kit", "writers/fixtures/kit"),
        ("console/screens", "writers/fixtures/console"),
        ("writers/fixtures/jsx/document", "writers/fixtures/document"),
        ("writers/fixtures/jsx/editor", "writers/fixtures/editor"),
        ("writers/fixtures/jsx/figures", "writers/fixtures/figures"),
        ("writers/fixtures/jsx/labels", "writers/fixtures/labels"),
        ("writers/fixtures/jsx/links", "writers/fixtures/links"),
        (
            "writers/fixtures/jsx/livegraph",
            "writers/fixtures/livegraph",
        ),
        ("writers/fixtures/jsx/machine", "writers/fixtures/machine"),
        ("writers/fixtures/jsx/marks", "writers/fixtures/marks"),
        ("writers/fixtures/jsx/messages", "writers/fixtures/messages"),
        (
            "writers/fixtures/jsx/parameters",
            "writers/fixtures/parameters",
        ),
        ("writers/fixtures/jsx/report", "writers/fixtures/report"),
        ("writers/fixtures/jsx/scope", "writers/fixtures/scope"),
        ("writers/fixtures/jsx/stamp", "writers/fixtures/stamp"),
        ("writers/fixtures/jsx/studio", "writers/fixtures/studio"),
        ("writers/fixtures/jsx/tones", "writers/fixtures/tones"),
        ("writers/fixtures/jsx/trace", "writers/fixtures/trace"),
        (
            "writers/fixtures/jsx/workbench",
            "writers/fixtures/workbench",
        ),
    ];
    let mut members = 0;
    for (dir, fixtures) in dirs {
        let v1 = common::request(dir);
        let m1 = v1.model.as_ref().expect("a --with model");
        let m2 =
            v2::embed(m1).unwrap_or_else(|e| panic!("{dir}: the --with sources embed: {e:#?}"));
        let request = v4::ReaderRequest {
            protocol: v4::PROTOCOL.into(),
            contribution: "reader".into(),
            plugin: "jsx".into(),
            options: v1.options.clone(),
            inputs: v1.inputs.clone(),
            model: Some(m2),
        };
        let answer = v4::read(&request);
        assert_eq!(answer.diagnostics, vec![], "{dir}");
        assert_valid(
            "reader-answer",
            &serde_json::to_value(&answer).expect("JSON"),
        );
        let published = ui_reader::read(&v1);
        same_units(&published, &answer, common::package_of(dir));
        members += hold_enum_members(request.model.as_ref().unwrap(), &answer);
        common::assert_expected_units(
            &published,
            fixtures,
            &format!(
                "build/writers/model2-units/{}",
                fixtures.rsplit('/').next().expect("a name")
            ),
        );
    }
    assert_ne!(members, 0);
}

/// The model of `spec 0.3` sources, checked by themselves.
fn checked_draft(with: &[&str]) -> v2::Model {
    checked_draft_and(with, None)
}

/// The model of `spec 0.3` sources and the unit `unit`.
fn checked_draft_and(with: &[&str], unit: Option<SourceFile>) -> v2::Model {
    let sources: Vec<SourceFile> = common::sources(with)
        .into_iter()
        .map(|name| SourceFile {
            text: common::text(&name),
            name,
        })
        .chain(unit)
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<_> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .collect();
    assert!(errors.is_empty(), "{with:?}: {errors:#?}");
    checked
        .systems
        .unwrap_or_else(|| panic!("{with:?}: sources of spec 0.3 alone"))
}

/// The units of the console package (console/.spec) are what the draft reader
/// writes from the components of kit/ and console/screens over the package's
/// own model, byte for byte, and the whole package checks. So are the units of
/// the screens over systems of a model in Spec 0.3, whose arguments are
/// instances of those systems, the screen over a system that a service
/// answers, and the screens over the levels and the systems a model declares
/// (D235).
#[test]
fn the_console_package_holds_the_units_of_its_components() {
    const KIT: &str = "writers/fixtures/kit-03";
    const SCREENS: &str = "writers/fixtures/console-03";
    const COMPUTED: &str = "writers/fixtures/jsx/computed";
    const GAUGES: &str = "writers/fixtures/jsx/gauges";
    const LEVELS: &str = "writers/fixtures/jsx/levels";
    const KETTLES: &str = "writers/fixtures/jsx/kettles";
    const COUNTER: &str = "writers/fixtures/jsx/counter";
    for (dir, with, units) in [
        ("kit", &[".model"][..], KIT),
        (
            "console/screens",
            &[".model", "console/console.spec", KIT][..],
            SCREENS,
        ),
        (
            COMPUTED,
            &[
                ".model",
                KIT,
                "writers/fixtures/jsx/computed/model.spec",
                "writers/fixtures/jsx/computed/effort.spec",
                "writers/fixtures/jsx/computed/board.spec",
            ][..],
            "writers/fixtures/computed",
        ),
        (
            GAUGES,
            &[
                ".model",
                KIT,
                "writers/fixtures/jsx/gauges/program.spec",
                "writers/fixtures/jsx/gauges/transport.spec",
            ][..],
            "writers/fixtures/gauges",
        ),
        (
            LEVELS,
            &[".model", KIT, "writers/fixtures/jsx/levels/model.spec"][..],
            "writers/fixtures/levels",
        ),
        (
            KETTLES,
            &[".model", KIT, "writers/fixtures/jsx/levels/model.spec"][..],
            "writers/fixtures/kettles",
        ),
        (
            COUNTER,
            &[
                ".model",
                KIT,
                "writers/fixtures/jsx/levels/model.spec",
                "writers/fixtures/jsx/counter/drawing.spec",
            ][..],
            "writers/fixtures/counter",
        ),
    ] {
        let package = common::package_of(dir);
        let request = v4::ReaderRequest {
            protocol: v4::PROTOCOL.into(),
            contribution: "reader".into(),
            plugin: "jsx".into(),
            options: [("package".into(), package.into())].into(),
            inputs: common::active(dir),
            model: Some(checked_draft(with)),
        };
        let answer = v4::read(&request);
        assert_eq!(answer.diagnostics, vec![], "{dir}");
        assert_ne!(
            hold_enum_members(request.model.as_ref().unwrap(), &answer),
            0,
            "{dir}"
        );
        common::assert_expected_units(
            &answer,
            units,
            &format!("build/writers/draft-units/{}", package.replace("::", "-")),
        );
    }
    checked_draft(&[".model", "console", KIT, SCREENS]);
}

/// The first declaration, field, member or value of `old` that `new` lacks.
/// A declaration may grow and stand elsewhere; `seq` and places are no part
/// of what it says.
fn lost(old: &Json, new: &Json, at: &str) -> Option<String> {
    match (old, new) {
        (Json::Object(old), Json::Object(new)) => old
            .iter()
            .filter(|(key, _)| !matches!(key.as_str(), "seq" | "span" | "spans"))
            .find_map(|(key, value)| match new.get(key) {
                Some(kept) => lost(value, kept, &format!("{at}.{key}")),
                None => Some(format!("{at}.{key}")),
            }),
        (Json::Array(old), Json::Array(new)) => old.iter().enumerate().find_map(|(i, item)| {
            if let Some(name) = item.get("name") {
                let at = format!("{at}[{name}]");
                let mut losses = new
                    .iter()
                    .filter(|n| n.get("name") == Some(name))
                    .map(|kept| lost(item, kept, &at));
                let Some(first) = losses.next() else {
                    return Some(at);
                };
                return first.filter(|_| losses.all(|l| l.is_some()));
            }
            let kept = new.iter().any(|n| lost(item, n, at).is_none());
            (!kept).then(|| format!("{at}[{i}]"))
        }),
        _ => (old != new).then(|| at.to_owned()),
    }
}

/// Both directions of the upgrade (records/spec-0.3.md): the active package
/// holds every declaration of the frozen `spec 0.1` package as spec embeds
/// it, and projects to a `spec-model/1` with every one of the original, which
/// is what a writer of `spec-plugin/3` reads.
#[test]
fn the_active_package_keeps_every_frozen_declaration() {
    let frozen = common::model_of(&[
        "writers/fixtures/model-01",
        "writers/fixtures/console-01/console.spec",
    ])
    .without_locations();
    let active = checked_draft(&[".model", "console/console.spec"]).without_locations();
    let json = |m: Result<Json, serde_json::Error>| m.expect("a model as JSON");
    let embedded = v2::embed(&frozen).expect("the frozen package embeds");
    assert_eq!(
        lost(
            &json(serde_json::to_value(embedded.without_locations())),
            &json(serde_json::to_value(&active)),
            "model"
        ),
        None
    );
    let projected = v2::project(&active).expect("the active package projects");
    assert_eq!(
        lost(
            &json(serde_json::to_value(&frozen)),
            &json(serde_json::to_value(projected.without_locations())),
            "model"
        ),
        None
    );
}

/// Root references in the checked context have no package in their model
/// identity. Only the draft source has to spell that distinction (D73).
/// Check the same JSX against both arrangements of the declarations.
#[test]
fn the_draft_names_only_resolved_root_instances_explicitly() {
    let dir = "console/screens";
    let mut previous = common::request(dir);
    for root in [false, true] {
        let sources: Vec<_> = common::sources(common::with_of(dir))
            .into_iter()
            .map(|name| {
                let mut text = common::text(&name);
                if root
                    && (name == "writers/fixtures/console-01/console.spec"
                        || name == "writers/fixtures/kit/Stack.spec")
                {
                    text = text
                        .replace("package ui::console\n", "")
                        .replace("package ui::kit\n", "");
                }
                SourceFile { name, text }
            })
            .collect();
        let checked = check_sources(&sources);
        previous.model = Some(
            checked
                .model
                .unwrap_or_else(|| panic!("{:#?}", checked.diagnostics)),
        );
        let mut request = spec_protocol::v4::ReaderRequest::new("jsx", previous.inputs.clone());
        request.options = previous.options.clone();
        request.model = Some(v2::embed(previous.model.as_ref().unwrap()).unwrap());
        let published = ui_reader::read(&previous);
        let draft = read4(&serde_json::to_value(&request).unwrap());
        assert!(errors(&draft).is_empty(), "{:?}", errors(&draft));
        assert!(errors(&published).is_empty(), "{:?}", errors(&published));
        same_units(&published, &draft, common::package_of(dir));
        let rendered = |answer: &ReaderAnswer| {
            answer
                .units
                .iter()
                .map(|u| u.text.as_str())
                .collect::<String>()
        };
        let text = rendered(&draft);
        let old = rendered(&published);
        for (field, name) in [
            ("source", "instances"),
            ("action", "fireEvent"),
            ("component", "kitStack"),
        ] {
            let other = if field == "component" {
                "ui::kit::"
            } else {
                ""
            };
            let prefix = if root { "::" } else { other };
            assert!(
                text.contains(&format!("    {field}: {prefix}{name};")),
                "{field} root={root}"
            );
            assert!(old.contains(&format!(
                "    {field} = {}{name}\n",
                if root { "" } else { other }
            )));
        }
        assert!(text.contains("    component: ui::kit::kitPanel;"));
        assert!(!text.contains("component: ::kitPanel;"));
    }
}

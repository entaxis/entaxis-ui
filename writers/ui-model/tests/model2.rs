//! The service view of `spec-model/2` (records/spec-0.3.md), against the
//! draft schemas of `spec-plugin/4` (`spec_protocol::v4::schemas`): a
//! minimal model and lifecycle document that the schemas hold valid, and
//! the todo fixture's checked model embedded into `spec-model/2`, whose view
//! must equal its `spec-model/1` view.

use serde_json::{Value as Json, json};
use spec_check::{SourceFile, check_sources};
use spec_model::v2;
use spec_model::{Param, TypeRef, Value};
use ui_model::lifecycle::{Lifecycle, LifecycleError};
use ui_model::{
    MachineView, ModelVersion, Refusal, ServiceView, TransitionView, ViewError, service_view,
    service_view_v2,
};

const DOCKER: &str = include_str!("../../fixtures/todo-docker/todo.spec");

fn schema(stem: &str) -> Json {
    spec_protocol::v4::schemas()
        .into_iter()
        .find(|(s, _)| *s == stem)
        .unwrap_or_else(|| panic!("no schema {stem}"))
        .1
}

fn errors(stem: &str, doc: &Json) -> Vec<String> {
    let s = schema(stem);
    let validator = jsonschema::draft202012::new(&s).expect("a valid JSON Schema");
    validator
        .iter_errors(doc)
        .map(|e| format!("{} at {}", e, e.instance_path()))
        .collect()
}

fn assert_valid(stem: &str, doc: &Json) {
    let errors = errors(stem, doc);
    assert!(errors.is_empty(), "{stem}: {errors:#?}");
}

fn named(name: &str) -> Json {
    json!({"kind": "named", "name": name})
}

fn lit(value: Json) -> Json {
    json!({"kind": "lit", "value": value})
}

/// A door that opens and closes, refusing a close by a stranger: the
/// smallest model of a system with a lifecycle, a param, a state field, a
/// let, a command with a refusal set and an instance.
fn door() -> Json {
    json!({
        "version": "spec-model/2",
        "types": [
            {"name": "Phase", "kind": "enum", "members": [{"name": "Open"}, {"name": "Closed"}]},
            {"name": "DoorRefusal", "kind": "enum", "members": [{"name": "Stranger"}]},
            {"name": "Door.close.Result", "kind": "struct", "lifted": true,
             "fields": [{"name": "at", "type": named("String")}]}
        ],
        "systems": [{
            "name": "Door",
            "collection": "doors",
            "lifecycle": "phase",
            "params": [{"name": "owner", "type": named("String"), "level": "Door",
                        "default": lit(json!({"kind": "string", "value": "ann"}))}],
            "state": [
                {"name": "phase", "type": named("Phase"), "level": "Door",
                 "default": lit(json!({"kind": "member", "type": "Phase", "name": "Open"}))},
                {"name": "note", "type": named("String"), "level": "Door",
                 "default": lit(json!({"kind": "string", "value": ""}))}
            ],
            "lets": [{"name": "shut", "type": named("Bool"), "level": "Door",
                      "value": {"kind": "binary", "op": "eq",
                                "left": {"kind": "read", "root": "state", "path": "phase"},
                                "right": lit(json!({"kind": "member", "type": "Phase",
                                                    "name": "Closed"}))}}],
            "operations": [{
                "name": "close", "kind": "command", "level": "Door",
                "input": [{"name": "actor", "type": named("String")}],
                "returns": named("Door.close.Result"),
                "refusal_set": "DoorRefusal",
                "refuses": [{"reason": "Stranger"}]
            }]
        }],
        "instances": [{"name": "front", "type": "Door"}]
    })
}

fn door_lifecycle() -> Json {
    json!({"systems": [{
        "system": "Door", "field": "phase", "states": ["Open", "Closed"], "initial": "Open",
        "transitions": [{"from": "Open", "to": "Closed",
                         "operation": "system:Door/operation:close",
                         "outcome": "system:Door/operation:close/outcome:0"}]
    }]})
}

fn text(name: &str) -> TypeRef {
    TypeRef::named(name)
}

#[test]
fn a_lifecycle_document_reads_as_the_console_machine() {
    let doc = door_lifecycle();
    assert_valid("lifecycle", &doc);
    let lifecycle = Lifecycle::from_json(&doc.to_string()).expect("a lifecycle");
    let machine = lifecycle
        .system("Door")
        .expect("Door")
        .machine()
        .expect("a machine");
    assert_eq!(
        machine,
        MachineView {
            field: "phase".into(),
            states: vec!["Open".into(), "Closed".into()],
            initial: "Open".into(),
            transitions: vec![TransitionView {
                from: "Open".into(),
                to: "Closed".into(),
                event: "close".into(),
                refusal: None,
            }],
        }
    );

    // A key the schema does not name is refused by the schema and here.
    let mut extra = door_lifecycle();
    extra["systems"][0]["transitions"][0]["refusal"] = json!("Stranger");
    assert!(!errors("lifecycle", &extra).is_empty());
    assert!(matches!(
        Lifecycle::from_json(&extra.to_string()),
        Err(LifecycleError::Json(_))
    ));

    // The schema holds the form of a node id; the view holds it to its
    // system and its states to the states listed.
    let mut other = door_lifecycle();
    other["systems"][0]["transitions"][0]["operation"] = json!("system:Gate/operation:close");
    assert_valid("lifecycle", &other);
    let other = Lifecycle::from_json(&other.to_string()).expect("a lifecycle");
    assert!(matches!(
        other.systems[0].machine(),
        Err(LifecycleError::Node { .. })
    ));
    let mut ajar = door_lifecycle();
    ajar["systems"][0]["transitions"][0]["to"] = json!("Ajar");
    let ajar = Lifecycle::from_json(&ajar.to_string()).expect("a lifecycle");
    assert_eq!(
        ajar.systems[0].machine(),
        Err(LifecycleError::State {
            system: "Door".into(),
            state: "Ajar".into(),
        })
    );
}

#[test]
fn a_minimal_model2_gives_the_service_view() {
    let doc = door();
    assert_valid("spec-model", &doc);
    let model: v2::Model = serde_json::from_value(doc).expect("spec-model/2");
    let lifecycle = Lifecycle::from_json(&door_lifecycle().to_string()).expect("a lifecycle");
    let view = service_view_v2(&model, &lifecycle).expect("a service view");

    assert_eq!(view.closed_sets["Phase"], ["Open", "Closed"]);
    assert_eq!(view.closed_sets["DoorRefusal"], ["Stranger"]);
    assert_eq!(
        view.types.len(),
        1,
        "a lifted result struct is no record type"
    );
    let door = view.service_type("Door").expect("Door");
    assert_eq!(
        door.machine.as_ref().expect("a machine").transitions.len(),
        1
    );
    let fields: Vec<(&str, bool, bool)> = door
        .fields
        .iter()
        .map(|f| (f.name.as_str(), f.scope, f.derived))
        .collect();
    assert_eq!(
        fields,
        [
            ("owner", true, false),
            ("note", false, false),
            ("shut", false, true)
        ],
        "params, state but the lifecycle field, lets"
    );
    assert_eq!(
        door.field("owner").expect("owner").default,
        Some(Value::Text {
            value: "ann".into()
        })
    );
    let close = door.event("close").expect("close");
    assert_eq!(
        close.inputs,
        [Param {
            name: "actor".into(),
            ty: text("String")
        }]
    );
    assert_eq!(
        close.outputs,
        [Param {
            name: "at".into(),
            ty: text("String")
        }]
    );
    assert_eq!(
        close.refusal,
        Some(Refusal {
            set: Some("DoorRefusal".into()),
            members: vec!["Stranger".into()],
        })
    );
    assert_eq!(door.refusals, ["Stranger"]);
    assert_eq!(door.instances.len(), 1);
}

#[test]
fn what_the_view_cannot_present_is_refused_by_name() {
    let lifecycle = Lifecycle::from_json(&door_lifecycle().to_string()).expect("a lifecycle");

    let none = Lifecycle {
        systems: Vec::new(),
    };
    let model: v2::Model = serde_json::from_value(door()).expect("spec-model/2");
    let error = service_view_v2(&model, &none).unwrap_err();
    assert_eq!(
        error,
        ViewError::NoLifecycle {
            system: "Door".into()
        }
    );
    assert_eq!(error.code(), "no-lifecycle");

    let mut signed = door();
    signed["systems"][0]["state"][1] = json!({"name": "note", "type": named("Int"),
        "level": "Door", "default": lit(json!({"kind": "int", "value": -1}))});
    assert_valid("spec-model", &signed);
    let model: v2::Model = serde_json::from_value(signed).expect("spec-model/2");
    let error = service_view_v2(&model, &lifecycle).unwrap_err();
    assert_eq!(
        error,
        ViewError::Unsupported {
            node: "system:Door/state:note".into(),
            what: "its default is an Int".into(),
        }
    );
    assert_eq!(error.code(), "unsupported-construct");

    let mut payload = door();
    payload["types"][1]["members"][0]["payload"] = named("String");
    assert_valid("spec-model", &payload);
    let model: v2::Model = serde_json::from_value(payload).expect("spec-model/2");
    assert!(matches!(
        service_view_v2(&model, &lifecycle),
        Err(ViewError::Unsupported { .. })
    ));
}

/// Real data: the todo fixture's model, embedded into `spec-model/2` by
/// spec's own `embed`, is valid against the draft schema, and its view is
/// its `spec-model/1` view with `embed`'s one rename, `Text` to `String`.
/// `spec model --lifecycle` is not built yet, so the machine's transitions
/// are not compared: the stand-in document gives the states alone.
#[test]
fn the_embedded_todo_model_reads_as_its_v1_view() {
    let checked = check_sources(&[SourceFile {
        name: "todo.spec".into(),
        text: DOCKER.into(),
    }]);
    let m1 = checked.model.expect("the fixture checks");
    let v1 = service_view(&m1).expect("a v1 view");
    let m2 = v2::embed(&m1).expect("the fixture embeds");
    assert_valid("spec-model", &serde_json::to_value(&m2).expect("JSON"));

    let machine = v1
        .service_type("TodoTask")
        .and_then(|t| t.machine.clone())
        .expect("a machine");
    let stand_in = json!({"systems": [{
        "system": "TodoTask", "field": machine.field, "states": machine.states,
        "initial": machine.initial, "transitions": []
    }]});
    assert_valid("lifecycle", &stand_in);
    let lifecycle = Lifecycle::from_json(&stand_in.to_string()).expect("a lifecycle");
    let mut v2 = service_view_v2(&m2, &lifecycle).expect("a v2 view");

    // `embed` lifts the inline enum of the lifecycle field to the named enum
    // `TodoTask.state` (G6), a closed set of the v2 view.
    assert_eq!(
        v2.closed_sets.remove("TodoTask.state"),
        Some(machine.states.clone())
    );
    assert_eq!(renamed(without_transitions(v1)), without_transitions(v2));
}

fn without_transitions(mut view: ServiceView) -> ServiceView {
    for t in &mut view.types {
        if let Some(m) = &mut t.machine {
            m.transitions.clear();
        }
    }
    view
}

/// `view` with `embed`'s rename of the type `Text` to `String`, as a view of
/// `spec-model/2`.
fn renamed(mut view: ServiceView) -> ServiceView {
    assert_eq!(view.version, ModelVersion::V1);
    view.version = ModelVersion::V2;
    fn ty(t: &mut TypeRef) {
        if let TypeRef::Named { name, args } = t {
            if name == "Text" {
                *name = "String".into();
            }
            args.iter_mut().for_each(ty);
        }
    }
    for t in &mut view.types {
        for f in &mut t.fields {
            ty(&mut f.ty);
        }
        for e in &mut t.events {
            e.inputs.iter_mut().for_each(|p| ty(&mut p.ty));
            e.outputs.iter_mut().for_each(|p| ty(&mut p.ty));
        }
    }
    view
}

/// A default of `spec-model/2` as its `spec-model/1` value: a decimal as
/// the member named by its canonical numeral, a duration's seconds as
/// milliseconds; one that `spec-model/1` cannot hold is refused.
#[test]
fn a_decimal_and_a_duration_of_model2_read_as_their_model1_values() {
    let decimal = |v: &str| ui_model::value_v1(&v2::Value::Decimal { value: v.into() });
    let member = |n: &str| Ok(Value::Member { name: n.into() });
    assert_eq!(decimal("12.50"), member("12.5"));
    assert_eq!(decimal("7"), member("7.0"));
    assert_eq!(decimal("007.000"), member("7.0"));
    assert_eq!(
        decimal("9223372036.854775807"),
        member("9223372036.854775807")
    );
    for refused in ["-1.50", "0.0000000001", "9223372036.854775808"] {
        assert!(decimal(refused).is_err(), "{refused}");
    }
    let duration = |s: &str| ui_model::value_v1(&v2::Value::Duration { seconds: s.into() });
    let ms = |ms: u64| Ok(Value::Duration { ms });
    assert_eq!(duration("1.5"), ms(1500));
    assert_eq!(duration("7200"), ms(7_200_000));
    assert_eq!(duration("0.001"), ms(1));
    for refused in ["-1", "0.0005", "9223372036854775.808"] {
        assert!(duration(refused).is_err(), "{refused}");
    }
}

/// A served record of `spec 0.1` is a struct that keeps its collection
/// (`compat.collection`, spec w16-embed 6c0b98a): the view reads it as a
/// record type of its fields; which types are served, and on which paths,
/// is no part of the view (records/console-design.md D160). A lifecycle
/// that spec inferred (G11, the document's `inferred`) is the machine of a
/// system that names none, its field no plain field.
#[test]
fn a_served_struct_is_a_record_type_and_an_inferred_lifecycle_is_read() {
    let mut doc = door();
    doc["types"].as_array_mut().expect("types").push(
        json!({"name": "Visit", "kind": "struct", "compat": {"collection": "visits"},
                     "fields": [{"name": "at", "type": named("String")}]}),
    );
    doc["systems"][0]
        .as_object_mut()
        .expect("a system")
        .remove("lifecycle");
    assert_valid("spec-model", &doc);
    let model: v2::Model = serde_json::from_value(doc).expect("spec-model/2");
    let mut lifecycle = door_lifecycle();
    lifecycle["systems"][0]["inferred"] = json!(true);
    assert_valid("lifecycle", &lifecycle);
    let lifecycle = Lifecycle::from_json(&lifecycle.to_string()).expect("a lifecycle");
    assert!(lifecycle.systems[0].inferred);
    let view = service_view_v2(&model, &lifecycle).expect("a service view");
    let visit = view.service_type("Visit").expect("Visit");
    assert_eq!(
        visit.fields.len(),
        1,
        "a served struct is a record type of its fields"
    );
    assert!(visit.machine.is_none());
    let door = view.service_type("Door").expect("Door");
    assert_eq!(
        door.machine.as_ref().expect("the inferred machine").field,
        "phase"
    );
    assert!(
        door.field("phase").is_none(),
        "the lifecycle field is no plain field"
    );
}

/// Spec contracts §1 and systems/N §4.1. Octets project as their canonical
/// text. The protocol's empty secret marker cannot fill any v1 value.
#[test]
fn byte_text_and_masked_values_are_distinct() {
    let bytes = v2::Value::Octets {
        value: vec![0, 255],
    };
    assert_eq!(
        ui_model::value_v1(&bytes),
        Ok(Value::Text {
            value: "AP8".into()
        })
    );
    let masked = v2::Value::Secret {
        value: v2::Secret::new(vec![0, 255]),
    };
    let marker = serde_json::to_value(&masked).unwrap();
    assert_eq!(marker, json!({"kind":"secret"}));
    assert!(serde_json::from_value::<v2::Value>(marker).is_err());
    assert_eq!(ui_model::value_v1(&masked), Err("a Secret".into()));
    let list = v2::Value::List {
        items: vec![masked].into(),
    };
    assert_eq!(ui_model::value_v1(&list), Err("a Secret".into()));
}

//! The service view of the two todo fixtures, checked in-process by
//! spec-check from their `.spec` sources.

use spec_check::{SourceFile, check_sources};
use spec_model::{Assignment, Model, Param, TypeRef, Value};
use ui_model::{
    FieldView, Refusal, ServiceType, ServiceView, TransitionView, ViewError, service_view,
};

const DOCKER: &str = include_str!("../../fixtures/todo-docker/todo.spec");
const DEMO: &str = include_str!("../../fixtures/todo-demo/todo.spec");

fn model(text: &str) -> Model {
    let checked = check_sources(&[SourceFile {
        name: "todo.spec".into(),
        text: text.into(),
    }]);
    checked
        .model
        .unwrap_or_else(|| panic!("the fixture checks: {:#?}", checked.diagnostics))
}

fn view(text: &str) -> ServiceView {
    service_view(&model(text)).expect("a service view")
}

fn named(name: &str) -> TypeRef {
    TypeRef::named(name)
}

fn list_of(item: TypeRef) -> TypeRef {
    TypeRef::Named {
        name: "List".into(),
        args: vec![item],
    }
}

fn param(name: &str, ty: TypeRef) -> Param {
    Param {
        name: name.into(),
        ty,
    }
}

fn texts(items: &[&str]) -> Value {
    Value::List {
        items: items
            .iter()
            .map(|t| Value::Text {
                value: t.to_string(),
            })
            .collect(),
    }
}

fn field(name: &str, ty: TypeRef, scope: bool, derived: bool, default: Option<Value>) -> FieldView {
    FieldView {
        name: name.into(),
        ty,
        scope,
        derived,
        default,
    }
}

fn members(values: &[&str]) -> Vec<Assignment> {
    vec![Assignment {
        field: "members".into(),
        value: texts(values),
    }]
}

fn names<T>(items: &[T], name: impl Fn(&T) -> &str) -> Vec<&str> {
    items.iter().map(name).collect()
}

fn inputs(t: &ServiceType, event: &str) -> Vec<Param> {
    t.event(event)
        .unwrap_or_else(|| panic!("no event {event}"))
        .inputs
        .clone()
}

#[test]
fn docker_todo_task() {
    let view = view(DOCKER);
    // The library's `Api`, which the unit uses, is a record type of the
    // model like any other; it serves the others and has no collection.
    assert_eq!(
        names(&view.types, |t| t.name.as_str()),
        ["std::build::Api", "TodoTask"]
    );
    let api = view.service_type("std::build::Api").expect("Api");
    assert_eq!(api.package.as_deref(), Some("std::build"));
    assert_eq!(api.collection, None);
    assert_eq!(names(&api.instances, |i| i.name.as_str()), ["todoApi"]);
    let t = view.service_type("TodoTask").expect("TodoTask");
    assert_eq!(t.package, None);

    let machine = t.machine.as_ref().expect("a machine");
    assert_eq!(machine.field, "state");
    assert_eq!(machine.states, ["Absent", "Open", "Done", "Deleted"]);
    assert_eq!(machine.initial, "Absent");
    assert_eq!(machine.transitions.len(), 19);
    assert_eq!(
        machine.transitions[1],
        TransitionView {
            from: "Absent".into(),
            to: "Absent".into(),
            event: "add".into(),
            refusal: Some("NotMember".into()),
        }
    );
    let refused = machine.transitions.iter().filter(|t| t.refusal.is_some());
    assert_eq!(refused.count(), 13);

    assert_eq!(
        t.fields,
        [
            field(
                "members",
                list_of(named("Text")),
                true,
                false,
                Some(texts(&[]))
            ),
            field(
                "title",
                named("Text"),
                false,
                false,
                Some(Value::Text { value: "".into() })
            ),
            field(
                "version",
                named("Natural"),
                false,
                false,
                Some(Value::Nat { value: 0 })
            ),
            field("done", named("Bool"), false, true, None),
        ]
    );

    assert_eq!(
        names(&t.events, |e| e.name.as_str()),
        ["add", "rename", "complete", "reopen", "delete"]
    );
    let actor = || param("actor", named("Text"));
    let expected = || param("expectedVersion", named("Natural"));
    assert_eq!(inputs(t, "add"), [actor(), param("title", named("Text"))]);
    assert_eq!(
        inputs(t, "rename"),
        [actor(), expected(), param("title", named("Text"))]
    );
    for event in ["complete", "reopen", "delete"] {
        assert_eq!(inputs(t, event), [actor(), expected()], "{event}");
    }
    let refusal = Refusal {
        set: "EditRefusal".into(),
        members: vec!["NotMember".into(), "Stale".into(), "EmptyTitle".into()],
    };
    for event in &t.events {
        assert!(event.outputs.is_empty(), "{}", event.name);
        assert_eq!(event.refusal.as_ref(), Some(&refusal), "{}", event.name);
    }
    assert_eq!(t.refusals, ["NotMember", "Stale", "EmptyTitle"]);

    assert_eq!(
        names(&t.instances, |i| i.name.as_str()),
        ["milk", "bread", "eggs", "carolNotes"]
    );
    for name in ["milk", "bread", "eggs"] {
        let i = t.instance(name).expect(name);
        assert_eq!(i.values, members(&["alice", "bob"]), "{name}");
    }
    let carol = t.instance("carolNotes").expect("carolNotes");
    assert_eq!(carol.values, members(&["carol"]));
    assert_eq!(carol.value("members"), Some(&texts(&["carol"])));
    assert_eq!(carol.value("title"), None);

    // The unit declares `todoApi : Api {}`: the checker gives the type the
    // collection its name derives (docs/contracts.md §1, Service
    // collections), and the view keeps it.
    assert_eq!(t.collection.as_deref(), Some("todotasks"));
}

#[test]
fn demo_todo() {
    let view = view(DEMO);
    assert_eq!(names(&view.types, |t| t.name.as_str()), ["Todo"]);
    let t = view.service_type("Todo").expect("Todo");

    let machine = t.machine.as_ref().expect("a machine");
    assert_eq!(machine.field, "state");
    assert_eq!(machine.states, ["Absent", "Active", "Deleted"]);
    assert_eq!(machine.initial, "Absent");
    assert_eq!(machine.transitions.len(), 10);
    let refused = machine.transitions.iter().filter(|t| t.refusal.is_some());
    assert_eq!(refused.count(), 6);

    assert_eq!(
        t.fields,
        [
            field(
                "members",
                list_of(named("Text")),
                true,
                false,
                Some(texts(&[]))
            ),
            field(
                "title",
                named("Text"),
                false,
                false,
                Some(Value::Text { value: "".into() })
            ),
            field(
                "done",
                named("Bool"),
                false,
                false,
                Some(Value::Bool { value: false })
            ),
            field(
                "changes",
                named("Natural"),
                false,
                false,
                Some(Value::Nat { value: 0 })
            ),
        ]
    );

    assert_eq!(
        names(&t.events, |e| e.name.as_str()),
        ["create", "edit", "complete", "delete"]
    );
    let actor = || param("actor", named("Text"));
    assert_eq!(
        inputs(t, "create"),
        [actor(), param("title", named("Text"))]
    );
    assert_eq!(inputs(t, "edit"), [actor(), param("title", named("Text"))]);
    assert_eq!(
        inputs(t, "complete"),
        [actor(), param("done", named("Bool"))]
    );
    assert_eq!(inputs(t, "delete"), [actor()]);
    let refusal = Refusal {
        set: "TodoRefusal".into(),
        members: vec!["NotMember".into(), "EmptyTitle".into()],
    };
    for event in &t.events {
        assert!(event.outputs.is_empty(), "{}", event.name);
        assert_eq!(event.refusal.as_ref(), Some(&refusal), "{}", event.name);
    }
    assert_eq!(t.refusals, ["NotMember", "EmptyTitle"]);

    assert_eq!(names(&t.instances, |i| i.name.as_str()), ["milk", "bread"]);
    for i in &t.instances {
        assert_eq!(i.values, members(&["ann", "ben"]), "{}", i.name);
    }

    // The unit declares no Api: no type has a collection.
    assert_eq!(t.collection, None);
}

/// A model that is not checked may name a refusal set it lacks, or an
/// instance of a type it lacks: the view refuses it and names both.
#[test]
fn unchecked_models_are_refused() {
    let mut lacking_set = model(DOCKER);
    lacking_set.types.retain(|t| t.name != "EditRefusal");
    let error = service_view(&lacking_set).unwrap_err();
    assert_eq!(
        error,
        ViewError::UnknownRefusal {
            type_name: "TodoTask".into(),
            event: "add".into(),
            refusal: "EditRefusal".into(),
        }
    );
    assert_eq!(error.code(), "unknown-refusal");

    let mut stray = model(DEMO);
    let mut ghost = stray.instances[0].clone();
    ghost.name = "ghost".into();
    ghost.ty = "Ghost".into();
    stray.instances.push(ghost);
    let error = service_view(&stray).unwrap_err();
    assert_eq!(
        error,
        ViewError::UnknownType {
            instance: "ghost".into(),
            type_name: "Ghost".into(),
        }
    );
    assert_eq!(error.code(), "unknown-instance-type");
}

/// A machine as a state graph (records/console-design.md D121), as
/// entaxis-studio's data holds it: one edge per ordered pair of states in
/// the order of its first transition, its labels once each, a refusal
/// labelled `event refused R`, and its transitions' indices.
#[test]
fn a_machine_is_a_state_graph() {
    let text = "spec 0.1\n\n\
        type Why = Late\n\n\
        type Door {\n\
        \x20   open : () -> () refuses Why\n\
        \x20   shut : () -> ()\n\
        \x20   knock : () -> ()\n\
        \x20   state : Shut | Open = Shut\n\
        \x20   Shut -> Open on open\n\
        \x20   Open -> Shut on shut\n\
        \x20   Shut -> Shut on knock\n\
        \x20   Shut -> Shut on open refused Late\n\
        \x20   Shut -> Open on knock\n\
        \x20   Shut -> Shut on knock\n\
        }\n";
    let v = view(text);
    let g = v.types[0].machine.as_ref().expect("a machine").graph();
    let nodes: Vec<(&str, bool)> = g.nodes.iter().map(|n| (n.id.as_str(), n.initial)).collect();
    assert_eq!(nodes, [("Shut", true), ("Open", false)]);
    let edges: Vec<(&str, &str, Vec<&str>, Vec<usize>)> = g
        .edges
        .iter()
        .map(|e| {
            (
                e.from.as_str(),
                e.to.as_str(),
                e.labels.iter().map(String::as_str).collect(),
                e.transitions.clone(),
            )
        })
        .collect();
    assert_eq!(
        edges,
        [
            ("Shut", "Open", vec!["open", "knock"], vec![0, 4]),
            ("Open", "Shut", vec!["shut"], vec![1]),
            (
                "Shut",
                "Shut",
                vec!["knock", "open refused Late"],
                vec![2, 3, 5]
            ),
        ]
    );
}

/// A machine's moves as a state graph (records/console-design.md D126):
/// the graph's nodes, and the edges of the transitions that are no refusal
/// alone, each labelled by its events once and holding the moves' indices
/// in the machine; a refusal, which changes no state, draws no edge.
#[test]
fn a_machine_s_moves_are_a_state_graph_without_its_refusals() {
    let text = "spec 0.1\n\n\
        type Why = Late\n\n\
        type Door {\n\
        \x20   open : () -> () refuses Why\n\
        \x20   shut : () -> ()\n\
        \x20   lock : () -> () refuses Why\n\
        \x20   state : Shut | Open = Shut\n\
        \x20   Shut -> Open on open\n\
        \x20   Open -> Shut on shut\n\
        \x20   Shut -> Shut on open refused Late\n\
        \x20   Open -> Open on lock refused Late\n\
        \x20   Shut -> Shut on lock\n\
        \x20   Shut -> Open on open\n\
        }\n";
    let v = view(text);
    let m = v.types[0].machine.as_ref().expect("a machine");
    let g = m.moves();
    assert_eq!(g.nodes, m.graph().nodes);
    let edges: Vec<(&str, &str, Vec<&str>, Vec<usize>)> = g
        .edges
        .iter()
        .map(|e| {
            (
                e.from.as_str(),
                e.to.as_str(),
                e.labels.iter().map(String::as_str).collect(),
                e.transitions.clone(),
            )
        })
        .collect();
    assert_eq!(
        edges,
        [
            ("Shut", "Open", vec!["open"], vec![0, 5]),
            ("Open", "Shut", vec!["shut"], vec![1]),
            ("Shut", "Shut", vec!["lock"], vec![4]),
        ]
    );
}

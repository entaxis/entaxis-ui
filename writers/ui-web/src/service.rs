//! The build-time value of an entry argument of type `ui::Service`
//! (records/console-design.md §2.1): the service types of the model's
//! service view, as the records of `.model/service.spec`.
//!
//! A service type is a record type the model gives a collection (D13), the
//! segment of its routes the console's route plan puts under `api/` (spec
//! batch 2b, S-1; `console/console.spec`, records/console-design.md D67): the
//! checker gives one to every type a unit's `std::build::Api` serves
//! (`TypeDecl.collection`, docs/contracts.md §1, Service collections). The
//! console's build joins the service with the IR, so the checker gives the
//! IR's own record types collections too; they are the writer's
//! vocabulary, never service types, and the writer leaves out every type of
//! the IR's package `ui`. A page that binds a `ui::Service` in a model that
//! serves no other type, a unit without an `Api`, is refused: the console
//! would have no API to call. No collection is derived here from a type's
//! name. An input of a type the page cannot edit refuses the build (D7); an
//! Option input holds the input of its value as its part (D77), a List input
//! the input of each item (D78), a Map input the inputs of each entry's key
//! and value (D79).

use spec_model::TypeRef;
use ui_model::{FieldView, ServiceType, ServiceView, StateGraph};

use crate::Refusal;
use crate::expr::PVal;

/// The package of the entaxis-ui IR, whose types are the writer's own
/// vocabulary and never service types.
const IR_PACKAGE: &str = "ui";

/// The service types of `view`: those with a collection, outside the IR's
/// package, in the model's order; refused when there is none.
pub(crate) fn service_types(view: &ServiceView) -> Result<Vec<&ServiceType>, Refusal> {
    let served: Vec<&ServiceType> = view
        .types
        .iter()
        .filter(|t| t.collection.is_some() && t.package.as_deref() != Some(IR_PACKAGE))
        .collect();
    if served.is_empty() {
        let why = if view.types.iter().any(|t| t.collection.is_some()) {
            "its std::build::Api serves the IR's own types only"
        } else {
            "it declares no std::build::Api, which gives each type it serves its collection \
             (docs/contracts.md §1, Service collections)"
        };
        return Err(Refusal::invalid(
            format!(
                "an entry argument of type ui::Service binds the service the model serves, and \
                 the model serves no type: {why}"
            ),
            None,
        ));
    }
    Ok(served)
}

/// The `ui::Service` of `view`.
pub(crate) fn service_value(view: &ServiceView) -> Result<PVal, Refusal> {
    let types = service_types(view)?;
    let mut out = Vec::new();
    for t in types {
        out.push(service_type(view, t)?);
    }
    Ok(PVal::record(vec![("types", PVal::list(out))]))
}

fn service_type(view: &ServiceView, t: &ServiceType) -> Result<PVal, Refusal> {
    let collection = t.collection.clone().unwrap_or_default();
    let (state_field, states, transitions) = match &t.machine {
        Some(m) => (
            PVal::text(&m.field),
            m.states.iter().map(PVal::text).collect(),
            m.transitions
                .iter()
                .enumerate()
                .map(|(index, tr)| {
                    PVal::record(vec![
                        ("index", PVal::Nat(index as u64)),
                        ("from", PVal::text(&tr.from)),
                        ("to", PVal::text(&tr.to)),
                        ("event", PVal::text(&tr.event)),
                        (
                            "refusal",
                            tr.refusal.as_ref().map_or(PVal::Absent, PVal::text),
                        ),
                    ])
                })
                .collect(),
        ),
        None => (PVal::Absent, Vec::new(), Vec::new()),
    };
    let fields = t.fields.iter().map(|f| field(view, f)).collect();
    let mut events = Vec::new();
    for e in &t.events {
        let mut inputs = Vec::new();
        for p in &e.inputs {
            let value = input(view, &p.name, &p.name, &p.ty, false).map_err(|why| {
                Refusal::unsupported(
                    format!(
                        "type `{}`, event `{}`, input `{}` of type {}: {why}",
                        t.name,
                        e.name,
                        p.name,
                        type_text(&p.ty)
                    ),
                    None,
                )
            })?;
            inputs.push(value);
        }
        let refusals = e
            .refusal
            .iter()
            .flat_map(|r| &r.members)
            .map(PVal::text)
            .collect();
        // The states a transition on the event starts from, refused or not, in
        // the machine's order of states (records/console-design.md D116).
        let from = t.machine.as_ref().map_or_else(Vec::new, |m| {
            m.states
                .iter()
                .filter(|s| {
                    m.transitions
                        .iter()
                        .any(|tr| tr.event == e.name && tr.from == **s)
                })
                .map(PVal::text)
                .collect()
        });
        events.push(PVal::record(vec![
            ("name", PVal::text(&e.name)),
            ("inputs", PVal::list(inputs)),
            ("refusals", PVal::list(refusals)),
            ("from", PVal::list(from)),
        ]));
    }
    // The machine as a state graph (records/console-design.md D121), and
    // the graph of its moves alone (D126).
    let (graph, moves) = match &t.machine {
        Some(m) => (state_graph(&m.graph()), state_graph(&m.moves())),
        None => (PVal::Absent, PVal::Absent),
    };
    Ok(PVal::record(vec![
        ("name", PVal::text(&t.name)),
        ("collection", PVal::Text(collection)),
        ("stateField", state_field),
        ("states", PVal::list(states)),
        ("transitions", PVal::list(transitions)),
        ("graph", graph),
        ("moves", moves),
        ("fields", PVal::list(fields)),
        ("events", PVal::list(events)),
        (
            "refusals",
            PVal::list(t.refusals.iter().map(PVal::text).collect()),
        ),
    ]))
}

/// The `ui::StateGraph` of a machine's graph.
fn state_graph(g: &StateGraph) -> PVal {
    let nodes = g
        .nodes
        .iter()
        .map(|n| {
            PVal::record(vec![
                ("id", PVal::text(&n.id)),
                ("initial", PVal::Bool(n.initial)),
            ])
        })
        .collect();
    let edges = g
        .edges
        .iter()
        .map(|e| {
            PVal::record(vec![
                ("from", PVal::text(&e.from)),
                ("to", PVal::text(&e.to)),
                (
                    "labels",
                    PVal::list(e.labels.iter().map(PVal::text).collect()),
                ),
                (
                    "transitions",
                    PVal::list(e.transitions.iter().map(|&i| PVal::Nat(i as u64)).collect()),
                ),
            ])
        })
        .collect();
    PVal::record(vec![
        ("nodes", PVal::list(nodes)),
        ("edges", PVal::list(edges)),
    ])
}

fn field(view: &ServiceView, f: &FieldView) -> PVal {
    let (kind, _) = kind_of(view, &f.ty);
    PVal::record(vec![
        ("name", PVal::text(&f.name)),
        ("typeText", PVal::text(type_text(&f.ty))),
        ("kind", PVal::Member(kind.into())),
        ("scope", PVal::Bool(f.scope)),
        ("derived", PVal::Bool(f.derived)),
    ])
}

/// What the page edits (records/console-design.md D7, D76 to D79).
const EDITS: &str = "the page edits Text, Natural, Decimal, Duration, Bool, closed-set, Option, \
                     List and Map inputs only (records/console-design.md D7, D76 to D79)";

/// The `ui::ServiceInput` of an event's parameter, or of a part of one
/// (`part`), named `name` and labelled `label`, of type `ty`: its kind,
/// members and parts (`.model/service.spec`); else why the page cannot
/// edit it. A List's part is the input of each item, `item` (D78), a Map's
/// parts the inputs of each entry's key and value, `key` and `value` (D79);
/// an Option's part is its value, `value`. A part takes the label of the
/// input that holds it: the screen names it by a message of its own
/// (`{label} item`, records/console-design.md D83), and the service view
/// holds no word of a page. No part is an Option: an absent
/// value has no tagged value inside another (contracts.md §1, absent is no
/// kind), so only a parameter, which `args` leaves out, may be absent.
fn input(
    view: &ServiceView,
    name: &str,
    label: &str,
    ty: &TypeRef,
    part: bool,
) -> Result<PVal, String> {
    let (kind, members) = kind_of(view, ty);
    let mut parts = Vec::new();
    match kind {
        "Other" => {
            return Err(if part {
                format!("its part `{name}` of type {}: {EDITS}", type_text(ty))
            } else {
                EDITS.to_string()
            });
        }
        "Optional" if part => {
            return Err(format!(
                "its part `{name}` of type {} is an Option inside another value, which has no \
                 tagged value when it is absent (docs/contracts.md §1: absent is no kind; \
                 records/console-design.md D77)",
                type_text(ty)
            ));
        }
        "Map" => {
            let TypeRef::Named { args, .. } = ty else {
                unreachable!("a Map is a named type");
            };
            for (part, arg) in ["key", "value"].into_iter().zip(args) {
                parts.push(input(view, part, label, arg, true)?);
            }
        }
        "Optional" | "List" => {
            let TypeRef::Named { args, .. } = ty else {
                unreachable!("an Option and a List are named types");
            };
            let part = if kind == "List" { "item" } else { "value" };
            parts.push(input(view, part, label, &args[0], true)?);
        }
        _ => {}
    }
    Ok(PVal::record(vec![
        ("name", PVal::text(name)),
        ("label", PVal::text(label)),
        ("typeText", PVal::text(type_text(ty))),
        ("kind", PVal::Member(kind.into())),
        (
            "members",
            PVal::list(members.iter().map(PVal::text).collect()),
        ),
        ("parts", PVal::list(parts)),
    ]))
}

/// The `ui::ValueKind` of a type, with the members of a closed set or an
/// inline enum.
fn kind_of(view: &ServiceView, ty: &TypeRef) -> (&'static str, Vec<String>) {
    match ty {
        TypeRef::Enum { members } => ("Member", members.clone()),
        TypeRef::Named { name, args } if name == "Option" && args.len() == 1 => {
            ("Optional", Vec::new())
        }
        TypeRef::Named { name, args } if name == "List" && args.len() == 1 => ("List", Vec::new()),
        TypeRef::Named { name, args } if name == "Map" && args.len() == 2 => ("Map", Vec::new()),
        TypeRef::Named { name, args } if args.is_empty() => match name.as_str() {
            "Text" => ("Text", Vec::new()),
            "Natural" => ("Natural", Vec::new()),
            "Decimal" => ("Decimal", Vec::new()),
            "Duration" => ("Duration", Vec::new()),
            "Bool" => ("Bool", Vec::new()),
            other => match view.closed_sets.get(other) {
                Some(members) => ("Member", members.clone()),
                None => ("Other", Vec::new()),
            },
        },
        _ => ("Other", Vec::new()),
    }
}

/// The canonical text of a type: `List<Text>`, `Low | High`.
pub(crate) fn type_text(ty: &TypeRef) -> String {
    match ty {
        TypeRef::Named { name, args } if args.is_empty() => name.clone(),
        TypeRef::Named { name, args } => format!(
            "{name}<{}>",
            args.iter().map(type_text).collect::<Vec<_>>().join(", ")
        ),
        TypeRef::Enum { members } => members.join(" | "),
        TypeRef::Signature {
            params,
            results,
            refuses,
        } => {
            let list = |ps: &[spec_model::Param]| {
                ps.iter()
                    .map(|p| format!("{} : {}", p.name, type_text(&p.ty)))
                    .collect::<Vec<_>>()
                    .join(", ")
            };
            let mut s = format!("({}) -> ({})", list(params), list(results));
            if let Some(r) = refuses {
                s.push_str(" refuses ");
                s.push_str(r);
            }
            s
        }
    }
}

//! The build-time value of an entry argument of type `ui::Service`
//! (records/console-design.md §2.1): the service types of the model's
//! service view, as the records of `.model/service.spec`, with the paths of
//! the service's route table.
//!
//! The route table of the writer's request says which types the service
//! serves and on which paths (spec-plugin/3, spec docs/routes.md §8.4,
//! records/console-design.md D160): a console's Build names the served build
//! in `routesOf`, and its request carries that build's table. A service type
//! is a type of the model that a route's target names (`list TodoTask`), in
//! the model's order; its `listPath` is the path of its first `list` route,
//! and each event's `firePath` the path of the first route that fires it, a
//! `fire T.e` route before a `fire T` route (routes.md §4), each written
//! relative without its leading `/`. A served type without a `list` route,
//! or an event no route fires, is refused by name, and so is a page that
//! binds a `ui::Service` in a request without a table: the console would
//! have no path to call. Nothing here reads `TypeDecl.collection` or
//! derives a path from a type's name. An input of a type the page cannot
//! edit refuses the build (D7); an Option input holds the input of its value
//! as its part (D77), a List input the input of each item (D78), a Map input
//! the inputs of each entry's key and value (D79).

use spec_model::TypeRef;
use spec_protocol::routes::RouteTable;
use ui_model::{FieldView, ModelVersion, ServiceType, ServiceView, StateGraph};

use crate::Refusal;
use crate::expr::PVal;

/// A route's target, `<action> <type>` or `<action> <type>.<name>` (spec
/// docs/routes.md §4).
struct Target<'t> {
    action: &'t str,
    ty: &'t str,
    name: Option<&'t str>,
}

impl<'t> Target<'t> {
    fn of(target: &'t str) -> Option<Target<'t>> {
        let (action, rest) = target.split_once(' ')?;
        let (ty, name) = match rest.rsplit_once('.') {
            Some((ty, name)) => (ty, Some(name)),
            None => (rest, None),
        };
        Some(Target { action, ty, name })
    }
}

/// The path a call takes of the route path `path`: written relative,
/// without its leading `/` (spec docs/routes.md §8.4).
fn relative(path: &str) -> &str {
    path.strip_prefix('/').unwrap_or(path)
}

/// The service types of `view`: those a target of `table` names, in the
/// model's order, each with the path of its first `list` route; refused
/// when there is none, or when a served type has no `list` route.
pub(crate) fn service_types<'v>(
    view: &'v ServiceView,
    table: &RouteTable,
) -> Result<Vec<(&'v ServiceType, String)>, Refusal> {
    let build = &table.build;
    let mut targets = Vec::new();
    for route in &table.routes {
        let target = Target::of(&route.target).ok_or_else(|| {
            Refusal::invalid(
                format!(
                    "the route {} of the table of build {build} has the target `{}`, which is no \
                     `<action> <type>` (spec docs/routes.md §4)",
                    route.route, route.target
                ),
                None,
            )
        })?;
        if view.service_type(target.ty).is_none() {
            return Err(Refusal::invalid(
                format!(
                    "the route {} of the table of build {build} names {}, which is no type of the \
                     model: a console's Build holds the sources of the build it names in \
                     routesOf (spec docs/routes.md §2)",
                    route.route, target.ty
                ),
                None,
            ));
        }
        targets.push(target.ty);
    }
    let mut served = Vec::new();
    for t in view
        .types
        .iter()
        .filter(|t| targets.contains(&t.name.as_str()))
    {
        let list = table
            .routes
            .iter()
            .find(|r| Target::of(&r.target).is_some_and(|x| x.action == "list" && x.ty == t.name));
        let Some(list) = list else {
            return Err(Refusal::invalid(
                format!(
                    "the service type {} has no `list` route in the table of build {build}: the \
                     console reads its instances from the first `list {}` route (spec \
                     docs/routes.md §8.4)",
                    t.name, t.name
                ),
                None,
            ));
        };
        served.push((t, relative(&list.path).to_string()));
    }
    if served.is_empty() {
        return Err(Refusal::invalid(
            format!(
                "an entry argument of type ui::Service binds the types the service serves, and the \
                 table of build {build} has no route"
            ),
            None,
        ));
    }
    Ok(served)
}

/// The path of the route of `table` that fires the event `event` of the
/// type `ty`: the first `fire ty.event` route, else the first `fire ty`
/// route (spec docs/routes.md §4), relative.
fn fire_path(table: &RouteTable, ty: &str, event: &str) -> Option<String> {
    let fires = |fixed: bool| {
        table.routes.iter().find(|r| {
            Target::of(&r.target).is_some_and(|x| {
                x.action == "fire"
                    && x.ty == ty
                    && if fixed {
                        x.name == Some(event)
                    } else {
                        x.name.is_none()
                    }
            })
        })
    };
    fires(true)
        .or_else(|| fires(false))
        .map(|r| relative(&r.path).to_string())
}

/// The `ui::Service` of `view` on the routes of `table`, the table the
/// writer's request carries; refused without one.
pub(crate) fn service_value(
    view: &ServiceView,
    table: Option<&RouteTable>,
) -> Result<PVal, Refusal> {
    let Some(table) = table else {
        return Err(Refusal::invalid(
            "an entry argument of type ui::Service binds the types the service serves on the \
             paths of its route table, and the writer's request carries none: name the served \
             build in the routesOf of the console's Build, whose unit declares std::build::Api \
             (spec docs/routes.md §2, §8.4)",
            None,
        ));
    };
    let types = service_types(view, table)?;
    let mut out = Vec::new();
    for (t, list) in types {
        out.push(service_type(view, t, list, table)?);
    }
    Ok(PVal::record(vec![("types", PVal::list(out))]))
}

fn service_type(
    view: &ServiceView,
    t: &ServiceType,
    list: String,
    table: &RouteTable,
) -> Result<PVal, Refusal> {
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
        let fire = fire_path(table, &t.name, &e.name).ok_or_else(|| {
            Refusal::invalid(
                format!(
                    "the event {} of {} has no route in the table of build {} that fires it, \
                     neither `fire {}.{}` nor `fire {}`: the console sends each event to the first \
                     route that fires it (spec docs/routes.md §4, §8.4)",
                    e.name, t.name, table.build, t.name, e.name, t.name
                ),
                None,
            )
        })?;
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
            ("firePath", PVal::Text(fire)),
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
        ("listPath", PVal::Text(list)),
        // The API the console reads: spec-model/1's, or spec-service/4 for a
        // service built from spec-model/2 (records/spec-0.3.md).
        (
            "model",
            PVal::Member(
                match view.version {
                    ModelVersion::V1 => "SpecModel1",
                    ModelVersion::V2 => "SpecModel2",
                }
                .into(),
            ),
        ),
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
    // A member of spec-model/2 names its closed set (contracts §1,
    // `member{type, name}`): the input's type, an enum the model declares
    // (an inline enum is lifted to one, G6).
    let closed_set = match (view.version, kind, ty) {
        (ModelVersion::V2, "Member", TypeRef::Named { name, .. }) => name.clone(),
        _ => String::new(),
    };
    Ok(PVal::record(vec![
        ("name", PVal::text(name)),
        ("label", PVal::text(label)),
        ("typeText", PVal::text(type_text(ty))),
        ("kind", PVal::Member(kind.into())),
        (
            "members",
            PVal::list(members.iter().map(PVal::text).collect()),
        ),
        ("closedSet", PVal::Text(closed_set)),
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
        TypeRef::Named { name, args } if args.is_empty() => match (view.version, name.as_str()) {
            (ModelVersion::V1, "Text") | (ModelVersion::V2, "String") => ("Text", Vec::new()),
            // `Natural` is spec-model/2's alias of `Int` marked natural (G17).
            (_, "Natural") => ("Natural", Vec::new()),
            // spec-model/2's whole number, signed (records/console-design.md
            // D145), which spec-model/1 does not have.
            (ModelVersion::V2, "Int") => ("Int", Vec::new()),
            (ModelVersion::V1, "Decimal") | (ModelVersion::V2, "decimal") => {
                ("Decimal", Vec::new())
            }
            (_, "Duration") => ("Duration", Vec::new()),
            (_, "Bool") => ("Bool", Vec::new()),
            (_, other) => match view.closed_sets.get(other) {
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

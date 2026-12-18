//! The service view of a checked Entaxis Spec model ([`spec_model::Model`]):
//! what the entaxis-ui writers need to present a service.
//!
//! Every record type of the model becomes a [`ServiceType`]: its state
//! machine, its fields, its events with their inputs in declaration order,
//! the members of the closed sets its events refuse with, and its instances
//! with their declared values. Nothing is inferred from names: the actor of
//! an event is an input like any other, since spec 0.1 has no actor.
//!
//! Which types a service serves, and on which paths, is no part of the view:
//! the route table of a writer's request says it (spec-plugin/3, spec
//! `docs/routes.md` §8.4, records/console-design.md D160). The view reads no
//! `TypeDecl.collection`, which spec-plugin/4 removes, and derives no path
//! from a type's name.
//!
//! [`service_view_v2`] gives the same view of a `spec-model/2` model, its
//! machines from the lifecycle document of `spec model --lifecycle`
//! ([`lifecycle`]); [`service_view`] stays the reading of `spec-model/1`
//! until the switch (records/spec-0.3.md).

pub mod lifecycle;
mod v2;

use std::collections::BTreeMap;
use std::fmt;

use spec_model::{Assignment, Model, Param, TypeDecl, TypeRef, Value};

pub use v2::{service_view_v2, value_v1};

/// The service view of a model: its record types, in the model's order, and
/// the members of each of its closed sets by the set's name.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ServiceView {
    pub types: Vec<ServiceType>,
    pub closed_sets: BTreeMap<String, Vec<String>>,
    /// The model the view is read from, whose built-in types are named its
    /// way (`Text` in `spec-model/1`, `String` in `spec-model/2`).
    pub version: ModelVersion,
}

/// The version of the model a view is read from.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ModelVersion {
    V1,
    V2,
}

impl ServiceView {
    /// The service type `name`, as the model names it.
    pub fn service_type(&self, name: &str) -> Option<&ServiceType> {
        self.types.iter().find(|t| t.name == name)
    }
}

/// One record type of the model, as a service presents it.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct ServiceType {
    /// As in the model: qualified (`task::Task`) outside the root package.
    pub name: String,
    pub package: Option<String>,
    pub machine: Option<MachineView>,
    /// The fields that are neither events nor the machine's state field, in
    /// declaration order.
    pub fields: Vec<FieldView>,
    /// The signature fields, in declaration order.
    pub events: Vec<Event>,
    /// The members of every closed set the events refuse with, each once,
    /// in order of first appearance.
    pub refusals: Vec<String>,
    /// The instances of the type, in the model's order.
    pub instances: Vec<InstanceView>,
}

impl ServiceType {
    pub fn event(&self, name: &str) -> Option<&Event> {
        self.events.iter().find(|e| e.name == name)
    }

    pub fn field(&self, name: &str) -> Option<&FieldView> {
        self.fields.iter().find(|f| f.name == name)
    }

    pub fn instance(&self, name: &str) -> Option<&InstanceView> {
        self.instances.iter().find(|i| i.name == name)
    }
}

/// The state machine of a type.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct MachineView {
    /// The enum field holding the state.
    pub field: String,
    pub states: Vec<String>,
    pub initial: String,
    /// In declaration order.
    pub transitions: Vec<TransitionView>,
}

impl MachineView {
    /// The machine as a state graph (entaxis-ui `ui::StateGraph`,
    /// records/console-design.md D121), as entaxis-studio's data holds a
    /// machine's `graph`: the states as nodes in declaration order, the
    /// initial one marked, and one edge per ordered pair of states a
    /// transition joins, in the order of its first transition, with the
    /// label `event`, or `event refused R` for a refusal, once each, and the
    /// indices of its transitions.
    pub fn graph(&self) -> StateGraph {
        self.graph_of(true)
    }

    /// The machine's moves as a state graph (records/console-design.md
    /// D126): the nodes of [`MachineView::graph`], and one edge per ordered
    /// pair of states a transition that is no refusal joins, in the order of
    /// its first such transition, with the label `event` once each and the
    /// indices of those transitions in the machine.
    pub fn moves(&self) -> StateGraph {
        self.graph_of(false)
    }

    /// The graph of the machine's transitions, its refusals among them when
    /// `refusals` holds.
    fn graph_of(&self, refusals: bool) -> StateGraph {
        let nodes = self
            .states
            .iter()
            .map(|s| GraphNode {
                id: s.clone(),
                initial: *s == self.initial,
            })
            .collect();
        let mut edges: Vec<GraphEdge> = Vec::new();
        for (index, t) in self.transitions.iter().enumerate() {
            if !refusals && t.refusal.is_some() {
                continue;
            }
            let label = match &t.refusal {
                Some(r) => format!("{} refused {r}", t.event),
                None => t.event.clone(),
            };
            match edges.iter_mut().find(|e| e.from == t.from && e.to == t.to) {
                Some(e) => {
                    if !e.labels.contains(&label) {
                        e.labels.push(label);
                    }
                    e.transitions.push(index);
                }
                None => edges.push(GraphEdge {
                    from: t.from.clone(),
                    to: t.to.clone(),
                    labels: vec![label],
                    transitions: vec![index],
                }),
            }
        }
        StateGraph { nodes, edges }
    }
}

/// A state machine's graph: its states as nodes and one edge per ordered
/// pair of states a transition joins ([`MachineView::graph`]).
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct StateGraph {
    pub nodes: Vec<GraphNode>,
    pub edges: Vec<GraphEdge>,
}

/// A state, by its name, and whether it is the machine's initial state.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct GraphNode {
    pub id: String,
    pub initial: bool,
}

/// The transitions from one state to another (or to itself): their labels,
/// each once, and their indices in the machine.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct GraphEdge {
    pub from: String,
    pub to: String,
    pub labels: Vec<String>,
    pub transitions: Vec<usize>,
}

/// `from -> to on event`, refused for `refusal` when it is a refusal
/// transition.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct TransitionView {
    pub from: String,
    pub to: String,
    pub event: String,
    pub refusal: Option<String>,
}

/// A field of a type.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct FieldView {
    pub name: String,
    pub ty: TypeRef,
    /// Declared `scope`: fixed by an instance or a default.
    pub scope: bool,
    /// Declared `derived`: computed, never assigned.
    pub derived: bool,
    pub default: Option<Value>,
}

/// An event: a signature field of the type.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Event {
    pub name: String,
    /// The signature's parameters, in declaration order.
    pub inputs: Vec<Param>,
    /// The signature's results, in declaration order.
    pub outputs: Vec<Param>,
    /// The closed set named by `refuses`, if the event names one.
    pub refusal: Option<Refusal>,
}

/// What an event refuses with: the closed set it names and its members
/// (`spec-model/1`; `spec-model/2`'s `refusal_set`), or the reasons an
/// operation of `spec-model/2` lists without a set.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Refusal {
    pub set: Option<String>,
    pub members: Vec<String>,
}

/// An instance of a type.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct InstanceView {
    pub name: String,
    pub package: Option<String>,
    /// The values the instance declares, in declaration order. A field the
    /// instance leaves to its default has none.
    pub values: Vec<Assignment>,
}

impl InstanceView {
    /// The value the instance declares for `field`.
    pub fn value(&self, field: &str) -> Option<&Value> {
        self.values
            .iter()
            .find(|a| a.field == field)
            .map(|a| &a.value)
    }
}

/// A model the view cannot be built from. A model spec checked holds none of
/// these; a model read from JSON may.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum ViewError {
    /// The event `event` of `type_name` refuses with `refusal`, which names
    /// no closed set of the model.
    UnknownRefusal {
        type_name: String,
        event: String,
        refusal: String,
    },
    /// The instance `instance` names `type_name`, which is no record type of
    /// the model.
    UnknownType { instance: String, type_name: String },
    /// A form of `spec-model/2` the view cannot present, at its node.
    Unsupported { node: String, what: String },
    /// The system has a lifecycle and the lifecycle document has no entry
    /// for it.
    NoLifecycle { system: String },
    /// The lifecycle document does not hold together.
    Lifecycle(lifecycle::LifecycleError),
}

impl ViewError {
    /// The diagnostic code of the error.
    pub fn code(&self) -> &'static str {
        match self {
            ViewError::UnknownRefusal { .. } => "unknown-refusal",
            ViewError::UnknownType { .. } => "unknown-instance-type",
            ViewError::Unsupported { .. } => "unsupported-construct",
            ViewError::NoLifecycle { .. } => "no-lifecycle",
            ViewError::Lifecycle(_) => "invalid-lifecycle",
        }
    }
}

impl fmt::Display for ViewError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            ViewError::UnknownRefusal {
                type_name,
                event,
                refusal,
            } => write!(
                f,
                "event `{event}` of `{type_name}` refuses with `{refusal}`, which is no closed set \
                 of the model"
            ),
            ViewError::UnknownType {
                instance,
                type_name,
            } => write!(
                f,
                "instance `{instance}` has the type `{type_name}`, which is no record type of the \
                 model"
            ),
            ViewError::Unsupported { node, what } => {
                write!(f, "{node}: the service view cannot present it: {what}")
            }
            ViewError::NoLifecycle { system } => write!(
                f,
                "system `{system}` has a lifecycle, and the lifecycle document (spec model \
                 --lifecycle) has no entry for it"
            ),
            ViewError::Lifecycle(e) => write!(f, "{e}"),
        }
    }
}

impl std::error::Error for ViewError {}

/// The service view of `model`.
pub fn service_view(model: &Model) -> Result<ServiceView, ViewError> {
    let mut types = Vec::new();
    for decl in model.types.iter().filter(|t| !t.is_closed_set()) {
        types.push(service_type(model, decl)?);
    }
    for instance in &model.instances {
        let Some(owner) = types.iter_mut().find(|t| t.name == instance.ty) else {
            return Err(ViewError::UnknownType {
                instance: instance.name.clone(),
                type_name: instance.ty.clone(),
            });
        };
        owner.instances.push(InstanceView {
            name: instance.name.clone(),
            package: instance.package.clone(),
            values: instance.values.clone(),
        });
    }
    let closed_sets = model
        .types
        .iter()
        .filter(|t| t.is_closed_set())
        .map(|t| (t.name.clone(), t.closed.clone()))
        .collect();
    Ok(ServiceView {
        types,
        closed_sets,
        version: ModelVersion::V1,
    })
}

fn service_type(model: &Model, decl: &TypeDecl) -> Result<ServiceType, ViewError> {
    let state = decl.machine.as_ref().map(|m| m.field.as_str());
    let mut fields = Vec::new();
    let mut events = Vec::new();
    let mut refusals: Vec<String> = Vec::new();
    for field in &decl.fields {
        if let Some(signature) = field.ty.signature() {
            let refusal = match signature.refuses {
                Some(set) => Some(refusal_of(model, decl, &field.name, set)?),
                None => None,
            };
            for member in refusal.iter().flat_map(|r| &r.members) {
                if !refusals.contains(member) {
                    refusals.push(member.clone());
                }
            }
            events.push(Event {
                name: field.name.clone(),
                inputs: signature.params.to_vec(),
                outputs: signature.results.to_vec(),
                refusal,
            });
        } else if state != Some(field.name.as_str()) {
            fields.push(FieldView {
                name: field.name.clone(),
                ty: field.ty.clone(),
                scope: field.scope,
                derived: field.derived.is_some(),
                default: field.default.clone(),
            });
        }
    }
    let machine = decl.machine.as_ref().map(|m| MachineView {
        field: m.field.clone(),
        states: m.states.clone(),
        initial: m.initial.clone(),
        transitions: m
            .transitions
            .iter()
            .map(|t| TransitionView {
                from: t.from.clone(),
                to: t.to.clone(),
                event: t.event.clone(),
                refusal: t.refusal.clone(),
            })
            .collect(),
    });
    Ok(ServiceType {
        name: decl.name.clone(),
        package: decl.package.clone(),
        machine,
        fields,
        events,
        refusals,
        instances: Vec::new(),
    })
}

fn refusal_of(
    model: &Model,
    decl: &TypeDecl,
    event: &str,
    set: &str,
) -> Result<Refusal, ViewError> {
    match model.type_decl(set) {
        Some(closed) if closed.is_closed_set() => Ok(Refusal {
            set: Some(set.to_string()),
            members: closed.closed.clone(),
        }),
        _ => Err(ViewError::UnknownRefusal {
            type_name: decl.name.clone(),
            event: event.to_string(),
            refusal: set.to_string(),
        }),
    }
}

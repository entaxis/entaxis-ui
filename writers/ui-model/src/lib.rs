//! The service view of a checked Entaxis Spec model ([`spec_model::Model`]):
//! what the entaxis-ui writers need to present a service.
//!
//! Every record type of the model becomes a [`ServiceType`]: its state
//! machine, its fields, its events with their inputs in declaration order,
//! the members of the closed sets its events refuse with, and its instances
//! with their declared values. Nothing is inferred from names: the actor of
//! an event is an input like any other, since spec 0.1 has no actor.
//!
//! The collection of a type, the path segment of its routes in the service
//! API (`api/<collection>`), is the model's `TypeDecl.collection` (spec
//! `docs/contracts.md` §1, Service collections; gap S-1 of
//! records/console-design.md, G5 here, closed by spec batch 2b): the checker
//! gives it to every type a unit's `std::build::Api` serves, and to none in
//! a unit without one. [`ServiceType::collection`] is that field as the
//! model holds it; nothing here derives one from a type's name.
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
    /// The collection the type's instances are served under
    /// (`TypeDecl.collection`); absent for a type no `std::build::Api` of
    /// the unit serves.
    pub collection: Option<String>,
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
        collection: decl.collection.clone(),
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

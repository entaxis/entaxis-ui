//! The lifecycle graph of a `spec-model/2` model: the document `spec model
//! --lifecycle` prints (spec `docs/contracts.md` §8, schema
//! `crates/protocol/schemas/4/lifecycle.schema.json`, slice A4). It stands
//! outside the model and its digest. The console's states and transitions
//! and the state graph read it, so nothing here rebuilds a transition from
//! the conditions of requires and outcomes (entaxis-org, 2026-12-18).
//!
//! The types follow the schema: every object is closed
//! (`additionalProperties: false`), so a key the schema does not name is
//! refused, and every key it requires is required here.

use serde::Deserialize;

use crate::{MachineView, TransitionView};

/// `{ "systems": [Lifecycle] }`: one entry per system of the model with a
/// lifecycle, in the model's order.
#[derive(Clone, Debug, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Lifecycle {
    pub systems: Vec<SystemLifecycle>,
}

/// The lifecycle of one system: its lifecycle field, the members of the
/// field's enum in order, the field's start value and the transitions its
/// commands' outcomes make.
#[derive(Clone, Debug, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct SystemLifecycle {
    /// The system's name, qualified as in the model.
    pub system: String,
    pub field: String,
    /// Whether spec inferred the field (G11): the system names no
    /// `lifecycle`. Left out when false.
    #[serde(default)]
    pub inferred: bool,
    pub states: Vec<String>,
    pub initial: String,
    pub transitions: Vec<LifecycleTransition>,
}

/// One outcome of a command, from one state to one state.
#[derive(Clone, Debug, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct LifecycleTransition {
    pub from: String,
    pub to: String,
    /// `system:<S>/operation:<o>`.
    pub operation: String,
    /// `system:<S>/operation:<o>/outcome:<i>`.
    pub outcome: String,
}

/// A lifecycle document the console cannot read.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum LifecycleError {
    /// The text is no lifecycle document: the serde message.
    Json(String),
    /// A transition's node id is not of its system, or names no operation.
    Node {
        system: String,
        node: String,
        why: String,
    },
    /// A state named by `initial` or a transition is no member of `states`.
    State { system: String, state: String },
}

impl std::fmt::Display for LifecycleError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            LifecycleError::Json(why) => write!(f, "no lifecycle document: {why}"),
            LifecycleError::Node { system, node, why } => {
                write!(f, "lifecycle of `{system}`: the node `{node}` {why}")
            }
            LifecycleError::State { system, state } => write!(
                f,
                "lifecycle of `{system}`: `{state}` is none of the states it lists"
            ),
        }
    }
}

impl std::error::Error for LifecycleError {}

impl Lifecycle {
    /// The document `text`, as `spec model --lifecycle` prints it.
    pub fn from_json(text: &str) -> Result<Lifecycle, LifecycleError> {
        serde_json::from_str(text).map_err(|e| LifecycleError::Json(e.to_string()))
    }

    /// The document of `model` that `spec model --lifecycle` prints, made
    /// by spec's own `spec_model::v2::lifecycles` and read as that JSON.
    pub fn of_model(model: &spec_model::v2::Model) -> Result<Lifecycle, LifecycleError> {
        let document = serde_json::to_value(spec_model::v2::lifecycles(model))
            .map_err(|e| LifecycleError::Json(e.to_string()))?;
        serde_json::from_value(document).map_err(|e| LifecycleError::Json(e.to_string()))
    }

    /// The lifecycle of the system `name`.
    pub fn system(&self, name: &str) -> Option<&SystemLifecycle> {
        self.systems.iter().find(|s| s.system == name)
    }
}

impl SystemLifecycle {
    /// The console's machine view: the lifecycle field, its states, its
    /// initial state, and per transition its states and the operation that
    /// makes it. A transition of `spec-model/2` is an outcome, so it has no
    /// refusal: a refusal is a require's reason, which the operation's
    /// refusals list.
    pub fn machine(&self) -> Result<MachineView, LifecycleError> {
        self.state(&self.initial)?;
        let mut transitions = Vec::new();
        for t in &self.transitions {
            self.state(&t.from)?;
            self.state(&t.to)?;
            let operation = self.operation_name(&t.operation)?;
            let prefix = format!("{}/outcome:", t.operation);
            let index = t.outcome.strip_prefix(&prefix);
            if !index.is_some_and(|i| !i.is_empty() && i.bytes().all(|b| b.is_ascii_digit())) {
                return Err(self.node(&t.outcome, "is no outcome of its transition's operation"));
            }
            transitions.push(TransitionView {
                from: t.from.clone(),
                to: t.to.clone(),
                event: operation.to_string(),
                refusal: None,
            });
        }
        Ok(MachineView {
            field: self.field.clone(),
            states: self.states.clone(),
            initial: self.initial.clone(),
            transitions,
        })
    }

    /// The operation's name in `system:<S>/operation:<o>`, `<S>` this
    /// system.
    pub fn operation_name<'n>(&self, node: &'n str) -> Result<&'n str, LifecycleError> {
        let prefix = format!("system:{}/operation:", self.system);
        match node.strip_prefix(&prefix) {
            Some(o) if !o.is_empty() && !o.contains('/') => Ok(o),
            _ => Err(self.node(node, "is no operation of this system")),
        }
    }

    fn state(&self, state: &str) -> Result<(), LifecycleError> {
        if self.states.iter().any(|s| s == state) {
            Ok(())
        } else {
            Err(LifecycleError::State {
                system: self.system.clone(),
                state: state.to_string(),
            })
        }
    }

    fn node(&self, node: &str, why: &str) -> LifecycleError {
        LifecycleError::Node {
            system: self.system.clone(),
            node: node.to_string(),
            why: why.to_string(),
        }
    }
}

//! The projection records of `entaxis-ui-engine` that placement reads
//! (0.6.x `0-spec/entaxis-ui-engine/projection.spec`). The projection itself
//! stays with the engine; placement takes its tree as input.

use std::collections::BTreeMap;

/// One projected instance, keyed by its complete path.
#[derive(Clone, Debug, PartialEq)]
pub struct UiInstance {
    pub id: String,
    pub path: String,
    pub ancestors: Vec<String>,
    pub generation: i64,
    pub kind: String,
    pub role: String,
    pub order: String,
    pub text: String,
    pub name: String,
    pub argument: String,
    pub destination: String,
    pub action: String,
    pub enabled: bool,
    pub layout: BTreeMap<String, String>,
    pub draft: String,
}

/// A projected tree: its instances in reading order.
#[derive(Clone, Debug, PartialEq)]
pub struct UiTree {
    pub epoch: i64,
    pub revision: i64,
    pub focus: String,
    pub nodes: Vec<UiInstance>,
}

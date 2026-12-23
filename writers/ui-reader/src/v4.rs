//! JSX over draft `spec-plugin/4` (Spec `docs/plugins.md` §6.7).
//! Resolve the component names against the checked `spec-model/2` context
//! and emit Spec 0.3 directly. A published reader still emits Spec 0.1.

use std::collections::BTreeMap;

use serde::Deserialize;
use spec_model::v2;
use spec_protocol::{File, ReaderAnswer};

/// The `protocol` of every message of `spec-plugin/4`.
pub const PROTOCOL: &str = spec_protocol::v4::PROTOCOL;

/// `{ protocol, contribution: "reader", plugin, options, inputs, model }`.
#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct ReaderRequest {
    pub protocol: String,
    pub contribution: String,
    pub plugin: String,
    pub options: BTreeMap<String, String>,
    pub inputs: Vec<File>,
    /// The checked model of the `--with` sources, or none.
    pub model: Option<v2::Model>,
}

impl ReaderRequest {
    /// The request `text`: JSON of the schema, of protocol [`PROTOCOL`] and
    /// contribution `reader`, its model of `spec-model/2`.
    pub fn from_json(text: &str) -> Result<ReaderRequest, String> {
        let request: ReaderRequest =
            serde_json::from_str(text).map_err(|e| format!("no {PROTOCOL} reader request: {e}"))?;
        if request.protocol != PROTOCOL {
            return Err(format!(
                "a request of {}, where this reads {PROTOCOL}",
                request.protocol
            ));
        }
        if request.contribution != "reader" {
            return Err(format!(
                "a request of a {}, where this reads a reader's",
                request.contribution
            ));
        }
        if let Some(m) = &request.model
            && m.version != v2::MODEL_VERSION
        {
            return Err(format!(
                "a model of {}, where {PROTOCOL} carries {}",
                m.version,
                v2::MODEL_VERSION
            ));
        }
        Ok(request)
    }
}

/// The answer to `request`, its protocol [`PROTOCOL`].
pub fn read(request: &ReaderRequest) -> ReaderAnswer {
    let (options, inputs) = (&request.options, &request.inputs);
    let mut answer = if crate::old::is_old(inputs) {
        crate::old::read(options, inputs, request.model.as_ref())
    } else {
        let types = request.model.as_ref().map(crate::types::Types::of_v2);
        crate::read_with(options, inputs, types.as_ref(), crate::SourceSyntax::Spec03)
    };
    answer.protocol = PROTOCOL.to_string();
    answer
}

//! The reader request of the draft `spec-plugin/4` (spec `docs/plugins.md`
//! §6.7; schema `crates/protocol/schemas/4/reader-request.schema.json`):
//! the request of `spec-plugin/2` with the model the units join in
//! `spec-model/2`. spec speaks `/4` to writers only until the switch (crate
//! map §5.2 B12; readers of `/4` are not built, docs/plugins.md §6.7), so
//! the request is typed here from the schema, every key the schema requires
//! required and no other key taken. spec-ui answers a reader request of `/4`
//! with [`read`].
//!
//! [`read`] answers it as [`crate::read`] answers a `/2` request, the names
//! of the components resolved against the `spec-model/2` model (module
//! `types`). The units it writes are still `spec 0.1` text: how a `spec 0.3`
//! unit writes an instance is G8, slice B10 (records/spec-0.3.md), and no
//! command reads a `/4` answer before the switch.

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
    let types = request.model.as_ref().map(crate::types::Types::of_v2);
    let mut answer = crate::read_with(&request.options, &request.inputs, types.as_ref());
    answer.protocol = PROTOCOL.to_string();
    answer
}

//! The writer request of the draft `spec-plugin/4` (spec `docs/plugins.md`
//! §6.7; schema `crates/protocol/schemas/4/writer-request.schema.json`):
//! the request of `spec-plugin/2` with the model in `spec-model/2`. spec
//! speaks `/4` to no plugin until the switch (crate map §5.2 B12), and
//! `spec_protocol` has no type of it yet, so the request is typed here from
//! the schema, every key the schema requires required and no other key
//! taken.
//!
//! What the writer reads of the model in `spec-model/2` today is the service
//! view ([`service_view`], `ui_model::service_view_v2`), its machines from
//! the lifecycle document of `spec model --lifecycle`. The IR's pages wait
//! for `spec-model/2` data of `.model/` (records/spec-0.3.md): until then
//! [`crate::render_with_service`] renders the IR of a `spec-model/1` model
//! with this view.

use std::collections::BTreeMap;

use serde::Deserialize;
use spec_model::v2;
use ui_model::ServiceView;
use ui_model::lifecycle::Lifecycle;

use crate::Refusal;

/// The `protocol` of every message of `spec-plugin/4`.
pub const PROTOCOL: &str = spec_protocol::v4::PROTOCOL;

/// `{ protocol, contribution: "writer", plugin, options, model, digest,
/// schemas }`.
#[derive(Clone, Debug, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct WriterRequest {
    pub protocol: String,
    pub contribution: String,
    pub plugin: String,
    pub options: BTreeMap<String, String>,
    pub model: v2::Model,
    /// `v2::Model::digest` of the model.
    pub digest: String,
    pub schemas: BTreeMap<String, serde_json::Value>,
}

impl WriterRequest {
    /// The request `text`: JSON of the schema, of protocol [`PROTOCOL`] and
    /// contribution `writer`, its model of `spec-model/2`.
    pub fn from_json(text: &str) -> Result<WriterRequest, String> {
        let request: WriterRequest =
            serde_json::from_str(text).map_err(|e| format!("no {PROTOCOL} writer request: {e}"))?;
        if request.protocol != PROTOCOL {
            return Err(format!(
                "a request of {}, where this reads {PROTOCOL}",
                request.protocol
            ));
        }
        if request.contribution != "writer" {
            return Err(format!(
                "a request of a {}, where this reads a writer's",
                request.contribution
            ));
        }
        if request.model.version != v2::MODEL_VERSION {
            return Err(format!(
                "a model of {}, where {PROTOCOL} carries {}",
                request.model.version,
                v2::MODEL_VERSION
            ));
        }
        Ok(request)
    }
}

/// The service view of the request's model, its machines from `lifecycle`.
pub fn service_view(
    request: &WriterRequest,
    lifecycle: &Lifecycle,
) -> Result<ServiceView, Refusal> {
    crate::view_of(ui_model::service_view_v2(&request.model, lifecycle))
}

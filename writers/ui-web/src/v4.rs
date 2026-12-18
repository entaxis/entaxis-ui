//! The writer over the draft `spec-plugin/4` (spec `docs/plugins.md` §6.7):
//! `spec build --target ui-web` of a plugin that declares `protocol = 4`
//! sends `spec_protocol::v4::WriterRequest`, the model of the build's
//! sources in `spec-model/2` (a spec 0.1 unit's embedding, with its spans
//! under the node ids of `spec-model/2`), its digest, the options and the
//! schemas. The answer is `/2`'s `WriterAnswer` of `Version::V4`, its
//! coverage at spans of that model (`spec_protocol::v4::coverage_problems`).
//!
//! The service is read from the model as it comes: the service view of
//! `ui_model::service_view_v2`, its machines from spec's own lifecycle
//! document (`ui_model::lifecycle::Lifecycle::of_model`). The IR, the kit
//! and the console are read from the model's projection to `spec-model/1`
//! (`spec_model::v2::project`, spec's inverse of `embed`), which the
//! renderer reads: their units are spec 0.1, and the IR's type rules are
//! `spec-model/1` checks until the IR is written in spec 0.3
//! (records/spec-0.3.md). A model outside the image of `embed` is refused,
//! each form `project` names.

use spec_model::{Model, Span, v2};
use spec_protocol::v4::WriterRequest;
use spec_protocol::{CoverageEntry, File, Location, Version, WriterAnswer};
use ui_model::ServiceView;
use ui_model::lifecycle::Lifecycle;

use crate::{Options, Refusal, UNSUPPORTED};

/// The `protocol` of every message of `spec-plugin/4`.
pub const PROTOCOL: &str = spec_protocol::v4::PROTOCOL;

/// The answer to a writer request of `/4`: the files of every page of the
/// model and the coverage of what they show, or one error diagnostic and no
/// file.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    match Options::of(&request.options).and_then(|o| render(&request.model, &o)) {
        Ok((files, coverage)) => {
            let mut answer = WriterAnswer::of_version(Version::V4, files);
            answer.coverage.entries = coverage;
            answer
        }
        Err(refusal) => {
            let mut answer = WriterAnswer::of_version(Version::V4, Vec::new());
            answer.diagnostics.push(refusal.diagnostic());
            answer
        }
    }
}

/// The files of the pages of `model` and their coverage: each `ui::Page`
/// the model declares, and, when a page binds the service, each type the
/// console shows, its fields and its operations, at their spans in `model`.
/// An element without a span (a type `embed` adds, such as the alias
/// `Natural`, or a system's lifted lifecycle enum) has no entry.
pub fn render(
    model: &v2::Model,
    options: &Options,
) -> Result<(Vec<File>, Vec<CoverageEntry>), Refusal> {
    if model.version != v2::MODEL_VERSION {
        return Err(Refusal::invalid(
            format!(
                "a model of {}, where {PROTOCOL} carries {}",
                model.version,
                v2::MODEL_VERSION
            ),
            None,
        ));
    }
    let ir = v2::project(model).map_err(|unsupported| {
        let forms: Vec<String> = unsupported.forms.iter().map(|f| f.to_string()).collect();
        Refusal {
            code: UNSUPPORTED,
            message: format!(
                "ui-web reads the IR from the projection of the model to spec-model/1 \
                 (spec_model::v2::project), which this model has none of: {}",
                forms.join("; ")
            ),
            span: None,
        }
    })?;
    let mut shown: Option<ServiceView> = None;
    let files = crate::render_with_view(&ir, options, &mut || {
        let view = service_view(model)?;
        let value = crate::service::service_value(&view)?;
        shown = Some(view);
        Ok(value)
    })?;
    let mut coverage = pages(&ir, model);
    if let Some(view) = &shown {
        coverage.extend(service(view, model)?);
    }
    Ok((files, coverage))
}

/// The service view of `model`, its machines from its lifecycle document.
pub fn service_view(model: &v2::Model) -> Result<ServiceView, Refusal> {
    let lifecycle = Lifecycle::of_model(model).map_err(|e| Refusal {
        code: crate::INVALID,
        message: e.to_string(),
        span: None,
    })?;
    crate::view_of(ui_model::service_view_v2(model, &lifecycle))
}

/// The entry of the first of `nodes` with a span in `model`, mapped, its
/// kind the node's last kind (`system`, `type`, `state`, `operation`, ...).
fn mapped(model: &v2::Model, nodes: &[String]) -> Option<CoverageEntry> {
    let (node, span): (&String, &Span) = nodes
        .iter()
        .find_map(|n| model.spans.get(n).map(|s| (n, s)))?;
    let last = node.rsplit('/').next().unwrap_or(node);
    let kind = last.split(':').next().unwrap_or(last);
    Some(CoverageEntry::mapped(
        Location::range(&span.file, span.start, span.end),
        kind,
    ))
}

/// Each `ui::Page` of the IR, written as its file.
fn pages(ir: &Model, model: &v2::Model) -> Vec<CoverageEntry> {
    ir.instances
        .iter()
        .filter(|i| i.ty == "ui::Page")
        .filter_map(|i| mapped(model, &[format!("instance:{}", i.name)]))
        .collect()
}

/// Each type the console shows, its fields and its operations: a system's
/// params, state and lets, a served struct's fields.
fn service(view: &ServiceView, model: &v2::Model) -> Result<Vec<CoverageEntry>, Refusal> {
    let mut out = Vec::new();
    for t in crate::service::service_types(view)? {
        let system = format!("system:{}", t.name);
        let ty = format!("type:{}", t.name);
        out.extend(mapped(model, &[system.clone(), ty.clone()]));
        for f in &t.fields {
            out.extend(mapped(
                model,
                &[
                    format!("{system}/param:{}", f.name),
                    format!("{system}/state:{}", f.name),
                    format!("{system}/let:{}", f.name),
                    format!("{ty}/field:{}", f.name),
                ],
            ));
        }
        for e in &t.events {
            out.extend(mapped(model, &[format!("{system}/operation:{}", e.name)]));
        }
    }
    Ok(out)
}

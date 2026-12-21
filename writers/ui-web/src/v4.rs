//! The writer over the draft `spec-plugin/4` (spec `docs/plugins.md` §6.7):
//! `spec build --target ui-web` of a plugin that declares `protocol = 4`
//! sends `spec_protocol::v4::WriterRequest`, the model of the build's
//! sources in `spec-model/2` (a spec 0.1 unit's embedding, with its spans
//! under the node ids of `spec-model/2`), its digest, the options and the
//! schemas. The answer is a `WriterAnswer` of `Version::V4`, its coverage at
//! spans of that model (`spec_protocol::v4::coverage_problems`).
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
//!
//! A request of `/4` carries no route table, no resources and no libraries:
//! `/3` gives them a writer, and the schema of `/4` has no field for them
//! yet (spec w16-sysn bec9bb4, `docs/plugins.md` §6.7). The console on
//! `spec-service/4` therefore calls the paths of the default table
//! ([`default_table`]): the table `spec build` computes for a service of a
//! `spec-model/2` model built without a declared build (`docs/build.md`
//! §5.1, `docs/routes.md` §5), which the Go service on `spec-service/4`
//! serves. The writer writes no `routes.json` for it: the table is no
//! build's (records/spec-0.3.md, the merge onto main).

use spec_model::{Model, Span, v2};
use spec_protocol::routes::{FORMAT, Method, Route, RouteTable};
use spec_protocol::v4::WriterRequest;
use spec_protocol::{CoverageEntry, File, Location, Version, WriterAnswer, WrittenFile};
use ui_model::ServiceView;
use ui_model::lifecycle::Lifecycle;

use crate::{Options, Refusal, UNSUPPORTED};

/// The `protocol` of every message of `spec-plugin/4`.
pub const PROTOCOL: &str = spec_protocol::v4::PROTOCOL;

/// The package of the entaxis-ui IR, whose types are the writer's own
/// vocabulary and never service types: the console's build joins the
/// service with the IR, and `embed` keeps the collection the checker gives
/// the IR's record types there (`compat.collection`).
const IR_PACKAGE: &str = "ui";

/// The name the default table gives its build, which the messages of the
/// service view name: the table is no declared build's.
const DEFAULT_BUILD: &str = "spec-service/4";

/// The answer to a writer request of `/4`: the files of every page of the
/// model and the coverage of what they show, or one error diagnostic and no
/// file. An answer of `/4` holds text files alone (`schemas/4`
/// `writer-answer`: a file is its path and its text), so the writer carries
/// no layout module over `/4`: a graph known at run time alone, whose module
/// is a binary file, is refused by name, as by a writer without the module
/// (records/console-design.md D165).
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let result = Options::of(&request.options).and_then(|o| render(&request.model, &o));
    match result {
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
    let mut shown: Option<(ServiceView, RouteTable)> = None;
    let files = crate::render_with_view(&ir, options, &mut || {
        let view = service_view(model)?;
        let table = default_table(&view, model)?;
        let value = crate::service::service_value(&view, Some(&table))?;
        shown = Some((view, table));
        Ok(value)
    })?;
    let files = files
        .into_iter()
        .map(|f| match f {
            WrittenFile::Text(f) => Ok(f),
            WrittenFile::Bytes(b) => Err(Refusal::unsupported(
                format!(
                    "the file {} is binary, and an answer of {PROTOCOL} holds text files alone \
                     (schemas/4 writer-answer)",
                    b.path
                ),
                None,
            )),
        })
        .collect::<Result<Vec<File>, Refusal>>()?;
    let mut coverage = pages(&ir, model);
    if let Some((view, table)) = &shown {
        coverage.extend(service(view, table, model)?);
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

/// The collection of the type `name` of `model`: a system's `collection`,
/// or the `compat.collection` a served record of spec 0.1 keeps as a
/// struct.
fn collection<'m>(model: &'m v2::Model, name: &str) -> Option<&'m str> {
    model
        .systems
        .iter()
        .find(|s| s.name == name)
        .and_then(|s| s.collection.as_deref())
        .or_else(|| {
            model
                .types
                .iter()
                .find(|t| t.name == name)
                .and_then(|t| t.compat.as_ref())
                .map(|c| c.collection.as_str())
        })
}

/// The default table of the types of `view` that `model` gives a
/// collection, outside the IR's package, in the view's order (spec
/// `docs/routes.md` §5, `docs/build.md` §5.1): per type `T` with the
/// collection `c` and `n` the last part of its name with its first letter in
/// lower case, `<n>List` (`GET /api/<c>`), `<n>Show` (`GET /api/<c>/{id}`),
/// `<n>Fire` (`POST /api/<c>/{id}/{event}`), `<n>Ask` and `<n>AskBody`
/// (`GET` and `POST /api/<c>/{id}/queries/{query}`). Refused when no type is
/// served: the console would have no API to call.
pub fn default_table(view: &ServiceView, model: &v2::Model) -> Result<RouteTable, Refusal> {
    let mut routes = Vec::new();
    for t in view
        .types
        .iter()
        .filter(|t| t.package.as_deref() != Some(IR_PACKAGE))
    {
        let Some(c) = collection(model, &t.name) else {
            continue;
        };
        let base = t.name.rsplit("::").next().unwrap_or(&t.name);
        let mut first = base.chars();
        let n: String = first
            .next()
            .map(|f| f.to_lowercase().chain(first).collect())
            .unwrap_or_default();
        for (suffix, method, path, action) in [
            ("List", Method::Get, format!("/api/{c}"), "list"),
            ("Show", Method::Get, format!("/api/{c}/{{id}}"), "show"),
            (
                "Fire",
                Method::Post,
                format!("/api/{c}/{{id}}/{{event}}"),
                "fire",
            ),
            (
                "Ask",
                Method::Get,
                format!("/api/{c}/{{id}}/queries/{{query}}"),
                "ask",
            ),
            (
                "AskBody",
                Method::Post,
                format!("/api/{c}/{{id}}/queries/{{query}}"),
                "ask",
            ),
        ] {
            routes.push(Route {
                route: format!("{n}{suffix}"),
                method,
                path,
                target: format!("{action} {}", t.name),
                ..Route::default()
            });
        }
    }
    if routes.is_empty() {
        return Err(Refusal::invalid(
            "an entry argument of type ui::Service binds the service the model serves, and the \
             model serves no type: it declares no std::build::Api, which gives each type it serves \
             its collection (docs/contracts.md §1, Service collections), or its Api serves the \
             IR's own types only",
            None,
        ));
    }
    Ok(RouteTable {
        format: FORMAT.to_string(),
        build: DEFAULT_BUILD.to_string(),
        digest: String::new(),
        routes,
    })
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
fn service(
    view: &ServiceView,
    table: &RouteTable,
    model: &v2::Model,
) -> Result<Vec<CoverageEntry>, Refusal> {
    let mut out = Vec::new();
    for (t, _) in crate::service::service_types(view, table)? {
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

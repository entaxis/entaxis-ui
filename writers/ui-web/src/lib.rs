//! The writer `ui-web`: a static page from units of the entaxis-ui IR, as
//! `spec build --target ui-web` writes it to `<out>/ui-web/` (spec
//! `docs/plugins.md` §6.3): `index.html`, `app.css` and `app.js`.
//!
//! The writer renders whatever IR the model holds (org decision D-C1 = B,
//! adr-0015): each `ui::Page`, its entry component and every unit it
//! reaches, the Body forms, bindings, arguments, event bindings and actions
//! with their HTTP uses, form scopes and Query scopes, and the page's theme.
//! It holds no screen and no kit: the console is one such UI. What it does
//! not render it refuses by name (`ui-web-unsupported`), and an IR that
//! breaks a rule it relies on is `ui-web-invalid`; then nothing is written.
//!
//! - `index.html` holds the page's title, its HTML and its live program
//!   (records/console-design.md §4.1, D33): [`compile`] stages the page and
//!   maps each element to HTML, [`html`] writes everything production as
//!   HTML the browser shows without script, one `<template>` per live node,
//!   and the bindings and declared answer types of the live program (schema
//!   `ui-web/6`) as JSON.
//! - `app.css` is the theme's tokens, light and dark, above the fixed style
//!   sheet of `runtime/app.css`.
//! - `app.js` is `runtime/app.js` verbatim, the same bytes for every page
//!   (records/console-design.md D12): it holds no mapping of elements; it
//!   clones the templates, fills the live places from the service's data,
//!   and handles the events and requests.
//!
//! A model may hold documents of the catalog contract `contracts::document`
//! beside or instead of `ui::Page`s (records/console-design.md D70): before
//! the compile step, [`lowering`] turns each Document into a `ui::Page` at
//! `<path>.html`, its entry Component and its Elements, which the one
//! mapping of elements to HTML renders as it renders any IR. The model must
//! hold the IR, the package `ui`, whose default theme the pages take.
//!
//! A page's file may lie below the site's root directory (`guide/start.html`,
//! records/console-design.md D58): its links to `app.css`, `app.js` and the
//! site's documents go up as many directories, and its live program holds
//! that way up as `root` for the links the runtime fills.
//!
//! The page calls the relative paths its routes name on the origin that
//! serves it (`routes`, spec docs/routes.md, records/console-design.md D67):
//! any path of routes.md's grammar but the paths it holds for health, the
//! dev controls and the front end's own files; a page below the site's root
//! goes up first. Nothing is laid out by the writer: until the layout
//! library's built-ins exist (org adr-0040), the page flows in the browser.
//! The one exception is a Graph's drawing ([`diagram`], records/console-design.md
//! D89 to D91), whose positions the writer takes from the layout library
//! ui-layout itself (`ui_layout::diagram::graph_place`) when the graph is
//! known as the page is built; a graph known at run time alone the runtime
//! places with ui-layout's wasm module, when the host serves it ([`Serving`],
//! D93).
//!
//! The page's arguments bind its entry's parameters of plain values (Text,
//! Natural, Bool), which the page shows as they are (records/console-design.md
//! D47). An entry argument of type `ui::Service` takes the service view of the
//! model (records/console-design.md §2.1): the types the model gives a
//! collection (`TypeDecl.collection`, spec batch 2b, S-1) outside the IR's
//! package `ui`, each with its collection, which the console's route plan
//! puts under `api/<collection>` (`console/console.spec`).

mod answer;
mod compile;
mod diagram;
mod expr;
mod html;
mod lowering;
mod messages;
mod model;
mod page;
mod routes;
mod service;
mod types;

use std::collections::BTreeSet;

use serde_json::json;
use spec_model::{Model, Span};
use spec_protocol::{Diagnostic, File, WriterAnswer, WriterRequest};

use crate::expr::PVal;
use crate::model::Ir;

/// The writer's name (`spec build --target ui-web`).
pub const WRITER: &str = "ui-web";

/// The runtime, written as `app.js` for every page.
pub const RUNTIME: &str = include_str!("../runtime/app.js");

/// The fixed part of `app.css`, below the theme's tokens.
pub const STYLE: &str = include_str!("../runtime/app.css");

/// The schema of the live program in `index.html`.
pub const SCHEMA: &str = "ui-web/6";

/// The glue of ui-layout's wasm module, which cir's wasm writer writes in
/// library mode (`task layout:wasm`), served beside `app.js`
/// (records/console-design.md D93).
pub const LAYOUT_MODULE: &str = "graph.mjs";

/// ui-layout's wasm module, served beside `app.js` and its glue (D93).
pub const LAYOUT_WASM: &str = "graph.wasm";

/// What the host that serves the pages serves beside them.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Serving {
    /// ui-layout's wasm module and its glue, [`LAYOUT_WASM`] and
    /// [`LAYOUT_MODULE`], beside `app.js`: a page may then draw a graph
    /// known at run time alone, which the runtime places with the module
    /// (records/console-design.md D93). spec's writer protocol answers text
    /// files alone (spec S-11, spec-plugin/3), so a writer request cannot
    /// ship them: [`write`] serves none and refuses such a graph by name.
    pub layout_module: bool,
}

/// The code of an IR that breaks a rule the writer relies on.
pub const INVALID: &str = "ui-web-invalid";

/// The code of an IR the writer does not render.
pub const UNSUPPORTED: &str = "ui-web-unsupported";

/// Why nothing is written: a code, a message that names the instance and
/// the form, and the span of the instance when the model has it.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Refusal {
    pub code: &'static str,
    pub message: String,
    pub span: Option<Span>,
}

impl Refusal {
    pub(crate) fn invalid(message: impl Into<String>, span: Option<Span>) -> Self {
        Refusal {
            code: INVALID,
            message: message.into(),
            span,
        }
    }

    pub(crate) fn unsupported(message: impl Into<String>, span: Option<Span>) -> Self {
        Refusal {
            code: UNSUPPORTED,
            message: message.into(),
            span,
        }
    }

    /// The refusal as the error diagnostic of a writer's answer.
    pub fn diagnostic(&self) -> Diagnostic {
        Diagnostic::error(self.code, self.message.clone(), self.span.clone())
    }
}

/// The answer to a writer request: the files of every page of the model, or
/// one error diagnostic and no file.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let result = if request.options.is_empty() {
        render(&request.model)
    } else {
        Err(Refusal::invalid(
            format!(
                "the writer ui-web reads no option; given: {}",
                request
                    .options
                    .keys()
                    .cloned()
                    .collect::<Vec<_>>()
                    .join(", ")
            ),
            None,
        ))
    };
    match result {
        Ok(files) => WriterAnswer::new(files),
        Err(refusal) => WriterAnswer {
            diagnostics: vec![refusal.diagnostic()],
            ..WriterAnswer::new(Vec::new())
        },
    }
}

/// A page's file: page-safe segments joined by `/`, the last a document
/// name, `^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$` (`ui::Page` rule
/// pageFile, records/console-design.md D58).
fn page_file(file: &str) -> bool {
    let safe = |s: &str| {
        !s.is_empty()
            && s.bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
    };
    let (dirs, name) = file.rsplit_once('/').unwrap_or(("", file));
    name.strip_suffix(".html").is_some_and(safe) && (dirs.is_empty() || dirs.split('/').all(safe))
}

/// The files of the model's pages, the documents' lowered pages among them;
/// the service view is the model's. Nothing is served beside them
/// ([`Serving`]).
pub fn render(model: &Model) -> Result<Vec<File>, Refusal> {
    render_serving(model, Serving::default())
}

/// The files of the model's pages, as [`render`] writes them, for a host
/// that serves `serving` beside them.
pub fn render_serving(model: &Model, serving: Serving) -> Result<Vec<File>, Refusal> {
    let lowered = lowering::lower(model)?;
    render_pages(lowered.as_ref().unwrap_or(model), serving, &mut || {
        let view = ui_model::service_view(model).map_err(|e| Refusal {
            code: e.code(),
            message: e.to_string(),
            span: None,
        })?;
        service::service_value(&view)
    })
}

fn render_pages(
    model: &Model,
    serving: Serving,
    service: &mut dyn FnMut() -> Result<PVal, Refusal>,
) -> Result<Vec<File>, Refusal> {
    let ir = Ir::new(model);
    let pages = ir.of_type("ui::Page");
    if pages.is_empty() {
        return Err(Refusal::invalid(
            "the model holds no ui::Page and no document of contracts::document: the writer \
             ui-web has nothing to write",
            None,
        ));
    }
    let mut known: Option<PVal> = None;
    let mut cached = || -> Result<PVal, Refusal> {
        if let Some(v) = &known {
            return Ok(v.clone());
        }
        let v = service()?;
        known = Some(v.clone());
        Ok(v)
    };
    // The files ui-web writes, whose paths no call of a page takes (spec
    // docs/routes.md §3.1, front-end-route).
    let mut written = vec!["app.css", "app.js"];
    if serving.layout_module {
        written.extend([LAYOUT_MODULE, LAYOUT_WASM]);
    }
    for p in &pages {
        written.push(p.req_text("file")?);
    }
    let front = routes::FrontEnd::new(written);
    let mut files = Vec::new();
    let mut names = BTreeSet::new();
    let mut theme: Option<&str> = None;
    for p in &pages {
        let file = p.req_text("file")?;
        if let Some(problem) = spec_protocol::path_problem(file) {
            return Err(p.invalid(format!("the file `{file}`: {problem}")));
        }
        if !page_file(file) {
            return Err(p.invalid(format!(
                "the file `{file}` is no document of the site: page-safe segments joined by `/`, \
                 the last a document name, ^([a-zA-Z0-9_-]+/)*[a-zA-Z0-9_-]+[.]html$ (rule \
                 pageFile)"
            )));
        }
        // A page below the site's root directory reaches the style sheet,
        // the runtime and the site's other documents up as many directories.
        let root = "../".repeat(file.matches('/').count());
        if !names.insert(file) {
            return Err(p.invalid(format!("a second page is written to `{file}`")));
        }
        let page_theme = p.req_reference("theme")?;
        match theme {
            None => theme = Some(page_theme),
            Some(t) if t == page_theme => {}
            Some(t) => {
                return Err(p.unsupported(format!(
                    "the theme `{page_theme}` beside `{t}`: the pages share one app.css"
                )));
            }
        }
        let title = p.req_text("title")?;
        let program = compile::Compiler::new(&ir, &root, &front).page(p, &mut cached)?;
        let written = html::write(&program.root);
        let mut live = json!({
            "schema": SCHEMA,
            "uses": program.uses,
            "types": program.types,
            "bindings": written.bindings,
        });
        if !root.is_empty() {
            live["root"] = json!(root);
        }
        files.push(File {
            path: file.to_string(),
            text: page::index_html(title, &written.html, &live.to_string(), &root),
        });
    }
    let themes = page::themes(&ir, theme.expect("a page has a theme"))?;
    // app.css and app.js are written once, in the site's root directory.
    files.push(File {
        path: "app.css".into(),
        text: page::app_css(&themes, STYLE),
    });
    files.push(File {
        path: "app.js".into(),
        text: RUNTIME.into(),
    });
    Ok(files)
}

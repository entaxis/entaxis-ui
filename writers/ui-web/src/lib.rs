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
//!   `ui-web/8`) as JSON.
//! - `app.css` is the theme's tokens, light and dark, above the fixed style
//!   sheet of `runtime/app.css`.
//! - `app.js` is `runtime/app.js` verbatim, the same bytes for every page
//!   (records/console-design.md D12): it holds no mapping of elements; it
//!   clones the templates, fills the live places from the service's data,
//!   and handles the events and requests.
//!
//! The plugin's option `output` (records/console-design.md D104) writes each
//! page as `single-file` instead: the page alone, its `<style>` the text of
//! `app.css` and its module script the runtime, byte for byte, so a report
//! mailed or archived as one file shows as it does in the site. A single
//! file opened from file:// is a static report with no API, so a page with
//! live bindings is refused by name: a page that talks to an API is served
//! same-origin by the service at `/`.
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
//! goes up first. A writer's request of spec-plugin/3 carries the route
//! table of the build the pages call (`WriterRequest.routes`, routes.md
//! §7.4, D160): a console's Build names the served build in `routesOf`. The
//! site holds that table as `routes.json` beside `app.css` (routes.md §7.1,
//! §8.4), no route of it may take a file or a directory the writer writes
//! (`front-end-route`), and a served build of the table whose model holds
//! no page is written as nothing, with a note. Nothing is laid out by the
//! writer: until the layout library's built-ins exist (org adr-0040), the
//! page flows in the browser. The one exception is a Graph's drawing
//! ([`diagram`], records/console-design.md D121 to D123), whose positions
//! the writer takes from the layout library ui-layout itself
//! (`ui_layout::diagram::graph_place`) when the graph is known as the page
//! is built; a graph known at run time alone the runtime places with
//! ui-layout's wasm module, when the host serves it ([`Serving`], D125).
//!
//! A build may name a branding overlay, the writer's option `overlay`
//! (records/console-design.md D99): the `ui::Overlay` of that name, whose
//! tokens lie over the page's theme, whose mode the pages show, and whose
//! brand and SVG logo every page shows: in the Brand of the page's own
//! Header, or in a banner above the content of a page without a Header, so
//! a page shows one banner (D118); a page whose Header holds no Brand is
//! refused under a brand. The logo is read from the directory of the unit
//! that declares the overlay and written beside the pages as `logo.svg`.
//!
//! The page's arguments bind its entry's parameters of plain values (Text,
//! Natural, Bool), which the page shows as they are (records/console-design.md
//! D47). An entry argument of type `ui::Service` takes the service view of the
//! model on the route table of the request (records/console-design.md §2.1,
//! D160): the types the table's targets name, each with the path of its
//! first `list` route and each event with the path of the first route that
//! fires it, which the console's plans take whole (`console/console.spec`);
//! nothing reads `TypeDecl.collection` or derives a path from a type's name.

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

use std::collections::{BTreeMap, BTreeSet};
use std::path::{Path, PathBuf};

use serde_json::json;
use spec_model::{Model, Span};
use spec_protocol::routes::RouteTable;
use spec_protocol::{Diagnostic, File, Severity, WriterAnswer, WriterRequest, WrittenFile};

use crate::expr::PVal;
use crate::model::Ir;

/// The writer's name (`spec build --target ui-web`).
pub const WRITER: &str = "ui-web";

/// The runtime, written as `app.js` for every page.
pub const RUNTIME: &str = include_str!("../runtime/app.js");

/// The fixed part of `app.css`, below the theme's tokens.
pub const STYLE: &str = include_str!("../runtime/app.css");

/// The schema of the live program in `index.html`.
pub const SCHEMA: &str = "ui-web/8";

/// The glue of ui-layout's wasm module, which cir's wasm writer writes in
/// library mode (`task layout:wasm`), served beside `app.js`
/// (records/console-design.md D125).
pub const LAYOUT_MODULE: &str = "graph.mjs";

/// ui-layout's wasm module, served beside `app.js` and its glue (D125).
pub const LAYOUT_WASM: &str = "graph.wasm";

/// What the host that serves the pages serves beside them.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Serving {
    /// ui-layout's wasm module and its glue, [`LAYOUT_WASM`] and
    /// [`LAYOUT_MODULE`], beside `app.js`: a page may then draw a graph
    /// known at run time alone, which the runtime places with the module
    /// (records/console-design.md D125). spec's writer protocol answers text
    /// files alone (spec S-11, spec-plugin/3), so a writer request cannot
    /// ship them: [`write`] serves none and refuses such a graph by name.
    pub layout_module: bool,
}

/// The code of an IR that breaks a rule the writer relies on.
pub const INVALID: &str = "ui-web-invalid";

/// The code of an IR the writer does not render.
pub const UNSUPPORTED: &str = "ui-web-unsupported";

/// The code of the note of a served build beside its front end, for which
/// the writer writes nothing (records/console-design.md D160).
pub const NOTHING: &str = "ui-web-nothing";

/// The file the route table a front end calls is written to, in the site's
/// root directory (spec docs/routes.md §7.1, §8.4).
pub const ROUTES: &str = "routes.json";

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

/// The option that says how the pages are written, [`Output`]
/// (records/console-design.md D104).
pub const OUTPUT: &str = "output";

/// The option that names the `ui::Overlay` laid over every page
/// (records/console-design.md D99).
pub const OVERLAY: &str = "overlay";

/// The options the writer reads, of its plugin's declaration
/// (`std::plugin::Plugin.options`, spec `docs/plugins.md` §6.1), which a
/// context block amends per profile: [`OUTPUT`] and [`OVERLAY`].
pub const OPTIONS: [&str; 2] = [OUTPUT, OVERLAY];

/// How the pages are written: a site, each page beside `app.css` and
/// `app.js` in the site's root directory (`site`, the default), or each page
/// one self-contained file that holds the style sheet and the runtime
/// (`single-file`), for a report mailed or archived as one file.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Output {
    #[default]
    Site,
    SingleFile,
}

impl Output {
    /// The output the option `output` names, `site` when it is absent;
    /// another value is refused by name.
    pub fn of(value: Option<&str>) -> Result<Output, Refusal> {
        match value {
            None | Some("site") => Ok(Output::Site),
            Some("single-file") => Ok(Output::SingleFile),
            Some(value) => Err(Refusal::invalid(
                format!(
                    "the option `{OUTPUT}` is `{value}`: it is `site`, each page beside app.css and \
                     app.js, or `single-file`, each page one file that holds both"
                ),
                None,
            )),
        }
    }
}

/// What a build asks of the writer beside its model.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Options {
    /// How the pages are written, the option `output`
    /// (records/console-design.md D104).
    pub output: Output,
    /// The name of the `ui::Overlay` laid over every page, the option
    /// `overlay` (records/console-design.md D99).
    pub overlay: Option<String>,
    /// The directory the model's source paths are relative to, where the
    /// files an overlay names are read: the working directory spec starts
    /// the writer in, `""`.
    pub project: PathBuf,
    /// The route table of the build the pages call (spec-plugin/3
    /// `WriterRequest.routes`, spec docs/routes.md §7.4): a console's Build
    /// names the served build in `routesOf` and gets its table, whose paths
    /// the service view takes (records/console-design.md D160).
    pub routes: Option<RouteTable>,
}

impl Options {
    /// The options of a writer request, [`OPTIONS`]; any other option, and
    /// another value of `output`, is refused by name.
    pub fn of(options: &BTreeMap<String, String>) -> Result<Options, Refusal> {
        let unknown: Vec<String> = options
            .keys()
            .filter(|k| !OPTIONS.contains(&k.as_str()))
            .map(|k| format!("`{k}`"))
            .collect();
        if !unknown.is_empty() {
            return Err(Refusal::invalid(
                format!(
                    "the writer ui-web reads the options `{OUTPUT}` (`site` or `single-file`) and \
                     `{OVERLAY}` alone; given: {}",
                    unknown.join(", ")
                ),
                None,
            ));
        }
        Ok(Options {
            output: Output::of(options.get(OUTPUT).map(String::as_str))?,
            overlay: options.get(OVERLAY).cloned(),
            project: PathBuf::new(),
            routes: None,
        })
    }
}

/// The answer to a writer request: the files of every page of the model, as
/// its options say, on the routes of the request's table, or one error
/// diagnostic and no file. A served build beside its front end, whose model
/// holds no page and no document, is written as nothing, with a note
/// (records/console-design.md D160): spec runs the writer on every Build of
/// the unit, the served one too (spec docs/plugins.md §6.3).
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let result = Options::of(&request.options).and_then(|o| {
        let options = Options {
            routes: request.routes.clone(),
            ..o
        };
        render_with(&request.model, &options)
    });
    match result {
        Ok(files) if files.is_empty() => {
            let mut note = Diagnostic::warning(
                NOTHING,
                format!(
                    "the build of the route table {} holds no ui::Page and no document of \
                     contracts::document: ui-web writes nothing for it; its front end is the \
                     Build that names it in routesOf",
                    request.routes.as_ref().map_or("", |t| t.build.as_str())
                ),
                None,
            );
            note.severity = Severity::Note;
            WriterAnswer {
                diagnostics: vec![note],
                ..WriterAnswer::new(Vec::new())
            }
        }
        Ok(files) => WriterAnswer {
            files,
            ..WriterAnswer::new(Vec::new())
        },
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

/// The files of the model's pages, the documents' lowered pages among them,
/// written as a site; the service view is the model's. Nothing is served
/// beside them ([`Serving`]).
pub fn render(model: &Model) -> Result<Vec<WrittenFile>, Refusal> {
    render_with(model, &Options::default())
}

/// The files of [`render`] with the build's `options`: the pages written as
/// a site or each as a single file (records/console-design.md D104), the
/// overlay laid over every page (D99).
pub fn render_with(model: &Model, options: &Options) -> Result<Vec<WrittenFile>, Refusal> {
    render_serving(model, options, Serving::default())
}

/// The stack the writer renders on (records/console-design.md D137). It
/// writes a page by recursion over its tree, an element through its
/// children and a call through its component's body, as deep as the page
/// nests and up to 64 calls; an unoptimized build takes some 80 KB of stack
/// per element, and a caller's thread, such as a test's of 2 MiB, does not
/// bound the pages the writer can write. Memory the thread does not touch
/// is not committed.
const STACK: usize = 64 * 1024 * 1024;

/// The files of [`render_with`] for a host that serves `serving` beside
/// them (records/console-design.md D125), rendered on a thread of the
/// writer's own with its stack of [`STACK`] bytes (D137).
pub fn render_serving(
    model: &Model,
    options: &Options,
    serving: Serving,
) -> Result<Vec<WrittenFile>, Refusal> {
    std::thread::scope(|s| {
        let rendering = std::thread::Builder::new()
            .name(WRITER.into())
            .stack_size(STACK)
            .spawn_scoped(s, || render_on_this_thread(model, options, serving))
            .map_err(|e| Refusal {
                code: UNSUPPORTED,
                message: format!("the writer cannot start the thread it renders on: {e}"),
                span: None,
            })?;
        rendering
            .join()
            .unwrap_or_else(|panic| std::panic::resume_unwind(panic))
    })
}

/// The files of [`render_serving`], rendered on the calling thread.
fn render_on_this_thread(
    model: &Model,
    options: &Options,
    serving: Serving,
) -> Result<Vec<WrittenFile>, Refusal> {
    let lowered = lowering::lower(model)?;
    render_pages(
        lowered.as_ref().unwrap_or(model),
        options,
        serving,
        &mut || {
            let view = ui_model::service_view(model).map_err(|e| Refusal {
                code: e.code(),
                message: e.to_string(),
                span: None,
            })?;
            service::service_value(&view, options.routes.as_ref())
        },
    )
}

/// The largest logo the writer reads, in bytes.
const MAX_LOGO: usize = 256 * 1024;

/// The file an overlay's logo is written to, in the site's root directory.
const LOGO: &str = "logo.svg";

/// The image formats a writer cannot write: its answer's files are text
/// (spec-plugin/2 `File {path, text}`).
const RASTER: [&str; 7] = ["png", "jpg", "jpeg", "webp", "gif", "avif", "bmp"];

/// The brand of the overlay `o` and the text of its logo: the logo is an SVG
/// file, its path page-safe segments joined by `/` relative to the
/// directory of the unit that declares the overlay, read below `project`.
fn brand(o: &model::Obj, project: &Path) -> Result<Option<(page::Brand, Option<String>)>, Refusal> {
    let name = o.text("brand")?;
    let logo = o.text("logo")?;
    let name = match (name, logo) {
        (None, None) => return Ok(None),
        (None, Some(l)) => {
            return Err(o.invalid(format!(
                "the logo `{l}` needs the brand's name (`brand`), its text alternative"
            )));
        }
        (Some(n), _) if n.trim().is_empty() => {
            return Err(o.invalid("the brand's name is empty"));
        }
        (Some(n), _) => n.to_string(),
    };
    let Some(logo) = logo else {
        return Ok(Some((page::Brand { name, logo: None }, None)));
    };
    let segments = |s: &str| {
        s.split('/').all(|seg| {
            !seg.is_empty()
                && seg
                    .bytes()
                    .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-' || b == b'.')
                && seg != "."
                && seg != ".."
        })
    };
    let ext = logo
        .rsplit_once('.')
        .map(|(_, e)| e.to_ascii_lowercase())
        .unwrap_or_default();
    if RASTER.contains(&ext.as_str()) {
        return Err(o.unsupported(format!(
            "the logo `{logo}` is a raster image: a writer answers text files only (spec-plugin/2 \
             File {{path, text}}), so a raster logo waits on binary files in a writer's answer \
             (spec gap S-11); give an SVG"
        )));
    }
    if ext != "svg" || !segments(logo) || logo.starts_with('/') {
        return Err(o.invalid(format!(
            "the logo `{logo}` is no SVG file below the directory of its unit: page-safe \
             segments joined by `/`, the last ending in .svg"
        )));
    }
    let unit = o
        .span()
        .map(|s| PathBuf::from(s.file))
        .ok_or_else(|| o.invalid("the overlay has no span, so its logo has no directory"))?;
    let path = project
        .join(unit.parent().unwrap_or(Path::new("")))
        .join(logo);
    let bytes = std::fs::read(&path)
        .map_err(|e| o.invalid(format!("the logo `{logo}` cannot be read: {e}")))?;
    if bytes.len() > MAX_LOGO {
        return Err(o.invalid(format!(
            "the logo `{logo}` is {} bytes, above {MAX_LOGO}",
            bytes.len()
        )));
    }
    let text = String::from_utf8(bytes)
        .map_err(|_| o.invalid(format!("the logo `{logo}` is no UTF-8 text")))?;
    let lower = text.to_ascii_lowercase();
    if !lower.contains("<svg") {
        return Err(o.invalid(format!("the logo `{logo}` holds no <svg> element")));
    }
    // The logo is shown by <img>, where nothing in it runs; opened on its
    // own from the site it would run in the site's origin, so it holds no
    // script, no foreign content and no event attribute.
    let event = lower.match_indices(" on").any(|(i, _)| {
        let rest = &lower[i + 3..];
        let name: String = rest
            .chars()
            .take_while(|c| c.is_ascii_lowercase())
            .collect();
        !name.is_empty() && rest[name.len()..].trim_start().starts_with('=')
    });
    if lower.contains("<script")
        || lower.contains("<foreignobject")
        || lower.contains("javascript:")
        || event
    {
        return Err(o.invalid(format!(
            "the logo `{logo}` holds a script, foreign content or an event attribute"
        )));
    }
    Ok(Some((
        page::Brand {
            name,
            logo: Some(LOGO.to_string()),
        },
        Some(text),
    )))
}

/// A text file of the answer.
fn text_file(path: impl Into<String>, text: impl Into<String>) -> WrittenFile {
    WrittenFile::from(File {
        path: path.into(),
        text: text.into(),
    })
}

fn render_pages(
    model: &Model,
    options: &Options,
    serving: Serving,
    service: &mut dyn FnMut() -> Result<PVal, Refusal>,
) -> Result<Vec<WrittenFile>, Refusal> {
    let ir = Ir::new(model);
    let pages = ir.of_type("ui::Page");
    if pages.is_empty() && options.routes.is_some() {
        // A served build beside its front end (records/console-design.md
        // D160): its model holds the service alone, and none of the IR an
        // overlay would name.
        return Ok(Vec::new());
    }
    let overlay = match &options.overlay {
        Some(name) => Some(ir.obj(name, "ui::Overlay")?),
        None => None,
    };
    let layer = match &overlay {
        Some(o) => Some(page::Layer::read(&ir, o)?),
        None => None,
    };
    let branded = match &overlay {
        Some(o) => brand(o, &options.project)?,
        None => None,
    };
    // A single file is the page alone (D104): an overlay's logo, a file
    // beside the pages, has no place in it.
    if let (Output::SingleFile, Some(o), Some((_, Some(_)))) = (options.output, &overlay, &branded)
    {
        return Err(o.unsupported(
            "its logo is written beside the pages as logo.svg, and a single file (output = \
             single-file) is the page alone: lay an overlay without a logo over single files",
        ));
    }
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
    // docs/routes.md §3.1, front-end-route): a single file holds the style
    // sheet and the runtime.
    let mut written = match options.output {
        Output::Site => vec!["app.css", "app.js"],
        Output::SingleFile => Vec::new(),
    };
    // ui-layout's wasm module and its glue beside the runtime, when the host
    // serves them (D125); a single file is the page alone.
    if serving.layout_module && options.output == Output::Site {
        written.extend([LAYOUT_MODULE, LAYOUT_WASM]);
    }
    if let Some((_, Some(_))) = &branded {
        written.push(LOGO);
    }
    let table = options
        .routes
        .as_ref()
        .filter(|_| options.output == Output::Site);
    if table.is_some() {
        written.push(ROUTES);
    }
    for p in &pages {
        written.push(p.req_text("file")?);
    }
    let front = routes::FrontEnd::new(written);
    // No route of the table the pages call lies on a file or a directory
    // ui-web writes (spec docs/routes.md §3.1, §8.4): the service would
    // answer it in place of the front end, or the front end in its place.
    if let Some(t) = &options.routes {
        for r in &t.routes {
            if let Some(reason) = front.taken_by(&r.path) {
                return Err(Refusal {
                    code: routes::FRONT_END_ROUTE,
                    message: format!(
                        "the route {} ({} {} {}) of the table of build {} {reason}: move the \
                         route or the page (spec docs/routes.md §3.1, §8.4)",
                        r.route, r.method, r.path, r.target, t.build
                    ),
                    span: None,
                });
            }
        }
    }
    // Each page's file, title, HTML and live program, written once the
    // style sheet is known.
    let mut staged = Vec::new();
    let mut names = BTreeSet::new();
    let mut theme: Option<(&str, &str)> = None;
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
        let page_theme = (
            p.req_reference("theme")?,
            p.member("mode")?.unwrap_or("Dark"),
        );
        match theme {
            None => theme = Some(page_theme),
            Some(t) if t == page_theme => {}
            Some((t, m)) => {
                return Err(p.unsupported(format!(
                    "the theme `{}` in the mode {} beside `{t}` in the mode {m}: the pages share \
                     one app.css",
                    page_theme.0, page_theme.1
                )));
            }
        }
        let title = p.req_text("title")?;
        // An overlay's brand fills the page's Brand in its own Header, and
        // stands in a banner of its own only above a page without a Header:
        // a page shows one banner (records/console-design.md D118).
        let fill = branded.as_ref().map(|(b, _)| compile::BrandFill {
            name: b.name.clone(),
            logo: b.logo.as_ref().map(|f| format!("{root}{f}")),
        });
        let program = compile::Compiler::new(&ir, &root, &front)
            .with_brand(fill.as_ref())
            .page(p, &mut cached)?;
        if let Some((b, _)) = &branded
            && program.header
            && !program.brand
        {
            return Err(p.invalid(format!(
                "the page `{file}` holds its own Header without a Brand: the overlay's brand \
                 `{}` fills the Brand of a page's Header, and a page shows one banner \
                 (records/console-design.md D118)",
                b.name
            )));
        }
        let written = html::write(&program.root);
        // A single file opened from file:// is a static report with no API;
        // a page that talks to an API is served same-origin by the service
        // at `/` (records/console-design.md D104, org adr-0028 and adr-0029).
        if options.output == Output::SingleFile && !written.bindings.is_empty() {
            let calls = if program.uses.is_empty() {
                String::new()
            } else {
                let names: Vec<&str> = program.uses.keys().map(String::as_str).collect();
                format!(", which call {}", names.join(", "))
            };
            return Err(p.unsupported(format!(
                "the page `{file}` has {} live bindings{calls}, and output = single-file writes \
                 a static report, opened from file:// with no API: a page with live bindings is \
                 served same-origin by the service at `/` (output = site)",
                written.bindings.len()
            )));
        }
        let mut live = json!({
            "schema": SCHEMA,
            "uses": program.uses,
            "types": program.types,
            "bindings": written.bindings,
        });
        if !root.is_empty() {
            live["root"] = json!(root);
        }
        // What the page shows for an unknown value of a spec-model/2 answer:
        // the IR's text, never the runtime's (records/console-design.md D144).
        if program.model2 {
            live["unknown"] = json!(p.req_text("unknownText")?);
        }
        staged.push((
            file,
            title,
            written.html,
            program.main,
            live.to_string(),
            root,
            program.header,
        ));
    }
    let (theme, mode) = theme.expect("a page has a theme");
    let themes = page::themes(&ir, theme, mode, STYLE, layer.as_ref())?;
    let css = page::app_css(&themes, STYLE);
    let brand = branded.as_ref().map(|(b, _)| b);
    let mut files = Vec::new();
    match options.output {
        Output::Site => {
            for (file, title, html, main, live, root, header) in &staged {
                files.push(text_file(
                    file.to_string(),
                    page::index_html(
                        title,
                        html,
                        *main,
                        live,
                        &page::Assets::Linked { root },
                        brand.filter(|_| !header),
                    ),
                ));
            }
            // app.css and app.js are written once, in the site's root
            // directory, and so is the overlay's logo.
            files.push(text_file("app.css", css));
            files.push(text_file("app.js", RUNTIME));
            // The table the pages were built with, which a deployment
            // compares with its own (spec docs/routes.md §7.1, §8.4,
            // stale-front-end).
            if let Some(t) = table {
                let json = serde_json::to_string_pretty(t).expect("a route table serializes");
                files.push(text_file(ROUTES, json + "\n"));
            }
            if let Some((_, Some(svg))) = &branded {
                files.push(text_file(LOGO, svg.clone()));
            }
        }
        Output::SingleFile => {
            // Each page holds the style sheet and the runtime as they are,
            // which neither may close nor confuse their elements.
            if !page::inline_safe(&css, "style") || !page::inline_safe(RUNTIME, "script") {
                return Err(Refusal::invalid(
                    "the style sheet or the runtime holds the end tag of its element, a comment's \
                     start or a script's: it cannot stand inline in a single file",
                    None,
                ));
            }
            let assets = page::Assets::Inline {
                css: &css,
                js: RUNTIME,
            };
            for (file, title, html, main, live, _, header) in &staged {
                files.push(text_file(
                    file.to_string(),
                    page::index_html(
                        title,
                        html,
                        *main,
                        live,
                        &assets,
                        brand.filter(|_| !header),
                    ),
                ));
            }
        }
    }
    Ok(files)
}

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
//!   `ui-web/12`) as JSON.
//! - `app.css` is the theme's tokens, light and dark, above the fixed style
//!   sheet of `runtime/app.css` and `runtime/site.css`.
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
//! same-origin by the service at `/`, or shows the answers recorded with the
//! build, the `ui::Recording` the option `recorded` names (D211). Filters read the rows the page shows
//! and call nothing, so a single file holds them (D187). Its raster images
//! and an overlay's logo, icon and font files are data URLs of their bytes,
//! its SVG images stand in it (D161, D194).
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
//! goes up first. A site served below a folder names the address on its
//! server that the paths start from with the option `data` (D216), and a
//! page of one file with live bindings is written with it too. A writer's
//! request carries the route table of the build the pages call
//! (`WriterRequest.routes`, routes.md §7.4, D160): a console's Build names
//! the served build in `routesOf`. The site holds that table as
//! `routes.json` beside `app.css` (routes.md §7.1, §8.4), no route of it may
//! take a file or a directory the writer writes (`front-end-route`), and a
//! served build of the table whose model holds no page is written as nothing,
//! with a note. Nothing is laid out by the
//! writer: until the layout library's built-ins exist (org adr-0040), the
//! page flows in the browser. The one exception is a Graph's drawing
//! ([`diagram`], records/console-design.md D121 to D123), whose positions
//! the writer takes from the layout library ui-layout itself
//! (`ui_layout::diagram::graph_place`) when the graph is known as the page
//! is built; a graph known at run time alone the runtime places with
//! ui-layout's wasm module (D125), which the writer answers beside the pages
//! when its build carries it ([`LayoutModule`], D165).
//!
//! A build may name a branding overlay, the writer's option `overlay`
//! (records/console-design.md D99): the `ui::Overlay` of that name, whose
//! tokens lie over the page's theme, whose mode the pages show, and whose
//! brand and logo every page shows: in the Brand of the page's own Header,
//! or in a banner above the content of a page without a Header, so a page
//! shows one banner (D118); a page whose Header holds no Brand is refused
//! under a brand. The logo is a resource the build ships, an SVG or a
//! raster image, written beside the pages at its path, or in a single file
//! as the data URL of its bytes (D161). So are the overlay's icon, which each
//! page's head links, and its font files, which the style sheet declares for
//! the families the tokens' faces name (D194, module `fonts`).
//!
//! An Image shows the picture of its `source`, a `std::core::Resource` of
//! placement Product whose bytes the writer's request
//! carries (`WriterRequest.resources`, records/console-design.md D161,
//! module `images`): an SVG is written into the page, any other image beside
//! the pages at the resource's path as a binary file, or in a single file as
//! a data URL. No picture comes from an external URL or from the disk.
//!
//! The page's arguments bind its entry's parameters of plain values (Text,
//! Natural, Bool), which the page shows as they are (records/console-design.md
//! D47). An argument of form Record gives a parameter of a record type of
//! the model one instance by its name, and one of form Instances gives a
//! parameter of type `List<T>` every instance of the record type `T` in the
//! model's order (D170, module `records`): the page shows what the model
//! stores for them, a field, a field through a reference and the number of
//! items of a list, each read as a run reads a field through a reference.
//! The writer evaluates no value. A derived field and a field a run changes
//! are shown over spec-plugin/4, whose request carries the values spec
//! evaluated (module `evaluated`), and refused over spec-plugin/3; an answer
//! of a query and a field without a value are refused over both, by the page,
//! the path and the field.
//! An entry argument of type `ui::Model` takes the model the page is built
//! from and no argument (D171): its `digest` is the digest of the writer's
//! request, `sha256:` and 64 hexadecimal digits, which the writer shows as
//! the request carries it and does not compute beside it; a call on a model
//! without a request shows the model's own (`Model::digest`).
//! An entry argument of type `ui::Service` takes the service view of the
//! model on the route table of the request (records/console-design.md §2.1,
//! D160): the types the table's targets name, each with the path of its
//! first `list` route and each event with the path of the first route that
//! fires it, which the console's plans take whole (`console/console.spec`);
//! nothing reads `TypeDecl.collection` or derives a path from a type's name.
//!
//! Over the draft spec-plugin/4 ([`v4`], records/spec-0.3.md) the request
//! carries the model in `spec-model/2`: the service view is read from that
//! model, the console reads `spec-service/4`, and its paths are those of the
//! route table of the request, or without one those of the default table
//! spec builds that service with ([`v4::default_table`]).

mod answer;
mod compile;
mod declared;
mod diagram;
mod evaluated;
mod expr;
mod figure;
mod fonts;
mod html;
mod images;
mod line;
mod lowering;
pub mod markdown;
mod messages;
mod model;
mod page;
mod records;
mod ring;
mod routes;
mod run;
mod service;
mod stage;
mod time;
mod types;
pub mod v4;

use std::collections::{BTreeMap, BTreeSet};

use serde_json::json;
use spec_model::{Model, Span};
use spec_protocol::routes::RouteTable;
use spec_protocol::{
    BinaryFile, CoverageEntry, Diagnostic, File, Severity, Version, WriterAnswer, WriterRequest,
    WrittenFile,
};

use crate::evaluated::Records;
use crate::expr::PVal;
use crate::images::Picture;
use crate::model::Ir;

/// The writer's name (`spec build --target ui-web`).
pub const WRITER: &str = "ui-web";

/// The runtime, written as `app.js` for every page.
pub const RUNTIME: &str = include_str!("../runtime/app.js");

/// The fixed part of `app.css`, below the theme's tokens: the look of the
/// kit's applications and documents, then of a site's pages. An `@media`
/// query in it that reads a token is written with the token's value.
pub const STYLE: &str = concat!(
    include_str!("../runtime/app.css"),
    include_str!("../runtime/site.css")
);

/// The schema of the live program in `index.html`.
pub const SCHEMA: &str = "ui-web/12";

/// The file of the glue of ui-layout's wasm module beside `app.js`
/// (records/console-design.md D125).
pub const LAYOUT_MODULE: &str = "graph.mjs";

/// The file of ui-layout's wasm module beside `app.js` and its glue (D125).
pub const LAYOUT_WASM: &str = "graph.wasm";

/// ui-layout's wasm module and its glue, as cir's wasm writer writes them in
/// library mode (`cir translate writers/layout --to wasm --library`, `task
/// layout:wasm`), which the runtime loads to place a graph known at run
/// time alone (records/console-design.md D125). A writer that carries them
/// ([`Options::layout`]) holds [`LAYOUT_MODULE`] and [`LAYOUT_WASM`] as
/// files of its front end, so no call and no route takes their paths, and
/// answers them beside the pages, the glue a text file and the module a
/// binary file, when a page draws such a graph; without
/// them such a graph is refused by name (D165).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct LayoutModule {
    /// The glue, an ES module that loads the wasm module (`graph.mjs`).
    pub glue: &'static str,
    /// The wasm module (`graph.wasm`).
    pub wasm: &'static [u8],
}

/// The page's module of entaxis-host-web beside `app.js`, which is its
/// worker too (records/run-host-design.md §4.2, §5.2).
pub const RUN_MODULE: &str = "entaxis-host-web.js";

/// The wasm-bindgen glue of entaxis-host's page host, beside the module, for
/// a compiled program (the module's default `program.host`).
pub const RUN_HOST_GLUE: &str = "entaxis_host_web.js";

/// entaxis-host's page host as wasm, which its glue loads beside it.
pub const RUN_HOST_WASM: &str = "entaxis_host_web_bg.wasm";

/// The wasm-bindgen glue of cir's interpreter cir-run-web, for a cir/1
/// program.
pub const RUN_INTERPRETER_GLUE: &str = "cir_run_web.js";

/// cir's interpreter as wasm with the page host linked in, which its glue
/// loads beside it.
pub const RUN_INTERPRETER_WASM: &str = "cir_run_web_bg.wasm";

/// What a page needs to run a program in a worker (records/run-host-design.md
/// §5.2): entaxis-host's page module, its host for a compiled program and
/// cir's interpreter for a cir/1 program with that host linked in, built at
/// one pinned revision (`task run-host`), which spec-ui builds in with its
/// feature `run-host`. A writer that carries them ([`Options::run_host`])
/// holds their files as files of its front end, and answers the module and
/// the files of the forms its pages run beside the pages; without them a page
/// that runs a program is refused by name.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct RunHost {
    /// The page's module and its worker ([`RUN_MODULE`]).
    pub module: &'static str,
    /// The host's glue ([`RUN_HOST_GLUE`]).
    pub host_glue: &'static str,
    /// The host ([`RUN_HOST_WASM`]).
    pub host_wasm: &'static [u8],
    /// The interpreter's glue ([`RUN_INTERPRETER_GLUE`]).
    pub interpreter_glue: &'static str,
    /// The interpreter ([`RUN_INTERPRETER_WASM`]).
    pub interpreter_wasm: &'static [u8],
}

impl RunHost {
    /// The files a program of `form` needs beside the module, by name.
    fn of(&self, form: run::Form) -> [(&'static str, &'static [u8]); 2] {
        match form {
            run::Form::Compiled => [
                (RUN_HOST_GLUE, self.host_glue.as_bytes()),
                (RUN_HOST_WASM, self.host_wasm),
            ],
            run::Form::Interpreted => [
                (RUN_INTERPRETER_GLUE, self.interpreter_glue.as_bytes()),
                (RUN_INTERPRETER_WASM, self.interpreter_wasm),
            ],
        }
    }
}

/// The code of an IR that breaks a rule the writer relies on.
pub const INVALID: &str = "ui-web-invalid";

/// The code of an IR the writer does not render.
pub const UNSUPPORTED: &str = "ui-web-unsupported";

/// The code of the note of a served build beside its front end, for which
/// the writer writes nothing (records/console-design.md D160).
pub const NOTHING: &str = "ui-web-nothing";

/// The code of the warning about a page that names no language
/// (records/console-design.md D232).
pub const NO_LANGUAGE: &str = "ui-web-no-language";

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

/// The option that names the address the data of the pages is read from,
/// [`DataAddress`] (records/console-design.md D216).
pub const DATA: &str = "data";

/// The option that names the language of every page that names none, such as
/// one written from a document (records/console-design.md D232).
pub const LANGUAGE: &str = "language";

/// The option that says how the pages are written, [`Output`]
/// (records/console-design.md D104).
pub const OUTPUT: &str = "output";

/// The option that names the `ui::Overlay` laid over every page
/// (records/console-design.md D99).
pub const OVERLAY: &str = "overlay";

/// The option that names the `ui::Recording` whose answers the pages show in
/// place of their origin's (records/console-design.md D211).
pub const RECORDED: &str = "recorded";

/// The option that says how the site is served, [`Serving`]
/// (records/run-host-design.md §6).
pub const SERVING: &str = "serving";

/// The options the writer reads, of its plugin's declaration
/// (`std::plugin::Plugin.options`, spec `docs/plugins.md` §6.1), which a
/// context block amends per profile: [`DATA`], [`LANGUAGE`], [`OUTPUT`],
/// [`OVERLAY`], [`RECORDED`] and [`SERVING`].
pub const OPTIONS: [&str; 6] = [DATA, LANGUAGE, OUTPUT, OVERLAY, RECORDED, SERVING];

/// The address on the server of the pages that the paths of their requests
/// start from (records/console-design.md D216), such as `/` or `/svc/`: the
/// page calls the server that serves it and no other, so it begins with one
/// `/` and has no host. Without one a page asks below the site's root
/// directory, which it reaches from its own folder.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct DataAddress(String);

impl DataAddress {
    /// The address the option `data` names: `/`, or path-safe segments each
    /// followed by `/`, none of them `.` or `..`; another value is refused
    /// by name.
    pub fn of(value: &str) -> Result<DataAddress, Refusal> {
        let safe = |segment: &str| {
            !matches!(segment, "" | "." | "..")
                && segment
                    .chars()
                    .all(|c| c.is_ascii_alphanumeric() || "._~-".contains(c))
        };
        let holds = value == "/"
            || value
                .strip_prefix('/')
                .and_then(|rest| rest.strip_suffix('/'))
                .is_some_and(|path| path.split('/').all(safe));
        if !holds {
            return Err(Refusal::invalid(
                format!(
                    "the option `{DATA}` is `{value}`: it is an address on the server of the \
                     page, `/` or segments of letters, digits, `.`, `_`, `~` and `-` between \
                     slashes, such as `/svc/`"
                ),
                None,
            ));
        }
        Ok(DataAddress(value.to_string()))
    }
}

/// How a site is served (records/run-host-design.md §6): by a host that
/// sends no response header of its own (`static`, the default: GitHub
/// Pages, a file server), or by a server that sends
/// `Cross-Origin-Opener-Policy: same-origin` and
/// `Cross-Origin-Embedder-Policy: require-corp` on every page and file
/// (`isolated`: serve.mjs), which a page that runs a program needs.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Serving {
    #[default]
    Static,
    Isolated,
}

impl Serving {
    /// The serving the option `serving` names, `static` when it is absent;
    /// another value is refused by name.
    pub fn of(value: Option<&str>) -> Result<Serving, Refusal> {
        match value {
            None | Some("static") => Ok(Serving::Static),
            Some("isolated") => Ok(Serving::Isolated),
            Some(value) => Err(Refusal::invalid(
                format!(
                    "the option `{SERVING}` is `{value}`: it is `static`, a host that sends no \
                     header of its own, or `isolated`, a server that sends \
                     Cross-Origin-Opener-Policy: same-origin and Cross-Origin-Embedder-Policy: \
                     require-corp"
                ),
                None,
            )),
        }
    }
}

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
    /// The address the data of the pages is read from, the option `data`
    /// (records/console-design.md D216).
    pub data: Option<DataAddress>,
    /// The language of every page that names none, the option `language`
    /// (records/console-design.md D232).
    pub language: Option<String>,
    /// How the pages are written, the option `output`
    /// (records/console-design.md D104).
    pub output: Output,
    /// How the site is served, the option `serving`
    /// (records/run-host-design.md §6).
    pub serving: Serving,
    /// The name of the `ui::Overlay` laid over every page, the option
    /// `overlay` (records/console-design.md D99).
    pub overlay: Option<String>,
    /// The name of the `ui::Recording` the pages answer their requests from,
    /// the option `recorded` (records/console-design.md D211).
    pub recorded: Option<String>,
    /// The bytes of the unit's resources
    /// (`WriterRequest.resources`, spec docs/resources.md §6), each by its
    /// resource's path: the pictures of Images, and the logo, the icon and
    /// the font files of an overlay (records/console-design.md D161, D194).
    pub resources: Vec<BinaryFile>,
    /// The route table of the build the pages call
    /// (`WriterRequest.routes`, spec docs/routes.md §7.4): a console's Build
    /// names the served build in `routesOf` and gets its table, whose paths
    /// the service view takes (records/console-design.md D160).
    pub routes: Option<RouteTable>,
    /// ui-layout's wasm module and its glue, which the writer answers beside
    /// the pages when a page draws a graph known at run time alone
    /// (records/console-design.md D165): spec-ui builds them in; a build
    /// without them refuses such a graph by name.
    pub layout: Option<LayoutModule>,
    /// The digest of the model the pages are built from
    /// (`WriterRequest.digest`), which an entry's parameter of type
    /// `ui::Model` shows (records/console-design.md D171); without one, as
    /// in a call on a model without a request, such a parameter shows the
    /// model's own digest.
    pub digest: Option<String>,
    /// entaxis-host's page host and cir's interpreter, which the writer
    /// answers beside a page that runs a program (records/run-host-design.md
    /// §5.2): spec-ui builds them in; a build without them refuses such a
    /// page by name.
    pub run_host: Option<RunHost>,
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
                    "the writer ui-web reads the options `{DATA}`, `{LANGUAGE}`, `{OUTPUT}` \
                     (`site` or `single-file`), `{OVERLAY}`, `{RECORDED}` and `{SERVING}` \
                     (`static` or `isolated`) alone; given: {}",
                    unknown.join(", ")
                ),
                None,
            ));
        }
        let language = options.get(LANGUAGE).cloned();
        if let Some(tag) = language.as_deref().filter(|tag| !page_language(tag)) {
            return Err(Refusal::invalid(
                format!("the option `{LANGUAGE}` is `{tag}`: {LANGUAGE_FORM}"),
                None,
            ));
        }
        Ok(Options {
            data: options
                .get(DATA)
                .map(|address| DataAddress::of(address))
                .transpose()?,
            language,
            output: Output::of(options.get(OUTPUT).map(String::as_str))?,
            serving: Serving::of(options.get(SERVING).map(String::as_str))?,
            overlay: options.get(OVERLAY).cloned(),
            recorded: options.get(RECORDED).cloned(),
            resources: Vec::new(),
            routes: None,
            layout: None,
            digest: None,
            run_host: None,
        })
    }
}

/// The answer to a writer request: the files of every page of the model, as
/// its options say, on the routes of the request's table, or one error
/// diagnostic and no file. A served build beside its front end, whose model
/// holds no page and no document, is written as nothing, with a note
/// (records/console-design.md D160): spec runs the writer on every Build of
/// the unit, the served one too (spec docs/plugins.md §6.3). The writer
/// carries no layout module: a graph known at run time alone is refused.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    write_with(request, None)
}

/// The answer of [`write`] by a writer that carries `layout`, ui-layout's
/// wasm module and its glue, which it answers beside the pages when a page
/// draws a graph known at run time alone (records/console-design.md D165).
pub fn write_with(request: &WriterRequest, layout: Option<LayoutModule>) -> WriterAnswer {
    write_carrying(request, layout, None)
}

/// The answer of [`write`] by a writer that carries `layout` and
/// `run_host`, entaxis-host's page host and cir's interpreter, which it
/// answers beside a page that runs a program (records/run-host-design.md
/// §5.2).
pub fn write_carrying(
    request: &WriterRequest,
    layout: Option<LayoutModule>,
    run_host: Option<RunHost>,
) -> WriterAnswer {
    let result = Options::of(&request.options).and_then(|o| {
        let options = Options {
            routes: request.routes.clone(),
            resources: request.resources.clone(),
            layout,
            digest: Some(request.digest.clone()),
            run_host,
            ..o
        };
        rendered(&request.model, &options)
    });
    answer(
        Version::V3,
        result.map(|rendered| (rendered, Vec::new())),
        request.routes.as_ref(),
    )
}

/// The answer of `version`: the files and the coverage of what they show, or
/// the refusal. No file is written as nothing, with a note: the model of a
/// served build on `routes` holds no page (records/console-design.md D160).
fn answer(
    version: Version,
    result: Result<(Rendered, Vec<CoverageEntry>), Refusal>,
    routes: Option<&RouteTable>,
) -> WriterAnswer {
    let mut answer = WriterAnswer::of_version(version, Vec::new());
    match result {
        Ok((rendered, _)) if rendered.files.is_empty() => {
            let mut note = Diagnostic::warning(
                NOTHING,
                format!(
                    "the build of the route table {} holds no ui::Page and no document of \
                     contracts::document: ui-web writes nothing for it; its front end is the \
                     Build that names it in routesOf",
                    routes.map_or("", |t| t.build.as_str())
                ),
                None,
            );
            note.severity = Severity::Note;
            answer.diagnostics.push(note);
        }
        Ok((rendered, coverage)) => {
            answer.files = rendered.files;
            answer.coverage.entries = coverage;
            answer.diagnostics = rendered.warnings;
        }
        Err(refusal) => answer.diagnostics.push(refusal.diagnostic()),
    }
    answer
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

/// The answers of the `ui::Recording` `name` as the live program holds them:
/// `[status, body]` by the method and the path of the request
/// (records/console-design.md D211).
fn recording(ir: &Ir, name: &str) -> Result<serde_json::Value, Refusal> {
    let recording = ir.obj(name, "ui::Recording")?;
    let mut out = serde_json::Map::new();
    for (field, method) in [("reads", "GET"), ("commands", "POST")] {
        for answer in recording.references(field)? {
            let answer = ir.obj(answer, "ui::RecordedAnswer")?;
            out.insert(
                format!("{method} {}", answer.req_text("path")?),
                json!([answer.nat("status")?, answer.req_text("body")?]),
            );
        }
    }
    Ok(out.into())
}

/// Whether a live binding of a page reads and changes that page alone: rows
/// that their filters choose, and the text that counts them (D187), the
/// drawing of a Stage (D236), and a button that copies a text (D239).
fn of_the_page(binding: &serde_json::Value) -> bool {
    binding.as_object().is_some_and(|b| {
        b.iter().all(|(name, value)| match name.as_str() {
            "filtered" | "stage" | "copy" => true,
            "messages" => value.as_object().is_some_and(|m| {
                m.keys()
                    .all(|case| matches!(case.as_str(), "shown" | "copied" | "refused"))
            }),
            _ => false,
        })
    })
}

/// What a page language is, in the words of a refusal.
const LANGUAGE_FORM: &str =
    "a page language needs a language code, with an optional script and region";

/// The Page profile of RFC 5646 §2.1 (D175). Validate the same subset
/// when receiving an already constructed model from a writer request.
fn page_language(tag: &str) -> bool {
    let alpha = |s: &str| s.bytes().all(|b| b.is_ascii_alphabetic());
    let mut parts = tag.split('-').peekable();
    if !parts
        .next()
        .is_some_and(|s| (2..=3).contains(&s.len()) && alpha(s))
    {
        return false;
    }
    parts.next_if(|s| s.len() == 4 && alpha(s));
    parts.next_if(|s| {
        (s.len() == 2 && alpha(s)) || (s.len() == 3 && s.bytes().all(|b| b.is_ascii_digit()))
    });
    parts.next().is_none()
}

#[test]
fn page_language_is_profile_tag() {
    for tag in [
        "en",
        "de-CH",
        "sr-Latn",
        "sr-Latn-RS",
        "es-419",
        "yue-Hant-HK",
    ] {
        assert!(page_language(tag), "{tag}");
    }
    for tag in [
        "",
        "e",
        "en_US",
        "en--US",
        "en-",
        "en-12",
        "en-US-Latn",
        "en\" hidden",
        "en🙂",
    ] {
        assert!(!page_language(tag), "{tag}");
    }
}

/// The files of the model's pages, the documents' lowered pages among them,
/// written as a site; the service view is the model's. The writer carries
/// no layout module ([`LayoutModule`]).
pub fn render(model: &Model) -> Result<Vec<WrittenFile>, Refusal> {
    render_with(model, &Options::default())
}

/// The files of [`render`] with the build's `options`: the pages written as
/// a site or each as a single file (records/console-design.md D104), the
/// overlay laid over every page (D99), and ui-layout's wasm module beside
/// the pages when the options carry it and a page draws a graph known at
/// run time alone (D165). It renders on a thread of the writer's own with
/// its stack of [`STACK`] bytes (D137).
pub fn render_with(model: &Model, options: &Options) -> Result<Vec<WrittenFile>, Refusal> {
    rendered(model, options).map(|rendered| rendered.files)
}

/// The files of the pages and what the writer warns of beside them.
struct Rendered {
    files: Vec<WrittenFile>,
    warnings: Vec<Diagnostic>,
}

/// The files of [`render_with`] with the warnings of an answer.
fn rendered(model: &Model, options: &Options) -> Result<Rendered, Refusal> {
    render_with_view(model, None, options, &mut || {
        service::service_value(
            &view_of(ui_model::service_view(model))?,
            options.routes.as_ref(),
        )
    })
}

/// The stack the writer renders on (records/console-design.md D137). It
/// writes a page by recursion over its tree, an element through its
/// children and a call through its component's body, as deep as the page
/// nests and up to 64 calls; an unoptimized build takes some 7 KB of stack
/// per element and 26 KB per call since the element's compile is split
/// (D149; 90 KB per element before), so the pages of the tests render on
/// 1 MiB, but the nesting of elements is the page's alone, and a caller's
/// thread, such as a test's of 2 MiB, does not bound the pages the writer
/// can write. Memory the thread does not touch is not committed.
const STACK: usize = 64 * 1024 * 1024;

/// The files of [`render_with`] for the IR of `ir`, a `ui::Service` bound
/// to `service`, the service view of a model of either version
/// (`ui_model::service_view`, `ui_model::service_view_v2`), on the routes
/// of `table` (records/console-design.md D160; over spec-plugin/4 the
/// default table of [`v4::default_table`]). The options' own table, when
/// they carry one, is written as `routes.json`. The IR is read from
/// `spec-model/1` until it has `spec-model/2` data (records/spec-0.3.md).
pub fn render_with_service(
    ir: &Model,
    service: &ui_model::ServiceView,
    table: &RouteTable,
    options: &Options,
) -> Result<Vec<WrittenFile>, Refusal> {
    render_with_view(ir, None, options, &mut || {
        service::service_value(service, Some(table))
    })
    .map(|rendered| rendered.files)
}

/// The files of [`render_with`] for the IR of `ir`, the values of its
/// records those of `records` when a request carries evaluated ones, a
/// `ui::Service` bound to what `service` gives, which runs once, when a page
/// first binds it; rendered on a thread of the writer's own with its stack
/// of [`STACK`] bytes (D137).
fn render_with_view(
    ir: &Model,
    records: Option<Records<'_>>,
    options: &Options,
    service: &mut (dyn FnMut() -> Result<PVal, Refusal> + Send),
) -> Result<Rendered, Refusal> {
    std::thread::scope(|s| {
        let rendering = std::thread::Builder::new()
            .name(WRITER.into())
            .stack_size(STACK)
            .spawn_scoped(s, || {
                let lowered = lowering::lower(ir)?;
                render_pages(
                    &Ir::over(lowered.as_ref().unwrap_or(ir), records),
                    options,
                    service,
                )
            })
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

/// A view, or its error as a refusal.
fn view_of(
    view: Result<ui_model::ServiceView, ui_model::ViewError>,
) -> Result<ui_model::ServiceView, Refusal> {
    view.map_err(|e| Refusal {
        code: e.code(),
        message: e.to_string(),
        span: None,
    })
}

/// The brand of the overlay `o`: its name and the picture of its logo, a
/// resource the build ships (records/console-design.md D99, D161).
fn brand(
    o: &model::Obj,
    pictures: &BTreeMap<String, Picture>,
) -> Result<Option<(String, Option<Picture>)>, Refusal> {
    let name = o.text("brand")?;
    let logo = o.reference("logo")?;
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
    let picture = logo.map(|l| pictures[l].clone());
    Ok(Some((name, picture)))
}

/// The digests of the run host's files a page that runs `program` loads,
/// which the runtime checks before it starts a run (org's ORG-2,
/// records/run-host-design.md §4.2), or the refusal of the page by name: a
/// single file or a site served by a static host, which sends no
/// cross-origin isolation, or a writer that carries no run host.
fn run_host_of(
    page: &model::Obj,
    file: &str,
    program: &compile::Program,
    runs: &run::Runs,
    options: &Options,
) -> Result<serde_json::Value, Refusal> {
    let first = &runs.by_instance[&program.run_instances[0]];
    let named = format!(
        "the page {file} runs the program {} (ui::ProgramRun {})",
        first.name, program.run_instances[0]
    );
    const ISOLATION: &str = "Cross-Origin-Opener-Policy: same-origin and \
                             Cross-Origin-Embedder-Policy: require-corp";
    if options.output == Output::SingleFile {
        return Err(page.unsupported(format!(
            "{named}, which needs a cross-origin isolated page; output = single-file writes a file \
             that no server sends {ISOLATION} with"
        )));
    }
    if options.serving == Serving::Static {
        return Err(page.unsupported(format!(
            "{named}, which needs a cross-origin isolated page; serving = static is a host that \
             sends no headers: build with serving = isolated for a server that sends {ISOLATION}"
        )));
    }
    let Some(host) = options.run_host else {
        return Err(page.unsupported(format!(
            "{named}, and this writer carries no run host: build spec-ui with the feature \
             `run-host` after `task run-host`, in a checkout of entaxis-ui"
        )));
    };
    let mut digests = serde_json::Map::new();
    digests.insert(
        RUN_MODULE.into(),
        json!(run::digest(host.module.as_bytes())),
    );
    for instance in &program.run_instances {
        for (name, bytes) in host.of(runs.by_instance[instance].form) {
            digests.insert(name.into(), json!(run::digest(bytes)));
        }
    }
    Ok(serde_json::Value::Object(digests))
}

/// Whether the page `page` of the file `file` holds a Stage, whose bindings in
/// `written` then name the elements its drawing may take a reader to
/// (records/console-design.md D236). A drawing is a script the page does not
/// trust, so it stands on no page that asks or tells a service anything: one
/// with a request, a form or a program is refused by name.
fn staged_drawings(
    page: &model::Obj,
    file: &str,
    program: &compile::Program,
    written: &mut html::Written,
) -> Result<bool, Refusal> {
    let has = |name: &str| written.bindings.iter().any(|b| b.get(name).is_some());
    if !has("stage") {
        return Ok(false);
    }
    let other = if let Some(name) = program.uses.keys().next() {
        Some(format!("the request {name}"))
    } else if let Some(run) = program.run_instances.first() {
        Some(format!("the program run {run}"))
    } else if has("submit") || has("scope") {
        Some("a form".to_string())
    } else {
        None
    };
    if let Some(other) = other {
        return Err(page.unsupported(format!(
            "the page `{file}` holds a Stage and {other}: the script of a Stage is not trusted, so \
             it stands on a page that shows what is known when it is built and asks no service"
        )));
    }
    for binding in &mut written.bindings {
        if let Some(stage) = binding.get_mut("stage") {
            *stage = stage::placed(stage, &written.ids)
                .map_err(|why| page.invalid(format!("the Stage of the page `{file}`: {why}")))?;
        }
    }
    Ok(true)
}

/// A binary file of the answer.
fn binary_file(path: impl Into<String>, bytes: Vec<u8>) -> WrittenFile {
    WrittenFile::from(BinaryFile {
        path: path.into(),
        bytes,
    })
}

/// A text file of the answer.
fn text_file(path: impl Into<String>, text: impl Into<String>) -> WrittenFile {
    WrittenFile::from(File {
        path: path.into(),
        text: text.into(),
    })
}

fn render_pages(
    ir: &Ir,
    options: &Options,
    service: &mut dyn FnMut() -> Result<PVal, Refusal>,
) -> Result<Rendered, Refusal> {
    let pages = ir.of_type("ui::Page");
    if pages.is_empty() && options.routes.is_some() {
        // A served build beside its front end (records/console-design.md
        // D160): its model holds the service alone, and none of the IR an
        // overlay would name.
        return Ok(Rendered {
            files: Vec::new(),
            warnings: Vec::new(),
        });
    }
    let overlay = match &options.overlay {
        Some(name) => Some(ir.obj(name, "ui::Overlay")?),
        None => None,
    };
    let layer = match &overlay {
        Some(o) => Some(page::Layer::read(ir, o)?),
        None => None,
    };
    let recorded = match &options.recorded {
        Some(name) => Some(recording(ir, name)?),
        None => None,
    };
    // The pictures of the model's Images and of the overlay, its logo and
    // its icon, and the overlay's font files, each a resource whose bytes
    // the request carries (D161, D194).
    let pictures = images::pictures(ir, overlay.as_ref(), &options.resources)?;
    // The scripts of the model's Stages (D236).
    let scripts = stage::scripts(ir, &options.resources)?;
    let fonts = fonts::fonts(ir, overlay.as_ref(), &options.resources)?;
    let icon = match &overlay {
        Some(o) => o.reference("icon")?.map(|i| &pictures[i]),
        None => None,
    };
    let branded = match &overlay {
        Some(o) => brand(o, &pictures)?,
        None => None,
    };
    if pages.is_empty() {
        return Err(Refusal::invalid(
            "the model holds no ui::Page and no document of contracts::document: the writer \
             ui-web has nothing to write",
            None,
        ));
    }
    ir.own_types()?;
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
    // ui-layout's wasm module and its glue beside the runtime, when the
    // writer carries them (D125, D165); a single file is the page alone.
    let layout = options.layout.filter(|_| options.output == Output::Site);
    if layout.is_some() {
        written.extend([LAYOUT_MODULE, LAYOUT_WASM]);
    }
    // The files written beside the pages: a raster Image's picture, the
    // logo, an image of the page's Brand or of its banner (D161), the page's
    // icon and the font files (D194). A single file holds them as data URLs,
    // and an Image's SVG stands in the page.
    let mut beside: BTreeMap<&str, &[u8]> = BTreeMap::new();
    if options.output == Output::Site {
        for picture in pictures.values() {
            let logo = matches!(&branded, Some((_, Some(l))) if l.resource == picture.resource);
            let icon = icon.is_some_and(|i| i.resource == picture.resource);
            if picture.svg.is_none() || logo || icon {
                beside.insert(&picture.path, &picture.bytes);
            }
        }
        for font in &fonts {
            beside.insert(&font.path, &font.bytes);
        }
    }
    for path in beside.keys() {
        if written.contains(path) {
            return Err(Refusal::invalid(
                format!(
                    "the resource `{path}` would be written over a file of the front end ui-web \
                     writes"
                ),
                None,
            ));
        }
        written.push(path);
    }
    // The programs the pages run, each read with its program's bytes, and
    // the files of the run host, which the site names whether or not a page
    // runs a form of program (records/run-host-design.md §5).
    let runs = run::runs(ir, &options.resources, options.routes.as_ref())?;
    if !runs.by_instance.is_empty() && options.output == Output::Site {
        written.extend([
            RUN_MODULE,
            RUN_HOST_GLUE,
            RUN_HOST_WASM,
            RUN_INTERPRETER_GLUE,
            RUN_INTERPRETER_WASM,
        ]);
        let mut programs: Vec<&str> = runs.by_instance.values().map(|r| r.path.as_str()).collect();
        programs.sort();
        programs.dedup();
        for path in programs {
            if written.contains(&path) {
                return Err(Refusal::invalid(
                    format!(
                        "the program `{path}` would be written over a file of the front end \
                         ui-web writes"
                    ),
                    None,
                ));
            }
            written.push(path);
        }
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
                         route or the page",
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
    let mut warnings = Vec::new();
    let mut live_graph = false;
    let mut used_runs: BTreeSet<String> = BTreeSet::new();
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
        let named = p.text("language")?;
        if named.is_some_and(|tag| !page_language(tag)) {
            return Err(p.invalid(LANGUAGE_FORM));
        }
        let language = named.or(options.language.as_deref());
        if language.is_none() {
            warnings.push(Diagnostic::warning(
                NO_LANGUAGE,
                format!(
                    "the page `{file}` names no language, so a screen reader reads it with its \
                     default voice (WCAG 2.2, 3.1.1): set `Page.language`, such as `en`; for a page \
                     written from a document, set the option `{LANGUAGE}` of the writer, which \
                     every page without a language takes"
                ),
                p.span(),
            ));
        }
        // An overlay's brand fills the page's Brand in its own Header, and
        // stands in a banner of its own only above a page without a Header:
        // a page shows one banner (records/console-design.md D118). Its logo
        // is the file beside the pages, from the page, or in a single file
        // the data URL of its bytes (D161).
        let single = options.output == Output::SingleFile;
        let fill = branded.as_ref().map(|(name, logo)| compile::BrandFill {
            name: name.clone(),
            logo: logo.as_ref().map(|l| {
                if single {
                    l.data_url()
                } else {
                    format!("{root}{}", l.path)
                }
            }),
        });
        let schemes = if scripts.is_empty() {
            Vec::new()
        } else {
            let themes = page::themes(ir, page_theme.0, page_theme.1, STYLE, layer.as_ref())?;
            themes.iter().map(|t| t.scheme().to_string()).collect()
        };
        let ground = stage::Ground {
            scripts: &scripts,
            schemes,
            language,
        };
        let program =
            compile::Compiler::new(ir, &root, &front, &pictures, &options.resources, single)
                .with_ground(&ground)
                .with_brand(fill.as_ref())
                .with_digest(options.digest.as_deref())
                .with_runs(&runs)
                .page(p, &mut cached)?;
        // A page that runs a program needs a cross-origin isolated page and
        // the run host (records/run-host-design.md §5.2, §6).
        let host = if program.runs.is_empty() {
            None
        } else {
            Some(run_host_of(p, file, &program, &runs, options)?)
        };
        if let Some((name, _)) = &branded
            && program.header
            && !program.brand
        {
            return Err(p.invalid(format!(
                "the page `{file}` holds its own Header without a Brand: the overlay's brand \
                 `{name}` fills the Brand of a page's Header, and a page shows one banner \
                 (records/console-design.md D118)"
            )));
        }
        let mut written = html::write(&program.root);
        if let Some(id) = &written.repeated {
            return Err(p.invalid(format!(
                "the page `{file}` holds two elements with the ID `{id}`: an ID is unique in its \
                 page, so elements beside each other have different IDs (rule validPage)"
            )));
        }
        let stage = staged_drawings(p, file, &program, &mut written)?;
        // A single file opened from file:// is a static report with no API;
        // a page that talks to an API is served same-origin by the service
        // at `/` (records/console-design.md D104, org adr-0028 and adr-0029),
        // or names the address of its data on the server that serves it
        // (D216). What the page does with the values it shows needs no
        // service.
        let served = written.bindings.iter().filter(|b| !of_the_page(b)).count();
        if options.output == Output::SingleFile
            && served > 0
            && recorded.is_none()
            && options.data.is_none()
        {
            let calls = if program.uses.is_empty() {
                String::new()
            } else {
                let names: Vec<&str> = program.uses.keys().map(String::as_str).collect();
                format!(", which call {}", names.join(", "))
            };
            return Err(p.unsupported(format!(
                "the page `{file}` has {served} live bindings{calls}, and output = single-file writes \
                 a static report, opened from file:// with no API: a page with live bindings is \
                 served same-origin by the service at `/` (output = site), or shows the answers \
                 the option `{RECORDED}` names, or reads its data from the address on its server \
                 that the option `{DATA}` names"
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
        // A page that shows recorded answers or calls nothing sends no
        // request, so it holds no address.
        if !program.uses.is_empty() {
            if let Some(answers) = &recorded {
                live["recorded"] = answers.clone();
            } else if let Some(DataAddress(address)) = &options.data {
                live["data"] = json!(address);
            }
        }
        if let Some(host) = host {
            live["runs"] = json!(program.runs);
            live["host"] = host;
            used_runs.extend(program.run_instances.iter().cloned());
        }
        // What the page shows for an unknown value of a spec-model/2 answer:
        // the IR's text, never the runtime's (records/console-design.md D144).
        if program.model2 {
            live["unknown"] = json!(p.req_text("unknownText")?);
        }
        staged.push((
            file,
            title,
            language,
            written.html,
            program.main,
            live.to_string(),
            root,
            program.header,
            stage,
        ));
        live_graph |= program.live_graph;
    }
    let (theme, mode) = theme.expect("a page has a theme");
    let themes = page::themes(ir, theme, mode, STYLE, layer.as_ref())?;
    let faces = fonts::rules(&fonts, &themes[0], options.output == Output::SingleFile)?;
    let css = page::app_css(&themes, &faces, STYLE);
    // The banner's logo and the page's icon: a file beside the pages, or in
    // a single file the data URL of its bytes (D161, D194).
    let source = |p: &Picture| match options.output {
        Output::Site => page::Source::File(p.path.clone()),
        Output::SingleFile => page::Source::Data(p.data_url()),
    };
    let brand = branded.as_ref().map(|(name, logo)| page::Brand {
        name: name.clone(),
        logo: logo.as_ref().map(source),
    });
    let brand = brand.as_ref();
    let icon = icon.map(|i| page::Icon {
        media: i.media,
        source: source(i),
    });
    let icon = icon.as_ref();
    let mut files = Vec::new();
    match options.output {
        Output::Site => {
            for (file, title, language, html, main, live, root, header, stage) in &staged {
                files.push(text_file(
                    file.to_string(),
                    page::index_html(
                        &page::Head {
                            title,
                            language: *language,
                            icon,
                            stage: *stage,
                        },
                        html,
                        *main,
                        live,
                        &page::Assets::Linked { root },
                        brand.filter(|_| !header),
                    ),
                ));
            }
            // app.css and app.js are written once, in the site's root
            // directory, and so are the overlay's logo, icon and font files.
            files.push(text_file("app.css", css));
            files.push(text_file("app.js", RUNTIME));
            // The table the pages were built with, which a deployment
            // compares with its own (spec docs/routes.md §7.1, §8.4,
            // stale-front-end).
            if let Some(t) = table {
                let json = serde_json::to_string_pretty(t).expect("a route table serializes");
                files.push(text_file(ROUTES, json + "\n"));
            }
            for (path, bytes) in &beside {
                files.push(binary_file(*path, bytes.to_vec()));
            }
            // ui-layout's wasm module and its glue, once, in the site's root
            // directory, when a page draws a graph known at run time alone
            // (D165): the glue a text file, the module a binary one.
            if let Some(module) = layout.filter(|_| live_graph) {
                files.push(text_file(LAYOUT_MODULE, module.glue));
                files.push(binary_file(LAYOUT_WASM, module.wasm.to_vec()));
            }
            // The run host and the programs the pages run, once, in the site's
            // root directory and at each program's path
            // (records/run-host-design.md §5).
            if !used_runs.is_empty() {
                let host = options
                    .run_host
                    .expect("a page ran a program with the run host");
                let used: Vec<&run::Run> = used_runs.iter().map(|r| &runs.by_instance[r]).collect();
                files.push(text_file(RUN_MODULE, host.module));
                for form in [run::Form::Compiled, run::Form::Interpreted] {
                    if used.iter().any(|r| r.form == form) {
                        let [(glue, text), (wasm, bytes)] = host.of(form);
                        let text = std::str::from_utf8(text).expect("a glue is text");
                        files.push(text_file(glue, text));
                        files.push(binary_file(wasm, bytes.to_vec()));
                    }
                }
                let mut written_programs = BTreeSet::new();
                for r in used {
                    if written_programs.insert(r.path.as_str()) {
                        files.push(binary_file(r.path.clone(), r.bytes.clone()));
                    }
                }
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
            for (file, title, language, html, main, live, _, header, stage) in &staged {
                files.push(text_file(
                    file.to_string(),
                    page::index_html(
                        &page::Head {
                            title,
                            language: *language,
                            icon,
                            stage: *stage,
                        },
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
    Ok(Rendered { files, warnings })
}

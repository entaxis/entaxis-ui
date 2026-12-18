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
//!   `ui-web/4`) as JSON.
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
//!
//! A build may name a branding overlay, the writer's option `overlay`
//! (records/console-design.md D99): the `ui::Overlay` of that name, whose
//! tokens lie over the page's theme, whose mode the pages show, and whose
//! brand and SVG logo every page shows in a banner above its content; the
//! logo is read from the directory of the unit that declares the overlay
//! and written beside the pages as `logo.svg`.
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
use std::path::{Path, PathBuf};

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
pub const SCHEMA: &str = "ui-web/4";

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

/// What a build asks of the writer beside its model.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Options {
    /// The name of the `ui::Overlay` laid over every page, the option
    /// `overlay` (records/console-design.md D99).
    pub overlay: Option<String>,
    /// The directory the model's source paths are relative to, where the
    /// files an overlay names are read: the working directory spec starts
    /// the writer in, `""`.
    pub project: PathBuf,
}

/// The options the writer reads: `overlay`, the name of a `ui::Overlay`.
pub const OPTIONS: [&str; 1] = ["overlay"];

/// The answer to a writer request: the files of every page of the model, or
/// one error diagnostic and no file. The option `overlay` names the
/// overlay laid over the pages; another option is refused by name.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let unknown: Vec<String> = request
        .options
        .keys()
        .filter(|k| !OPTIONS.contains(&k.as_str()))
        .cloned()
        .collect();
    let result = if unknown.is_empty() {
        render_with(
            &request.model,
            &Options {
                overlay: request.options.get("overlay").cloned(),
                project: PathBuf::new(),
            },
        )
    } else {
        Err(Refusal::invalid(
            format!(
                "the writer ui-web reads the option overlay alone; given: {}",
                unknown.join(", ")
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
/// the service view is the model's.
pub fn render(model: &Model) -> Result<Vec<File>, Refusal> {
    render_with(model, &Options::default())
}

/// The files of [`render`] with the build's `options`: the overlay laid over
/// every page.
pub fn render_with(model: &Model, options: &Options) -> Result<Vec<File>, Refusal> {
    let lowered = lowering::lower(model)?;
    render_pages(lowered.as_ref().unwrap_or(model), options, &mut || {
        let view = ui_model::service_view(model).map_err(|e| Refusal {
            code: e.code(),
            message: e.to_string(),
            span: None,
        })?;
        service::service_value(&view)
    })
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

fn render_pages(
    model: &Model,
    options: &Options,
    service: &mut dyn FnMut() -> Result<PVal, Refusal>,
) -> Result<Vec<File>, Refusal> {
    let ir = Ir::new(model);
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
    if let Some((_, Some(_))) = &branded {
        written.push(LOGO);
    }
    for p in &pages {
        written.push(p.req_text("file")?);
    }
    let front = routes::FrontEnd::new(written);
    let mut files = Vec::new();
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
            p.member("mode")?.unwrap_or("System"),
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
            text: page::index_html(
                title,
                &written.html,
                &live.to_string(),
                &root,
                branded.as_ref().map(|(b, _)| b),
            ),
        });
    }
    let (theme, mode) = theme.expect("a page has a theme");
    let themes = page::themes(&ir, theme, mode, STYLE, layer.as_ref())?;
    // app.css and app.js are written once, in the site's root directory.
    files.push(File {
        path: "app.css".into(),
        text: page::app_css(&themes, STYLE),
    });
    files.push(File {
        path: "app.js".into(),
        text: RUNTIME.into(),
    });
    if let Some((_, Some(svg))) = branded {
        files.push(File {
            path: LOGO.into(),
            text: svg,
        });
    }
    Ok(files)
}

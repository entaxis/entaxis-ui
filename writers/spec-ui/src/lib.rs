//! The entaxis-ui writers and reader, served by name over `spec-plugin/3`
//! (spec `docs/plugins.md` §6.2-6.5) and over the draft
//! `spec-plugin/4` (§6.7): spec writes one request as JSON to stdin and
//! closes it; the program writes one answer as JSON to stdout and exits 0.
//! A request of another protocol, `spec-plugin/1` and `spec-plugin/2`
//! included, or no request, is refused on stderr with a nonzero exit.
//!
//! The program reads and answers the version each request names, of the two
//! it speaks: [`PROTOCOL`] and [`PROTOCOL_4`]. A plugin declaration names
//! one per contribution (`std::plugin::Plugin`, `docs/plugins.md` §6.1).
//! With `protocol = 3` spec writes every request in that version: a
//! reader's with the model its units join (`ReaderRequest.model`), a
//! writer's with the bytes of the unit's resources (`resources`) and the
//! route table of the build it writes for (`routes`), and a writer's answer
//! may hold binary files (`spec_protocol::WrittenFile`), which no earlier
//! version carries. With `protocol = 4` the writer's request carries
//! `spec-model/2` (a spec 0.1 unit embedded), no route table and no
//! resources, and its answer gives coverage at the model's spans.
//! The draft reader resolves names in that model and emits Spec 0.3.
//! Checks remain unsupported (records/spec-0.3.md).
//!
//! The writers are named by [`WRITERS`], the readers by [`READERS`]. The
//! writer `ui-web` writes a static page from the IR units of the model and
//! from each document of `contracts::document`, which it lowers into the IR
//! first (crate `ui_web`); the reader `jsx` reads `.jsx` components into
//! Spec 0.1 or 0.3 units (crate `ui_reader`).
//!
//! The program carries ui-layout's wasm module and its glue, [`LAYOUT`],
//! built in from the tracked files of `layout/` (records/console-design.md
//! D190): the writer `ui-web` answers them beside the pages, the module a
//! binary file, when a page draws a graph known at run time alone
//! (records/console-design.md D125, D165). The module belongs to the writer,
//! not to a project: no project declares it, and every build of one program
//! answers the same bytes. Built with the feature `run-host`, it carries
//! entaxis-host's page host and cir's interpreter too, [`RUN_HOST`], which
//! `ui-web` answers beside a page that runs a program
//! (records/run-host-design.md §5.2).
//!
//! It also carries the unit `ui`, the plan and the kit of its own revision,
//! [`SOURCE`], and [`write_source`] writes them into a directory
//! (`spec-ui source <directory>`, records/console-design.md D195): a project
//! that installs the program by a revision has the unit its screens name and
//! the components they use without a checkout of this repository.

use std::path::Path;

use spec_protocol::{
    CheckAnswer, Diagnostic, ProtocolError, ReaderAnswer, ReaderRequest, Request, Version,
    WriterAnswer, WriterRequest, to_json, v4,
};
use ui_web::LayoutModule;

/// The version of the protocol the program reads and answers, the number
/// its plugin declaration names (`protocol = 3`).
pub const PROTOCOL: Version = Version::V3;

/// The draft version the writer `ui-web` also speaks (`protocol = 4`).
pub const PROTOCOL_4: Version = Version::V4;

/// The writers this program serves, by the name a plugin declaration gives
/// them (`spec build --target <name>`).
pub const WRITERS: &[&str] = &[ui_web::WRITER];

/// The readers this program serves (`spec read <name>`).
pub const READERS: &[&str] = &[ui_reader::READER];

/// ui-layout's wasm module and its glue, which the writer `ui-web` answers
/// beside the pages that need them (records/console-design.md D165). cir's
/// wasm writer wrote both files from `writers/layout`; `layout/` holds them
/// as a record, so that the program builds from a revision alone, and
/// `task layout:wasm` compares the record with a fresh translation (D190).
pub const LAYOUT: LayoutModule = LayoutModule {
    glue: include_str!(concat!(env!("CARGO_MANIFEST_DIR"), "/layout/graph.mjs")),
    wasm: include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"), "/layout/graph.wasm")),
};

/// entaxis-host's page host and cir's interpreter for the browser, which the
/// writer `ui-web` answers beside a page that runs a program
/// (records/run-host-design.md §5.2). Both come from private repositories, so
/// no file of theirs is tracked here: `task run-host` builds them at the
/// revision `writers/run-host/Cargo.toml` pins into `build/run-host`, and the
/// feature `run-host` builds them in. A program without it carries none.
#[cfg(not(feature = "run-host"))]
pub const RUN_HOST: Option<ui_web::RunHost> = None;
/// entaxis-host's page host and cir's interpreter, of `build/run-host`.
#[cfg(feature = "run-host")]
pub const RUN_HOST: Option<ui_web::RunHost> = Some(ui_web::RunHost {
    module: include_str!("../../../build/run-host/entaxis-host-web.js"),
    host_glue: include_str!("../../../build/run-host/entaxis_host_web.js"),
    host_wasm: include_bytes!("../../../build/run-host/entaxis_host_web_bg.wasm"),
    interpreter_glue: include_str!("../../../build/run-host/cir_run_web.js"),
    interpreter_wasm: include_bytes!("../../../build/run-host/cir_run_web_bg.wasm"),
});

/// The files of the unit `ui` (`.model/<name>`), of the plan, a package of
/// its own (`.model/plan/<name>`), and of the kit (`kit/<name>.jsx`), each by
/// its path in this repository, which the build script lists.
pub const SOURCE: &[(&str, &[u8])] = include!(concat!(env!("OUT_DIR"), "/source.rs"));

/// The units of [`SOURCE`] by directory, each with the Spec version that the
/// first line of its manifest names. The kit is JSX and has none.
pub fn units() -> impl Iterator<Item = (&'static str, &'static str)> {
    SOURCE.iter().filter_map(|(path, bytes)| {
        let first = std::str::from_utf8(bytes).ok()?.lines().next()?;
        Some((path.strip_suffix("/.spec")?, first.strip_prefix("spec ")?))
    })
}

/// Writes [`SOURCE`] as the directory `to`, whole or not at all: the files go
/// into a directory of this process beside it, which takes the name `to` at
/// the end. A run that is cut off leaves that one, `<to>.partial-<process>`,
/// and no `to`. A directory that holds anything is refused and left as it is,
/// since a file of another revision would stay beside the new ones.
pub fn write_source(to: &Path) -> Result<(), String> {
    let shown = to.display();
    match std::fs::read_dir(to).map(|mut entries| entries.next().is_some()) {
        Ok(true) => return Err(format!("`{shown}` is not empty: remove it first")),
        Ok(false) => {}
        Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
        Err(e) => return Err(format!("cannot read `{shown}`: {e}")),
    }
    let Some(name) = to.file_name() else {
        return Err(format!("`{shown}` names no directory to create"));
    };
    let mut partial = name.to_os_string();
    partial.push(format!(".partial-{}", std::process::id()));
    let partial = to.with_file_name(partial);
    let written = write_files(&partial).and_then(|()| std::fs::rename(&partial, to));
    written.map_err(|e| {
        // What this run wrote is of no use to anyone.
        let _ = std::fs::remove_dir_all(&partial);
        format!("cannot write `{shown}`: {e}")
    })
}

fn write_files(to: &Path) -> std::io::Result<()> {
    for (path, bytes) in SOURCE {
        let file = to.join(path);
        std::fs::create_dir_all(file.parent().expect("a directory"))?;
        std::fs::write(&file, bytes)?;
    }
    Ok(())
}

/// The answer to the request `text`, as one line of JSON, in the version it
/// names. A request of another version than [`PROTOCOL`] and [`PROTOCOL_4`]
/// is refused (`protocol-mismatch`).
pub fn serve(text: &str) -> Result<String, ProtocolError> {
    if let Err(ProtocolError::Version {
        found: Some(found), ..
    }) = Version::of_message(text)
        && found == v4::PROTOCOL
    {
        return serve_4(text);
    }
    Ok(match Request::from_json_as(text, PROTOCOL)? {
        Request::Writer(request) => to_json(&write(&request)),
        Request::Check(request) => {
            let mut answer = CheckAnswer::new(vec![unknown("check", &request.plugin)]);
            answer.protocol = PROTOCOL.name().to_string();
            to_json(&answer)
        }
        Request::Reader(request) => to_json(&read(&request)),
    })
}

/// The answer to a request of `spec-plugin/4`.
fn serve_4(text: &str) -> Result<String, ProtocolError> {
    Ok(match v4::Request::from_json(text)? {
        v4::Request::Writer(request) => to_json(&write_4(&request)),
        v4::Request::Check(request) => to_json(&CheckAnswer::of_version(
            PROTOCOL_4,
            vec![unknown("check", &request.plugin)],
        )),
        v4::Request::Reader(_) => {
            let request =
                ui_reader::v4::ReaderRequest::from_json(text).map_err(ProtocolError::Json)?;
            to_json(&read_4(&request))
        }
    })
}

/// The answer of the writer the request names.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let mut answer = if request.plugin == ui_web::WRITER {
        ui_web::write_carrying(request, Some(LAYOUT), RUN_HOST)
    } else {
        WriterAnswer {
            diagnostics: vec![unknown("writer", &request.plugin)],
            ..WriterAnswer::new(Vec::new())
        }
    };
    answer.protocol = PROTOCOL.name().to_string();
    answer
}

/// The answer of the writer a request of `/4` names. An answer of `/4` holds
/// text files alone, so [`LAYOUT`] does not travel over it: a page that draws
/// a graph known at run time alone is refused by name (`ui_web::v4::write`).
pub fn write_4(request: &v4::WriterRequest) -> WriterAnswer {
    if request.plugin == ui_web::WRITER {
        ui_web::v4::write(request)
    } else {
        WriterAnswer {
            diagnostics: vec![unknown("writer", &request.plugin)],
            ..WriterAnswer::of_version(PROTOCOL_4, Vec::new())
        }
    }
}

/// The answer of the reader the request names.
pub fn read(request: &ReaderRequest) -> ReaderAnswer {
    let mut answer = if request.plugin == ui_reader::READER {
        ui_reader::read(request)
    } else {
        let mut answer = ReaderAnswer::new(Vec::new());
        answer.diagnostics.push(unknown("reader", &request.plugin));
        answer
    };
    answer.protocol = PROTOCOL.name().to_string();
    answer
}

/// The answer of the reader a request of `/4` names.
fn read_4(request: &ui_reader::v4::ReaderRequest) -> ReaderAnswer {
    if request.plugin == ui_reader::READER {
        ui_reader::v4::read(request)
    } else {
        let mut answer = ReaderAnswer::new(Vec::new());
        answer.diagnostics.push(unknown("reader", &request.plugin));
        answer.protocol = PROTOCOL_4.name().to_string();
        answer
    }
}

fn unknown(contribution: &str, name: &str) -> Diagnostic {
    Diagnostic::error(
        "unknown-plugin",
        format!(
            "spec-ui makes no {contribution} `{name}`; it serves the writers {} and the readers {}",
            WRITERS.join(", "),
            READERS.join(", ")
        ),
        None,
    )
}

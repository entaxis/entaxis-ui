//! The entaxis-ui writers and reader, served by name over `spec-plugin/3`
//! (spec `docs/plugins.md` §6.2-6.5): spec writes one request as JSON to
//! stdin and closes it; the program writes one answer as JSON to stdout and
//! exits 0. A request of another protocol, `spec-plugin/1` and
//! `spec-plugin/2` included, or no request, is refused on stderr with a
//! nonzero exit.
//!
//! The program pins the version it reads and answers, [`PROTOCOL`]: its
//! plugin declaration names `protocol = 3` (`std::plugin::Plugin`,
//! `docs/plugins.md` §6.1), and spec then writes every request in that
//! version: a reader's with the model its units join (`ReaderRequest.model`),
//! a writer's with the bytes of the unit's resources (`resources`) and the
//! route table of the build it writes for (`routes`), and a writer's answer
//! may hold binary files (`spec_protocol::WrittenFile`), which no earlier
//! version carries.
//!
//! The writers are named by [`WRITERS`], the readers by [`READERS`]. The
//! writer `ui-web` writes a static page from the IR units of the model and
//! from each document of `contracts::document`, which it lowers into the IR
//! first (crate `ui_web`); the reader `jsx` reads `.jsx` components into
//! spec 0.1 units (crate `ui_reader`).
//!
//! The program carries ui-layout's wasm module and its glue, [`LAYOUT`],
//! built in when the program is built (`build.rs`, `task layout:wasm`
//! first): the writer `ui-web` answers them beside the pages, the module a
//! binary file, when a page draws a graph known at run time alone
//! (records/console-design.md D125, D165). The module belongs to the writer,
//! not to a project: no project declares it, and every build of one program
//! answers the same bytes. So does it carry entaxis-host's page host and
//! cir's interpreter, [`RUN_HOST`] (`task run-host` first), which `ui-web`
//! answers beside a page that runs a program (records/run-host-design.md
//! §5.2).

use spec_protocol::{
    CheckAnswer, Diagnostic, ProtocolError, ReaderAnswer, ReaderRequest, Request, Version,
    WriterAnswer, WriterRequest, to_json,
};
use ui_web::{LayoutModule, RunHost};

/// The version of the protocol the program reads and answers, the number
/// its plugin declaration names (`protocol = 3`).
pub const PROTOCOL: Version = Version::V3;

/// The writers this program serves, by the name a plugin declaration gives
/// them (`spec build --target <name>`).
pub const WRITERS: &[&str] = &[ui_web::WRITER];

/// The readers this program serves (`spec read <name>`).
pub const READERS: &[&str] = &[ui_reader::READER];

/// ui-layout's wasm module and its glue as `task layout:wasm` wrote them
/// when the program was built (`build/layout-wasm/`, cir's wasm writer in
/// library mode), which the writer `ui-web` answers beside the pages that
/// need them (records/console-design.md D165).
pub const LAYOUT: LayoutModule = LayoutModule {
    glue: include_str!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/layout-wasm/graph.mjs"
    )),
    wasm: include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/layout-wasm/graph.wasm"
    )),
};

/// entaxis-host's page host and cir's interpreter for the browser as `task
/// run-host` built them at the revisions `writers/run-host/Cargo.toml` pins
/// (`build/run-host/`), which the writer `ui-web` answers beside a page that
/// runs a program (records/run-host-design.md §5.2).
pub const RUN_HOST: RunHost = RunHost {
    module: include_str!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/run-host/entaxis-host-web.js"
    )),
    host_glue: include_str!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/run-host/entaxis_host_web.js"
    )),
    host_wasm: include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/run-host/entaxis_host_web_bg.wasm"
    )),
    interpreter_glue: include_str!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/run-host/cir_run_web.js"
    )),
    interpreter_wasm: include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/../../build/run-host/cir_run_web_bg.wasm"
    )),
};

/// The record `task run-host` wrote beside the files: the revisions they
/// were built from and the size and SHA-256 of each (`run-host.json`,
/// schema `run-host/1`).
pub const RUN_HOST_RECORD: &str = include_str!(concat!(
    env!("CARGO_MANIFEST_DIR"),
    "/../../build/run-host/run-host.json"
));

/// The answer to the request `text`, as one line of JSON. A request of
/// another version than [`PROTOCOL`] is refused (`protocol-mismatch`).
pub fn serve(text: &str) -> Result<String, ProtocolError> {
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

/// The answer of the writer the request names.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    let mut answer = if request.plugin == ui_web::WRITER {
        ui_web::write_carrying(request, Some(LAYOUT), Some(RUN_HOST))
    } else {
        WriterAnswer {
            diagnostics: vec![unknown("writer", &request.plugin)],
            ..WriterAnswer::new(Vec::new())
        }
    };
    answer.protocol = PROTOCOL.name().to_string();
    answer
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

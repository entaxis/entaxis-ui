//! The entaxis-ui writers and reader, served by name over `spec-plugin/1`
//! (spec `docs/plugins.md` §6.2-6.5): spec writes one request as JSON to
//! stdin and closes it; the program writes one answer as JSON to stdout and
//! exits 0. A request of another protocol, or no request, is refused on
//! stderr with a nonzero exit.
//!
//! The writers are named by [`WRITERS`], the readers by [`READERS`]. The
//! writer `ui-web` writes a static page from the IR units of the model
//! (crate `ui_web`); the reader `jsx` reads `.jsx` components into spec 0.1
//! units (crate `ui_reader`).

use spec_protocol::{
    CheckAnswer, Diagnostic, ProtocolError, ReaderAnswer, ReaderRequest, Request, WriterAnswer,
    WriterRequest, to_json,
};

/// The writers this program serves, by the name a plugin declaration gives
/// them (`spec build --target <name>`).
pub const WRITERS: &[&str] = &[ui_web::WRITER];

/// The readers this program serves (`spec read <name>`).
pub const READERS: &[&str] = &[ui_reader::READER];

/// The answer to the request `text`, as one line of JSON.
pub fn serve(text: &str) -> Result<String, ProtocolError> {
    Ok(match Request::from_json(text)? {
        Request::Writer(request) => to_json(&write(&request)),
        Request::Check(request) => {
            to_json(&CheckAnswer::new(vec![unknown("check", &request.plugin)]))
        }
        Request::Reader(request) => to_json(&read(&request)),
    })
}

/// The answer of the writer the request names.
pub fn write(request: &WriterRequest) -> WriterAnswer {
    if request.plugin == ui_web::WRITER {
        return ui_web::write(request);
    }
    WriterAnswer {
        diagnostics: vec![unknown("writer", &request.plugin)],
        ..WriterAnswer::new(Vec::new())
    }
}

/// The answer of the reader the request names.
pub fn read(request: &ReaderRequest) -> ReaderAnswer {
    if request.plugin == ui_reader::READER {
        return ui_reader::read(request);
    }
    let mut answer = ReaderAnswer::new(Vec::new());
    answer.diagnostics.push(unknown("reader", &request.plugin));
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

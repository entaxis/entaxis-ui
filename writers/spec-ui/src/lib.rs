//! The entaxis-ui writers and reader, served by name over `spec-plugin/2`
//! (spec `docs/plugins.md` §6.2-6.5) and, for the writer, over the draft
//! `spec-plugin/4` (§6.7): spec writes one request as JSON to stdin and
//! closes it; the program writes one answer as JSON to stdout and exits 0. A
//! request of another protocol, `spec-plugin/1` included, or no request, is
//! refused on stderr with a nonzero exit.
//!
//! The program reads and answers the version each request names, of the two
//! it speaks: [`PROTOCOL`] and [`PROTOCOL_4`]. A plugin declaration names
//! one per contribution: the reader `jsx` `protocol = 2`, which spec then
//! writes every request in, a reader's with the model its units join
//! (`ReaderRequest.model`); the writer `ui-web` `protocol = 2`, whose
//! request carries `spec-model/1` with the types' collections and the forms
//! of batch 2b (queries, quantifiers, `instances`, `index`), which
//! `spec-plugin/1` cannot carry (`unsupported-protocol`), or `protocol = 4`,
//! whose request carries `spec-model/2` (a spec 0.1 unit embedded) and whose
//! answer gives coverage at its spans. spec speaks `/4` to writers only
//! (§6.7); a check or a reader of `/4` is answered as `/2` answers one, the
//! reader's names resolved against the `spec-model/2` model.
//!
//! The writers are named by [`WRITERS`], the readers by [`READERS`]. The
//! writer `ui-web` writes a static page from the IR units of the model and
//! from each document of `contracts::document`, which it lowers into the IR
//! first (crate `ui_web`); the reader `jsx` reads `.jsx` components into
//! spec 0.1 units (crate `ui_reader`).

use spec_protocol::{
    CheckAnswer, Diagnostic, ProtocolError, ReaderAnswer, ReaderRequest, Request, Version,
    WriterAnswer, WriterRequest, to_json, v4,
};

/// The published version of the protocol the program reads and answers,
/// the number its plugin declarations name (`protocol = 2`).
pub const PROTOCOL: Version = Version::V2;

/// The draft version the writer `ui-web` also speaks (`protocol = 4`).
pub const PROTOCOL_4: Version = Version::V4;

/// The writers this program serves, by the name a plugin declaration gives
/// them (`spec build --target <name>`).
pub const WRITERS: &[&str] = &[ui_web::WRITER];

/// The readers this program serves (`spec read <name>`).
pub const READERS: &[&str] = &[ui_reader::READER];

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
        ui_web::write(request)
    } else {
        WriterAnswer {
            diagnostics: vec![unknown("writer", &request.plugin)],
            ..WriterAnswer::new(Vec::new())
        }
    };
    answer.protocol = PROTOCOL.name().to_string();
    answer
}

/// The answer of the writer a request of `/4` names.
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

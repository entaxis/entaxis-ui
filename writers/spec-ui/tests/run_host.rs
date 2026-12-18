//! The run host spec-ui builds in (records/run-host-design.md §5.2): the
//! files `task run-host` wrote into build/run-host at the revisions
//! writers/run-host/Cargo.toml pins, byte for byte; the record beside them
//! names those revisions and the SHA-256 of each file, which the bytes the
//! program carries hold; and no file names a path of the machine that built
//! it (HOST-1). The host's three files have the SHA-256 that
//! writers/run-host/run-host.sha256 records for entaxis-host's pin, which the
//! build of spec-ui checks too; the interpreter is carried once cir's pin
//! links that host, and run-host.json says why when it is not.

use std::path::{Path, PathBuf};

use serde_json::Value as Json;
use sha2::{Digest, Sha256};
use spec_ui::{RUN_HOST, RUN_HOST_RECORD};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn hex(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

/// The files the program carries, by their names in build/run-host.
fn carried() -> Vec<(&'static str, &'static [u8])> {
    let mut files = vec![
        (ui_web::RUN_MODULE, RUN_HOST.module.as_bytes()),
        (ui_web::RUN_HOST_GLUE, RUN_HOST.host_glue.as_bytes()),
        (ui_web::RUN_HOST_WASM, RUN_HOST.host_wasm),
    ];
    if let Some(i) = RUN_HOST.interpreter {
        files.push((ui_web::RUN_INTERPRETER_GLUE, i.glue.as_bytes()));
        files.push((ui_web::RUN_INTERPRETER_WASM, i.wasm));
    }
    files
}

#[test]
fn the_program_carries_the_files_task_run_host_wrote() {
    for (name, bytes) in carried() {
        let file = root().join("build/run-host").join(name);
        let written = std::fs::read(&file).unwrap_or_else(|e| panic!("{}: {e}", file.display()));
        assert!(
            written == bytes,
            "{name} is not the file task run-host wrote"
        );
    }
}

#[test]
fn the_record_names_the_pinned_revisions_and_each_file_s_digest() {
    let record: Json = serde_json::from_str(RUN_HOST_RECORD).expect("run-host.json");
    assert_eq!(record["schema"], "run-host/1");
    let pins =
        std::fs::read_to_string(root().join("writers/run-host/Cargo.toml")).expect("the pins");
    for key in ["host", "interpreter"] {
        let revision = record[key]["revision"].as_str().expect("a revision");
        assert_eq!(revision.len(), 40, "{key}: {revision}");
        assert!(
            pins.contains(&format!("rev = \"{revision}\"")),
            "{key}: {revision} is not pinned"
        );
    }
    let files = record["files"].as_object().expect("files");
    assert_eq!(files.len(), carried().len());
    assert_eq!(
        RUN_HOST.interpreter.is_none(),
        record["interpreter"]["pending"].is_string(),
        "an interpreter carried, or the reason it is not"
    );
    for (name, bytes) in carried() {
        assert_eq!(files[name]["bytes"], bytes.len(), "{name}");
        assert_eq!(files[name]["sha256"], hex(bytes), "{name}");
    }
}

/// The host's files are those of the pin, by the SHA-256 entaxis-host's
/// builds of it gave (writers/run-host/run-host.sha256).
#[test]
fn the_host_is_the_pinned_build_by_its_digests() {
    let sums = std::fs::read_to_string(root().join("writers/run-host/run-host.sha256"))
        .expect("the digests");
    let carried = carried();
    let mut named = 0;
    for line in sums.lines() {
        let (sum, name) = line.split_once("  ").expect("<sha256>  <file>");
        let (_, bytes) = carried
            .iter()
            .find(|(n, _)| *n == name)
            .expect("a carried file");
        assert_eq!(hex(bytes), sum, "{name}");
        named += 1;
    }
    assert_eq!(named, 3);
}

#[test]
fn no_carried_file_names_a_path_of_the_machine_that_built_it() {
    for (name, bytes) in carried() {
        let text = String::from_utf8_lossy(bytes);
        for path in ["/home/", "/Users/", "/root/", "/.cargo/"] {
            assert!(!text.contains(path), "{name} holds a path with {path}");
        }
    }
}

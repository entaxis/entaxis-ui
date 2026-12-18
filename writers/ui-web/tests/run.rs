//! The writer over the synthetic page of a program run in the page
//! (records/run-host-design.md): the screen writers/fixtures/jsx/run/Echo.jsx
//! as the reader writes it (writers/fixtures/run, captured from the reader),
//! the kit's units of writers/fixtures/kit, and the screen's page and
//! transport beside them. Its program is writers/fixtures/jsx/run/echo-api.wasm,
//! the boundary module echo-api.wat beside it compiled with the `wat` crate,
//! which the first test holds to its source (`UI_WEB_BLESS=1` writes it
//! anew).

use std::path::{Path, PathBuf};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

const PROGRAM: &str = "writers/fixtures/jsx/run/echo-api.wasm";
const SOURCE: &str = "writers/fixtures/jsx/run/echo-api.wat";

/// The committed program is its text compiled: the binary is no source of
/// its own, and a change to the text that is not compiled fails here.
#[test]
fn the_program_is_its_text_compiled() {
    let compiled = wat::parse_file(root().join(SOURCE)).unwrap_or_else(|e| panic!("{SOURCE}: {e}"));
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::write(root().join(PROGRAM), &compiled).expect("the program written");
    }
    let committed = std::fs::read(root().join(PROGRAM)).unwrap_or_else(|e| panic!("{PROGRAM}: {e}"));
    assert!(committed == compiled, "{PROGRAM} is not {SOURCE} compiled: UI_WEB_BLESS=1 writes it");
    assert_eq!(&committed[..8], b"\0asm\x01\0\0\0");
}

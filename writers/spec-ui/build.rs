//! spec-ui builds in ui-layout's wasm module and its glue (records/console-design.md
//! D165), as `task layout:wasm` writes them with cir's wasm writer in library mode:
//! `build/layout-wasm/graph.wasm` and `graph.mjs` of the repository. The Taskfile builds
//! them before spec-ui; a build without them stops here and says so.

//!
//! It builds in entaxis-host's page host and cir's interpreter for the browser
//! too (records/run-host-design.md §5.2), as `task run-host` writes them at
//! their pinned revisions into `build/run-host/`.

use std::path::Path;

use sha2::{Digest, Sha256};

/// The run host of `task run-host` (records/run-host-design.md §5.2): its
/// files must be there, the host's with the SHA-256 that
/// `writers/run-host/run-host.sha256` records for the pinned revision, and
/// the interpreter's both or neither (none until cir's pin links this
/// host). Writes `run_host.rs` into OUT_DIR, which `src/lib.rs` includes.
fn run_host() {
    let manifest = Path::new(env!("CARGO_MANIFEST_DIR"));
    let dir = manifest.join("../../build/run-host");
    let sums = manifest.join("../run-host/run-host.sha256");
    println!("cargo:rerun-if-changed={}", sums.display());
    let sums = std::fs::read_to_string(&sums).unwrap_or_else(|e| panic!("{}: {e}", sums.display()));
    for name in [
        "entaxis-host-web.js",
        "entaxis_host_web.js",
        "entaxis_host_web_bg.wasm",
        "run-host.json",
    ] {
        let file = dir.join(name);
        println!("cargo:rerun-if-changed={}", file.display());
        if !file.is_file() {
            panic!(
                "spec-ui builds in entaxis-host's page host, and {} is not there: run `task \
                 run-host` in the repository first",
                file.display()
            );
        }
    }
    for line in sums.lines().filter(|l| !l.trim().is_empty()) {
        let (sum, name) = line.split_once("  ").expect("<sha256>  <file>");
        let bytes = std::fs::read(dir.join(name)).expect("a file of the run host");
        let got: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        if got != sum {
            panic!(
                "build/run-host/{name} has the SHA-256 {got}, not {sum} of the pinned revision \
                 (writers/run-host/run-host.sha256): run `task run-host` again"
            );
        }
    }
    let glue = dir.join("cir_run_web.js");
    let wasm = dir.join("cir_run_web_bg.wasm");
    println!("cargo:rerun-if-changed={}", glue.display());
    println!("cargo:rerun-if-changed={}", wasm.display());
    let interpreter = match (glue.is_file(), wasm.is_file()) {
        (true, true) => format!(
            "Some(ui_web::RunInterpreter {{ glue: include_str!({:?}), wasm: include_bytes!({:?}) }})",
            glue.display().to_string(),
            wasm.display().to_string()
        ),
        (false, false) => "None".to_string(),
        _ => panic!(
            "build/run-host holds one of the interpreter's two files: run `task run-host` again"
        ),
    };
    let file = |name: &str| format!("{:?}", dir.join(name).display().to_string());
    let code = format!(
        "pub const RUN_HOST: ui_web::RunHost = ui_web::RunHost {{ module: include_str!({}), \
         host_glue: include_str!({}), host_wasm: include_bytes!({}), interpreter: {interpreter} }};\n\
         pub const RUN_HOST_RECORD: &str = include_str!({});\n",
        file("entaxis-host-web.js"),
        file("entaxis_host_web.js"),
        file("entaxis_host_web_bg.wasm"),
        file("run-host.json"),
    );
    let out = Path::new(&std::env::var("OUT_DIR").expect("OUT_DIR")).join("run_host.rs");
    std::fs::write(&out, code).expect("run_host.rs written");
}

fn main() {
    run_host();
    let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../build/layout-wasm");
    for name in ["graph.wasm", "graph.mjs"] {
        let file = dir.join(name);
        println!("cargo:rerun-if-changed={}", file.display());
        if !file.is_file() {
            panic!(
                "spec-ui builds in ui-layout's wasm module and its glue, and {} is not there: \
                 run `task layout:wasm` in the repository first (cir translate writers/layout \
                 --to wasm --library)",
                file.display()
            );
        }
    }
}

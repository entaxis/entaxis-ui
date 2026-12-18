//! spec-ui builds in ui-layout's wasm module and its glue (records/console-design.md
//! D165), as `task layout:wasm` writes them with cir's wasm writer in library mode:
//! `build/layout-wasm/graph.wasm` and `graph.mjs` of the repository. The Taskfile builds
//! them before spec-ui; a build without them stops here and says so.

//!
//! It builds in entaxis-host's page host and cir's interpreter for the browser
//! too (records/run-host-design.md §5.2), as `task run-host` writes them at
//! their pinned revisions into `build/run-host/`.

use std::path::Path;

fn main() {
    let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../build/run-host");
    for name in [
        "entaxis-host-web.js",
        "entaxis_host_web.js",
        "entaxis_host_web_bg.wasm",
        "cir_run_web.js",
        "cir_run_web_bg.wasm",
        "run-host.json",
    ] {
        let file = dir.join(name);
        println!("cargo:rerun-if-changed={}", file.display());
        if !file.is_file() {
            panic!(
                "spec-ui builds in entaxis-host's page host and cir's interpreter, and {} is not \
                 there: run `task run-host` in the repository first",
                file.display()
            );
        }
    }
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

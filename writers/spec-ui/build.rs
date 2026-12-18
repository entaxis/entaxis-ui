//! spec-ui builds in ui-layout's wasm module and its glue (records/console-design.md
//! D165), as `task layout:wasm` writes them with cir's wasm writer in library mode:
//! `build/layout-wasm/graph.wasm` and `graph.mjs` of the repository. The Taskfile builds
//! them before spec-ui; a build without them stops here and says so.

use std::path::Path;

fn main() {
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

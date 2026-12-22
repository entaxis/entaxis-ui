//! The run host the feature `run-host` builds in (records/run-host-design.md
//! §5.2), of the files `task run-host` wrote into build/run-host. That a page
//! runs a program on them is the browser test's
//! (writers/ui-web/tests/browser/run.spec.mjs).

use spec_ui::RUN_HOST;

/// No file names a path of the machine that built it (HOST-1): each lies on a
/// site that runs a program.
#[test]
fn no_carried_file_names_a_path_of_the_machine_that_built_it() {
    let host = RUN_HOST.expect("the feature run-host");
    for bytes in [
        host.module.as_bytes(),
        host.host_glue.as_bytes(),
        host.host_wasm,
        host.interpreter_glue.as_bytes(),
        host.interpreter_wasm,
    ] {
        let text = String::from_utf8_lossy(bytes);
        for path in ["/home/", "/Users/", "/root/", "/.cargo/"] {
            assert!(!text.contains(path), "a file holds a path with {path}");
        }
    }
}

//! Lists the files of the unit `ui` (`.model`), of the plan (`.model/plan`)
//! and of the kit (`kit`) for the program to carry (`SOURCE` of `src/lib.rs`, records/console-design.md
//! D195). They lie in the revision the program is built from, so an
//! installation by a revision alone finds them.

use std::path::{Path, PathBuf};

fn main() {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
    let mut list = String::from("&[\n");
    for dir in [".model", ".model/plan", "kit"] {
        let from = root.join(dir);
        println!("cargo::rerun-if-changed={}", from.display());
        let mut files: Vec<PathBuf> = std::fs::read_dir(&from)
            .unwrap_or_else(|e| panic!("{}: {e}", from.display()))
            .map(|entry| entry.expect("an entry").path())
            .filter(|path| path.is_file())
            .collect();
        files.sort();
        for file in files {
            let name = file.file_name().expect("a name").to_str().expect("UTF-8");
            list.push_str(&format!(
                "    ({:?}, include_bytes!({:?})),\n",
                format!("{dir}/{name}"),
                file.display().to_string()
            ));
        }
    }
    list.push_str("]\n");
    let out = std::env::var("OUT_DIR").expect("cargo names the directory");
    std::fs::write(Path::new(&out).join("source.rs"), list).expect("the list is written");
}

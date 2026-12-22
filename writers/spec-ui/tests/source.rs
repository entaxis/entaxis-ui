//! `spec-ui source <directory>` writes the unit `ui`, the plan and the kit of
//! the program's own revision (records/console-design.md D195): the files of
//! `.model`, of `.model/plan` and of `kit` byte for byte, and into no
//! directory that holds `.model` or `kit`.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn source(args: &[&Path]) -> Output {
    Command::new(env!("CARGO_BIN_EXE_spec-ui"))
        .arg("source")
        .args(args)
        .stdin(Stdio::null())
        .output()
        .expect("the program runs")
}

/// The files of `dir`, by name, without its directories.
fn files(dir: &Path) -> BTreeMap<String, Vec<u8>> {
    std::fs::read_dir(dir)
        .unwrap_or_else(|e| panic!("{}: {e}", dir.display()))
        .map(|e| e.expect("an entry").path())
        .filter(|p| p.is_file())
        .map(|p| {
            let name = p.file_name().expect("a name").to_string_lossy();
            (name.into_owned(), std::fs::read(&p).expect("a file"))
        })
        .collect()
}

#[test]
fn the_program_writes_the_unit_the_plan_and_the_kit_of_its_revision() {
    let out = Path::new(env!("CARGO_TARGET_TMPDIR")).join("source");
    let _ = std::fs::remove_dir_all(&out);
    let written = source(&[&out]);
    assert!(
        written.status.success(),
        "{}",
        String::from_utf8_lossy(&written.stderr)
    );
    for (dir, file) in [
        (".model", ".spec"),
        (".model/plan", ".spec"),
        ("kit", "Badge.jsx"),
    ] {
        let expected = files(&root().join(dir));
        assert!(expected.contains_key(file), "{dir} holds {file}");
        assert_eq!(
            files(&out.join(dir)).keys().collect::<Vec<_>>(),
            expected.keys().collect::<Vec<_>>()
        );
        assert!(files(&out.join(dir)) == expected, "{dir} byte for byte");
    }

    // A directory that holds one of the two keeps what it holds: a file of
    // another revision would stay beside the new ones.
    std::fs::write(out.join("kit/Badge.jsx"), "changed").expect("a file");
    std::fs::remove_dir_all(out.join(".model")).expect("a directory");
    let again = source(&[&out]);
    assert!(!again.status.success());
    let message = String::from_utf8_lossy(&again.stderr).into_owned();
    assert!(message.contains("already holds `kit`"), "{message}");
    assert!(!out.join(".model").exists());
    assert_eq!(
        std::fs::read(out.join("kit/Badge.jsx")).expect("a file"),
        b"changed"
    );
}

#[test]
fn the_command_takes_one_directory() {
    let two: [&Path; 2] = [Path::new("a"), Path::new("b")];
    for args in [&two[..0], &two[..]] {
        let output = source(args);
        assert!(!output.status.success());
        let message = String::from_utf8_lossy(&output.stderr).into_owned();
        assert!(message.contains("spec-ui source <directory>"), "{message}");
    }
}

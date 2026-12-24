//! `spec-ui source <directory>` writes the unit `ui`, the plan and the kit of
//! the program's own revision (records/console-design.md D195): the files of
//! `.model`, of `.model/plan` and of `kit` byte for byte, whole or not at all,
//! and into no directory that holds something.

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
    assert_eq!(
        String::from_utf8_lossy(&written.stdout),
        ".model: spec 0.3\n.model/plan: spec 0.1\n"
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

    // A directory that holds something keeps it: a file of another revision
    // would stay beside the new ones.
    std::fs::write(out.join("kit/Badge.jsx"), "changed").expect("a file");
    std::fs::remove_dir_all(out.join(".model")).expect("a directory");
    let again = source(&[&out]);
    assert!(!again.status.success());
    let message = String::from_utf8_lossy(&again.stderr).into_owned();
    assert!(
        message.contains("is not empty: remove it first"),
        "{message}"
    );
    assert!(!out.join(".model").exists());
    assert_eq!(
        std::fs::read(out.join("kit/Badge.jsx")).expect("a file"),
        b"changed"
    );
}

/// A run that is cut off while it writes leaves no directory a project could
/// take for a whole one. The limit on a file's size ends the program inside
/// `ir.spec`, the first file larger than it, after the files before it.
#[cfg(unix)]
#[test]
fn a_run_that_is_cut_off_leaves_no_directory() {
    use std::os::unix::process::ExitStatusExt;

    let base = Path::new(env!("CARGO_TARGET_TMPDIR")).join("cut-off");
    let _ = std::fs::remove_dir_all(&base);
    std::fs::create_dir_all(&base).expect("a directory");
    let out = base.join("ui");
    let cut = Command::new("sh")
        .args(["-c", "ulimit -f 32; exec \"$0\" source \"$1\""])
        .arg(env!("CARGO_BIN_EXE_spec-ui"))
        .arg(&out)
        .stdin(Stdio::null())
        .output()
        .expect("the program runs");
    assert!(cut.status.signal().is_some(), "{:?}", cut.status);
    assert!(!out.exists());
    let left: Vec<PathBuf> = std::fs::read_dir(&base)
        .expect("a directory")
        .map(|e| e.expect("an entry").path())
        .collect();
    let [partial] = left.as_slice() else {
        panic!("one directory is left: {left:?}");
    };
    let name = partial.file_name().expect("a name").to_string_lossy();
    assert!(name.starts_with("ui.partial-"), "{name}");
    assert!(partial.join(".model/http.spec").is_file());
    assert!(!partial.join("kit").exists());

    // The next run is whole, also into a directory that is there and empty.
    std::fs::create_dir(&out).expect("a directory");
    let whole = source(&[&out]);
    assert!(
        whole.status.success(),
        "{}",
        String::from_utf8_lossy(&whole.stderr)
    );
    assert!(files(&out.join("kit")) == files(&root().join("kit")));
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

/// `--help` answers and does not wait for a request.
#[test]
fn the_help_lists_the_command() {
    let help = Command::new(env!("CARGO_BIN_EXE_spec-ui"))
        .arg("--help")
        .stdin(Stdio::null())
        .output()
        .expect("the program runs");
    assert!(help.status.success());
    let text = String::from_utf8_lossy(&help.stdout).into_owned();
    assert!(text.contains("\nCommands:\n  source  "), "{text}");
}

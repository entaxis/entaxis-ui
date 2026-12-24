use std::io::{Read, Write};
use std::process::ExitCode;

/// The build task supplies these values from the checkout at compile time.
/// A plain Cargo build cannot attest to a clean pin.
fn version(commit: Option<&str>, dirty: Option<&str>) -> serde_json::Value {
    let source = commit.filter(|s| s.len() == 40 && s.bytes().all(|b| b.is_ascii_hexdigit()));
    let known = source.is_some() && matches!(dirty, Some("0" | "1"));
    serde_json::json!({
        "version": env!("CARGO_PKG_VERSION"),
        "commit": if known { source.unwrap_or("unknown") } else { "unknown" },
        "dirty": dirty == Some("1"),
        "spec": spec_ui::units().collect::<std::collections::BTreeMap<_, _>>()
    })
}

/// What a person can run. `spec` starts the program without arguments and
/// writes its request to the standard input.
const HELP: &str = "\
Entaxis Spec UI: it writes web pages and reads screens in JSX for Entaxis Spec.

`spec` runs this program as a plugin and gives it a request on the standard input. Declare it as
a Plugin in the manifest `.spec` of a project.

Usage: spec-ui <command>

Commands:
  source  Write the unit `ui` and the kit of this program into a new directory:
          spec-ui source <directory>

Options:
  --version --json  Print the version and the revision of this program
  --help            Print this text
";

fn main() -> ExitCode {
    if std::env::args_os().skip(1).eq(["--version", "--json"]) {
        println!(
            "{}",
            version(
                option_env!("ENTAXIS_UI_COMMIT"),
                option_env!("ENTAXIS_UI_DIRTY")
            )
        );
        return ExitCode::SUCCESS;
    }
    let args: Vec<_> = std::env::args_os().skip(1).collect();
    if args.as_slice() == ["--help"] {
        print!("{HELP}");
        return ExitCode::SUCCESS;
    }
    if args.first().is_some_and(|a| a == "source") {
        let [_, to] = args.as_slice() else {
            eprintln!(
                "spec-ui: `spec-ui source <directory>` writes the unit `ui`, the plan and the kit of the \
                 program's revision into one directory"
            );
            return ExitCode::FAILURE;
        };
        return match spec_ui::write_source(to.as_ref()) {
            Ok(()) => {
                for (unit, version) in spec_ui::units() {
                    println!("{unit}: spec {version}");
                }
                ExitCode::SUCCESS
            }
            Err(e) => {
                eprintln!("spec-ui: {e}");
                ExitCode::FAILURE
            }
        };
    }
    let mut text = String::new();
    if let Err(e) = std::io::stdin().read_to_string(&mut text) {
        eprintln!("spec-ui: cannot read the request: {e}");
        return ExitCode::FAILURE;
    }
    match spec_ui::serve(&text) {
        Ok(answer) => {
            let mut out = std::io::stdout().lock();
            if let Err(e) = out.write_all(answer.as_bytes()).and_then(|()| out.flush()) {
                eprintln!("spec-ui: cannot write the answer: {e}");
                return ExitCode::FAILURE;
            }
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("spec-ui: {}: {e}", e.code());
            ExitCode::FAILURE
        }
    }
}

#[test]
fn build_identity_is_explicit() {
    let head = "b".repeat(40);
    let known = version(Some(&head), Some("0"));
    assert_eq!(known["commit"], head);
    assert_eq!(known["dirty"], false);
    assert_eq!(
        known["spec"],
        serde_json::json!({".model": "0.3", ".model/plan": "0.1"})
    );
    assert_eq!(version(Some(&head), Some("1"))["dirty"], true);
    for metadata in [
        version(None, None),
        version(Some(&head), None),
        version(Some("abcd"), Some("0")),
    ] {
        assert_eq!(metadata["commit"], "unknown");
    }
}

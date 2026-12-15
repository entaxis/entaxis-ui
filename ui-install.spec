/// Installed Linux runtime, checked only after a browser has exercised the staged command.
package ui-install;
layer world;
use entaxis-ui-command;

/// Acceptance of a standalone development installation.
domain installation;

/// Names and public output from the isolated starter. No host paths, environment values or project
/// sources enter the receipt.
struct InstallReceipt {
    files: List<String>,
    environment: List<String>,
    empty_path: Bool,
    project: List<String>,
    page: List<String>,
    matching: Bool,
    headings: List<String>,
    diagnostic: Bool,
}

/// Paths inside a complete standalone installation.
fn installation_files(bundle: entaxis-ui-command::Distribution) -> List<String> {
    [bundle.launcher, bundle.companion] + bundle.release
}

/// Count every file and allow only an empty search path and local working directories.
fn isolated_runtime(files: List<String>, environment: List<String>, empty_path: Bool) -> Bool {
    sorted(files) == sorted(installation_files(distribution()))
        && sorted(environment) == ["HOME", "PATH", "TMPDIR"]
        && empty_path
}

/// An invalid edit must preserve the last working page until a repair arrives.
fn preview_recovered(headings: List<String>, diagnostic: Bool) -> Bool {
    diagnostic && headings == ["Hello, world.", "Hello, Rae.", "Hello, Rae.", "Hello, world."]
}

/// Only a recorded run can satisfy the roadmap's installation scenario.
#[domain(installation)]
system Install {
    let observed = captured();
    let files = installation_files(distribution());
    let environment = ["HOME", "PATH", "TMPDIR"];

    scenario one-package {
        expect {
            isolated_runtime(
                let.observed.files,
                let.observed.environment,
                let.observed.empty_path,
            );
            let.observed.project == ["index.spec"];
            sorted(let.observed.page) == ["index.html", "theme.css"];
            let.observed.matching;
            preview_recovered(let.observed.headings, let.observed.diagnostic);
        }
    }

    scenario standalone-files {
        expect {
            distribution().examples == [
                "examples/books/books-app.spec",
                "examples/books/entaxis.ui.json",
            ];
            all(distribution().examples, |file| !contains(let.files, file));
            len(let.files) == 9 && all(
                let.files,
                |path| len(filter(let.files, |p| p == path)) == 1,
            );
            isolated_runtime(let.files, let.environment, true);
        }
    }

    scenario reject-leaks {
        expect {
            !isolated_runtime(
                let.files + ["systems/specs/std/storage.spec"],
                let.environment,
                true,
            );
            !isolated_runtime(slice(let.files, 1, len(let.files)), let.environment, true);
            !isolated_runtime(let.files, let.environment + ["ENTAXIS_HOME"], true);
            !isolated_runtime(let.files, let.environment, false);
        }
    }

    scenario reject-stale-preview {
        expect {
            !preview_recovered(["Hello, world.", "Hello, Rae.", "", "Hello, world."], true);
            !preview_recovered(
                ["Hello, world.", "Hello, Rae.", "Hello, Rae.", "Hello, Rae."],
                true,
            );
            !preview_recovered(
                ["Hello, world.", "Hello, Rae.", "Hello, Rae.", "Hello, world."],
                false,
            );
        }
    }
}

/// Read the isolated browser's receipt. Missing or malformed input must fail the check.
data-input captured {
    file: "build/runner-proof/install.json";
    type: "InstallReceipt";
}

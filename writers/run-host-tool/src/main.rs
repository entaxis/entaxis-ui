//! `run-host`: entaxis-host's page host and cir's interpreter for the browser,
//! built at the revisions writers/run-host/Cargo.toml pins, which spec-ui
//! builds in as it builds in ui-layout's wasm module (records/run-host-design.md
//! §5.2, records/console-design.md D165). Run from the repository's root:
//!
//! - `run-host build` writes build/run-host/:
//!   - `entaxis-host-web.js`, the page's module and its worker (entaxis-host's
//!     `js/`);
//!   - `entaxis_host_web.js` and `entaxis_host_web_bg.wasm`, the host's
//!     wasm-bindgen glue and the host, for a compiled program;
//!   - `cir_run_web.js` and `cir_run_web_bg.wasm`, the interpreter's glue and
//!     the interpreter with the host linked in, for a cir/1 program;
//!   - `run-host.json`, the revisions and the size and SHA-256 of each file.
//!
//!   Each is built in its own repository's workspace with its own Cargo.lock,
//!   as its own tasks build it (entaxis-host `task web:build`, cir
//!   `scripts/xcheck-run-web`), so cir-run-web keeps the stack its build script
//!   links. The host is built with web:build's own path remapping, so no path of
//!   the machine that builds reaches a page (HOST-1), and its three files must
//!   have the SHA-256 writers/run-host/run-host.sha256 records, entaxis-host's
//!   two builds of the pin. The interpreter is built only when the page module
//!   of the entaxis-host-web cir-run-web links is the pinned one byte for byte:
//!   the module refuses an interpreter of another host (`host-mismatch`,
//!   HOST-2), so until cir's pin links this host no interpreter is written and
//!   run-host.json says why. A file that names a path of the machine fails the
//!   build. Needs cargo with the target wasm32-unknown-unknown and wasm-bindgen
//!   [`BINDGEN`].
//! - `run-host current` exits 0 when build/run-host holds the files its
//!   run-host.json names, each with its size and SHA-256, for the revisions the
//!   manifest pins, and 1 naming what differs: `task run-host` is up to date.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

use serde_json::{Value as Json, json};
use sha2::{Digest, Sha256};

/// The wasm-bindgen of the pinned crates: its command line must be this one.
const BINDGEN: &str = "0.2.130";
const PINS: &str = "writers/run-host/Cargo.toml";
const SUMS: &str = "writers/run-host/run-host.sha256";
const OUT: &str = "build/run-host";
const WORK: &str = "build/run-host-work";
const RECORD: &str = "run-host.json";
const MODULE: &str = "entaxis-host-web.js";
const INTERPRETER_WASM: &str = "cir_run_web_bg.wasm";

fn main() -> ExitCode {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let result = match args
        .iter()
        .map(String::as_str)
        .collect::<Vec<_>>()
        .as_slice()
    {
        ["build"] => build(Path::new(".")),
        ["current"] => current(Path::new(".")),
        _ => Err("usage: run-host build | run-host current (from the repository's root)".into()),
    };
    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(why) => {
            eprintln!("run-host: {why}");
            ExitCode::FAILURE
        }
    }
}

type Result<T> = std::result::Result<T, String>;

/// The packages the pins name, from `cargo metadata` of the pins' manifest.
#[derive(Debug, PartialEq, Eq)]
struct Pinned {
    /// entaxis-host-web at the pin: its crate directory and revision.
    host: (PathBuf, String),
    /// cir-run-web at the pin.
    cir: (PathBuf, String),
    /// The entaxis-host-web cir-run-web links.
    cir_host: (PathBuf, String),
}

/// The pinned packages of the metadata `metadata` (`cargo metadata
/// --format-version 1`): the dependencies entaxis-host-web and cir-run-web of
/// run-host-pins, and the entaxis-host-web of cir-run-web.
fn pinned(metadata: &Json) -> Result<Pinned> {
    let packages = metadata["packages"]
        .as_array()
        .ok_or("the metadata lists no packages")?;
    let by_id: BTreeMap<&str, &Json> = packages
        .iter()
        .filter_map(|p| Some((p["id"].as_str()?, p)))
        .collect();
    let root = packages
        .iter()
        .find(|p| p["name"] == "run-host-pins")
        .ok_or("the metadata has no package run-host-pins")?;
    let nodes = metadata["resolve"]["nodes"]
        .as_array()
        .ok_or("the metadata has no resolve")?;
    let dep = |owner: &Json, name: &str| -> Result<&Json> {
        let node = nodes
            .iter()
            .find(|n| n["id"] == owner["id"])
            .ok_or("a package without its node")?;
        node["deps"]
            .as_array()
            .into_iter()
            .flatten()
            .filter_map(|d| by_id.get(d["pkg"].as_str()?).copied())
            .find(|p| p["name"] == name)
            .ok_or_else(|| format!("{} links no {name}", owner["name"].as_str().unwrap_or("?")))
    };
    let of = |p: &Json| -> Result<(PathBuf, String)> {
        let manifest = p["manifest_path"]
            .as_str()
            .ok_or("a package without its manifest")?;
        let dir = Path::new(manifest)
            .parent()
            .ok_or("a manifest without its directory")?
            .to_path_buf();
        let source = p["source"].as_str().unwrap_or("");
        let revision = source
            .rsplit_once('#')
            .map(|(_, r)| r)
            .filter(|r| r.len() == 40 && r.bytes().all(|b| b.is_ascii_hexdigit()))
            .unwrap_or("unknown")
            .to_string();
        Ok((dir, revision))
    };
    let host = dep(root, "entaxis-host-web")?;
    let cir = dep(root, "cir-run-web")?;
    let cir_host = dep(cir, "entaxis-host-web")?;
    Ok(Pinned {
        host: of(host)?,
        cir: of(cir)?,
        cir_host: of(cir_host)?,
    })
}

/// The revision the manifest `pins` pins of the crate `name`.
fn pin_of(pins: &str, name: &str) -> Option<String> {
    pins.lines().find_map(|line| {
        let rest = line
            .trim()
            .strip_prefix(name)?
            .trim_start()
            .strip_prefix('=')?;
        let (_, after) = rest.split_once("rev = \"")?;
        let (rev, _) = after.split_once('"')?;
        Some(rev.to_string())
    })
}

/// The lines `<sha256>  <file>` of a digest file, by file.
fn sums(text: &str) -> Result<BTreeMap<String, String>> {
    text.lines()
        .filter(|l| !l.trim().is_empty())
        .map(|l| {
            l.split_once("  ")
                .map(|(sum, name)| (name.to_string(), sum.to_string()))
                .ok_or_else(|| format!("{SUMS}: `{l}` is no line `<sha256>  <file>`"))
        })
        .collect()
}

fn hex(bytes: &[u8]) -> String {
    Sha256::digest(bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect()
}

/// The first of `paths` that `bytes` hold, a path of the machine that built them.
fn machine_path<'p>(bytes: &[u8], paths: &[&'p str]) -> Option<&'p str> {
    paths
        .iter()
        .find(|p| !p.is_empty() && bytes.windows(p.len()).any(|w| w == p.as_bytes()))
        .copied()
}

fn read(path: &Path) -> Result<Vec<u8>> {
    std::fs::read(path).map_err(|e| format!("{}: {e}", path.display()))
}

/// The output of `command`, which must succeed.
fn output(command: &mut Command) -> Result<String> {
    let out = command.output().map_err(|e| format!("{command:?}: {e}"))?;
    if !out.status.success() {
        return Err(format!(
            "{command:?}: {}\n{}",
            out.status,
            String::from_utf8_lossy(&out.stderr)
        ));
    }
    String::from_utf8(out.stdout).map_err(|e| format!("{command:?}: {e}"))
}

/// Runs `command`, its output the build's, which must succeed.
fn run(command: &mut Command) -> Result<()> {
    let status = command.status().map_err(|e| format!("{command:?}: {e}"))?;
    if status.success() {
        Ok(())
    } else {
        Err(format!("{command:?}: {status}"))
    }
}

/// A cargo of the build, without the variables `cargo run` gives this tool.
fn cargo() -> Command {
    let mut c = Command::new("cargo");
    for (key, _) in std::env::vars_os() {
        let key = key.to_string_lossy().to_string();
        if [
            "CARGO_PKG_",
            "CARGO_MANIFEST_",
            "CARGO_BIN_",
            "CARGO_CRATE_",
            "CARGO_PRIMARY_",
        ]
        .iter()
        .any(|p| key.starts_with(p))
        {
            c.env_remove(key);
        }
    }
    c
}

/// Builds the crate `package` of the workspace `root` for the browser with
/// the cargo home and the workspace root remapped (the root's mapping last:
/// the checkout lies in the cargo home, and the last mapping that matches
/// wins), and its wasm-bindgen glue into `pkg`.
fn wasm(
    root: &Path,
    as_: &str,
    package: &str,
    cargo_home: &Path,
    target: &Path,
    pkg: &Path,
) -> Result<()> {
    let flags = format!(
        "--remap-path-prefix={}=/cargo --remap-path-prefix={}={as_}",
        cargo_home.display(),
        root.display()
    );
    run(cargo()
        .env("CARGO_TARGET_WASM32_UNKNOWN_UNKNOWN_RUSTFLAGS", flags)
        .args([
            "build",
            "--locked",
            "--release",
            "--lib",
            "--target",
            "wasm32-unknown-unknown",
            "-p",
            package,
        ])
        .arg("--manifest-path")
        .arg(root.join("Cargo.toml"))
        .arg("--target-dir")
        .arg(target))?;
    let wasm = target
        .join("wasm32-unknown-unknown/release")
        .join(format!("{}.wasm", package.replace('-', "_")));
    run(Command::new("wasm-bindgen")
        .args(["--target", "web", "--out-dir"])
        .arg(pkg)
        .arg(wasm))
}

fn copy(from: &Path, to: &Path) -> Result<()> {
    std::fs::copy(from, to)
        .map(|_| ())
        .map_err(|e| format!("{} to {}: {e}", from.display(), to.display()))
}

fn build(root: &Path) -> Result<()> {
    let found = Command::new("wasm-bindgen").arg("--version").output().ok();
    let version = found
        .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string())
        .unwrap_or_default();
    if version != format!("wasm-bindgen {BINDGEN}") {
        return Err(format!(
            "wasm-bindgen {BINDGEN} is needed, the version of the pinned crates' wasm-bindgen; found: `{version}`"
        ));
    }
    let root = std::fs::canonicalize(root).map_err(|e| format!("the repository's root: {e}"))?;
    if !root.join(PINS).is_file() {
        return Err(format!(
            "{PINS} is not there: run run-host from the repository's root"
        ));
    }
    let out = root.join(OUT);
    let work = root.join(WORK);
    if out.exists() {
        std::fs::remove_dir_all(&out).map_err(|e| format!("{}: {e}", out.display()))?;
    }
    for dir in [&out, &work] {
        std::fs::create_dir_all(dir).map_err(|e| format!("{}: {e}", dir.display()))?;
    }
    let cargo_home = match std::env::var_os("CARGO_HOME") {
        Some(home) => PathBuf::from(home),
        None => {
            PathBuf::from(std::env::var_os("HOME").ok_or("neither CARGO_HOME nor HOME is set")?)
                .join(".cargo")
        }
    };
    let metadata = output(
        cargo()
            .args([
                "metadata",
                "--locked",
                "--format-version",
                "1",
                "--filter-platform",
                "wasm32-unknown-unknown",
            ])
            .arg("--manifest-path")
            .arg(root.join(PINS)),
    )?;
    let metadata: Json =
        serde_json::from_str(&metadata).map_err(|e| format!("cargo metadata: {e}"))?;
    let pins = pinned(&metadata)?;
    let workspace = |dir: &Path| -> Result<PathBuf> {
        let up = dir.join("../..");
        std::fs::canonicalize(&up).map_err(|e| format!("{}: {e}", up.display()))
    };
    let host_root = workspace(&pins.host.0)?;
    let cir_root = workspace(&pins.cir.0)?;
    println!(
        "run-host: {}, wasm-bindgen {BINDGEN}",
        output(Command::new("rustc").arg("--version"))?.trim()
    );

    // The host, as entaxis-host's web:build builds it.
    wasm(
        &host_root,
        "/entaxis-host",
        "entaxis-host-web",
        &cargo_home,
        &work.join("target-host"),
        &work.join("host-pkg"),
    )?;
    for name in ["entaxis_host_web.js", "entaxis_host_web_bg.wasm"] {
        copy(&work.join("host-pkg").join(name), &out.join(name))?;
    }
    let module = pins.host.0.join("js").join(MODULE);
    copy(&module, &out.join(MODULE))?;
    for (name, sum) in sums(&String::from_utf8_lossy(&read(&root.join(SUMS))?))? {
        let got = hex(&read(&out.join(&name))?);
        if got != sum {
            return Err(format!(
                "{OUT}/{name} has the SHA-256 {got}, not {sum} of {SUMS}: the host's files are not those of the pin"
            ));
        }
    }

    // The interpreter, when it links this host's page module.
    if read(&module)? == read(&pins.cir_host.0.join("js").join(MODULE))? {
        wasm(
            &cir_root,
            "/cir",
            "cir-run-web",
            &cargo_home,
            &work.join("target-cir"),
            &work.join("cir-pkg"),
        )?;
        for name in ["cir_run_web.js", INTERPRETER_WASM] {
            copy(&work.join("cir-pkg").join(name), &out.join(name))?;
        }
    } else {
        println!(
            "run-host: no interpreter: cir-run-web links an entaxis-host-web whose page module is not the pinned one, which refuses it (host-mismatch)"
        );
    }

    // No file names a path of the machine that built it; then the record.
    let cargo_home = cargo_home.display().to_string();
    let work_path = work.display().to_string();
    let mut files = serde_json::Map::new();
    let mut names: Vec<String> = std::fs::read_dir(&out)
        .map_err(|e| format!("{}: {e}", out.display()))?
        .filter_map(|e| e.ok()?.file_name().into_string().ok())
        .collect();
    names.sort();
    for name in &names {
        let bytes = read(&out.join(name))?;
        if let Some(path) = machine_path(&bytes, &["/home/", &cargo_home, &work_path]) {
            return Err(format!(
                "{OUT}/{name} holds a path of the machine that built it: {path}"
            ));
        }
        println!("{name} {} bytes sha256:{}", bytes.len(), hex(&bytes));
        files.insert(
            name.clone(),
            json!({"bytes": bytes.len(), "sha256": hex(&bytes)}),
        );
    }
    let mut interpreter = json!({
        "repository": "https://github.com/entaxis/cir",
        "revision": pins.cir.1,
        "host": pins.cir_host.1,
    });
    if !files.contains_key(INTERPRETER_WASM) {
        interpreter["pending"] = json!(format!(
            "cir-run-web links entaxis-host-web at {}, whose page module the pinned one refuses (host-mismatch): no interpreter until cir's pin links {}",
            pins.cir_host.1, pins.host.1
        ));
    }
    let record = json!({
        "schema": "run-host/1",
        "host": {"repository": "https://github.com/entaxis/entaxis-host", "revision": pins.host.1},
        "interpreter": interpreter,
        "files": files,
    });
    let text = serde_json::to_string_pretty(&record).expect("a record") + "\n";
    std::fs::write(out.join(RECORD), text).map_err(|e| format!("{OUT}/{RECORD}: {e}"))
}

/// What keeps build/run-host at `root` from being the pinned build, if anything.
fn stale(root: &Path) -> Result<Vec<String>> {
    let pins = String::from_utf8_lossy(&read(&root.join(PINS))?).to_string();
    let record: Json = serde_json::from_slice(&read(&root.join(OUT).join(RECORD))?)
        .map_err(|e| format!("{OUT}/{RECORD}: {e}"))?;
    let mut out = Vec::new();
    if record["host"]["revision"].as_str() != pin_of(&pins, "entaxis-host-web").as_deref() {
        out.push("the host's revision".to_string());
    }
    if record["interpreter"]["revision"].as_str() != pin_of(&pins, "cir-run-web").as_deref() {
        out.push("the interpreter's revision".to_string());
    }
    for (name, f) in record["files"].as_object().into_iter().flatten() {
        match std::fs::read(root.join(OUT).join(name)) {
            Ok(bytes) if json!(bytes.len()) == f["bytes"] && json!(hex(&bytes)) == f["sha256"] => {}
            _ => out.push(name.clone()),
        }
    }
    Ok(out)
}

fn current(root: &Path) -> Result<()> {
    let stale = stale(root)?;
    if stale.is_empty() {
        Ok(())
    } else {
        Err(format!(
            "{OUT} is not the pinned build: {}",
            stale.join(", ")
        ))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn package(id: &str, name: &str, dir: &str, source: Option<&str>) -> Json {
        json!({"id": id, "name": name, "manifest_path": format!("{dir}/Cargo.toml"), "source": source})
    }

    /// The pinned packages are found by their names and links, each with
    /// its crate directory and the revision of its git source.
    #[test]
    fn the_metadata_names_the_pinned_packages() {
        let host = "a".repeat(40);
        let old = "b".repeat(40);
        let cir = "c".repeat(40);
        let metadata = json!({
            "packages": [
                package("pins", "run-host-pins", "/w/run-host", None),
                package("host", "entaxis-host-web", "/g/host/crates/entaxis-host-web", Some(&format!("git+https://x/h?rev={host}#{host}"))),
                package("old", "entaxis-host-web", "/g/old/crates/entaxis-host-web", Some(&format!("git+https://x/h#{old}"))),
                package("cir", "cir-run-web", "/g/cir/crates/cir-run-web", Some(&format!("git+https://x/c?rev={cir}#{cir}"))),
            ],
            "resolve": {"nodes": [
                {"id": "pins", "deps": [{"pkg": "host"}, {"pkg": "cir"}]},
                {"id": "cir", "deps": [{"pkg": "old"}]},
                {"id": "host", "deps": []},
                {"id": "old", "deps": []},
            ]},
        });
        let p = pinned(&metadata).expect("the pins");
        assert_eq!(
            p.host,
            (PathBuf::from("/g/host/crates/entaxis-host-web"), host)
        );
        assert_eq!(p.cir, (PathBuf::from("/g/cir/crates/cir-run-web"), cir));
        assert_eq!(
            p.cir_host,
            (PathBuf::from("/g/old/crates/entaxis-host-web"), old)
        );
        let unlinked = json!({"packages": [package("pins", "run-host-pins", "/w", None)], "resolve": {"nodes": [{"id": "pins", "deps": []}]}});
        assert_eq!(
            pinned(&unlinked).unwrap_err(),
            "run-host-pins links no entaxis-host-web"
        );
    }

    /// The manifest's pins, the digest file and the search for a path of
    /// the machine.
    #[test]
    fn pins_digests_and_machine_paths_are_read_by_name() {
        let pins = std::fs::read_to_string(
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../run-host/Cargo.toml"),
        )
        .expect("the pins");
        for name in ["entaxis-host-web", "cir-run-web"] {
            let rev = pin_of(&pins, name).unwrap_or_else(|| panic!("{name} is pinned"));
            assert_eq!(rev.len(), 40, "{name}");
        }
        assert_eq!(pin_of("x = { git = \"g\", rev = \"r1\" }", "y"), None);
        let text = std::fs::read_to_string(
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../run-host/run-host.sha256"),
        )
        .expect("the digests");
        let s = sums(&text).expect("digests");
        assert_eq!(
            s.keys().map(String::as_str).collect::<Vec<_>>(),
            [
                "entaxis-host-web.js",
                "entaxis_host_web.js",
                "entaxis_host_web_bg.wasm"
            ]
        );
        assert!(s.values().all(|v| v.len() == 64));
        assert!(sums("no line").is_err());
        assert_eq!(
            machine_path(b"at /cargo/registry", &["/home/", "/srv/c"]),
            None
        );
        assert_eq!(
            machine_path(b"panicked at /home/u/x.rs", &["/home/", ""]),
            Some("/home/")
        );
        assert_eq!(
            hex(b""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
    }

    /// A build directory is current while its record names the pinned
    /// revisions and each file it lists is there with its size and digest.
    #[test]
    fn a_build_is_current_while_its_record_holds() {
        let root =
            Path::new(env!("CARGO_MANIFEST_DIR")).join("../../build/writers/run-host-current");
        let _ = std::fs::remove_dir_all(&root);
        std::fs::create_dir_all(root.join(OUT)).expect("the output");
        std::fs::create_dir_all(root.join("writers/run-host")).expect("the pins' directory");
        let (h, c) = ("1".repeat(40), "2".repeat(40));
        std::fs::write(
            root.join(PINS),
            format!("entaxis-host-web = {{ git = \"g\", rev = \"{h}\" }}\ncir-run-web = {{ git = \"g\", rev = \"{c}\" }}\n"),
        )
        .expect("pins");
        std::fs::write(root.join(OUT).join("a.js"), "a").expect("a file");
        let record = |host: &str, size: usize| json!({"host": {"revision": host}, "interpreter": {"revision": c}, "files": {"a.js": {"bytes": size, "sha256": hex(b"a")}}});
        std::fs::write(root.join(OUT).join(RECORD), record(&h, 1).to_string()).expect("record");
        assert_eq!(stale(&root).expect("a record"), Vec::<String>::new());
        std::fs::write(root.join(OUT).join(RECORD), record(&c, 2).to_string()).expect("record");
        assert_eq!(
            stale(&root).expect("a record"),
            ["the host's revision", "a.js"]
        );
        std::fs::remove_file(root.join(OUT).join(RECORD)).expect("removed");
        assert!(current(&root).is_err());
    }
}

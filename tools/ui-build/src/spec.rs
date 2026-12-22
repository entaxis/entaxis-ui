use std::env;
use std::ffi::OsStr;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::Command;

use super::Result;

/// Read the revision and the resolved commit of each Spec package. A
/// branch, an abbreviated revision or two different pins cannot select a CLI.
fn revision(lock: &str) -> Result<&str> {
    let mut pin = None;
    for line in lock.lines() {
        let Some((key, value)) = line.split_once('=') else {
            continue;
        };
        if key.trim() != "source" {
            continue;
        }
        let source = value
            .trim()
            .strip_prefix('"')
            .and_then(|v| v.strip_suffix('"'))
            .ok_or("invalid source in writers/Cargo.lock")?;
        let repo = source.split(['?', '#']).next().unwrap_or_default();
        if repo.trim_end_matches(".git") != "git+https://github.com/entaxis/spec" {
            continue;
        }
        let (rev, commit) = source[repo.len()..]
            .strip_prefix("?rev=")
            .and_then(|s| s.split_once('#'))
            .filter(|(rev, id)| hex(rev, 40) && rev == id)
            .ok_or("writers/Cargo.lock must pin Spec by a full, matching revision and commit")?;
        if pin.replace(rev).is_some_and(|p| p != commit) {
            return Err("writers/Cargo.lock pins multiple Spec revisions".into());
        }
    }
    pin.ok_or_else(|| {
        "writers/Cargo.lock has no revision of https://github.com/entaxis/spec".into()
    })
}

fn hex(s: &str, len: usize) -> bool {
    s.len() == len
        && s.bytes()
            .all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase())
}

/// Spec's docs/contracts.md §8. The plain output also has to agree
/// with the version and revision the machine-readable output reports.
fn version(text: &str, json: &[u8], pin: &str) -> Result<()> {
    let v: serde_json::Value = serde_json::from_slice(json)?;
    let number = v["version"]
        .as_str()
        .filter(|s| !s.is_empty() && !s.contains(char::is_whitespace))
        .ok_or("missing Spec version")?;
    if v["commit"] != pin
        || v["dirty"] != false
        || text.trim_end() != format!("spec {number} ({pin})")
    {
        return Err(format!("version mismatch or dirty build ({})", text.trim_end()).into());
    }
    Ok(())
}

fn executable(name: &OsStr, path: &OsStr) -> Result<PathBuf> {
    let candidate = Path::new(name);
    let file = if candidate.components().count() > 1 {
        candidate.to_owned()
    } else {
        env::split_paths(path)
            .map(|dir| dir.join(candidate))
            .find(|f| {
                f.metadata()
                    .is_ok_and(|m| m.is_file() && m.permissions().mode() & 0o111 != 0)
            })
            .ok_or_else(|| format!("{} missing from PATH", candidate.display()))?
    };
    Ok(file.canonicalize()?)
}

pub fn select(root: &Path, name: &OsStr) -> Result<PathBuf> {
    let lock = fs::read_to_string(root.join("writers/Cargo.lock"))?;
    let pin = revision(&lock)?;
    let check = || -> Result<PathBuf> {
        let file = executable(name, &env::var_os("PATH").unwrap_or_default())?;
        let plain = Command::new(&file).arg("--version").output()?;
        let json = Command::new(&file).args(["--version", "--json"]).output()?;
        if !plain.status.success() || !json.status.success() {
            return Err("the --version or --version --json command failed".into());
        }
        let text = std::str::from_utf8(&plain.stdout)?;
        version(text, &json.stdout, pin)?;
        println!("{}: {}", file.display(), text.trim_end());
        Ok(file)
    };
    check().map_err(|why| {
        format!("spec-cli: {}: {why}. Set SPEC to an installed clean build of {pin} (writers/Cargo.lock)", name.to_string_lossy()).into()
    })
}

/// The digest in the dependency declaration printed by 'spec install console',
/// in the language of the package: `digest = "…"` in Spec 0.1, `digest: "…";`
/// in Spec 0.3.
pub fn digest(dependency: &str) -> Result<&str> {
    let mut found = dependency
        .lines()
        .filter_map(|line| line.trim().strip_prefix("digest"))
        .filter_map(|rest| {
            let rest = rest.trim_start();
            rest.strip_prefix('=')
                .or_else(|| rest.strip_prefix(':')?.strip_suffix(';'))
        })
        .map(str::trim);
    let digest = found
        .next()
        .and_then(|value| value.strip_prefix('"')?.strip_suffix('"'))
        .filter(|s| s.strip_prefix("sha256:").is_some_and(|hash| hex(hash, 64)))
        .ok_or("spec install console printed no valid sha256 digest")?;
    if found.next().is_some() {
        return Err("spec install console printed multiple digests".into());
    }
    Ok(digest)
}

#[cfg(test)]
mod tests {
    use super::*;

    // The sample release in Spec docs/contracts.md §8.
    const PIN: &str = "6c20dca82b6f99eefd34d6d15f2fb9be02ff6b28";

    #[test]
    fn one_pin_for_all_spec_packages() {
        let line = |pin: &str| {
            format!(r#"source = "git+https://github.com/entaxis/spec?rev={pin}#{pin}""#)
        };
        let first = line(PIN);
        let other = line(&"a".repeat(40));
        assert_eq!(revision(&format!("{first}\n{first}")).unwrap(), PIN);
        for bad in [
            String::new(),
            line("abc"),
            line(&"z".repeat(40)),
            first.replace("?rev=", "?branch="),
            first.replace("spec?", "spec-formats?"),
            first.replacen(PIN, &"a".repeat(40), 1),
            format!("{first}\n{other}"),
            format!("{first}\n{}", other.replace("spec?", "spec.git?")),
        ] {
            assert!(revision(&bad).is_err(), "{bad}");
        }
        assert!(revision(include_str!("../../../writers/Cargo.lock")).is_ok());
    }

    #[test]
    fn both_version_reports_must_name_the_same_clean_pin() {
        let text = format!("spec 0.1.0 ({PIN})\n");
        let json = format!(r#"{{"version":"0.1.0","commit":"{PIN}","dirty":false}}"#);
        version(&text, json.as_bytes(), PIN).unwrap();
        for bad in [
            text.replace(PIN, "unknown"),
            text.replace(')', ", dirty)"),
            text.replace("0.1.0", "0.2.0"),
        ] {
            assert!(version(&bad, json.as_bytes(), PIN).is_err());
        }
        for bad in [
            json.replace(PIN, "unknown"),
            json.replace("false", "true"),
            json.replace("false", "\"false\""),
            json.replace("dirty", "missing"),
            json.replace("commit", "missing"),
            json.replace("version", "missing"),
            String::from("invalid"),
        ] {
            assert!(version(&text, bad.as_bytes(), PIN).is_err());
        }
        assert!(version(&text, json.as_bytes(), &"a".repeat(40)).is_err());
    }

    #[test]
    fn path_search_and_explicit_selection_are_absolute() {
        let file = env::current_exe().unwrap();
        let path = file.parent().unwrap().as_os_str();
        assert_eq!(executable(file.file_name().unwrap(), path).unwrap(), file);
        assert_eq!(executable(file.as_os_str(), OsStr::new("")).unwrap(), file);
        let missing = file.join("unavailable");
        assert!(executable(missing.as_os_str(), path).is_err());
        let root = Path::new(env!("CARGO_MANIFEST_DIR"))
            .ancestors()
            .nth(2)
            .unwrap();
        let error = select(root, missing.as_os_str()).unwrap_err().to_string();
        let actual = revision(include_str!("../../../writers/Cargo.lock")).unwrap();
        assert!(error.contains(actual) && error.contains("Set SPEC"));
    }

    #[test]
    fn install_prints_one_digest() {
        let hash = format!("sha256:{}", "a".repeat(64));
        let old = format!("    digest = \"{hash}\"\n");
        let new = format!("    digest: \"{hash}\";\n");
        for declaration in [&old, &new] {
            assert_eq!(digest(declaration).unwrap(), hash);
            for invalid in [
                String::new(),
                declaration.repeat(2),
                declaration.replace(&hash, "sha256:abc"),
                declaration.replace(&hash, &format!("sha256:{}", "x".repeat(64))),
                declaration.replace('"', ""),
            ] {
                assert!(digest(&invalid).is_err());
            }
        }
        for mixed in [new.replace(';', ""), old.replace("\"\n", "\";\n")] {
            assert!(digest(&mixed).is_err());
        }
    }
}

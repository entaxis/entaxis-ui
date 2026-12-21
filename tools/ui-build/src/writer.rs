//! Identify the checkout used to build the UI writer. Studio compares this
//! with ui.pin before it runs a reader or writes a page.

use super::{Result, run};
use std::env;
use std::path::Path;
use std::process::Command;

#[derive(Clone, Debug, Eq, PartialEq)]
struct Source {
    commit: String,
    dirty: bool,
}

impl Source {
    fn new(commit: String, dirty: &str) -> Result<Self> {
        if commit.len() != 40 || !commit.bytes().all(|c| c.is_ascii_hexdigit()) {
            return Err("writer build needs a full checkout revision".into());
        }
        let dirty = match dirty {
            "1" => true,
            "0" => false,
            _ => return Err("writer build needs a known checkout state".into()),
        };
        Ok(Self { commit, dirty })
    }

    fn from_tree(root: &Path) -> Result<Self> {
        if let Some(top) = env::var_os("SLOT_GIT_TOPLEVEL")
            && Path::new(&top).canonicalize()? == root
        {
            return Self::new(env::var("SLOT_GIT_HEAD")?, &env::var("SLOT_GIT_DIRTY")?);
        }
        let git = |args: &[&str]| -> Result<String> {
            let output = Command::new("git").current_dir(root).args(args).output()?;
            if !output.status.success() {
                return Err(format!("cannot identify writer source with git {args:?}").into());
            }
            Ok(String::from_utf8(output.stdout)?.trim_end().to_owned())
        };
        let top = git(&["rev-parse", "--show-toplevel"])?;
        if Path::new(&top).canonicalize()? != root {
            return Err("writer must be built from the UI checkout root".into());
        }
        let commit = git(&["rev-parse", "HEAD"])?;
        let changes = git(&["status", "--porcelain", "--untracked-files=normal"])?;
        Self::new(commit, if changes.is_empty() { "0" } else { "1" })
    }

    fn check(&self, reported: &serde_json::Value) -> Result<()> {
        if reported["commit"] != self.commit || reported["dirty"] != self.dirty {
            return Err("spec-ui does not match the source checkout".into());
        }
        Ok(())
    }
}

pub(super) fn build(root: &Path) -> Result<()> {
    let source = Source::from_tree(root)?;
    let target = root.join("build/writers");
    run(Command::new("cargo")
        .current_dir(root.join("writers"))
        .env("ENTAXIS_UI_COMMIT", &source.commit)
        .env("ENTAXIS_UI_DIRTY", if source.dirty { "1" } else { "0" })
        .args(["build", "--locked", "--release", "--target-dir"])
        .arg(&target))?;
    let output = Command::new(target.join("release/spec-ui"))
        .args(["--version", "--json"])
        .output()?;
    if !output.status.success() {
        return Err("spec-ui did not report its build revision".into());
    }
    source.check(&serde_json::from_slice(&output.stdout)?)?;
    if source != Source::from_tree(root)? {
        return Err("the UI checkout changed while building spec-ui".into());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;

    #[test]
    fn only_a_matching_writer_can_be_paired_with_the_checkout() {
        let commit = "b".repeat(40);
        let source = Source::new(commit.clone(), "0").unwrap();
        source
            .check(&json!({"commit":commit, "dirty":false}))
            .unwrap();
        for other in [
            json!({"commit":commit, "dirty":true}),
            json!({"commit":"c".repeat(40), "dirty":false}),
            json!({"commit":"unknown", "dirty":false}),
            json!({"commit":commit}),
            json!({"commit":commit, "dirty":0}),
        ] {
            assert!(source.check(&other).is_err());
        }
        assert!(Source::new(commit, "").is_err());
        assert!(Source::new("a".repeat(7), "0").is_err());
        assert!(Source::new("z".repeat(40), "0").is_err());
    }
}

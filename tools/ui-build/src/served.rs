//! The files that `task served` needs from the units of `served/fixtures`: the
//! route table, the page and the bindings of its service. No command of Spec
//! writes them.
use std::fs;
use std::path::Path;
use std::process::{Command, Stdio};

use serde_json::Value;

use super::{Build, Result};

const PROJECT: &str = "served/fixtures";
const PAGE: &str = "build/writers/served";
const FILES: [&str; 4] = ["app.css", "app.js", "app.json", "index.html"];
/// Where the project finds the catalog. `spec test` of a file runs the cases of
/// the packages it uses too when a world file stands beside it.
const CATALOG: &str = "../../build/catalog/";

/// Every case of this repository's files in a report of `spec test --json` that
/// did not pass, or an error when the report holds none of them.
pub(super) fn failed(report: &Value) -> Result<Vec<String>> {
    let cases = report["projects"].as_array().into_iter().flatten();
    let own = cases
        .flat_map(|p| p["cases"].as_array().into_iter().flatten())
        .filter(|c| !c["file"].as_str().unwrap_or("").starts_with(CATALOG))
        .collect::<Vec<_>>();
    if own.is_empty() {
        return Err("the report holds no case of this repository".into());
    }
    let bad = own.iter().filter(|c| c["outcome"] != "pass");
    Ok(bad.map(ToString::to_string).collect())
}

/// The texts of the files `names` in the trace of the scenario that wrote them.
pub(super) fn files(trace: &str, names: &[&str]) -> Result<Vec<String>> {
    let first: Value = serde_json::from_str(trace.lines().next().unwrap_or("null"))?;
    let set = first["set"]["files"].as_str();
    let set = set.ok_or_else(|| format!("no files: {}", first["data"]))?;
    let files: serde_json::Map<String, Value> = serde_json::from_str(set)?;
    if !files.keys().eq(names) {
        return Err(format!("unexpected files: {:?}", files.keys().collect::<Vec<_>>()).into());
    }
    let text =
        |v: &Value| -> Result<String> { Ok(v.as_str().ok_or("a file without text")?.to_owned()) };
    files.values().map(text).collect()
}

impl Build {
    /// Export the table before the page and the service are written from it, so
    /// neither can be older than the routes, and write the page.
    pub(super) fn served(&self) -> Result<()> {
        let project = self.root.join(PROJECT);
        let table = self.printed(&project, &["routes", "--json"])?;
        for dir in ["build", "door/build"] {
            fs::create_dir_all(project.join(dir))?;
            fs::write(project.join(dir).join("routes.json"), &table)?;
        }
        let mut cmd = self.command(&project);
        let out = cmd.args(["test", "--json", "shelf-desk.spec"]).output()?;
        let bad = failed(
            &serde_json::from_slice(&out.stdout)
                .map_err(|e| format!("{cmd:?}: {e}: {}", String::from_utf8_lossy(&out.stderr)))?,
        )?;
        if !bad.is_empty() {
            return Err(format!("{cmd:?}:\n{}", bad.join("\n")).into());
        }
        let texts = self.rendered(&project, "shelf-desk", "DeskPage", &FILES)?;
        let dir = self.fresh(Path::new(PAGE), &FILES)?;
        for (name, text) in FILES.iter().zip(texts) {
            fs::write(dir.join(name), text)?;
        }
        Ok(())
    }

    /// Write the bindings of the built service with the digest of its module.
    pub(super) fn bindings(&self) -> Result<()> {
        let door = self.root.join(PROJECT).join("door");
        let texts = self.rendered(&door, "shelf-bindings", "Bindings", &["bindings.json"])?;
        let mut bindings: Value = serde_json::from_str(&texts[0])?;
        let module = door.join("build/module/cir/door.wasm");
        let sum = output(Command::new("sha256sum").arg(module))?;
        let hex = sum.split_whitespace().next().ok_or("no digest")?;
        bindings["digest"] = format!("sha256:{hex}").into();
        fs::write(door.join("build/bindings.json"), bindings.to_string())?;
        Ok(())
    }

    /// The files `names` that the scenario `render` of a system of the package writes.
    fn rendered(
        &self,
        dir: &Path,
        package: &str,
        system: &str,
        names: &[&str],
    ) -> Result<Vec<String>> {
        let member = format!("{package}::{system}/render");
        let unit = format!("{package}.spec");
        files(
            &self.printed(dir, &["sim", "--member", &member, &unit])?,
            names,
        )
    }

    fn printed(&self, dir: &Path, args: &[&str]) -> Result<String> {
        output(self.command(dir).args(args))
    }
}

fn output(cmd: &mut Command) -> Result<String> {
    let out = cmd.stderr(Stdio::inherit()).output()?;
    if !out.status.success() {
        return Err(format!("{cmd:?}: {}", out.status).into());
    }
    Ok(String::from_utf8(out.stdout)?)
}

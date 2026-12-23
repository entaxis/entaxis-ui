//! The page over a route table that `served/entaxis-ui-http-web.spec` writes,
//! in a browser against a service in Spec (`served/fixtures`).
use std::fs;
use std::io::{BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};

use serde_json::{Value, json};

use super::{Build, Result, run};

const PROJECT: &str = "served/fixtures";
const PAGE: &str = "build/writers/served";
const FILES: [&str; 4] = ["app.css", "app.js", "app.json", "index.html"];
/// Where the project finds the catalog: its cases are the catalog's own.
const CATALOG: &str = "../../build/catalog/";

/// The runner of the service, stopped with this value.
struct Service(Child);

impl Drop for Service {
    fn drop(&mut self) {
        let _ = self.0.kill();
        let _ = self.0.wait();
    }
}

impl Service {
    /// Start a module on a free port of the loopback and read its address from
    /// the first line of its trace, the one of `listen`.
    fn start(runner: &Path, module: &Path, dir: &Path) -> Result<(Self, String)> {
        let file = dir.join("bindings.json");
        fs::write(&file, bindings(&digest(module)?).to_string())?;
        let mut child = Command::new(runner)
            .env_clear()
            .arg("--bindings")
            .args([&file, module])
            .stdout(Stdio::piped())
            .spawn()
            .map_err(|e| format!("{}: {e}", runner.display()))?;
        let out = child.stdout.take().ok_or("a runner without an output")?;
        let service = Self(child);
        let mut lines = BufReader::new(out).lines();
        let first = lines
            .next()
            .ok_or("the service ended before it listened")??;
        // The rest is read and dropped: a full pipe would stop the service.
        std::thread::spawn(move || lines.for_each(drop));
        Ok((service, address(&first)?))
    }
}

/// The address in the trace line of `listen`.
pub(super) fn address(line: &str) -> Result<String> {
    let line: Value = serde_json::from_str(line)?;
    let bound = line["set"]["bound"].as_str();
    let bound = bound.ok_or_else(|| format!("the service did not listen: {line}"))?;
    Ok(serde_json::from_str(bound)?)
}

fn digest(module: &Path) -> Result<String> {
    let out = Command::new("sha256sum").arg(module).output()?;
    let text = String::from_utf8(out.stdout)?;
    let hex = text.split_whitespace().next();
    Ok(format!(
        "sha256:{}",
        hex.ok_or("sha256sum printed nothing")?
    ))
}

/// What the service may use: one listener of the loopback, and no peer.
fn bindings(digest: &str) -> Value {
    let runner = json!({"provider": "runner", "scope": {}});
    let listen = json!({"shelf": {"address": "127.0.0.1:0"}});
    json!({
        "format": "entaxis-bindings/2",
        "name": "door",
        "digest": digest,
        "role": "run",
        "args": [],
        "listen": "loopback",
        "runner": {"health": "127.0.0.1:0"},
        "capabilities": {
            "stdio": {"provider": "process"},
            "process": runner,
            "service": runner,
            "clock": {"provider": "system", "scope": {}},
            "records": {
                "provider": "memory",
                "scope": {"collections": ["instances"], "mode": "ReadWrite"},
            },
            "streamIn": {
                "provider": "local",
                "scope": {"listeners": ["shelf"], "secure": []},
                "settings": {"listeners": listen, "secret": false},
            },
            "streamOut": {
                "provider": "local",
                "scope": {"peers": []},
                "settings": {"secret": false},
            },
        },
    })
}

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

/// The files of a page in the trace of the scenario that rendered it.
pub(super) fn files(trace: &str) -> Result<Vec<(String, String)>> {
    let first: Value = serde_json::from_str(trace.lines().next().unwrap_or("null"))?;
    let set = first["set"]["files"].as_str();
    let set = set.ok_or_else(|| format!("no page: {}", first["data"]))?;
    let files: serde_json::Map<String, Value> = serde_json::from_str(set)?;
    if !files.keys().eq(FILES) {
        return Err(format!("unexpected files: {:?}", files.keys().collect::<Vec<_>>()).into());
    }
    let text = |v: Value| v.as_str().map(String::from).ok_or("a file without text");
    files
        .into_iter()
        .map(|(name, v)| Ok((name, text(v)?)))
        .collect()
}

impl Build {
    /// The table is exported before the page and the service are written from
    /// it, so neither can be older than the routes.
    pub(super) fn served(&self, runner: &Path) -> Result<()> {
        let project = self.root.join(PROJECT);
        let door = project.join("door");
        let table = self.printed(&project, &["routes", "--json"])?;
        for dir in [&project, &door] {
            fs::create_dir_all(dir.join("build"))?;
            fs::write(dir.join("build/routes.json"), &table)?;
        }
        self.cases(&project, "shelf-desk.spec")?;
        self.cases(&door, ".")?;
        let page = self.page(&project)?;
        run(self.command(&door).args([
            "build",
            "--target",
            "cir/wasi-wasm32",
            "--entry",
            "service",
            ".",
        ]))?;
        let module = door.join("build/module/cir/door.wasm");
        let (_service, address) = Service::start(runner, &module, &door.join("build"))?;
        run(Command::new("npx")
            .current_dir(self.root.join("writers/ui-web/tests/browser"))
            .env("UI_SERVED_PAGE", page)
            .env("UI_SERVED_SERVICE", format!("http://{address}"))
            .args(["playwright", "test", "--config"])
            .args([
                "playwright.service.config.mjs",
                "--workers=1",
                "served.spec",
            ]))
    }

    fn printed(&self, dir: &Path, args: &[&str]) -> Result<String> {
        let mut cmd = self.command(dir);
        let out = cmd.args(args).stderr(Stdio::inherit()).output()?;
        if !out.status.success() {
            return Err(format!("{cmd:?}: {}", out.status).into());
        }
        Ok(String::from_utf8(out.stdout)?)
    }

    fn cases(&self, dir: &Path, location: &str) -> Result<()> {
        let mut cmd = self.command(dir);
        let out = cmd.args(["test", "--json", location]).output()?;
        let bad = failed(
            &serde_json::from_slice(&out.stdout)
                .map_err(|e| format!("{cmd:?}: {e}: {}", String::from_utf8_lossy(&out.stderr)))?,
        )?;
        if !bad.is_empty() {
            return Err(format!("{cmd:?}:\n{}", bad.join("\n")).into());
        }
        Ok(())
    }

    fn page(&self, project: &Path) -> Result<PathBuf> {
        let args = [
            "sim",
            "--member",
            "shelf-desk::DeskPage/render",
            "shelf-desk.spec",
        ];
        let files = files(&self.printed(project, &args)?)?;
        let dir = self.fresh(Path::new(PAGE), &FILES)?;
        for (name, text) in files {
            fs::write(dir.join(name), text)?;
        }
        Ok(dir)
    }
}

//! UI writer integration gates. All commands use the same verified Spec
//! executable, including those started from a fixture or the browser tests.

mod gauges;
mod old;
mod output;
mod pages;
mod served;
mod spec;
#[cfg(test)]
mod tests;
mod values;
mod writer;

use std::env;
use std::fs::{self, File};
use std::io::Write;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

use output::compare;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

const TODO: &str = "build/writers/todo-console";
const PAGES: &str = "build/writers/pages";
const LIVE: &str = "build/writers/pages/livegraph/out/ui-web";
const CONSOLES: &str = "build/writers/console4";
const GOLDEN: &str = "writers/ui-web/tests/golden";
const RUNTIME: &str = "writers/ui-web/runtime/app.js";
const LAYOUT: &str = "writers/spec-ui/layout";
const INSTALLED: &str = "build/writers/installed";
/// The page of a console in Spec 0.3: the package holds the component, its
/// consumer the page.
const PAGE: &str = include_str!("../fixtures/service.spec.in");

/// The Spec version of a project with the installed console package. A unit
/// has one version, so the package and the units of the service share it.
#[derive(Clone, Copy, PartialEq)]
enum Line {
    /// The units as they are, with the frozen package.
    Spec01,
    /// The units upgraded, with the active package. The writer refuses each
    /// console until a field of Spec can name a declaration: a component names
    /// its types as text, which reaches nothing of a package.
    Spec03,
}

impl Line {
    /// Build a console: whether it wrote a page to compare.
    fn build(self, cmd: &mut Command) -> Result<bool> {
        if self == Self::Spec01 {
            return run(cmd).map(|()| true);
        }
        let texts = ["ui-web-invalid", "of no record type the model declares"];
        refused(cmd, &texts, "spec-field-cannot-name-a-type").map(|()| false)
    }

    fn package(self) -> &'static str {
        match self {
            Self::Spec01 => "writers/fixtures/console-01",
            Self::Spec03 => "console",
        }
    }
}

struct Fixture {
    name: &'static str,
    source: &'static str,
    golden: &'static str,
    service: &'static str,
}

const FIXTURES: [Fixture; 2] = [
    Fixture {
        name: "todo",
        source: "writers/fixtures/todo-docker/todo.spec",
        golden: "todo-docker-v2/index.html",
        service: "build/writers/todo-docker-service-v2",
    },
    Fixture {
        name: "kinds",
        source: "writers/fixtures/console-kinds/kinds.spec",
        golden: "console-kinds-v2/index.html",
        service: "build/writers/console-kinds-service-v2",
    },
];

fn run(cmd: &mut Command) -> Result<()> {
    let status = cmd.status().map_err(|e| format!("{cmd:?}: {e}"))?;
    if !status.success() {
        return Err(format!("{cmd:?}: {status}").into());
    }
    Ok(())
}

/// Run a build that has to fail, with `texts` in what it prints. `passes` says
/// what it means that it does not fail.
fn fails(cmd: &mut Command, texts: &[&str], passes: &str) -> Result<()> {
    let out = cmd.output().map_err(|e| format!("{cmd:?}: {e}"))?;
    if out.status.success() {
        return Err(format!("{cmd:?}: passes, so {passes}").into());
    }
    let printed = [out.stderr, out.stdout].concat();
    let printed = String::from_utf8_lossy(&printed);
    if let Some(text) = texts.iter().find(|text| !printed.contains(**text)) {
        return Err(format!("{cmd:?}: expected `{text}`: {printed}").into());
    }
    Ok(())
}

/// Run a build that an open gap makes fail, with `texts` in what it prints. A
/// build that passes is an error too: the gap is closed, and what it writes has
/// to be checked again.
fn refused(cmd: &mut Command, texts: &[&str], gap: &str) -> Result<()> {
    let closed = format!("the gap {gap} is closed: check its output");
    fails(cmd, texts, &closed)?;
    println!("refused as expected, gap {gap}: {cmd:?}");
    Ok(())
}

fn copy(source: &Path, dir: &Path) -> Result<()> {
    if !source.symlink_metadata()?.is_file() || source.canonicalize()? != source {
        return Err(format!("expected a fixture file: {}", source.display()).into());
    }
    let dest = dir.join(source.file_name().ok_or("missing fixture name")?);
    std::io::copy(&mut File::open(source)?, &mut File::create_new(dest)?)?;
    Ok(())
}

struct Build {
    root: PathBuf,
    spec: PathBuf,
}

impl Build {
    fn fresh(&self, out: &Path, owned: &[&str]) -> Result<PathBuf> {
        if self.spec.starts_with(self.root.join(out)) {
            return Err("output contains the selected Spec executable".into());
        }
        output::fresh(&self.root, out, owned)
    }

    fn command(&self, cwd: &Path) -> Command {
        let mut cmd = Command::new(&self.spec);
        cmd.current_dir(cwd).env("SPEC", &self.spec);
        cmd
    }

    fn dependency(&self, dir: &Path, line: Line) -> Result<String> {
        let file = dir.join("dependency");
        run(self
            .command(&self.root)
            .env("XDG_DATA_HOME", dir.join("data"))
            .args(["install", line.package()])
            .stdout(File::create_new(&file)?))?;
        Ok(spec::digest(&fs::read_to_string(file)?)?.to_owned())
    }

    /// The units of a service. `spec upgrade` writes those in Spec 0.3 from
    /// the fixtures, which the published service protocol keeps reading, and
    /// the manifest of the console replaces theirs.
    fn service_units(&self, project: &Path, from: &str, units: &[&str], line: Line) -> Result<()> {
        for unit in units {
            copy(&self.root.join(from).join(unit), project)?;
        }
        if line == Line::Spec01 {
            return Ok(());
        }
        let manifest = project.join(".spec");
        let text = include_str!("../fixtures/units.spec.in")
            .replace("@sources@", &serde_json::to_string(units)?);
        File::create_new(&manifest)?.write_all(text.as_bytes())?;
        self.upgrade(project, None)?;
        fs::remove_file(manifest)?;
        File::create_new(project.join("page.spec"))?.write_all(PAGE.as_bytes())?;
        Ok(())
    }

    /// Rewrite the project from Spec 0.1, or the unit of its build `build`.
    /// Its files are copies.
    fn upgrade(&self, project: &Path, build: Option<&str>) -> Result<()> {
        let mut cmd = self.command(&self.root);
        cmd.arg("upgrade").arg(project);
        match build {
            Some(name) => cmd.args(["--build", name]),
            None => cmd.arg("--project"),
        };
        run(cmd.arg("--allow-dirty"))
    }

    fn manifest(&self, path: &Path, template: &str, name: &str, digest: &str) -> Result<()> {
        let writer = self.root.join("build/writers/release/spec-ui");
        let contents = template
            .replace("@name@", name)
            .replace("@digest@", digest)
            .replace("@writer@", &serde_json::to_string(&writer)?);
        File::create_new(path)?.write_all(contents.as_bytes())?;
        Ok(())
    }

    /// Keep all three binding profiles. The demo uses the default service,
    /// the browser test the moved and renamed service.
    fn todo(&self, out: &Path, profiles: &str, line: Line) -> Result<()> {
        let dir = self.fresh(
            out,
            &[
                "project",
                "dependency",
                "data",
                "default",
                "moved",
                "renamed",
                "service",
                "moved-service",
            ],
        )?;
        let project = dir.join("project");
        fs::create_dir(&project)?;
        self.service_units(
            &project,
            "writers/fixtures/todo-docker",
            &["todo.spec", "renamed.spec", "build.spec", "routes.spec"],
            line,
        )?;
        let digest = self.dependency(&dir, line)?;
        self.manifest(
            &project.join("console.spec"),
            match line {
                Line::Spec01 => include_str!("../fixtures/todo.spec.in"),
                Line::Spec03 => include_str!("../fixtures/todo-03.spec.in"),
            },
            "todo",
            &digest,
        )?;
        for (target, profile) in [
            ("default", ""),
            ("moved", "moved"),
            ("renamed", "moved renamed"),
        ] {
            let built = line.build(&mut self.todo_build(&dir, profile, false))?;
            output::inspect(&project)?;
            if built {
                fs::rename(project.join("out/ui-web"), dir.join(target))?;
            }
        }
        run(&mut self.todo_build(&dir, profiles, true))?;
        output::inspect(&dir)
    }

    fn todo_build(&self, dir: &Path, profiles: &str, service: bool) -> Command {
        let mut cmd = self.command(&dir.join("project"));
        cmd.env("XDG_DATA_HOME", dir.join("data")).arg("build");
        if service {
            cmd.env("CGO_ENABLED", "0").args([
                "build.spec",
                "routes.spec",
                "--target",
                "go",
                "--entry",
                "service",
            ]);
        } else {
            cmd.args([
                "console.spec",
                "build.spec",
                "routes.spec",
                "--target",
                "ui-web",
            ]);
        }
        cmd.args(profiles.split_whitespace().flat_map(|p| ["--profile", p]));
        if service {
            cmd.arg("--out").arg(dir.join("service"));
        }
        cmd
    }

    fn console4(&self, out: &Path, line: Line) -> Result<()> {
        let dir = self.fresh(out, &["data", "dependency", "todo", "kinds"])?;
        let digest = self.dependency(&dir, line)?;
        for fixture in &FIXTURES {
            let project = dir.join(fixture.name);
            fs::create_dir(&project)?;
            let (from, unit) = fixture
                .source
                .rsplit_once('/')
                .ok_or("no fixture directory")?;
            self.service_units(&project, from, &[unit], line)?;
            self.manifest(
                &project.join(".spec"),
                match line {
                    Line::Spec01 => include_str!("../fixtures/console4.spec.in"),
                    Line::Spec03 => include_str!("../fixtures/console4-03.spec.in"),
                },
                fixture.name,
                &digest,
            )?;
            let built = line.build(
                self.command(&self.root)
                    .env("XDG_DATA_HOME", dir.join("data"))
                    .arg("build")
                    .arg(&project)
                    .args(["--target", "ui-web"]),
            )?;
            output::inspect(&project)?;
            if built {
                self.compare_console4(&project.join("out/ui-web"), fixture)?;
            }
        }
        Ok(())
    }

    fn compare_console4(&self, site: &Path, fixture: &Fixture) -> Result<()> {
        let golden = self.root.join(GOLDEN);
        compare(&site.join("index.html"), &golden.join(fixture.golden))?;
        compare(&site.join("app.css"), &golden.join("console-kinds/app.css"))?;
        compare(&site.join("app.js"), &self.root.join(RUNTIME))
    }

    fn service4(&self, fixture: &Fixture) -> Result<()> {
        let dir = self.fresh(Path::new(fixture.service), &["model.json", "build"])?;
        let [mut model, mut build] = self.service4_commands(fixture);
        run(model.stdout(File::create_new(dir.join("model.json"))?))?;
        run(&mut build)?;
        output::inspect(&dir)
    }

    fn service4_commands(&self, fixture: &Fixture) -> [Command; 2] {
        let dir = self.root.join(fixture.service);
        let mut model = self.command(&self.root);
        model.args(["model", fixture.source]);
        let mut build = self.command(&self.root);
        build
            .env("CGO_ENABLED", "0")
            .args(["build", "--v2", "--model"])
            .arg(dir.join("model.json"))
            .args([
                "--name",
                fixture.name,
                "--target",
                "go",
                "--entry",
                "service",
                "--out",
            ])
            .arg(dir.join("build"));
        [model, build]
    }

    fn compare_sites(&self) -> Result<()> {
        let site = self.root.join(LIVE);
        compare(&site.join("app.js"), &self.root.join(RUNTIME))?;
        for file in ["graph.mjs", "graph.wasm"] {
            compare(&site.join(file), &self.root.join(LAYOUT).join(file))?;
        }
        self.compare_todo(&self.root.join(TODO))
    }

    fn compare_todo(&self, todo: &Path) -> Result<()> {
        let golden = self.root.join(GOLDEN);
        for file in ["index.html", "routes.json"] {
            compare(
                &todo.join("default").join(file),
                &golden.join("todo-docker").join(file),
            )?;
        }
        compare(
            &todo.join("moved/app.css"),
            &golden.join("console-kinds/app.css"),
        )?;
        compare(&todo.join("moved/app.js"), &self.root.join(RUNTIME))?;
        for file in ["index.html", "app.css", "app.js", "routes.json"] {
            compare(
                &todo.join("moved").join(file),
                &todo.join("renamed").join(file),
            )?;
        }
        Ok(())
    }

    fn browser(&self) -> [Command; 2] {
        let cwd = self.root.join("writers/ui-web/tests/browser");
        let mut install = Command::new("npm");
        install
            .env("SPEC", &self.spec)
            .current_dir(&cwd)
            .args(["ci", "--no-audit", "--no-fund"]);
        // A network of its own, as in task writers:browser: Chromium drops each running request when a link of the
        // machine comes or goes.
        let mut cmd = Command::new("unshare");
        let todo = self.root.join(TODO);
        cmd.current_dir(cwd)
            .env("SPEC", &self.spec)
            .env("UI_WEB_SPEC", &self.spec)
            .env("UI_WEB_SERVICE", todo.join("service/go/todo"))
            .env("UI_WEB_CONSOLE", todo.join("renamed"))
            .env("UI_WEB_CONSOLE_MOVED", todo.join("moved"))
            .env("UI_WEB_PROJECT", todo.join("project"))
            .env("UI_WEB_SITE", self.root.join(LIVE))
            .env("UI_WEB_GAUGES", self.root.join(gauges::SITE))
            .args([
                "--map-root-user",
                "--net",
                "npx",
                "playwright",
                "test",
                "--config",
                "playwright.service.config.mjs",
                "--workers=1",
            ]);
        let services = FIXTURES.iter().chain([&gauges::GAUGES]);
        for (fixture, name) in services.zip(["SERVICE4", "SERVICE4_KINDS", "SERVICE4_GAUGES"]) {
            let built = self.root.join(fixture.service).join("build/go");
            cmd.env(format!("UI_WEB_{name}"), built.join(fixture.name));
        }
        for (fixture, suffix) in FIXTURES.iter().zip(["", "_KINDS"]) {
            cmd.env(
                format!("UI_WEB_CONSOLE4{suffix}"),
                self.root
                    .join(CONSOLES)
                    .join(fixture.name)
                    .join("out/ui-web"),
            );
        }
        [install, cmd]
    }

    fn browser_outputs(&self, dir: &Path) -> Result<()> {
        if dir.canonicalize()? != dir {
            return Err("browser test directory contains a symlink".into());
        }
        let modules = dir.join("node_modules");
        let results = self
            .root
            .join("build/writers/ui-web/browser-service-results");
        if self.spec.starts_with(&modules) || self.spec.starts_with(&results) {
            return Err("browser output contains the selected Spec executable".into());
        }
        // npm ci removes the contents of node_modules. Its own bin links
        // are expected, but the root itself must be a real directory.
        match modules.symlink_metadata() {
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {}
            Err(e) => return Err(e.into()),
            Ok(meta) if meta.is_dir() => {}
            Ok(_) => return Err("browser node_modules is a symlink or non-directory".into()),
        }
        output::inspect(&output::directory(&self.root, &results)?)
    }

    fn service(&self) -> Result<()> {
        self.todo(Path::new(TODO), "moved renamed", Line::Spec01)?;
        self.pages(Path::new(PAGES))?;
        self.console4(Path::new(CONSOLES), Line::Spec01)?;
        self.compare_sites()?;
        for fixture in &FIXTURES {
            self.service4(fixture)?;
        }
        self.gauges()?;
        let [mut install, mut browser] = self.browser();
        self.browser_outputs(browser.get_current_dir().unwrap())?;
        run(&mut install)?;
        run(&mut browser)?;
        self.installed()
    }

    /// The consoles of the active package. Each is refused; when one builds,
    /// it has to equal the page of the Spec 0.1 project that the browser tests
    /// cover, the todo console by [`Build::compare_todo`].
    fn installed(&self) -> Result<()> {
        let out = Path::new(INSTALLED);
        self.console4(&out.join("console4"), Line::Spec03)?;
        self.todo(&out.join("todo"), "moved renamed", Line::Spec03)
    }
}

fn task() -> Result<()> {
    let root = env::current_dir()?;
    let args = env::args_os().skip(1).collect::<Vec<_>>();
    if args.len() == 1 && args[0] == "writer" {
        return writer::build(&root);
    }
    let [task, name, args @ ..] = &args[..] else {
        return Err("expected task and Spec executable".into());
    };
    let spec = spec::select(&root, name)?;
    let ui = Build { root, spec };
    match (task.to_str(), args) {
        (Some("spec-cli"), []) => Ok(()),
        (Some("service"), []) => ui.service(),
        (Some("values"), []) => ui.values(),
        (Some("old"), []) => ui.old(),
        (Some("served"), []) => ui.served(),
        (Some("bindings"), []) => ui.bindings(),
        (Some("console4"), [out]) => {
            ui.console4(Path::new(out), Line::Spec01)?;
            ui.installed()
        }
        (Some("pages"), [out]) => ui.pages(Path::new(out)),
        (Some("todo"), [out]) => ui.todo(Path::new(out), "", Line::Spec01),
        (Some("todo"), [out, profiles]) => {
            let profiles = profiles.to_str().ok_or("invalid profiles")?;
            ui.todo(Path::new(out), profiles, Line::Spec01)
        }
        _ => Err("invalid task or arguments".into()),
    }
}

fn main() -> ExitCode {
    match task() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("ui-build: {e}");
            ExitCode::FAILURE
        }
    }
}

//! UI writer integration gates. All commands use the same verified Spec
//! executable, including those started from a fixture or the browser tests.

mod output;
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
const LIVE: &str = "build/writers/livegraph-site";
const CONSOLES: &str = "build/writers/console4";
const GOLDEN: &str = "writers/ui-web/tests/golden";
const RUNTIME: &str = "writers/ui-web/runtime/app.js";
const LAYOUT: &str = "writers/spec-ui/layout";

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

    fn dependency(&self, dir: &Path) -> Result<String> {
        let file = dir.join("dependency");
        run(self
            .command(&self.root)
            .env("XDG_DATA_HOME", dir.join("data"))
            .args(["install", "console"])
            .stdout(File::create_new(&file)?))?;
        Ok(spec::digest(&fs::read_to_string(file)?)?.to_owned())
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
    fn todo(&self, out: &Path, profiles: &str) -> Result<()> {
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
        for file in ["todo.spec", "renamed.spec", "build.spec", "routes.spec"] {
            copy(
                &self.root.join("writers/fixtures/todo-docker").join(file),
                &project,
            )?;
        }
        let digest = self.dependency(&dir)?;
        self.manifest(
            &project.join("console.spec"),
            include_str!("../fixtures/todo.spec.in"),
            "todo",
            &digest,
        )?;
        for (target, profile) in [
            ("default", ""),
            ("moved", "moved"),
            ("renamed", "moved renamed"),
        ] {
            run(&mut self.todo_build(&dir, profile, false))?;
            output::inspect(&project)?;
            fs::rename(project.join("out/ui-web"), dir.join(target))?;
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

    fn livegraph(&self, out: &Path) -> Result<()> {
        let dir = self.fresh(out, &["project", "site"])?;
        let project = dir.join("project");
        fs::create_dir(&project)?;
        for (source, target) in [(".model", "model"), ("writers/fixtures/kit", "kit")] {
            let dest = project.join(target);
            fs::create_dir(&dest)?;
            let mut found = false;
            for entry in fs::read_dir(self.root.join(source))? {
                let entry = entry?;
                let path = entry.path();
                if path.extension().is_some_and(|ext| ext == "spec")
                    && !entry.file_name().as_encoded_bytes().starts_with(b".")
                {
                    copy(&path, &dest)?;
                    found = true;
                }
            }
            if !found {
                return Err(format!("no spec files in {source}").into());
            }
        }
        for source in [
            "livegraph/Live.spec",
            "livegraph/Current.spec",
            "livegraph/Hidden.spec",
            "jsx/livegraph/page.spec",
            "jsx/livegraph/transport.spec",
        ] {
            copy(&self.root.join("writers/fixtures").join(source), &project)?;
        }
        self.manifest(
            &project.join("live.spec"),
            include_str!("../fixtures/live.spec.in"),
            "",
            "",
        )?;
        run(self
            .command(&project)
            .args(["build", "live.spec", "--target", "ui-web"]))?;
        output::inspect(&project)?;
        fs::rename(project.join("out/ui-web"), dir.join("site"))?;
        Ok(())
    }

    fn console4(&self, out: &Path) -> Result<()> {
        let dir = self.fresh(out, &["data", "dependency", "todo", "kinds"])?;
        let digest = self.dependency(&dir)?;
        for fixture in &FIXTURES {
            let project = dir.join(fixture.name);
            fs::create_dir(&project)?;
            copy(&self.root.join(fixture.source), &project)?;
            self.manifest(
                &project.join(".spec"),
                include_str!("../fixtures/console4.spec.in"),
                fixture.name,
                &digest,
            )?;
            run(self
                .command(&self.root)
                .env("XDG_DATA_HOME", dir.join("data"))
                .arg("build")
                .arg(&project)
                .args(["--target", "ui-web"]))?;
            output::inspect(&project)?;
            self.compare_console4(&project.join("out/ui-web"), fixture)?;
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
        let golden = self.root.join(GOLDEN);
        let todo = self.root.join(TODO);
        let site = self.root.join(LIVE).join("site");
        for file in ["live.html", "current.html", "hidden.html"] {
            compare(&site.join(file), &golden.join("livegraph-page").join(file))?;
        }
        compare(&site.join("app.js"), &self.root.join(RUNTIME))?;
        for file in ["graph.mjs", "graph.wasm"] {
            compare(&site.join(file), &self.root.join(LAYOUT).join(file))?;
        }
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
        let mut cmd = Command::new("npx");
        let todo = self.root.join(TODO);
        cmd.current_dir(cwd)
            .env("SPEC", &self.spec)
            .env("UI_WEB_SPEC", &self.spec)
            .env("UI_WEB_SERVICE", todo.join("service/go/todo"))
            .env("UI_WEB_CONSOLE", todo.join("renamed"))
            .env("UI_WEB_CONSOLE_MOVED", todo.join("moved"))
            .env("UI_WEB_PROJECT", todo.join("project"))
            .env("UI_WEB_SITE", self.root.join(LIVE).join("site"))
            .args([
                "playwright",
                "test",
                "--config",
                "playwright.service.config.mjs",
                "--workers=1",
            ]);
        for (fixture, suffix) in FIXTURES.iter().zip(["", "_KINDS"]) {
            cmd.env(
                format!("UI_WEB_SERVICE4{suffix}"),
                self.root
                    .join(fixture.service)
                    .join("build/go")
                    .join(fixture.name),
            )
            .env(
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
        self.todo(Path::new(TODO), "moved renamed")?;
        self.livegraph(Path::new(LIVE))?;
        self.console4(Path::new(CONSOLES))?;
        self.compare_sites()?;
        for fixture in &FIXTURES {
            self.service4(fixture)?;
        }
        let [mut install, mut browser] = self.browser();
        self.browser_outputs(browser.get_current_dir().unwrap())?;
        run(&mut install)?;
        run(&mut browser)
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
        (Some("console4"), [out]) => ui.console4(Path::new(out)),
        (Some("livegraph"), [out]) => ui.livegraph(Path::new(out)),
        (Some("todo"), [out]) => ui.todo(Path::new(out), ""),
        (Some("todo"), [out, profiles]) => {
            ui.todo(Path::new(out), profiles.to_str().ok_or("invalid profiles")?)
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

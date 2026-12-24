//! The fixture pages over the active model in Spec 0.3 (adr-0194).
//!
//! The sources of a page are staged in Spec 0.1 at their paths below
//! writers/fixtures, beside the frozen model and kit, and `spec upgrade`
//! rewrites them as one project. The active files are the source, the frozen
//! ones a fixture. A page is upgraded with the frozen ones and built on the
//! active ones, and it has to be the golden file that the tests of the writer
//! render from the frozen model. The published protocol 3 and the draft 4 build
//! every page to the same files, with their resources, their routes and their
//! binary files. The reader over the draft 4 reads the active JSX into the
//! active units.
use std::collections::BTreeSet;
use std::ffi::OsString;
use std::fs::{self, File};
use std::io::Write;
use std::path::{Path, PathBuf};

use super::{Build, FIXTURES, Fixture, GOLDEN, Line, Result, compare, copy, fails, output, run};

const MODEL: &str = "model-01";
/// The build of a page on a route table.
const SITE: &str = "site.spec";

/// The frozen sources that have active files, by their directories.
const ACTIVE: [(&str, &str); 4] = [
    (MODEL, ".model"),
    ("kit", "writers/fixtures/kit-03"),
    ("console", "writers/fixtures/console-03"),
    ("console-01", "console"),
];

/// The service whose types a page shows and whose route table it calls.
#[derive(PartialEq)]
pub struct Service {
    /// The unit that declares its `Api`.
    unit: &'static str,
    /// The unit of the route table and the build it declares.
    routes: &'static str,
    build: &'static str,
}

const KINDS: Service = Service {
    unit: "console-kinds/kinds.spec",
    routes: "console-kinds/routes/build.spec",
    build: "kinds",
};

impl Service {
    pub fn sources(&self) -> [String; 2] {
        [self.unit, self.routes].map(String::from)
    }

    /// Put its route table, upgraded in the project `own`, beside the page, in
    /// the place of the Spec 0.1 copy that the directory of the page brings.
    fn join(&self, own: &Path, project: &Path) -> Result<()> {
        let dest = project.join(self.routes);
        if dest.exists() {
            fs::remove_file(&dest)?;
        }
        let dir = dest.parent().ok_or("a unit without a directory")?;
        fs::create_dir_all(dir)?;
        copy(&own.join(self.routes), dir)
    }
}

/// Another build of the units of a page.
pub struct Variant {
    /// The page whose units it has.
    of: &'static str,
    /// The options of the writer.
    options: &'static [[&'static str; 2]],
    /// The further unit it has, and the files that unit ships.
    unit: Option<&'static str>,
    ships: &'static [&'static str],
    /// The directory of its golden files.
    golden: &'static str,
}

/// The page of the units `of`, built into a single file.
const fn single(of: &'static str) -> Variant {
    Variant {
        of,
        options: &[["output", "single-file"]],
        unit: None,
        ships: &[],
        golden: "single-file",
    }
}

pub struct Page {
    pub name: &'static str,
    pub variant: Option<Variant>,
    /// The files held to the golden ones.
    pub files: &'static [&'static str],
    pub service: Option<&'static Service>,
}

pub const fn page(name: &'static str, files: &'static [&'static str]) -> Page {
    Page {
        name,
        variant: None,
        files,
        service: None,
    }
}

pub const PAGES: &[Page] = &[
    page("document", &["docs/guide.html"]),
    page("editor", &["editor.html"]),
    page("figures", &["figures.html"]),
    page("links", &["links.html", "guide/about.html"]),
    page(PACKAGED, &["past.html"]),
    page("report", &["report.html"]),
    Page {
        variant: Some(single("figures")),
        ..page("single-figures", &["figures.html"])
    },
    page("filter", &["filter.html"]),
    Page {
        variant: Some(single("filter")),
        ..page("single-filter", &["filter.html"])
    },
    Page {
        variant: Some(Variant {
            options: &[
                ["output", "single-file"],
                ["recorded", "recorded::parcelAnswers"],
            ],
            ..single("recorded")
        }),
        ..page("single-recorded", &["recorded.html"])
    },
    Page {
        variant: Some(Variant {
            of: "figures",
            options: &[["overlay", "shipped::exampleShipped"]],
            unit: Some("brand/shipped.spec"),
            ships: &["brand/example-blocks.ttf", "brand/icon.svg"],
            golden: "shipped-page",
        }),
        ..page(
            "shipped",
            &["figures.html", "app.css", "example-blocks.ttf", "icon.svg"],
        )
    },
    page("rings", &["rings.html"]),
    page("rows", &["rows.html"]),
    page("runs", &["runs.html"]),
    page("tally", &["tally.html"]),
    page("studio", &["studio.html"]),
    page("tones", &["tones.html"]),
    page("trace", &["trace.html"]),
    page("images", &["images.html"]),
    page("harbour", &["harbour.html", "command.html", "ships.html"]),
    page("hub", &["hub.html"]),
    page("pictures", &["pictures.html"]),
    page("site", &["site.html"]),
    page("livegraph", &["live.html", "current.html", "hidden.html"]),
    Page {
        service: Some(&Service {
            unit: "jsx/machine/service.spec",
            routes: "machine/routes/build.spec",
            build: "machine",
        }),
        ..page("machine", &["machines.html"])
    },
    Page {
        service: Some(&Service {
            unit: "jsx/marks/transport.spec",
            routes: "marks/routes/build.spec",
            build: "marks",
        }),
        ..page("marks", &["marks.html", "app.css"])
    },
    Page {
        service: Some(&KINDS),
        ..page("messages", &["messages.html"])
    },
    Page {
        service: Some(&KINDS),
        ..page("workbench", &["workbench.html"])
    },
];

/// The page that is built once more on the installed package: it reads fields
/// of an answer, calls a component of the package whose parameter is a list of
/// records, and shows both modes of the theme of the package.
const PACKAGED: &str = "past";

/// What the page over every token of the installed package is refused with: the
/// writer knows an installed package by the place of its files alone, so this
/// build fails the check when Spec moves that place (records/console-design.md
/// D224).
const LISTED: [&str; 2] = [
    "is a record of an installed package",
    "a list of every ui::Token can lack some",
];

/// A field of the answer that the page [`PACKAGED`] reads, and one that the
/// answer does not have.
const LACKING: [&str; 2] = ["\"page.visits\"", "\"page.reads\""];

/// The style sheet of every page that shows both modes of the kit's theme.
const BOTH_MODES: &str = "marks-page/app.css";

/// The manifest of a project that only has units.
fn units(sources: &[String]) -> Result<String> {
    Ok(include_str!("../fixtures/units.spec.in")
        .replace("@sources@", &serde_json::to_string(sources)?))
}

/// A build in Spec 0.3, on the routes of the build `routes`.
pub fn site(sources: &[String], routes: Option<&str>, writer: &Path) -> Result<String> {
    let routes = routes.map_or(String::new(), |b| format!("    routesOf: {b};\n"));
    Ok(include_str!("../fixtures/site.spec.in")
        .replace("@sources@", &serde_json::to_string(sources)?)
        .replace("@routes@", &routes)
        .replace("@writer@", &serde_json::to_string(writer)?))
}

/// A console built from the sources of this repository, which its project
/// holds as its own. [`Build::todo`] and [`Build::console4`] build the same
/// pages with the installed package.
struct Console {
    /// The service and its page over the draft 4.
    fixture: &'static Fixture,
    /// The units of the service and, after them, those of its route table.
    service: &'static [&'static str],
    routes: &'static [&'static str],
    /// The page on the route table, over the published protocol.
    golden: &'static str,
    files: &'static [&'static str],
    /// The path of a type on the default routes and on those of the profile
    /// `moved`, as the page writes it.
    moved: [&'static str; 2],
}

const CONSOLES: [Console; 2] = [
    Console {
        fixture: &FIXTURES[0],
        service: &["todo-docker/todo.spec", "todo-docker/renamed.spec"],
        routes: &["todo-docker/build.spec", "todo-docker/routes.spec"],
        golden: "todo-docker",
        files: &["index.html", "routes.json"],
        moved: ["api/todotasks", "api/todos"],
    },
    Console {
        fixture: &FIXTURES[1],
        service: &[KINDS.unit],
        routes: &[KINDS.routes],
        golden: "console-kinds",
        files: &["index.html", "app.css"],
        moved: ["api/tickets", "api/requests"],
    },
];

impl Page {
    pub fn golden(&self) -> PathBuf {
        Path::new(GOLDEN).join(match &self.variant {
            Some(variant) => variant.golden.to_owned(),
            None => format!("{}-page", self.name),
        })
    }

    /// Its own units below writers/fixtures, the model first.
    pub fn sources(&self) -> Vec<String> {
        let mut out = vec![MODEL.to_owned()];
        match self.variant.as_ref().map_or(self.name, |v| v.of) {
            "images" => out.push("images".into()),
            name => {
                out.extend(["kit".into(), name.into(), format!("jsx/{name}")]);
            }
        }
        out.extend(self.variant.iter().filter_map(|v| v.unit).map(String::from));
        out
    }

    /// What its project holds: its units and the files they ship from no
    /// directory of their own.
    pub fn staged(&self) -> Vec<String> {
        let mut out = self.unit();
        out.extend(
            self.variant
                .iter()
                .flat_map(|v| v.ships)
                .map(|s| (*s).into()),
        );
        out
    }

    /// The files of its build: a page and its service are one unit (spec
    /// docs/routes.md section 2).
    fn unit(&self) -> Vec<String> {
        let mut out = self.sources();
        if let Some(service) = self.service
            && !out.iter().any(|s| Path::new(service.unit).starts_with(s))
        {
            out.push(service.unit.into());
        }
        out
    }

    /// The Spec 0.1 manifest its unit is upgraded with, as the client of its
    /// service when it has one. A manifest names no build of another file, so
    /// the build on the route table stands in [`Page::site`].
    pub fn manifest(&self, writer: &Path) -> Result<String> {
        let sources = self.unit();
        if let Some(service) = self.service {
            return Ok(include_str!("../fixtures/client.spec.in")
                .replace("@sources@", &serde_json::to_string(&sources)?)
                .replace("@server@", service.build)
                .replace("@unit@", &serde_json::to_string(service.unit)?));
        }
        let options = match &self.variant {
            Some(v) => format!("    options = {}\n", serde_json::to_string(v.options)?),
            None => String::new(),
        };
        Ok(include_str!("../fixtures/page.spec.in")
            .replace("@name@", self.name)
            .replace("@sources@", &serde_json::to_string(&sources)?)
            .replace("@options@", &options)
            .replace("@writer@", &serde_json::to_string(writer)?))
    }

    /// The build of a page on the route table of a service, read beside the
    /// file that declares the table.
    pub fn site(&self, writer: &Path) -> Result<Option<String>> {
        let Some(service) = self.service else {
            return Ok(None);
        };
        Ok(Some(site(&self.unit(), Some(service.build), writer)?))
    }
}

/// The names in `dir` that a project takes: not its manifest, nor the JSX
/// beside the units the reader wrote from it, nor its notes.
fn names(dir: &Path) -> Result<BTreeSet<OsString>> {
    let mut out = BTreeSet::new();
    for entry in fs::read_dir(dir)? {
        let name = entry?.file_name();
        let left = [&b".jsx"[..], b".md"]
            .iter()
            .any(|e| name.as_encoded_bytes().ends_with(e));
        if !left && !name.as_encoded_bytes().starts_with(b".") {
            out.insert(name);
        }
    }
    Ok(out)
}

fn stage(from: &Path, to: &Path) -> Result<()> {
    fs::create_dir_all(to)?;
    for name in names(from)? {
        let path = from.join(&name);
        if path.is_dir() {
            stage(&path, &to.join(name))?;
        } else {
            copy(&path, to)?;
        }
    }
    Ok(())
}

/// The units the reader wrote are the active ones: the same names, the same
/// bytes.
pub fn compare_units(written: &Path, active: &Path) -> Result<()> {
    let units = |dir: &Path| -> Result<BTreeSet<OsString>> {
        let mut names = names(dir)?;
        names.retain(|n| n.as_encoded_bytes().ends_with(b".spec"));
        Ok(names)
    };
    let expected = units(active)?;
    if expected.is_empty() || units(written)? != expected {
        return Err(format!(
            "{} and {} hold other units",
            written.display(),
            active.display()
        )
        .into());
    }
    for name in expected {
        compare(&written.join(&name), &active.join(&name))?;
    }
    Ok(())
}

/// The page in `site` is the golden one, with `to` for the path `from`.
fn moved(site: &Path, golden: &Path, from: &str, to: &str) -> Result<()> {
    let page = site.join("index.html");
    if fs::read_to_string(&page)? != fs::read_to_string(golden)?.replace(from, to) {
        let (page, golden) = (page.display(), golden.display());
        return Err(format!("{page} differs from {golden} on the routes {to}").into());
    }
    Ok(())
}

/// Two directories hold the same files, binary ones included.
pub fn compare_dirs(a: &Path, b: &Path) -> Result<()> {
    let names = |dir: &Path| -> Result<BTreeSet<OsString>> {
        fs::read_dir(dir)?.map(|e| Ok(e?.file_name())).collect()
    };
    let expected = names(b)?;
    if expected.is_empty() || names(a)? != expected {
        return Err(format!("{} and {} hold other files", a.display(), b.display()).into());
    }
    for name in expected {
        let [a, b] = [a, b].map(|dir| dir.join(&name));
        if b.is_dir() {
            compare_dirs(&a, &b)?;
        } else {
            compare(&a, &b)?;
        }
    }
    Ok(())
}

/// The manifest with the draft protocol instead of the published one.
pub fn draft(manifest: &str) -> Result<String> {
    const PUBLISHED: &str = "    protocol: 3;\n";
    if manifest.matches(PUBLISHED).count() != 1 {
        return Err("the upgraded manifest declares no single protocol 3".into());
    }
    Ok(manifest.replace(PUBLISHED, "    protocol: 4;\n"))
}

impl Build {
    /// Stage `sources` in Spec 0.1 below `project` with `manifest`.
    fn staged(&self, project: &Path, sources: &[String], manifest: &str) -> Result<()> {
        let fixtures = self.root.join("writers/fixtures");
        for source in sources {
            let from = fixtures.join(source);
            if from.is_dir() {
                stage(&from, &project.join(source))?;
            } else {
                let to = project.join(source);
                let dir = to.parent().ok_or("a source without a directory")?;
                fs::create_dir_all(dir)?;
                copy(&from, dir)?;
            }
        }
        File::create_new(project.join(".spec"))?.write_all(manifest.as_bytes())?;
        Ok(())
    }

    /// Put the active files in the place of the upgraded copies of the model
    /// and the kit, as a project uses them. The copies count their places with
    /// the declarations of the page, so their marks can hold other numbers.
    fn activate(&self, project: &Path, sources: &[String]) -> Result<()> {
        for (frozen, active) in ACTIVE {
            if sources.iter().any(|s| s == frozen) {
                let copies = project.join(frozen);
                fs::remove_dir_all(&copies)?;
                stage(&self.root.join(active), &copies)?;
            }
        }
        Ok(())
    }

    /// Upgrade the units of `page` below `project`, over the active files.
    pub fn project(&self, page: &Page, project: &Path, writer: &Path) -> Result<()> {
        let sources = page.staged();
        self.staged(project, &sources, &page.manifest(writer)?)?;
        self.upgrade(project, page.service.map(|_| "site"))?;
        self.activate(project, &sources)
    }

    /// Upgrade and build every page of [`PAGES`] and every console.
    pub fn pages(&self, out: &Path) -> Result<()> {
        let mut owned = vec!["consoles", "package", "reader", "services"];
        owned.extend(PAGES.iter().map(|p| p.name));
        let dir = self.fresh(out, &owned)?;
        let writer = self.root.join("build/writers/release/spec-ui");
        self.read(&dir.join("reader"), &writer)?;
        for page in PAGES {
            let project = dir.join(page.name);
            self.project(page, &project, &writer)?;
            if let Some(service) = page.service {
                let own = dir.join("services").join(page.name);
                let sources = service.sources();
                self.staged(&own, &sources, &units(&sources)?)?;
                self.upgrade(&own, None)?;
                service.join(&own, &project)?;
                fs::remove_file(project.join(".spec"))?;
                let site = page.site(&writer)?.ok_or("no build of the page")?;
                File::create_new(project.join(SITE))?.write_all(site.as_bytes())?;
            }
            self.page(page, &project, None)?;
            if page.name == PACKAGED {
                self.packaged(page, &project, &dir.join("package"), &writer)?;
            }
        }
        for console in &CONSOLES {
            let project = dir.join("consoles").join(console.fixture.name);
            self.console(console, &project, &writer)?;
        }
        output::inspect(&dir)
    }

    fn console(&self, console: &Console, project: &Path, writer: &Path) -> Result<()> {
        let mut sources: Vec<String> = console.service.iter().map(|s| (*s).into()).collect();
        let mut service = sources.clone();
        service.extend(console.routes.iter().map(|s| (*s).to_owned()));
        self.staged(project, &service, &units(&service)?)?;
        self.upgrade(project, None)?;
        fs::remove_file(project.join(".spec"))?;
        for (name, active) in ACTIVE {
            stage(&self.root.join(active), &project.join(name))?;
            sources.push(name.into());
        }
        let out = project.join("out/ui-web");
        let build = |manifest: &str, files: &[&str], profile: &[&str]| -> Result<()> {
            if out.exists() {
                fs::remove_dir_all(project.join("out"))?;
            }
            fs::write(project.join(SITE), manifest)?;
            let mut cmd = self.command(project);
            cmd.arg("build").arg(SITE).args(files).args(profile);
            run(cmd.args(["--target", "ui-web"]))
        };
        build(&draft(&site(&sources, None, writer)?)?, &[], &[])?;
        self.compare_console4(&out, console.fixture)?;
        let published = site(&sources, Some(console.fixture.name), writer)?;
        build(&published, console.routes, &[])?;
        let golden = self.root.join(GOLDEN).join(console.golden);
        for file in console.files {
            compare(&out.join(file), &golden.join(file))?;
        }
        // The published protocol and the draft call the same routes, those of
        // the binding, which alone moves a path. Their pages differ by the
        // service protocol of their models.
        let draft = draft(&published)?;
        let golden4 = self.root.join(GOLDEN).join(console.fixture.golden);
        let [from, to] = console.moved;
        for (profile, to) in [(&[][..], from), (&["--profile", "moved"], to)] {
            build(&published, console.routes, profile)?;
            let table = fs::read(out.join("routes.json"))?;
            moved(&out, &golden.join("index.html"), from, to)?;
            build(&draft, console.routes, profile)?;
            if fs::read(out.join("routes.json"))? != table {
                return Err(format!("{}: the draft 4 has other routes", project.display()).into());
            }
            moved(&out, &golden4, from, to)?;
        }
        Ok(())
    }

    /// Read the kit, then the screens of the console with it, as
    /// records/console-design.md section 2.5 does.
    fn read(&self, project: &Path, writer: &Path) -> Result<()> {
        fs::create_dir_all(project)?;
        let manifest = include_str!("../fixtures/reader4.spec.in")
            .replace("@writer@", &serde_json::to_string(writer)?);
        File::create_new(project.join(".spec"))?.write_all(manifest.as_bytes())?;
        for dir in ["kit", "console/screens"] {
            fs::create_dir_all(project.join(dir))?;
            for entry in fs::read_dir(self.root.join(dir))? {
                copy(&entry?.path(), &project.join(dir))?;
            }
        }
        let read = |input: &str, package: &str, out: &str| {
            let mut cmd = self.command(project);
            cmd.args(["read", "jsx", input, "--out", out, "--option"])
                .arg(format!("package={package}"))
                .arg("--with")
                .arg(self.root.join(".model"));
            cmd
        };
        run(&mut read("kit", "ui::kit", "units/kit"))?;
        run(read("console/screens", "ui::console", "units/console")
            .arg("--with")
            .arg(self.root.join("console/console.spec"))
            .args(["--with", "units/kit"]))?;
        for (units, frozen) in [("units/kit", "kit"), ("units/console", "console")] {
            let active = ACTIVE.iter().find(|(name, _)| *name == frozen);
            let (_, active) = active.ok_or("no active units")?;
            compare_units(&project.join(units), &self.root.join(active))?;
        }
        Ok(())
    }

    /// Build `page` from its own units in `from` on the installed package, as
    /// a project outside this repository does. Spec gives the writer what those
    /// units refer to, and not every declaration of the package.
    fn packaged(&self, page: &Page, from: &Path, dir: &Path, writer: &Path) -> Result<()> {
        let project = dir.join("project");
        fs::create_dir_all(&project)?;
        let digest = self.dependency(dir, Line::Spec03)?;
        let mut sources = page.sources();
        sources.retain(|s| ACTIVE.iter().all(|(frozen, _)| s != frozen));
        for source in &sources {
            stage(&from.join(source), &project.join(source))?;
        }
        let manifest = |sources: &[String]| -> Result<String> {
            Ok(include_str!("../fixtures/package.spec.in")
                .replace("@digest@", &digest)
                .replace("@sources@", &serde_json::to_string(sources)?)
                .replace("@writer@", &serde_json::to_string(writer)?))
        };
        File::create_new(project.join(".spec"))?.write_all(manifest(&sources)?.as_bytes())?;
        self.page(page, &project, Some(&dir.join("data")))?;
        compare(
            &project.join("out/ui-web/app.css"),
            &self.root.join(GOLDEN).join(BOTH_MODES),
        )?;
        let refuses =
            |project: &Path, sources: &[String], texts: &[&str], passes: &str| -> Result<()> {
                File::create_new(project.join(".spec"))?
                    .write_all(manifest(sources)?.as_bytes())?;
                let mut cmd = self.command(project);
                cmd.env("XDG_DATA_HOME", dir.join("data"));
                fails(cmd.args(["build", "--target", "ui-web"]), texts, passes)
            };
        let listed = dir.join("listed");
        fs::create_dir_all(&listed)?;
        let unit = "tokens.spec";
        File::create_new(listed.join(unit))?
            .write_all(include_bytes!("../fixtures/tokens.spec.in"))?;
        refuses(
            &listed,
            &[unit.to_owned()],
            &LISTED,
            "a page lists the records of an installed package that the project leads to as if \
             they were all",
        )?;
        let lacking = dir.join("lacking");
        for source in &sources {
            stage(&project.join(source), &lacking.join(source))?;
        }
        let unit = lacking.join("past/Past.spec");
        let held = fs::read_to_string(&unit)?;
        let [path, other] = LACKING;
        if !held.contains(path) {
            return Err(format!("{}: no {path}", unit.display()).into());
        }
        fs::write(&unit, held.replace(path, other))?;
        refuses(
            &lacking,
            &sources,
            &["`page` is a shop::Loaded, which declares no field `reads`"],
            "a page shows an empty text for a field that its service does not answer",
        )
    }

    /// Build `page` over both protocols, with the packages installed in `data`.
    fn page(&self, page: &Page, project: &Path, data: Option<&Path>) -> Result<()> {
        let files = page.service.map(|s| [SITE, s.routes]);
        let manifest = project.join(files.map_or(".spec", |[site, _]| site));
        let published = fs::read_to_string(&manifest)?;
        let build = |text: &str| -> Result<()> {
            fs::write(&manifest, text)?;
            let mut cmd = self.command(project);
            cmd.envs(data.map(|dir| ("XDG_DATA_HOME", dir)));
            cmd.arg("build").args(files.into_iter().flatten());
            run(cmd.args(["--target", "ui-web"]))?;
            self.compare_page(page, project)
        };
        build(&draft(&published)?)?;
        let [out, drafted] = ["out", "out-4"].map(|dir| project.join(dir));
        fs::rename(&out, &drafted)?;
        build(&published)?;
        compare_dirs(&drafted.join("ui-web"), &out.join("ui-web"))
    }

    pub fn compare_page(&self, page: &Page, project: &Path) -> Result<()> {
        let golden = self.root.join(page.golden());
        for file in page.files {
            compare(&project.join("out/ui-web").join(file), &golden.join(file))?;
        }
        Ok(())
    }
}

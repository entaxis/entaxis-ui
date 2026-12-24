//! The page over a program that Spec serves (records/console-design.md D227): the
//! Go service that `spec build --entry service` writes of the unit in
//! `systems 2`, and the page whose build has the file of that unit among its
//! sources. The browser tests run the two together. The same page with a field
//! that its type does not have is refused by the build.
use std::fs::{self, File};
use std::io::Write;
use std::path::Path;
use std::process::Command;

use super::{Build, Fixture, GOLDEN, Result, compare, fails, output, pages, run};

pub const GAUGES: Fixture = Fixture {
    name: "gauges",
    source: "writers/fixtures/jsx/gauges/program.spec",
    golden: "gauges-page/gauges.html",
    service: "build/writers/gauges-service",
};

const OUT: &str = "build/writers/gauges";

/// The directory of the page, which the browser tests serve.
pub const SITE: &str = "build/writers/gauges/page/out/ui-web";

/// The units of the page but the one of its screen, the program first.
const UNITS: [&str; 5] = [
    GAUGES.source,
    "writers/fixtures/jsx/gauges/transport.spec",
    "writers/fixtures/jsx/gauges/page.spec",
    ".model",
    "writers/fixtures/kit-03",
];

const SCREEN: &str = "writers/fixtures/gauges/Gauges.spec";

/// A field that the page reads of an item of a let, and one that its type does
/// not have, with what the build says of it.
const LACKING: [&str; 3] = [
    "\"share.percent\"",
    "\"share.part\"",
    "`share` is a meters::Share, which declares no field `part`",
];

impl Build {
    pub fn gauges(&self) -> Result<()> {
        let service = self.fresh(Path::new(GAUGES.service), &["build"])?;
        run(&mut self.gauges_service())?;
        output::inspect(&service)?;
        let dir = self.fresh(Path::new(OUT), &["page", "lacking"])?;
        let screen = fs::read_to_string(self.root.join(SCREEN))?;
        run(&mut self.gauges_page(&dir.join("page"), &screen)?)?;
        output::inspect(&dir)?;
        compare(
            &self.root.join(SITE).join("gauges.html"),
            &self.root.join(GOLDEN).join(GAUGES.golden),
        )?;
        let [read, other, refusal] = LACKING;
        if !screen.contains(read) {
            return Err(format!("{SCREEN}: no {read}").into());
        }
        fails(
            &mut self.gauges_page(&dir.join("lacking"), &screen.replace(read, other))?,
            &[refusal],
            "a page shows an unknown value for a field that no program can answer",
        )
    }

    /// The build of the service from the unit itself: `spec build --model` reads
    /// a model of a unit in `spec 0.1`.
    pub fn gauges_service(&self) -> Command {
        let mut build = self.command(&self.root);
        build
            .env("CGO_ENABLED", "0")
            .args(["build", GAUGES.source, "--name", GAUGES.name])
            .args(["--target", "go", "--entry", "service", "--out"])
            .arg(self.root.join(GAUGES.service).join("build"));
        build
    }

    /// The build of the page with the unit `screen`, in the new directory `dir`.
    fn gauges_page(&self, dir: &Path, screen: &str) -> Result<Command> {
        fs::create_dir(dir)?;
        File::create_new(dir.join("Gauges.spec"))?.write_all(screen.as_bytes())?;
        let mut sources = UNITS.map(|unit| format!("../../../../{unit}")).to_vec();
        sources.push("Gauges.spec".into());
        let writer = self.root.join("build/writers/release/spec-ui");
        let site = pages::draft(&pages::site(&sources, None, &writer)?)?;
        File::create_new(dir.join("site.spec"))?.write_all(site.as_bytes())?;
        let mut build = self.command(&self.root);
        build
            .arg("build")
            .arg(dir.join("site.spec"))
            .args(["--target", "ui-web"]);
        Ok(build)
    }
}

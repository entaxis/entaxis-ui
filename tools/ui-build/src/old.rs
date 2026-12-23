//! Pages of UI 0.6.x on this line (records/old-page-reader.md): the reader
//! takes the component files, and the writer builds the page over the functions
//! that they call and the values of the project.
use std::fs::{self, File};
use std::io::Write;
use std::path::Path;

use super::{Build, GOLDEN, Result, compare, copy, output, pages, run};

const OUT: &str = "build/writers/old";
const CATALOG: &str = "build/catalog/specs";

struct Old {
    name: &'static str,
    /// The directory of the project, with its files and component files.
    project: &'static str,
    /// What the project has from elsewhere below [`CATALOG`]: a file beside
    /// its own, the component files and the units of their functions.
    record: Option<&'static str>,
    components: &'static [&'static str],
    units: &'static [&'static str],
    /// The unit of the project that has the functions.
    texts: Option<&'static str>,
    options: [&'static str; 2],
}

/// An invented page, held to its golden file.
const SHELF: Old = Old {
    name: "shelf",
    project: "writers/fixtures/old",
    record: None,
    components: &[],
    units: &[],
    texts: Some("shelf-texts.spec"),
    options: ["package=shelf", "leave=Star,datetime,script,title"],
};

/// The page of gaps of the old catalog, which the browser test `old.spec.mjs`
/// holds to the one that the old line wrote. The picture of `VkBrand` has no
/// kind, so the project has a file of that name.
const GAPS: Old = Old {
    name: "gaps",
    project: "writers/fixtures/old-catalog",
    record: Some("examples/consumer-views/gaps.yaml"),
    components: &[
        "domains/gap-record-views/GrvCard.jsx",
        "domains/gap-record-views/GrvGapsPage.jsx",
        "domains/views-kit/VkBadge.jsx",
        "domains/views-kit/VkChg.jsx",
        "domains/views-kit/VkCtile.jsx",
        "domains/views-kit/VkEmpty.jsx",
        "domains/views-kit/VkNav.jsx",
        "domains/views-kit/VkPage.jsx",
        "domains/views-kit/VkTile.jsx",
        "domains/views-kit/VkUpdated.jsx",
    ],
    units: &[
        "domains/gap-record-views.spec",
        "domains/views-kit.spec",
        "pillars/information.spec",
        "pillars/logic.spec",
        "std/brand.spec",
        "std/html.spec",
        "std/theme.spec",
    ],
    texts: None,
    options: [
        "package=desk",
        "leave=data-count,data-n,datetime,script,span,title",
    ],
};

impl Build {
    pub fn old(&self) -> Result<()> {
        let dir = self.fresh(OUT.as_ref(), &[SHELF.name, GAPS.name])?;
        for page in [&SHELF, &GAPS] {
            self.old_page(page, &dir.join(page.name))?;
        }
        let golden = self.root.join(GOLDEN).join("old-page/shelf.html");
        compare(&dir.join("shelf/out/ui-web/shelf.html"), &golden)
    }

    fn old_page(&self, page: &Old, dir: &Path) -> Result<()> {
        fs::create_dir(dir)?;
        let catalog = self.root.join(CATALOG);
        let mut components = Vec::new();
        let mut sources = page
            .units
            .iter()
            .map(|u| catalog.join(u))
            .collect::<Vec<_>>();
        for entry in fs::read_dir(self.root.join(page.project))? {
            let from = entry?.path();
            copy(&from, dir)?;
            let file = dir.join(from.file_name().ok_or("a file without a name")?);
            if file.extension().is_some_and(|e| e == "jsx") {
                components.push(file);
            } else if !file.to_string_lossy().ends_with(".world.spec") {
                sources.push(file);
            }
        }
        if let Some(record) = page.record {
            copy(&catalog.join(record), dir)?;
        }
        components.extend(page.components.iter().map(|c| catalog.join(c)));
        components.sort();

        let writer = self.root.join("build/writers/release/spec-ui");
        let manifest = include_str!("../fixtures/reader4.spec.in")
            .replace("@writer@", &serde_json::to_string(&writer)?);
        File::create_new(dir.join(".spec"))?.write_all(manifest.as_bytes())?;
        let model = self.root.join(".model");
        let mut read = self.command(dir);
        read.args(["read", "jsx", "--out", "units"])
            .args(components);
        read.args(page.options.iter().flat_map(|o| ["--option", o]));
        let units = page.units.iter().map(|u| catalog.join(u));
        for unit in units
            .chain(page.texts.map(|t| dir.join(t)))
            .chain([model.clone()])
        {
            read.arg("--with").arg(unit);
        }
        run(&mut read)?;

        sources.extend([model, dir.join("units")]);
        let sources = sources.iter().map(|s| s.display().to_string());
        let site = pages::site(&sources.collect::<Vec<_>>(), None, &writer)?;
        File::create_new(dir.join("site.spec"))?.write_all(pages::draft(&site)?.as_bytes())?;
        let mut build = self.command(dir);
        run(build.args(["build", "site.spec", "--target", "ui-web"]))?;
        output::inspect(dir)
    }
}

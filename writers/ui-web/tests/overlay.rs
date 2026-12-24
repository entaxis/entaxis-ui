//! A branding overlay laid over every page at build time
//! (records/console-design.md D99): the writer's option `overlay` names a
//! `ui::Overlay`, whose tokens lie over the page's theme by name, whose mode
//! the pages show, and whose brand and logo every page shows above its
//! content, without a change to a screen or a component. The logo is a
//! resource the build ships (D161), whose bytes a writer's request carries. The synthetic
//! overlay Example Co of writers/fixtures/brand over the console of the
//! synthetic service is held byte for byte to tests/golden/brand-console/
//! (`UI_WEB_BLESS=1` writes it anew) and written to
//! build/writers/ui-web/brand-console/ for review and the browser test. An
//! overlay may replace every token; a token the theme has not, of another
//! kind or form, is refused by name. A raster logo is written beside the
//! pages byte for byte, and a single file holds a logo as a data URL. The
//! synthetic overlay of writers/fixtures/brand/shipped.spec ships the page's
//! icon and the font of a face (D194): its pages are held byte for byte to
//! tests/golden/shipped-page/ and tests/golden/single-file/shipped.html,
//! which the browser test opens.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{WriterRequest, WrittenFile};
use ui_web::{Options, Output, Refusal};

/// The console's build on the route table of the synthetic service's build
/// (records/console-design.md D160).
fn on_kinds() -> ui_web::Options {
    ui_web::Options {
        routes: Some(common::table(
            &["writers/fixtures/console-kinds/routes/build.spec"],
            "kinds",
            &[],
        )),
        ..ui_web::Options::default()
    }
}

const OVERLAY: &str = "brand::exampleCo";

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn text(rel: &str) -> String {
    std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"))
}

/// The `.spec` files of `dir`, sorted, as `dir/<name>`.
fn spec_files(dir: &str) -> Vec<String> {
    let mut names: Vec<String> = std::fs::read_dir(root().join(dir))
        .unwrap_or_else(|e| panic!("{dir}: {e}"))
        .map(|e| {
            e.expect("an entry")
                .file_name()
                .into_string()
                .expect("UTF-8")
        })
        .filter(|n| n.ends_with(".spec") && n != ".spec")
        .map(|n| format!("{dir}/{n}"))
        .collect();
    names.sort();
    names
}

/// The checked model of the console over the synthetic service with the
/// overlay fixture and the units `inline` (name, text).
fn console(inline: &[(&str, String)]) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/console"));
    names.push("writers/fixtures/console-01/page.spec".into());
    names.push("writers/fixtures/console-01/console.spec".into());
    names.extend(spec_files("writers/fixtures/kit"));
    names.push("writers/fixtures/console-kinds/kinds.spec".into());
    names.extend(spec_files("writers/fixtures/brand"));
    checked(names, inline)
}

/// The console of [`console`] on a page that follows the reader's color
/// scheme (`mode = System`): a page shows the dark mode alone by default
/// (records/console-design.md D114), and this one holds both, so a test reads
/// the overlay's tokens over each mode.
fn console_of_both_modes(inline: &[(&str, String)]) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/console"));
    names.push("writers/fixtures/console-01/console.spec".into());
    names.extend(spec_files("writers/fixtures/kit"));
    names.push("writers/fixtures/console-kinds/kinds.spec".into());
    names.extend(spec_files("writers/fixtures/brand"));
    let page = text("writers/fixtures/console-01/page.spec").replacen(
        "    entry = console\n",
        "    entry = console\n    mode = System\n",
        1,
    );
    assert!(page.contains("mode = System"), "{page}");
    let mut all: Vec<(&str, String)> = vec![("writers/fixtures/console-01/page.spec", page)];
    all.extend(inline.iter().cloned());
    checked(names, &all)
}

/// The checked model of the page of key figures (writers/fixtures/figures,
/// records/console-design.md D100), which has no live binding, with the
/// overlay fixture and the units `inline` (name, text).
fn figures(inline: &[(&str, String)]) -> Model {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/figures"));
    names.extend(spec_files("writers/fixtures/jsx/figures"));
    names.extend(spec_files("writers/fixtures/kit"));
    names.extend(spec_files("writers/fixtures/brand"));
    checked(names, inline)
}

/// The checked model of the units `names` and `inline` (name, text), each
/// named by its path, against whose directory the checker resolves a
/// resource (spec docs/resources.md §2).
fn checked(names: Vec<String>, inline: &[(&str, String)]) -> Model {
    let mut sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: text(&name),
            name: root().join(&name).display().to_string(),
        })
        .collect();
    for (name, t) in inline {
        sources.push(SourceFile {
            name: root().join(name).display().to_string(),
            text: t.clone(),
        });
    }
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    assert_eq!(errors, Vec::<String>::new());
    checked.model.expect("a model")
}

/// The options of the model `m` with the overlay `overlay`, the bytes of
/// its resources and the synthetic service's route table.
fn options(m: &Model, overlay: &str) -> Options {
    Options {
        overlay: Some(overlay.into()),
        resources: common::resources(m),
        ..on_kinds()
    }
}

fn render(m: &Model, overlay: &str) -> Vec<WrittenFile> {
    ui_web::render_with(m, &options(m, overlay))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn refusal(m: &Model, overlay: &str) -> Refusal {
    match ui_web::render_with(m, &options(m, overlay)) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => r,
    }
}

fn file<'f>(files: &'f [WrittenFile], path: &str) -> &'f str {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
        .text()
        .expect("a text file")
}

/// The console's Brand, in its own Header, as the page shows it, and as the
/// overlay's brand fills it (records/console-design.md D118).
const BRAND: &str = "<h1 id=\"console.header.title\" class=\"kit-brand\">Service console</h1>";
const FILLED: &str = "<h1 id=\"console.header.title\" class=\"kit-brand\"><img alt=\"\" \
                      class=\"ui-brand-logo\" src=\"logo.svg\"><span \
                      class=\"ui-brand-name\">Example Co</span></h1>";

#[test]
fn the_console_with_the_example_overlay_is_its_golden_page() {
    let m = console(&[]);
    let files = render(&m, OVERLAY);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        ["index.html", "app.css", "app.js", "routes.json", "logo.svg"]
    );
    let out = root().join("build/writers/ui-web/brand-console");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/brand-console");
    let names = ["index.html", "app.css"];
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(&golden).expect("the golden directory");
        for name in names {
            std::fs::write(golden.join(name), file(&files, name)).expect("a golden file");
        }
    }
    for name in names {
        let expected = std::fs::read_to_string(golden.join(name))
            .unwrap_or_else(|e| panic!("golden {name}: {e}"));
        assert!(
            file(&files, name) == expected,
            "{name} differs from tests/golden/brand-console; see build/writers/ui-web/brand-console"
        );
    }
    assert_eq!(file(&files, "app.js"), ui_web::RUNTIME);
    // The logo is the resource's bytes, written as they are (D161).
    let logo = files
        .iter()
        .find(|f| f.path() == "logo.svg")
        .expect("the logo");
    assert_eq!(logo.text(), None, "a binary file");
    let bytes = std::fs::read(root().join("writers/fixtures/brand/logo.svg")).expect("the logo");
    assert_eq!(logo.bytes(), bytes.as_slice());
    assert_eq!(
        std::fs::read(golden.join("logo.svg")).expect("the golden logo"),
        bytes
    );
}

/// The overlay changes no screen and no component: the page is the console's
/// own, its one banner the console's Header, whose Brand the overlay's brand
/// fills with its logo and name (records/console-design.md D118), and its
/// style sheet the console's with the overlay's tokens in place of the
/// theme's, in both modes of a page that follows the reader's color scheme.
#[test]
fn the_overlay_fills_the_brand_and_lays_its_tokens_and_changes_no_screen() {
    let m = console_of_both_modes(&[]);
    let plain = ui_web::render_with(&m, &on_kinds()).unwrap_or_else(|r| panic!("{}", r.message));
    let branded = render(&m, OVERLAY);
    let index = file(&branded, "index.html");
    assert_eq!(index.matches("<header").count(), 1, "{index}");
    assert!(!index.contains("ui-brand\"><"), "{index}");
    assert_eq!(index.matches(FILLED).count(), 1, "{index}");
    assert_eq!(file(&plain, "index.html").matches(BRAND).count(), 1);
    assert_eq!(index.replacen(FILLED, BRAND, 1), file(&plain, "index.html"));
    let css = file(&branded, "app.css");
    let dark = css.split("@media").next().expect("the dark block");
    let light = css
        .split("@media (prefers-color-scheme: light)")
        .nth(1)
        .expect("the light block");
    for line in [
        "  --ui-accent: rgb(246 160 77);",
        "  --ui-on-accent: rgb(42 19 0);",
        "  --ui-link: rgb(255 197 143);",
        "  --ui-font-body: \"Example Sans\", system-ui, sans-serif;",
        "  --ui-radius-md: 4px;",
        "  --ui-radius-lg: 6px;",
        "  --ui-background: rgb(9 15 26);",
    ] {
        assert!(dark.lines().any(|l| l == line), "{line}\n{dark}");
    }
    for line in [
        "    --ui-accent: rgb(168 72 10);",
        "    --ui-on-accent: rgb(255 255 255);",
        "    --ui-background: rgb(243 246 250);",
    ] {
        assert!(light.lines().any(|l| l == line), "{line}\n{light}");
    }
    assert!(css.ends_with(&common::fixed_style()));
}

/// One `name : Token {...}` of `writers/fixtures/model-01/theme.spec`: its instance, name,
/// kind and value field with its value as written.
struct Written {
    instance: String,
    name: String,
    kind: String,
    field: String,
    value: String,
}

fn theme_tokens() -> Vec<Written> {
    let t = text("writers/fixtures/model-01/theme.spec");
    let mut out = Vec::new();
    for block in t.split("\n}\n") {
        let Some((head, body)) = block.split_once(" : Token {\n") else {
            continue;
        };
        let instance = head.rsplit('\n').next().expect("a name").to_string();
        let mut w = Written {
            instance,
            name: String::new(),
            kind: String::new(),
            field: String::new(),
            value: String::new(),
        };
        for line in body.lines() {
            let (k, v) = line.trim().split_once(" = ").expect("a field");
            match k {
                "name" => w.name = v.trim_matches('"').to_string(),
                "kind" => w.kind = v.to_string(),
                _ => {
                    w.field = k.to_string();
                    w.value = v.to_string();
                }
            }
        }
        out.push(w);
    }
    out
}

/// The channels of the Color instance `name` of `writers/fixtures/model-01/theme.spec`.
fn theme_color(name: &str) -> [u64; 3] {
    let t = text("writers/fixtures/model-01/theme.spec");
    let at = t
        .find(&format!("\n{name} : Color {{\n"))
        .unwrap_or_else(|| panic!("no {name}"));
    let body = &t[at..at + t[at..].find("\n}\n").expect("its end")];
    let channel = |c: &str| -> u64 {
        body.lines()
            .find_map(|l| l.trim().strip_prefix(&format!("{c} = ")))
            .expect("a channel")
            .parse()
            .expect("a natural")
    };
    [channel("red"), channel("green"), channel("blue")]
}

/// An overlay may replace every token of the theme, the colors of each mode
/// and the tokens both share: each takes a value next to the theme's, and
/// each custom property of app.css holds the overlay's value.
#[test]
fn an_overlay_replaces_every_token_of_the_theme() {
    let tokens = theme_tokens();
    let mut unit = String::from("spec 0.1\n\npackage every\n\nuse ui::{Color, Overlay, Token}\n\n");
    let (mut shared, mut light, mut dark) = (Vec::new(), Vec::new(), Vec::new());
    let mut expected: Vec<(String, String)> = Vec::new();
    let mut expected_light: Vec<(String, String)> = Vec::new();
    for w in &tokens {
        let inst = format!("every{}", w.instance);
        let (field, value, css) = match w.field.as_str() {
            "color" => {
                let [r, g, b] = theme_color(&w.value);
                let r2 = if r == 255 { 254 } else { r + 1 };
                unit.push_str(&format!(
                    "{inst}Rgb : Color {{\n    red = {r2}\n    green = {g}\n    blue = {b}\n}}\n\n"
                ));
                (
                    "color".to_string(),
                    format!("{inst}Rgb"),
                    format!("rgb({r2} {g} {b})"),
                )
            }
            "units" if w.kind == "Elevation" => {
                unit.push_str(&format!(
                    "{inst}Shadow : Color {{\n    red = 0\n    green = 0\n    blue = 0\n}}\n\n"
                ));
                (
                    "units".to_string(),
                    format!("2\n    color = {inst}Shadow"),
                    "0 2px 4px rgb(0 0 0)".to_string(),
                )
            }
            "units" => {
                let u: u64 = w.value.parse().expect("units");
                let css = if w.kind == "Typography" {
                    let tenths = (u + 1) * 625;
                    let part = format!("{:04}", tenths % 10000);
                    let part = part.trim_end_matches('0');
                    if part.is_empty() {
                        format!("{}rem", tenths / 10000)
                    } else {
                        format!("{}.{part}rem", tenths / 10000)
                    }
                } else {
                    format!("{}px", u + 1)
                };
                ("units".to_string(), (u + 1).to_string(), css)
            }
            "face" => (
                "face".to_string(),
                "\"Example Sans, sans-serif\"".to_string(),
                "\"Example Sans\", sans-serif".to_string(),
            ),
            "weight" => {
                let v: u64 = w.value.parse().expect("a weight");
                (
                    "weight".to_string(),
                    (v - 10).to_string(),
                    (v - 10).to_string(),
                )
            }
            "leading" => ("leading".to_string(), "1.6".to_string(), "1.6".to_string()),
            "tracking" => (
                "tracking".to_string(),
                "0.5".to_string(),
                "0.5px".to_string(),
            ),
            "duration" => (
                "duration".to_string(),
                "100ms".to_string(),
                "100ms".to_string(),
            ),
            other => panic!("a token's field {other}"),
        };
        unit.push_str(&format!(
            "{inst} : Token {{\n    name = \"{}\"\n    kind = {}\n    {field} = {value}\n}}\n\n",
            w.name, w.kind
        ));
        if w.instance.starts_with("nightLight") {
            light.push(inst);
            expected_light.push((w.name.clone(), css));
        } else if w.instance.starts_with("nightDark") {
            dark.push(inst);
            expected.push((w.name.clone(), css));
        } else {
            shared.push(inst);
            expected.push((w.name.clone(), css));
        }
    }
    unit.push_str(&format!(
        "everyToken : Overlay {{\n    tokens = [{}]\n    light = [{}]\n    dark = [{}]\n}}\n",
        shared.join(", "),
        light.join(", "),
        dark.join(", ")
    ));
    let m = console_of_both_modes(&[("writers/fixtures/brand/every.spec", unit)]);
    let files = render(&m, "every::everyToken");
    let css = file(&files, "app.css");
    let (head, _) = css.split_once("@media").expect("the media blocks");
    let light_block = css
        .split("@media (prefers-color-scheme: light)")
        .nth(1)
        .expect("the light block")
        .split("\n}\n")
        .next()
        .expect("its end");
    let plain = ui_web::render_with(&console_of_both_modes(&[]), &on_kinds()).expect("the console");
    for (name, css_value) in &expected {
        let line = format!("  --ui-{name}: {css_value};");
        assert!(head.lines().any(|l| l == line), "{line}\n{head}");
        assert!(
            !file(&plain, "app.css").lines().any(|l| l == line),
            "{line} unchanged"
        );
    }
    for (name, css_value) in &expected_light {
        let line = format!("    --ui-{name}: {css_value};");
        assert!(
            light_block.lines().any(|l| l == line),
            "{line}\n{light_block}"
        );
    }
    for name in [
        "line",
        "muted",
        "error",
        "font-body",
        "text-body",
        "leading-body",
        "text-h1",
        "text-h2",
        "text-h3",
        "text-h4",
        "text-h5",
        "text-h6",
        "code-surface",
        "code-ink",
    ] {
        assert!(
            expected.iter().any(|(n, _)| n == name),
            "{name} is replaced"
        );
    }
}

fn probe(body: &str, tokens: &str) -> String {
    format!(
        "spec 0.1\n\npackage probe\n\nuse ui::{{Color, FontFile, Overlay, Token}}\n\nprobeOverlay : Overlay \
         {{\n{body}\n}}\n\n{tokens}"
    )
}

fn probe_refusal(body: &str, tokens: &str) -> Refusal {
    let m = console(&[("writers/fixtures/brand/probe.spec", probe(body, tokens))]);
    refusal(&m, "probe::probeOverlay")
}

const GLOW: &str = "glow : Token {\n    name = \"accent-glow\"\n    kind = Color\n    color = \
                    glowRgb\n}\n\nglowRgb : Color {\n    red = 1\n    green = 2\n    blue = 3\n}\n";

/// A token the theme has not, a token of another kind and one of another
/// form, a geometry over one mode, a token over both modes and over one too,
/// and an overlay the model has not, are refused by name.
#[test]
fn unknown_tokens_and_wrong_kinds_are_refused_by_name() {
    let cases: [(&str, String, &str); 6] = [
        (
            "    tokens = [glow]",
            GLOW.to_string(),
            "ui::Overlay `probe::probeOverlay`: the token `accent-glow` is no token of the theme \
             `night`",
        ),
        (
            "    tokens = [space]",
            "space : Token {\n    name = \"space-md\"\n    kind = Color\n    color = spaceRgb\n}\n\n\
             spaceRgb : Color {\n    red = 1\n    green = 2\n    blue = 3\n}\n"
                .to_string(),
            "the token `space-md` is a Spacing token of the theme `night`; the overlay gives a Color",
        ),
        (
            "    tokens = [body]",
            "body : Token {\n    name = \"text-body\"\n    kind = Typography\n    face = \"serif\"\n}\n"
                .to_string(),
            "the token `text-body` of the theme `night` holds a length (`units`); the overlay \
             gives a face (`face`)",
        ),
        (
            "    light = [space]",
            "space : Token {\n    name = \"space-md\"\n    kind = Spacing\n    units = 12\n}\n"
                .to_string(),
            "the token `space-md` of kind Spacing lies over the light mode alone",
        ),
        (
            "    tokens = [ink]\n    dark = [ink]",
            "ink : Token {\n    name = \"ink\"\n    kind = Color\n    color = inkRgb\n}\n\ninkRgb : \
             Color {\n    red = 250\n    green = 250\n    blue = 250\n}\n"
                .to_string(),
            "the token `ink` lies over both modes (`tokens`) and over the dark mode",
        ),
        (
            "    dark = [ink]",
            "ink : Token {\n    name = \"ink\"\n    kind = Color\n    color = inkRgb\n}\n\ninkRgb : \
             Color {\n    red = 20\n    green = 30\n    blue = 40\n}\n"
                .to_string(),
            "the dark mode of the theme `night` sets `ink` on `background` at a contrast of 1.",
        ),
    ];
    for (body, tokens, why) in cases {
        let r = probe_refusal(body, &tokens);
        assert_eq!(r.code, "ui-web-invalid", "{body}: {}", r.message);
        assert!(r.message.contains(why), "{body}: {}", r.message);
    }
    let m = console(&[]);
    let r = refusal(&m, "brand::noSuchOverlay");
    assert!(
        r.message
            .contains("no instance `brand::noSuchOverlay`, which a ui::Overlay is expected"),
        "{}",
        r.message
    );
}

/// A raster logo is written beside the pages byte for byte (D161); a logo
/// without the brand's name, whose bytes the request lacks, outside the
/// site, of placement Host, no image, or an SVG that would run is refused by
/// name.
#[test]
fn a_raster_logo_is_written_and_an_unsafe_logo_is_refused_by_name() {
    let raster = "probeLogo : Resource {\n    path = \"mark.png\"\n    media = \"image/png\"\n}\n";
    let m = console(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    brand = \"Example Co\"\n    logo = probeLogo", raster),
    )]);
    let files = render(&m, "probe::probeOverlay");
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        ["index.html", "app.css", "app.js", "routes.json", "mark.png"]
    );
    let png = std::fs::read(root().join("writers/fixtures/brand/mark.png")).expect("the png");
    let logo = files
        .iter()
        .find(|f| f.path() == "mark.png")
        .expect("the logo");
    assert_eq!(logo.bytes(), png.as_slice());
    // The console's Header holds its Brand, which the brand fills (D118).
    assert!(
        file(&files, "index.html").contains(&FILLED.replace("logo.svg", "mark.png")),
        "a raster logo is an image element of the Brand"
    );
    let logo = |path: &str, extra: &str| {
        format!("probeLogo : Resource {{\n    path = \"{path}\"\n{extra}}}\n")
    };
    for (body, tokens, why) in [
        (
            "    logo = probeLogo",
            logo("mark.png", ""),
            "the logo `probe::probeLogo` needs the brand's name (`brand`), its text alternative"
                .into(),
        ),
        (
            "    brand = \"Example Co\"\n    logo = probeLogo",
            logo(
                "/srv/logo.png",
                "    placement = Host\n    digest = \"sha256:0000000000000000000000000000000000000000000000000000000000000000\"\n",
            ),
            "the resource `probe::probeLogo` is of placement Host".to_string(),
        ),
        (
            "    brand = \"Example Co\"\n    logo = probeLogo",
            logo("example.spec", ""),
            "(`example.spec`) is no image the page shows".to_string(),
        ),
        (
            "    brand = \" \"",
            String::new(),
            "the brand's name is empty".to_string(),
        ),
    ] {
        let r = probe_refusal(body, &tokens);
        assert_eq!(r.code, "ui-web-invalid", "{body}: {}", r.message);
        assert!(r.message.contains(&why), "{body}: {}", r.message);
    }
    // A logo the request carries no bytes of.
    let m = console(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    brand = \"Example Co\"\n    logo = probeLogo", raster),
    )]);
    let options = Options {
        overlay: Some("probe::probeOverlay".into()),
        ..on_kinds()
    };
    let r = ui_web::render_with(&m, &options).expect_err("refused");
    assert!(
        r.message.contains(
            "the resource `probe::probeLogo` (`mark.png`) has no bytes in the writer's request"
        ),
        "{}",
        r.message
    );
    let dir = root().join("build/writers/ui-web/overlay-probe");
    std::fs::create_dir_all(&dir).expect("the probe directory");
    for (svg, file_name, why) in [
        (
            "<svg><script>alert(1)</script></svg>",
            "script.svg",
            "a script",
        ),
        (
            "<svg onload=\"alert(1)\"></svg>",
            "event.svg",
            "an event attribute",
        ),
        ("<html></html>", "nosvg.svg", "no SVG"),
    ] {
        std::fs::write(dir.join(file_name), svg).expect("a probe logo");
        let m = console(&[(
            "build/writers/ui-web/overlay-probe/probe.spec",
            probe(
                "    brand = \"Example Co\"\n    logo = probeLogo",
                &logo(file_name, ""),
            ),
        )]);
        let r = refusal(&m, "probe::probeOverlay");
        assert_eq!(r.code, "ui-web-invalid", "{file_name}: {}", r.message);
        assert!(
            r.message
                .contains(&format!("the resource `probe::probeLogo` (`{file_name}`)"))
                && r.message.contains(why),
            "{}",
            r.message
        );
    }
}

/// The overlay's mode is the pages' mode: Dark keeps the dark mode alone.
/// A brand without a logo shows its name alone.
#[test]
fn the_overlay_sets_the_mode_and_a_brand_may_have_no_logo() {
    let m = console(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    brand = \"Example Co\"\n    mode = Dark", ""),
    )]);
    let files = render(&m, "probe::probeOverlay");
    let css = file(&files, "app.css");
    assert!(css.contains("  color-scheme: dark;\n"), "{css}");
    assert!(!css.contains("prefers-color-scheme"), "{css}");
    let index = file(&files, "index.html");
    assert!(
        index.contains(
            "<h1 id=\"console.header.title\" class=\"kit-brand\"><span \
             class=\"ui-brand-name\">Example Co</span></h1>"
        ),
        "{index}"
    );
    assert!(!files.iter().any(|f| f.path() == "logo.svg"));
}

/// A page shows one banner (records/console-design.md D118): a page without
/// a Header takes the overlay's banner above its content, one whose Header
/// holds a Brand has its Brand filled, and one whose Header holds no Brand is
/// refused by name under a brand, as it would show two banners; without a
/// brand the overlay leaves it as it is.
#[test]
fn a_page_shows_one_banner_and_a_header_without_a_brand_is_refused() {
    let files = render(&figures(&[]), OVERLAY);
    let page = file(&files, "figures.html");
    assert_eq!(page.matches("<header").count(), 1, "{page}");
    assert!(
        page.contains(
            "<header class=\"ui-brand\"><img class=\"ui-brand-logo\" src=\"logo.svg\" \
             alt=\"\"><span class=\"ui-brand-name\">Example Co</span></header>\n<main \
             id=\"ui-root\">"
        ),
        "{page}"
    );
    let index = file(&render(&console(&[]), OVERLAY), "index.html").to_string();
    assert_eq!(index.matches("<header").count(), 1, "{index}");
    assert_eq!(index.matches(FILLED).count(), 1, "{index}");

    let report = |inline: &[(&str, String)]| {
        let mut names = spec_files("writers/fixtures/model-01");
        names.extend(spec_files("writers/fixtures/report"));
        names.extend(spec_files("writers/fixtures/kit"));
        names.push("writers/fixtures/jsx/report/transport.spec".into());
        names.push("writers/fixtures/jsx/report/page.spec".into());
        names.extend(spec_files("writers/fixtures/brand"));
        checked(names, inline)
    };
    let branded = report(&[]);
    let r = match ui_web::render_with(&branded, &options(&branded, OVERLAY)) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    };
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("holds its own Header without a Brand: the overlay's brand `Example Co`")
            && r.message.contains("a page shows one banner"),
        "{}",
        r.message
    );
    let unbranded = report(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    mode = Dark", ""),
    )]);
    let files = render(&unbranded, "probe::probeOverlay");
    let page = file(&files, "report.html");
    assert_eq!(page.matches("<header").count(), 1, "{page}");
}

/// The writer request's option `overlay` names the overlay; another option is
/// refused by name.
#[test]
fn the_writer_reads_the_option_overlay_and_refuses_another() {
    let m = console(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    brand = \"Example Co\"", ""),
    )]);
    let mut request = WriterRequest::new("ui-web", m.clone());
    request.routes = on_kinds().routes;
    request.resources = common::resources(&m);
    request
        .options
        .insert("overlay".into(), "probe::probeOverlay".into());
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    assert!(
        answer
            .files
            .iter()
            .any(|f| f.path() == "index.html"
                && f.text().is_some_and(|t| t.contains("ui-brand-name"))),
    );
    let mut request = WriterRequest::new("ui-web", m);
    request.routes = on_kinds().routes;
    request.options.insert("brand".into(), "x".into());
    let answer = ui_web::write(&request);
    assert!(answer.files.is_empty());
    assert_eq!(answer.diagnostics[0].code, "ui-web-invalid");
    assert!(
        answer.diagnostics[0].message.contains(
            "reads the options `data`, `language`, `output` (`site` or `single-file`), `overlay`, `recorded` \
                 and `serving` (`static` or `isolated`) alone; given: `brand`"
        ),
        "{}",
        answer.diagnostics[0].message
    );
}

/// A single file is the page alone (records/console-design.md D104), a
/// static report: an overlay lays its tokens, its mode and its brand's
/// banner over the page of key figures as over a site, and its logo is the
/// data URL of the resource's bytes (D161).
#[test]
fn a_single_file_takes_the_brand_and_its_logo_as_a_data_url() {
    let single = |m: &Model, overlay: &str| Options {
        output: Output::SingleFile,
        ..options(m, overlay)
    };
    let m = figures(&[]);
    let files = ui_web::render_with(&m, &single(&m, OVERLAY))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["figures.html"]);
    let svg = std::fs::read(root().join("writers/fixtures/brand/logo.svg")).expect("the logo");
    let url = format!(
        "data:image/svg+xml;base64,{}",
        spec_protocol::base64::encode(&svg)
    );
    let page = file(&files, "figures.html");
    assert!(
        page.contains(&format!(
            "<header class=\"ui-brand\"><img class=\"ui-brand-logo\" src=\"{url}\" alt=\"\">"
        )),
        "{page}"
    );
    let m = figures(&[(
        "writers/fixtures/brand/probe.spec",
        probe("    brand = \"Example Co\"\n    mode = Dark", ""),
    )]);
    let files = ui_web::render_with(&m, &single(&m, "probe::probeOverlay"))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["figures.html"]);
    let page = file(&files, "figures.html");
    assert!(
        page.contains(
            "<header class=\"ui-brand\"><span class=\"ui-brand-name\">Example Co</span></header>\n\
             <main id=\"ui-root\">"
        ),
        "{page}"
    );
    assert!(page.contains("  color-scheme: dark;\n"), "{page}");
    assert!(
        !page.contains("logo.svg") && !page.contains("<link "),
        "{page}"
    );
}

const SHIPPED: &str = "shipped::exampleShipped";

/// The page of key figures under the overlay `overlay` of `m`, written as
/// `output`, without a route table.
fn shipped(m: &Model, overlay: &str, output: Output) -> Vec<WrittenFile> {
    let options = Options {
        output,
        overlay: Some(overlay.into()),
        resources: common::resources(m),
        ..Options::default()
    };
    ui_web::render_with(m, &options).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

/// The bytes of the file `name` of the brand fixture.
fn fixture(name: &str) -> Vec<u8> {
    std::fs::read(root().join("writers/fixtures/brand").join(name))
        .unwrap_or_else(|e| panic!("{name}: {e}"))
}

/// Holds `files` to the golden files of `dir`, by their names there, and
/// writes them for review.
fn hold(files: &[(&str, &[u8])], dir: &str) {
    let out = root().join("build/writers/ui-web").join(dir);
    let golden = root().join("writers/ui-web/tests/golden").join(dir);
    std::fs::create_dir_all(&out).expect("the review directory");
    for (name, bytes) in files {
        std::fs::write(out.join(name), bytes).expect("a file written for review");
        if std::env::var_os("UI_WEB_BLESS").is_some() {
            std::fs::create_dir_all(&golden).expect("the golden directory");
            std::fs::write(golden.join(name), bytes).expect("a golden file");
        }
        let expected =
            std::fs::read(golden.join(name)).unwrap_or_else(|e| panic!("golden {name}: {e}"));
        assert!(
            *bytes == expected.as_slice(),
            "{name} differs from tests/golden/{dir}; see build/writers/ui-web/{dir}"
        );
    }
}

/// The icon and the font file of an overlay are written beside the pages
/// byte for byte (records/console-design.md D194): the page's head links the
/// icon, the style sheet declares the family from the file, and nothing else
/// of the page changes but the face.
#[test]
fn an_overlay_ships_the_icon_and_the_font_of_a_face_beside_the_page() {
    let m = figures(&[]);
    let files = shipped(&m, SHIPPED, Output::Site);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "figures.html",
            "app.css",
            "app.js",
            "example-blocks.ttf",
            "icon.svg"
        ]
    );
    for name in ["example-blocks.ttf", "icon.svg"] {
        let written = files.iter().find(|f| f.path() == name).expect("the file");
        assert_eq!(written.text(), None, "{name} is a binary file");
        assert_eq!(written.bytes(), fixture(name).as_slice(), "{name}");
    }
    let plain = ui_web::render(&m).unwrap_or_else(|r| panic!("{}", r.message));
    let page = file(&files, "figures.html");
    let link = "<link rel=\"icon\" href=\"icon.svg\" type=\"image/svg+xml\">\n";
    assert_eq!(page.matches(link).count(), 1, "{page}");
    assert_eq!(page.replacen(link, "", 1), file(&plain, "figures.html"));
    let css = file(&files, "app.css");
    let face = "@font-face {\n  font-family: \"Example Blocks\";\n  \
                src: url(\"example-blocks.ttf\") format(\"truetype\");\n  \
                font-weight: 400;\n  font-style: normal;\n  font-display: swap;\n}\n\n";
    assert_eq!(css.matches(face).count(), 1, "{css}");
    let line = "  --ui-font-body: \"Example Blocks\", sans-serif;\n";
    assert_eq!(css.matches(line).count(), 1, "{css}");
    assert_eq!(
        css.replacen(face, "", 1)
            .replacen(line, "  --ui-font-body: system-ui, sans-serif;\n", 1),
        file(&plain, "app.css")
    );
    let held: Vec<(&str, &[u8])> = files
        .iter()
        .filter(|f| f.path() != "app.js")
        .map(|f| (f.path(), f.bytes()))
        .collect();
    hold(&held, "shipped-page");
}

/// A single file holds the icon and the font file as data URLs of their
/// bytes (records/console-design.md D194) and links nothing beside itself.
#[test]
fn a_single_file_holds_the_icon_and_the_font_as_data_urls() {
    let m = figures(&[]);
    let files = shipped(&m, SHIPPED, Output::SingleFile);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["figures.html"]);
    let page = file(&files, "figures.html");
    let url = |media: &str, name: &str| {
        format!(
            "data:{media};base64,{}",
            spec_protocol::base64::encode(&fixture(name))
        )
    };
    let icon = url("image/svg+xml", "icon.svg");
    let link = format!("<link rel=\"icon\" href=\"{icon}\" type=\"image/svg+xml\">\n");
    assert_eq!(page.matches(&link).count(), 1, "{page}");
    assert_eq!(page.matches("<link ").count(), 1, "{page}");
    let source = format!(
        "  src: url(\"{}\") format(\"truetype\");\n",
        url("font/ttf", "example-blocks.ttf")
    );
    assert_eq!(page.matches(&source).count(), 1, "{page}");
    assert!(
        !page.contains("icon.svg") && !page.contains("example-blocks.ttf"),
        "{page}"
    );
    hold(&[("shipped.html", page.as_bytes())], "single-file");
}

/// The body of an overlay of the font files `fonts` whose body face names
/// Example Blocks, and that face.
const BLOCKS: &str = "    tokens = [face]";
const FACE: &str = "face : Token {\n    name = \"font-body\"\n    kind = Typography\n    face = \
                    \"Example Blocks, sans-serif\"\n}\n\n";

/// A font file `name` of Example Blocks with the fields `extra`, and its
/// resource with the fields `source`.
fn blocks(name: &str, extra: &str, source: &str) -> String {
    format!(
        "{name} : FontFile {{\n    family = \"Example Blocks\"\n    source = {name}File\n{extra}}}\n\n\
         {name}File : Resource {{\n{source}}}\n\n"
    )
}

/// A variable font has the weights from `weight` to `heaviest`, and an
/// italic is a file of its own.
#[test]
fn a_font_file_has_its_weights_and_its_style() {
    let ttf = "    path = \"example-blocks.ttf\"\n";
    let unit = probe(
        &format!("    fonts = [upright, slanted]\n{BLOCKS}"),
        &format!(
            "{FACE}{}{}",
            blocks("upright", "    weight = 100\n    heaviest = 900\n", ttf),
            blocks("slanted", "    weight = 700\n    italic = true\n", ttf)
        ),
    );
    let m = figures(&[("writers/fixtures/brand/probe.spec", unit)]);
    let files = shipped(&m, "probe::probeOverlay", Output::Site);
    let css = file(&files, "app.css");
    for rule in [
        "  font-weight: 100 900;\n  font-style: normal;\n",
        "  font-weight: 700;\n  font-style: italic;\n",
    ] {
        assert_eq!(css.matches(rule).count(), 1, "{rule}\n{css}");
    }
}

/// A font file no face names, of a generic family, of weights that are none,
/// of placement Host, no font, of bytes that are not the font they say and a
/// second one of a weight and a style, and an icon that is no image, are
/// refused by name.
#[test]
fn an_unfit_font_file_or_icon_is_refused_by_name() {
    let ttf = "    path = \"example-blocks.ttf\"\n    media = \"font/ttf\"\n";
    let one = format!("    fonts = [plain]\n{BLOCKS}");
    let with = |extra: &str, source: &str| format!("{FACE}{}", blocks("plain", extra, source));
    for (body, tokens, why) in [
        (
            "    fonts = [plain]".to_string(),
            blocks("plain", "", ttf),
            "ui::FontFile `probe::plain`: the family `Example Blocks` is named by no face of the \
             page's tokens: a token of the overlay names it, `face: \"Example Blocks, ...\"` \
             (`face = \"Example Blocks, ...\"` in spec 0.1)",
        ),
        (
            one.clone(),
            with("", ttf).replace("family = \"Example Blocks\"", "family = \"serif\""),
            "the family `serif` is no name of a font's family",
        ),
        (
            one.clone(),
            with("    weight = 700\n    heaviest = 400\n", ttf),
            "the weights 700 to 400: a font file holds a weight of 1 to 1000",
        ),
        (
            one.clone(),
            with(
                "",
                "    path = \"/srv/blocks.ttf\"\n    placement = Host\n    digest = \"sha256:0000000000000000000000000000000000000000000000000000000000000000\"\n",
            ),
            "the resource `probe::plainFile` is of placement Host, read on the host when the \
             system runs: a font file is a resource of placement Product",
        ),
        (
            one.clone(),
            with("", "    path = \"example.spec\"\n"),
            "the resource `probe::plainFile` (`example.spec`) is no font a page loads",
        ),
        (
            one.clone(),
            with("", "    path = \"mark.png\"\n    media = \"font/ttf\"\n"),
            "(`mark.png`) is declared font/ttf, and its bytes do not begin as a file of font/ttf \
             does",
        ),
        (
            format!("    fonts = [plain, other]\n{BLOCKS}"),
            format!("{}{}", with("", ttf), blocks("other", "", ttf)),
            "ui::FontFile `probe::other`: a second font file of the family `Example Blocks` in \
             the weight 400",
        ),
        (
            "    icon = probeIcon".to_string(),
            "probeIcon : Resource {\n    path = \"example.spec\"\n}\n".to_string(),
            "the resource `probe::probeIcon` (`example.spec`) is no image the page shows",
        ),
    ] {
        let r = probe_refusal(&body, &tokens);
        assert_eq!(r.code, "ui-web-invalid", "{body}: {}", r.message);
        assert!(r.message.contains(why), "{body}: {}", r.message);
    }
}

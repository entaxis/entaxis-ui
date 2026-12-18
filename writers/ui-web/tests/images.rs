//! Pictures from resources (records/console-design.md D161): the synthetic
//! page of writers/fixtures/images, a PNG and an SVG declared as
//! `std::core::Resource`s beside it, rendered with the bytes a writer's
//! request of spec-plugin/3 carries (`WriterRequest.resources`). The PNG is
//! written beside the page byte for byte as a binary file and shown by an
//! image element; the SVG is written into the page, named or decorative; a
//! single file holds the PNG as a data URL. The page is held byte for byte
//! to tests/golden/images-page/images.html (`UI_WEB_BLESS=1` writes it
//! anew), and every refusal names the resource.

mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::{BinaryFile, WriterRequest, WrittenFile};
use ui_web::{Options, Output, Refusal};

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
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

/// The checked model of `.model/` and the pictures page, its unit
/// changed by `edit`, each source named by its path, against whose
/// directory the checker resolves a resource (spec docs/resources.md §2).
fn model(edit: &dyn Fn(String) -> String) -> Model {
    let mut sources: Vec<SourceFile> = spec_files(".model")
        .into_iter()
        .map(|name| SourceFile {
            text: std::fs::read_to_string(root().join(&name)).expect("a source"),
            name,
        })
        .collect();
    let page = root().join("writers/fixtures/images/page.spec");
    sources.push(SourceFile {
        text: edit(std::fs::read_to_string(&page).expect("the page")),
        name: page.display().to_string(),
    });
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

fn same(text: String) -> String {
    text
}

/// The options of a request of the model `m`, with its resources' bytes.
fn options(m: &Model, output: Output) -> Options {
    Options {
        output,
        resources: common::resources(m),
        ..Options::default()
    }
}

fn render(m: &Model, output: Output) -> Vec<WrittenFile> {
    ui_web::render_with(m, &options(m, output))
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message))
}

fn refusal(m: &Model, resources: Vec<BinaryFile>) -> Refusal {
    let options = Options {
        resources,
        ..Options::default()
    };
    match ui_web::render_with(m, &options) {
        Ok(files) => panic!(
            "written: {:?}",
            files.iter().map(|f| f.path()).collect::<Vec<_>>()
        ),
        Err(r) => r,
    }
}

fn find<'f>(files: &'f [WrittenFile], path: &str) -> &'f WrittenFile {
    files
        .iter()
        .find(|f| f.path() == path)
        .unwrap_or_else(|| panic!("no {path}"))
}

fn page(files: &[WrittenFile]) -> &str {
    find(files, "images.html").text().expect("a text file")
}

#[test]
fn a_raster_image_is_written_beside_the_page_and_an_svg_into_it() {
    let m = model(&same);
    let files = render(&m, Output::Site);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(
        paths,
        [
            "images.html",
            "app.css",
            "app.js",
            "photo.png",
            "images.sourcemap.json"
        ]
    );
    let png = std::fs::read(root().join("writers/fixtures/images/photo.png")).expect("the png");
    let photo = find(&files, "photo.png");
    assert_eq!(photo.text(), None, "a binary file");
    assert_eq!(photo.bytes(), png.as_slice());
    let html = page(&files);
    assert!(
        html.contains(
            "<img id=\"pictures.photo\" alt=\"A blue tile\" class=\"Image\" src=\"photo.png\">"
        ),
        "{html}"
    );
    let svg = "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 24 24\" width=\"24\" \
               height=\"24\">";
    assert!(
        html.contains(&format!(
            "<span id=\"pictures.mark\" aria-label=\"The mark of the pictures page\" class=\"Image\" \
             role=\"img\">{svg}"
        )),
        "{html}"
    );
    assert!(
        html.contains(&format!(
            "<span id=\"pictures.ornament\" aria-hidden=\"true\" class=\"Image\">{svg}"
        )),
        "{html}"
    );
    assert!(!html.contains("<?xml"), "{html}");
    let out = root().join("build/writers/ui-web/images-page");
    std::fs::create_dir_all(&out).expect("the review directory");
    for f in &files {
        std::fs::write(out.join(f.path()), f.bytes()).expect("a file written for review");
    }
    let golden = root().join("writers/ui-web/tests/golden/images-page/images.html");
    if std::env::var_os("UI_WEB_BLESS").is_some() {
        std::fs::create_dir_all(golden.parent().expect("a directory")).expect("the directory");
        std::fs::write(&golden, html).expect("the golden page");
    }
    let expected = std::fs::read_to_string(&golden).expect("the golden page");
    assert!(
        html == expected,
        "images.html differs from tests/golden/images-page; see build/writers/ui-web/images-page"
    );
}

/// The writer's answer to a request with the resources' bytes holds the
/// PNG as a binary file, base64 on the wire (spec-plugin/3).
#[test]
fn the_answer_holds_the_png_as_a_binary_file() {
    let m = model(&same);
    let mut request = WriterRequest::new("ui-web", m.clone());
    request.resources = common::resources(&m);
    let answer = ui_web::write(&request);
    assert_eq!(answer.diagnostics, vec![]);
    let json = spec_protocol::to_json(&answer);
    let png = std::fs::read(root().join("writers/fixtures/images/photo.png")).expect("the png");
    let encoded = spec_protocol::base64::encode(&png);
    assert!(
        json.contains(&format!(
            "{{\"path\":\"photo.png\",\"bytes\":\"{encoded}\"}}"
        )),
        "{json}"
    );
}

/// A single file holds its raster image as a data URL of its bytes, its SVG
/// as in a site, and writes nothing beside it (D104, D161).
#[test]
fn a_single_file_holds_a_raster_image_as_a_data_url() {
    let m = model(&same);
    let files = render(&m, Output::SingleFile);
    let paths: Vec<&str> = files.iter().map(|f| f.path()).collect();
    assert_eq!(paths, ["images.html", "images.sourcemap.json"]);
    let png = std::fs::read(root().join("writers/fixtures/images/photo.png")).expect("the png");
    let url = format!(
        "data:image/png;base64,{}",
        spec_protocol::base64::encode(&png)
    );
    let html = page(&files);
    assert!(
        html.contains(&format!(
            "<img id=\"pictures.photo\" alt=\"A blue tile\" class=\"Image\" src=\"{url}\">"
        )),
        "{html}"
    );
    assert!(html.contains("class=\"Image\" role=\"img\"><svg"));
}

/// An image without its source, without a name or decorative and named,
/// and a source on another kind are refused by name.
#[test]
fn an_image_is_named_or_decorative_and_shows_its_source() {
    for (edit, why) in [
        (
            (
                "    source = photo\n    semantics = photo_s\n",
                "    semantics = photo_s\n",
            ),
            "an image shows the picture of its source",
        ),
        (
            (
                "    role = Image\n    label = photo_t\n",
                "    role = Image\n",
            ),
            "an image is named by its label, its text alternative, or is decorative",
        ),
        (
            (
                "    decorative = true\n",
                "    decorative = true\n    label = photo_t\n",
            ),
            "a decorative image has no label",
        ),
        (
            (
                "    kind = Heading\n    text = title_t\n",
                "    kind = Heading\n    text = title_t\n    source = mark\n",
            ),
            "a source belongs to an Image",
        ),
    ] {
        let m = model(&|t| {
            assert!(t.contains(edit.0), "{}", edit.0);
            t.replacen(edit.0, edit.1, 1)
        });
        let r = refusal(&m, common::resources(&m));
        assert_eq!(r.code, "ui-web-invalid", "{why}: {}", r.message);
        assert!(r.message.contains(why), "{why}: {}", r.message);
    }
}

/// A resource whose bytes the request lacks, one of placement Host, one
/// that is no image, bytes that are not the image they say, an SVG that
/// would run or style the page, and a path outside the site are refused,
/// naming the resource.
#[test]
fn a_picture_the_build_does_not_ship_as_it_says_is_refused_by_name() {
    let m = model(&same);
    let r = refusal(&m, Vec::new());
    assert!(
        r.message.contains(
            "the resource `images::photo` (`photo.png`) has no bytes in the writer's request"
        ),
        "{}",
        r.message
    );
    let host = |t: String| {
        t.replacen(
            "    path = \"photo.png\"\n    media = \"image/png\"\n",
            "    path = \"/srv/photo.png\"\n    placement = Host\n    digest = \"sha256:0000000000000000000000000000000000000000000000000000000000000000\"\n",
            1,
        )
    };
    let m = model(&host);
    let r = refusal(&m, common::resources(&m));
    assert!(
        r.message
            .contains("the resource `images::photo` is of placement Host"),
        "{}",
        r.message
    );
    let good = common::resources(&model(&same));
    let with = |path: &str, bytes: &[u8]| -> Vec<BinaryFile> {
        good.iter()
            .map(|f| BinaryFile {
                path: f.path.clone(),
                bytes: if f.path == path {
                    bytes.to_vec()
                } else {
                    f.bytes.clone()
                },
            })
            .collect()
    };
    let m = model(&same);
    for (resources, why) in [
        (
            with("photo.png", b"GIF89a"),
            "is declared image/png, and its bytes do not begin as a file of image/png does",
        ),
        (
            with("mark.svg", b"<svg><script>x</script></svg>"),
            "the SVG holds a script",
        ),
        (
            with("mark.svg", b"<svg><style>main{display:none}</style></svg>"),
            "the SVG holds a style element",
        ),
        (with("mark.svg", b"<p>no picture</p>"), "no SVG"),
    ] {
        let r = refusal(&m, resources);
        assert_eq!(r.code, "ui-web-invalid", "{why}: {}", r.message);
        assert!(r.message.contains(why), "{why}: {}", r.message);
    }
    let text = |t: String| {
        t.replacen(
            "    media = \"image/png\"\n",
            "    media = \"text/plain\"\n",
            1,
        )
    };
    let m = model(&text);
    let r = refusal(&m, common::resources(&m));
    assert!(
        r.message
            .contains("(`photo.png`, text/plain) is no image the page shows"),
        "{}",
        r.message
    );
}

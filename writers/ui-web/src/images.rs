//! Pictures from resources (records/console-design.md D161, org decision:
//! a declared resource only, copied beside the page, inlined when SVG; no
//! external image URL). An Image's `source`, an overlay's `logo` and its
//! `icon` (D194) name a `std::core::Resource` of placement Product (spec
//! docs/resources.md), whose bytes the writer's request of spec-plugin/3
//! carries (`WriterRequest.resources`), found by the resource's `path`.
//!
//! - An SVG is UTF-8 text holding one `svg` element and nothing that runs or
//!   styles the page around it: no script, foreign content, `javascript:`,
//!   event attribute or style element, no document type. An Image writes it
//!   into the page; a logo, an image element beside the brand's name, and
//!   the page's icon take it as a file beside the pages, or as a data URL in
//!   a single file.
//! - A raster image is a PNG, JPEG, GIF, WebP or AVIF whose bytes begin as
//!   its format says: written byte for byte beside the pages at the
//!   resource's path, or as a data URL of its bytes in a single file.
//!
//! A resource of placement Host, one whose bytes the request lacks, one of
//! another kind, a path that is no file of the site and bytes that are not
//! the image they say are refused by name, at the instance that names it.

use std::collections::BTreeMap;

use spec_protocol::{BinaryFile, base64};

use crate::Refusal;
use crate::compile::local_file;
use crate::model::{Ir, Obj};

/// The largest SVG the writer takes, in bytes.
const MAX_SVG: usize = 256 * 1024;

/// A raster format: its media type, its extensions, and the bytes a file of
/// it begins with (`None` any byte).
type Raster = (&'static str, &'static [&'static str], &'static [Option<u8>]);

/// The raster formats.
const RASTER: [Raster; 5] = [
    (
        "image/png",
        &["png"],
        &[
            Some(0x89),
            Some(b'P'),
            Some(b'N'),
            Some(b'G'),
            Some(0x0d),
            Some(0x0a),
            Some(0x1a),
            Some(0x0a),
        ],
    ),
    (
        "image/jpeg",
        &["jpg", "jpeg"],
        &[Some(0xff), Some(0xd8), Some(0xff)],
    ),
    (
        "image/gif",
        &["gif"],
        &[Some(b'G'), Some(b'I'), Some(b'F'), Some(b'8')],
    ),
    (
        "image/webp",
        &["webp"],
        &[
            Some(b'R'),
            Some(b'I'),
            Some(b'F'),
            Some(b'F'),
            None,
            None,
            None,
            None,
            Some(b'W'),
            Some(b'E'),
            Some(b'B'),
            Some(b'P'),
        ],
    ),
    (
        "image/avif",
        &["avif"],
        &[
            None,
            None,
            None,
            None,
            Some(b'f'),
            Some(b't'),
            Some(b'y'),
            Some(b'p'),
            Some(b'a'),
            Some(b'v'),
            Some(b'i'),
            Some(b'f'),
        ],
    ),
];

/// The SVG media type.
const SVG: &str = "image/svg+xml";

/// A picture of a resource: its path in the site, its media type, and its
/// bytes, or the markup of an SVG.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Picture {
    /// The `Resource` instance.
    pub(crate) resource: String,
    pub(crate) path: String,
    pub(crate) media: &'static str,
    pub(crate) bytes: Vec<u8>,
    /// The markup of an SVG, one `svg` element without what precedes it.
    pub(crate) svg: Option<String>,
}

impl Picture {
    /// The data URL of its bytes (RFC 2397), for a single file.
    pub(crate) fn data_url(&self) -> String {
        format!("data:{};base64,{}", self.media, base64::encode(&self.bytes))
    }
}

/// The pictures of the model's Images and of the overlay `overlay`, its logo
/// and its icon, by resource instance, from the bytes `resources` carries.
pub(crate) fn pictures(
    ir: &Ir,
    overlay: Option<&Obj>,
    resources: &[BinaryFile],
) -> Result<BTreeMap<String, Picture>, Refusal> {
    let mut out = BTreeMap::new();
    for el in ir.of_type("ui::Element") {
        if let Some(source) = el.reference("source")?
            && !out.contains_key(source)
        {
            let picture = picture(ir, &el, source, resources)?;
            out.insert(source.to_string(), picture);
        }
    }
    if let Some(o) = overlay {
        for field in ["logo", "icon"] {
            if let Some(source) = o.reference(field)?
                && !out.contains_key(source)
            {
                let picture = picture(ir, o, source, resources)?;
                out.insert(source.to_string(), picture);
            }
        }
    }
    Ok(out)
}

/// A resource of placement Product with the bytes the request carries.
pub(crate) struct Shipped<'m, 'r> {
    /// The resource as a refusal names it.
    pub(crate) what: String,
    pub(crate) path: &'m str,
    /// The media type it declares.
    pub(crate) declared: Option<&'m str>,
    /// The extension of its path, in lowercase.
    pub(crate) ext: String,
    pub(crate) bytes: &'r [u8],
}

/// The resource `name` that `at` names as `kind` (a picture, a font file).
pub(crate) fn shipped<'m, 'r>(
    ir: &Ir<'m>,
    at: &Obj,
    name: &str,
    resources: &'r [BinaryFile],
    kind: &str,
) -> Result<Shipped<'m, 'r>, Refusal> {
    let r = ir.obj(name, "std::core::Resource")?;
    let what = format!("the resource `{name}`");
    if r.member("placement")?.unwrap_or("Product") != "Product" {
        return Err(at.invalid(format!(
            "{what} is of placement Host, read on the host when the system runs: {kind} is a \
             resource of placement Product, whose bytes the build ships (spec docs/resources.md)"
        )));
    }
    let path = r
        .text("path")?
        .ok_or_else(|| at.invalid(format!("{what} names no path")))?;
    if !local_file(path) {
        return Err(at.invalid(format!(
            "{what} has the path `{path}`, which is no file of the site: page-safe segments \
             joined by `/`, the last a file name with its extension"
        )));
    }
    let Some(file) = resources.iter().find(|f| f.path == path) else {
        return Err(at.invalid(format!(
            "{what} (`{path}`) has no bytes in the writer's request: spec-plugin/3 carries the \
             files of every Product resource of the unit (WriterRequest.resources)"
        )));
    };
    Ok(Shipped {
        what,
        path,
        declared: r.text("media")?,
        ext: path
            .rsplit_once('.')
            .map(|(_, e)| e.to_ascii_lowercase())
            .unwrap_or_default(),
        bytes: &file.bytes,
    })
}

/// The picture of the resource `name` that `at` names.
fn picture(ir: &Ir, at: &Obj, name: &str, resources: &[BinaryFile]) -> Result<Picture, Refusal> {
    let Shipped {
        what,
        path,
        declared,
        ext,
        bytes,
    } = shipped(ir, at, name, resources, "a picture")?;
    if declared == Some(SVG) || (declared.is_none() && ext == "svg") {
        let svg = svg(bytes).map_err(|why| at.invalid(format!("{what} (`{path}`): {why}")))?;
        return Ok(Picture {
            resource: name.to_string(),
            path: path.to_string(),
            media: SVG,
            bytes: bytes.to_vec(),
            svg: Some(svg),
        });
    }
    let format = RASTER.iter().find(|(media, exts, _)| match declared {
        Some(d) => d == *media,
        None => exts.contains(&ext.as_str()),
    });
    let Some((media, _, magic)) = format else {
        return Err(at.invalid(format!(
            "{what} (`{path}`{}) is no image the page shows: an SVG, a PNG, a JPEG, a GIF, a \
             WebP or an AVIF",
            declared.map(|d| format!(", {d}")).unwrap_or_default()
        )));
    };
    let fits = bytes.len() >= magic.len()
        && magic
            .iter()
            .zip(bytes)
            .all(|(m, b)| m.is_none_or(|m| m == *b));
    if !fits {
        return Err(at.invalid(format!(
            "{what} (`{path}`) is declared {media}, and its bytes do not begin as a file of {media} \
             does"
        )));
    }
    Ok(Picture {
        resource: name.to_string(),
        path: path.to_string(),
        media,
        bytes: bytes.to_vec(),
        svg: None,
    })
}

/// The markup of an SVG of the bytes `bytes`: one `svg` element, without a
/// leading XML declaration, comment or white space; or why it is none the
/// page takes.
fn svg(bytes: &[u8]) -> Result<String, String> {
    if bytes.len() > MAX_SVG {
        return Err(format!("{} bytes, above {MAX_SVG}", bytes.len()));
    }
    let text = std::str::from_utf8(bytes).map_err(|_| "no UTF-8 text".to_string())?;
    let mut rest = text.trim_start_matches('\u{feff}').trim();
    loop {
        if let Some(after) = rest.strip_prefix("<?xml") {
            let end = after
                .find("?>")
                .ok_or("an XML declaration without its end")?;
            rest = after[end + 2..].trim_start();
        } else if let Some(after) = rest.strip_prefix("<!--") {
            let end = after.find("-->").ok_or("a comment without its end")?;
            rest = after[end + 3..].trim_start();
        } else {
            break;
        }
    }
    let lower = rest.to_ascii_lowercase();
    if !lower.starts_with("<svg") || !lower.ends_with("</svg>") {
        return Err("no SVG: its text is not one svg element".into());
    }
    // An SVG in the page runs in the page and styles it: it holds no
    // script, no foreign content, no `javascript:`, no event attribute and
    // no style element, and no document type, which HTML does not read.
    let event = lower.match_indices(" on").any(|(i, _)| {
        let after = &lower[i + 3..];
        let name: String = after
            .chars()
            .take_while(|c| c.is_ascii_lowercase())
            .collect();
        !name.is_empty() && after[name.len()..].trim_start().starts_with('=')
    });
    for (found, what) in [
        (lower.contains("<script"), "a script"),
        (lower.contains("<foreignobject"), "foreign content"),
        (lower.contains("javascript:"), "a javascript: URL"),
        (event, "an event attribute"),
        (
            lower.contains("<style"),
            "a style element, which would style the page",
        ),
        (
            lower.contains("<!doctype") || lower.contains("<!entity"),
            "a document type",
        ),
    ] {
        if found {
            return Err(format!("the SVG holds {what}"));
        }
    }
    Ok(rest.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn an_svg_is_one_svg_element_that_neither_runs_nor_styles_the_page() {
        let ok =
            "<?xml version=\"1.0\"?>\n<!-- a mark -->\n<svg viewBox=\"0 0 1 1\"><rect/></svg>\n";
        assert_eq!(
            svg(ok.as_bytes()),
            Ok("<svg viewBox=\"0 0 1 1\"><rect/></svg>".into())
        );
        for (text, why) in [
            ("<svg><script>x</script></svg>", "a script"),
            ("<svg><foreignObject/></svg>", "foreign content"),
            ("<svg><a href=\"javascript:x\"/></svg>", "javascript:"),
            ("<svg onload = \"x\"></svg>", "event attribute"),
            ("<svg><style>p{}</style></svg>", "style element"),
            ("<!DOCTYPE svg><svg></svg>", "not one svg element"),
            ("<svg></svg><p>more</p>", "not one svg element"),
            ("<p>no</p>", "not one svg element"),
        ] {
            let problem = svg(text.as_bytes()).expect_err(text);
            assert!(problem.contains(why), "{text}: {problem}");
        }
        assert!(svg(&[0xff, 0xfe]).expect_err("bytes").contains("UTF-8"));
        assert!(
            svg(&vec![b' '; MAX_SVG + 1])
                .expect_err("large")
                .contains("above")
        );
    }

    #[test]
    fn a_data_url_holds_the_bytes_in_base64() {
        let p = Picture {
            resource: "dot".into(),
            path: "dot.png".into(),
            media: "image/png",
            bytes: vec![0x89, b'P', b'N', b'G'],
            svg: None,
        };
        assert_eq!(p.data_url(), "data:image/png;base64,iVBORw==");
    }
}

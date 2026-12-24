//! Font files from resources (records/console-design.md D194). An overlay's
//! `fonts` (`ui::FontFile` of `.model/appearance.spec`) each name a
//! `std::core::Resource` of placement Product, whose bytes the writer's
//! request carries as it carries a picture's (module `images`), and the
//! family they hold, which a face of the page's tokens names. The style
//! sheet declares each by an `@font-face` whose source is the file beside
//! `app.css`, or in a single file the data URL of its bytes, and never one
//! installed on the reader's machine: a page shows the same letters
//! everywhere and with no network.
//!
//! A file is a WOFF2, WOFF, TrueType or OpenType font whose bytes begin as
//! its format says. A resource that is none, a family no face names, a
//! generic family, a weight outside 1 to 1000 and a second file of one
//! family, weight and style are refused by name, at the instance that names
//! it.

use spec_protocol::{BinaryFile, base64};

use crate::Refusal;
use crate::images::{Shipped, shipped};
use crate::model::{Ir, Obj};
use crate::page::{Tokens, family_name};

/// A font format: its media type, its name in a style sheet, its extension
/// and the bytes a file of it may begin with.
struct Format {
    media: &'static str,
    css: &'static str,
    ext: &'static str,
    begins: &'static [&'static [u8]],
}

const FORMATS: [Format; 4] = [
    Format {
        media: "font/woff2",
        css: "woff2",
        ext: "woff2",
        begins: &[b"wOF2"],
    },
    Format {
        media: "font/woff",
        css: "woff",
        ext: "woff",
        begins: &[b"wOFF"],
    },
    Format {
        media: "font/ttf",
        css: "truetype",
        ext: "ttf",
        begins: &[&[0, 1, 0, 0], b"true"],
    },
    Format {
        media: "font/otf",
        css: "opentype",
        ext: "otf",
        begins: &[b"OTTO"],
    },
];

/// A font file of an overlay.
pub(crate) struct Font {
    /// The `FontFile` instance as a refusal names it.
    at: Refusal,
    pub(crate) path: String,
    pub(crate) bytes: Vec<u8>,
    format: &'static Format,
    family: String,
    /// The weight, or the first and the last of a variable font.
    weight: String,
    italic: bool,
}

/// The font files of the overlay `overlay`, from the bytes `resources`
/// carries.
pub(crate) fn fonts(
    ir: &Ir,
    overlay: Option<&Obj>,
    resources: &[BinaryFile],
) -> Result<Vec<Font>, Refusal> {
    let mut out: Vec<Font> = Vec::new();
    let Some(o) = overlay else {
        return Ok(out);
    };
    for name in o.references("fonts")? {
        let f = ir.obj(name, "ui::FontFile")?;
        let font = font(ir, &f, resources)?;
        if out
            .iter()
            .any(|b| b.family == font.family && b.weight == font.weight && b.italic == font.italic)
        {
            return Err(f.invalid(format!(
                "a second font file of the family `{}` in the weight {}{}",
                font.family,
                font.weight,
                if font.italic { ", italic" } else { "" }
            )));
        }
        out.push(font);
    }
    Ok(out)
}

fn font(ir: &Ir, f: &Obj, resources: &[BinaryFile]) -> Result<Font, Refusal> {
    let family = f.req_text("family")?;
    if !family_name(family) {
        return Err(f.invalid(format!(
            "the family `{family}` is no name of a font's family: letters, digits, spaces and \
             `-`, and no generic family (system-ui, sans-serif, ...)"
        )));
    }
    let first = f.nat("weight")?.unwrap_or(400);
    let last = f.nat("heaviest")?;
    if !(1..=1000).contains(&first) || last.is_some_and(|l| l <= first || l > 1000) {
        return Err(f.invalid(match last {
            Some(l) => format!(
                "the weights {first} to {l}: a font file holds a weight of 1 to 1000, a variable \
                 font each from `weight` to a larger `heaviest`"
            ),
            None => format!("the weight {first} is outside 1 to 1000"),
        }));
    }
    let Shipped {
        what,
        path,
        declared,
        ext,
        bytes,
    } = shipped(ir, f, f.req_reference("source")?, resources, "a font file")?;
    let format = FORMATS.iter().find(|k| match declared {
        Some(d) => d == k.media,
        None => ext == k.ext,
    });
    let Some(format) = format else {
        return Err(f.invalid(format!(
            "{what} (`{path}`{}) is no font a page loads: a WOFF2, a WOFF, a TrueType or an \
             OpenType file",
            declared.map(|d| format!(", {d}")).unwrap_or_default()
        )));
    };
    if !format.begins.iter().any(|b| bytes.starts_with(b)) {
        return Err(f.invalid(format!(
            "{what} (`{path}`) is declared {}, and its bytes do not begin as a file of {} does",
            format.media, format.media
        )));
    }
    Ok(Font {
        at: f.invalid(""),
        path: path.to_string(),
        bytes: bytes.to_vec(),
        format,
        family: family.to_string(),
        weight: match last {
            Some(l) => format!("{first} {l}"),
            None => first.to_string(),
        },
        italic: f.bool("italic")?.unwrap_or(false),
    })
}

/// The `@font-face` rules of `fonts`, each of a family a face of `tokens`
/// names: from the file beside the style sheet, or in a `single` file from
/// its data URL (RFC 2397). A text shows in the next family of its face
/// until the file is loaded.
pub(crate) fn rules(fonts: &[Font], tokens: &Tokens, single: bool) -> Result<String, Refusal> {
    let mut out = String::new();
    for f in fonts {
        if !tokens.names_family(&f.family) {
            return Err(Refusal {
                message: format!(
                    "{}the family `{}` is named by no face of the page's tokens: a token of the \
                     overlay names it, `face: \"{}, ...\"` (`face = \"{}, ...\"` in spec 0.1)",
                    f.at.message, f.family, f.family, f.family
                ),
                ..f.at.clone()
            });
        }
        let source = if single {
            format!(
                "data:{};base64,{}",
                f.format.media,
                base64::encode(&f.bytes)
            )
        } else {
            f.path.clone()
        };
        out.push_str(&format!(
            "@font-face {{\n  font-family: \"{}\";\n  src: url(\"{source}\") format(\"{}\");\n  \
             font-weight: {};\n  font-style: {};\n  font-display: swap;\n}}\n\n",
            f.family,
            f.format.css,
            f.weight,
            if f.italic { "italic" } else { "normal" }
        ));
    }
    Ok(out)
}

//! The files of a page: `index.html` with the page's HTML and its live
//! program, and `app.css`, the theme's tokens above the fixed style sheet of
//! the kit's variants.

use crate::Refusal;
use crate::html::escape;
use crate::model::{Ir, Obj};

/// The tokens of one theme.
pub(crate) struct Tokens {
    scheme: String,
    colors: Vec<(&'static str, [u64; 3])>,
    space: u64,
    radius: u64,
}

const COLORS: [(&str, &str); 5] = [
    ("background", "--ui-background"),
    ("surface", "--ui-surface"),
    ("ink", "--ui-ink"),
    ("accent", "--ui-accent"),
    ("on_accent", "--ui-on-accent"),
];

pub(crate) fn tokens(ir: &Ir, theme: &Obj) -> Result<Tokens, Refusal> {
    let mut colors = Vec::new();
    for (field, property) in COLORS {
        let color = ir.obj(theme.req_reference(field)?, "ui::Color")?;
        let mut rgb = [0; 3];
        for (slot, channel) in rgb.iter_mut().zip(["red", "green", "blue"]) {
            let v = color
                .nat(channel)?
                .ok_or_else(|| color.invalid(format!("field `{channel}` is absent")))?;
            if v > 255 {
                return Err(color.invalid(format!("{channel} {v} is above 255")));
            }
            *slot = v;
        }
        colors.push((property, rgb));
    }
    Ok(Tokens {
        scheme: theme.member("scheme")?.unwrap_or("Light").to_lowercase(),
        colors,
        space: theme.nat("space")?.unwrap_or(16),
        radius: theme.nat("radius")?.unwrap_or(14),
    })
}

/// The theme of the page and, when the model has one, the theme of the same
/// name for the other scheme.
pub(crate) fn themes(ir: &Ir, theme: &str) -> Result<Vec<Tokens>, Refusal> {
    let main = ir.obj(theme, "ui::Theme")?;
    let name = main.req_text("name")?;
    let scheme = main.member("scheme")?.unwrap_or("Light");
    let mut out = vec![tokens(ir, &main)?];
    for other in ir.of_type("ui::Theme") {
        if other.name() != main.name()
            && other.req_text("name")? == name
            && other.member("scheme")?.unwrap_or("Light") != scheme
        {
            out.push(tokens(ir, &other)?);
            break;
        }
    }
    Ok(out)
}

fn block(t: &Tokens, indent: &str, out: &mut String) {
    for (property, [r, g, b]) in &t.colors {
        out.push_str(&format!("{indent}{property}: rgb({r} {g} {b});\n"));
    }
    out.push_str(&format!("{indent}--ui-space: {}px;\n", t.space));
    out.push_str(&format!("{indent}--ui-radius: {}px;\n", t.radius));
}

/// `app.css`: the tokens of `themes` (the first by default, the second for
/// its scheme by `prefers-color-scheme`), then `fixed`.
pub(crate) fn app_css(themes: &[Tokens], fixed: &str) -> String {
    let mut out = String::from(
        "/* Written by the writer ui-web from the tokens of the page's theme. */\n\n:root {\n",
    );
    let schemes: Vec<&str> = themes.iter().map(|t| t.scheme.as_str()).collect();
    out.push_str(&format!("  color-scheme: {};\n", schemes.join(" ")));
    block(&themes[0], "  ", &mut out);
    out.push_str("}\n");
    for t in &themes[1..] {
        out.push_str(&format!(
            "\n@media (prefers-color-scheme: {}) {{\n  :root {{\n",
            t.scheme
        ));
        block(t, "    ", &mut out);
        out.push_str("  }\n}\n");
    }
    out.push('\n');
    out.push_str(fixed);
    out
}

/// `index.html`: the title, the style sheet, the runtime, the page's HTML
/// `body` in `<main>` and the live program, whose JSON is kept inert inside
/// its script element. `root` is the way up from the page's directory to
/// the site's root directory, where `app.css` and `app.js` are (`""` or
/// `../` once per directory).
pub(crate) fn index_html(title: &str, body: &str, live: &str, root: &str) -> String {
    let json = live.replace('<', "\\u003c");
    format!(
        "<!doctype html>\n<html>\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" \
         content=\"width=device-width, initial-scale=1\">\n<title>{}</title>\n<link \
         rel=\"stylesheet\" href=\"{root}app.css\">\n<script type=\"module\" \
         src=\"{root}app.js\"></script>\n</head>\n<body>\n<main id=\"ui-root\">{body}</main>\n<script \
         type=\"application/json\" id=\"ui-live\">{json}</script>\n</body>\n</html>\n",
        escape(title)
    )
}

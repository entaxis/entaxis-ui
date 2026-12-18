//! The files of a page: `index.html` with the page's HTML and its live
//! program, and `app.css`, the theme's tokens above the fixed style sheet of
//! the kit's variants.
//!
//! Every value of a page's look is a token of its theme
//! (records/console-design.md D85): each `ui::Token` is the custom property
//! `--ui-<name>`, written from its value by its kind, and the fixed style
//! sheet reads only those properties. A token whose value does not fit its
//! kind is refused by name (`ui-web-invalid`), deciding the open rule
//! `tokenValue` of `.model/appearance.spec` for the tokens a page takes.

use crate::Refusal;
use crate::html::escape;
use crate::model::{Ir, Obj};

/// The largest length of a spacing, a radius, a font size or an
/// elevation's depth, in logical pixels.
const MAX_UNITS: u64 = 256;

/// The widest border, in logical pixels.
const MAX_BORDER: u64 = 16;

/// The longest motion, in milliseconds (0.6.x theme_duration: a longer one
/// suppresses animation; here it is refused).
const MAX_MOTION_MS: u64 = 500;

/// The font families CSS names by keyword, written without quotes.
const GENERIC_FAMILIES: [&str; 13] = [
    "serif",
    "sans-serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "ui-serif",
    "ui-sans-serif",
    "ui-monospace",
    "ui-rounded",
    "math",
    "emoji",
    "fangsong",
];

/// One token as its custom property: its name, kind and CSS value.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Token {
    pub(crate) name: String,
    pub(crate) kind: String,
    pub(crate) css: String,
}

impl Token {
    /// Whether the token's value may differ between the two modes of one
    /// theme: a color and an elevation's shadow do, the geometry, type and
    /// motion do not.
    fn per_mode(&self) -> bool {
        matches!(self.kind.as_str(), "Color" | "Elevation")
    }
}

/// The tokens of one theme in one mode.
pub(crate) struct Tokens {
    scheme: String,
    pub(crate) tokens: Vec<Token>,
}

/// The CSS value of the token `t`, by its kind, or a refusal naming the
/// token and what its value lacks.
fn token(ir: &Ir, t: &Obj) -> Result<Token, Refusal> {
    let name = t.req_text("name")?;
    if !token_name(name) {
        return Err(t.invalid(format!(
            "the name `{name}` is no token name: lowercase words joined by `-`, \
             ^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
        )));
    }
    let kind = t.req_member("kind")?;
    let fields = [
        "color", "units", "face", "weight", "leading", "tracking", "duration",
    ];
    let given: Vec<&str> = fields.iter().copied().filter(|f| t.has(f)).collect();
    let holds = |allowed: &[&[&str]]| allowed.iter().any(|set| *set == given.as_slice());
    let form = match kind {
        "Color" => "a color (`color`)",
        "Spacing" | "Radius" | "Border" => "a length (`units`)",
        "Elevation" => "a depth (`units`) and, above 0, the color of its shadow (`color`)",
        "Typography" => {
            "one of a face (`face`), a size (`units`), a weight (`weight`), a line height \
             (`leading`) and letter spacing (`tracking`)"
        }
        "Motion" => "a duration (`duration`)",
        other => return Err(t.invalid(format!("the kind {other} is no TokenKind"))),
    };
    let fits = match kind {
        "Color" => holds(&[&["color"]]),
        "Spacing" | "Radius" | "Border" => holds(&[&["units"]]),
        "Elevation" => holds(&[&["units"], &["color", "units"]]),
        "Typography" => holds(&[
            &["face"],
            &["units"],
            &["weight"],
            &["leading"],
            &["tracking"],
        ]),
        _ => holds(&[&["duration"]]),
    };
    if !fits {
        return Err(t.invalid(format!(
            "the token `{name}` of kind {kind} holds {form} and no other value; it holds {}",
            if given.is_empty() {
                "none".to_string()
            } else {
                given
                    .iter()
                    .map(|f| format!("`{f}`"))
                    .collect::<Vec<_>>()
                    .join(", ")
            }
        )));
    }
    let units = |most: u64| -> Result<u64, Refusal> {
        let u = t.nat("units")?.unwrap_or(0);
        if u > most {
            return Err(t.invalid(format!(
                "the token `{name}` of kind {kind} is {u} units, above {most}"
            )));
        }
        Ok(u)
    };
    let css = match kind {
        "Color" => color(ir, t.req_reference("color")?)?,
        "Spacing" | "Radius" => format!("{}px", units(MAX_UNITS)?),
        "Border" => format!("{}px", units(MAX_BORDER)?),
        "Elevation" => {
            let depth = units(MAX_UNITS)?;
            match (depth, t.reference("color")?) {
                (0, _) => "none".to_string(),
                (d, Some(c)) => format!("0 {d}px {}px {}", 2 * d, color(ir, c)?),
                (_, None) => {
                    return Err(t.invalid(format!(
                        "the elevation `{name}` of depth above 0 needs the color of its shadow \
                         (`color`)"
                    )));
                }
            }
        }
        "Typography" => match given[0] {
            "face" => face(t, name, t.req_text("face")?)?,
            "units" => {
                let u = units(MAX_UNITS)?;
                if u == 0 {
                    return Err(t.invalid(format!("the font size `{name}` is 0")));
                }
                rem(u)
            }
            "weight" => {
                let w = t.nat("weight")?.unwrap_or(0);
                if !(1..=1000).contains(&w) {
                    return Err(t.invalid(format!("the weight `{name}` is {w}, outside 1 to 1000")));
                }
                w.to_string()
            }
            "leading" => {
                let d = decimal(t, name, "leading")?;
                if d == "0" {
                    return Err(t.invalid(format!("the line height `{name}` is 0")));
                }
                d
            }
            _ => format!("{}px", decimal(t, name, "tracking")?),
        },
        _ => {
            let ms = t.duration("duration")?.unwrap_or(0);
            if ms > MAX_MOTION_MS {
                return Err(t.invalid(format!(
                    "the motion `{name}` is {ms} ms, above {MAX_MOTION_MS} ms"
                )));
            }
            format!("{ms}ms")
        }
    };
    Ok(Token {
        name: name.to_string(),
        kind: kind.to_string(),
        css,
    })
}

/// Lowercase words joined by `-`: ^[a-z][a-z0-9]*(-[a-z0-9]+)*$.
pub(crate) fn token_name(name: &str) -> bool {
    name.starts_with(|c: char| c.is_ascii_lowercase())
        && name.split('-').all(|w| {
            !w.is_empty()
                && w.bytes()
                    .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit())
        })
}

/// The color `name` as `rgb(r g b)`.
fn color(ir: &Ir, name: &str) -> Result<String, Refusal> {
    let [r, g, b] = rgb(ir, name)?;
    Ok(format!("rgb({r} {g} {b})"))
}

/// The channels of the color `name`, each at most 255.
pub(crate) fn rgb(ir: &Ir, name: &str) -> Result<[u64; 3], Refusal> {
    let color = ir.obj(name, "ui::Color")?;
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
    Ok(rgb)
}

/// A font size of `units` logical pixels in rem, a sixteenth each, so that
/// it follows the reader's own font size: 14 is `0.875rem`.
fn rem(units: u64) -> String {
    let tenths = units * 625;
    let (whole, part) = (tenths / 10000, tenths % 10000);
    if part == 0 {
        format!("{whole}rem")
    } else {
        let part = format!("{part:04}");
        format!("{whole}.{}rem", part.trim_end_matches('0'))
    }
}

/// The decimal `field` of the token as written, `1.45`, its canonical
/// numeral without a point when it is whole.
fn decimal(t: &Obj, name: &str, field: &str) -> Result<String, Refusal> {
    let numeral = t.req_member(field)?;
    let (whole, part) = numeral.split_once('.').unwrap_or((numeral, "0"));
    let digits = |s: &str| !s.is_empty() && s.bytes().all(|b| b.is_ascii_digit());
    if !digits(whole) || !digits(part) {
        return Err(t.invalid(format!(
            "the token `{name}` holds `{numeral}`, no decimal numeral"
        )));
    }
    let part = part.trim_end_matches('0');
    if whole.parse::<u64>().map_or(true, |w| w > MAX_UNITS) {
        return Err(t.invalid(format!(
            "the token `{name}` holds {numeral}, above {MAX_UNITS}"
        )));
    }
    Ok(if part.is_empty() {
        whole.to_string()
    } else {
        format!("{whole}.{part}")
    })
}

/// A font stack: families joined by `, `, a generic family as its keyword
/// and any other quoted, its name of letters, digits, spaces and `-`.
fn face(t: &Obj, name: &str, stack: &str) -> Result<String, Refusal> {
    let mut out = Vec::new();
    for family in stack.split(", ") {
        if GENERIC_FAMILIES.contains(&family) {
            out.push(family.to_string());
            continue;
        }
        let plain = family
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b' ' || b == b'-');
        if family.is_empty() || !plain || family.starts_with(' ') || family.ends_with(' ') {
            return Err(t.invalid(format!(
                "the face `{name}` names the family `{family}`: a family is a generic one \
                 (system-ui, sans-serif, ...) or a name of letters, digits, spaces and `-`, \
                 the families joined by `, `"
            )));
        }
        out.push(format!("\"{family}\""));
    }
    Ok(out.join(", "))
}

/// The tokens of the theme `theme`, one per name.
pub(crate) fn tokens(ir: &Ir, theme: &Obj) -> Result<Tokens, Refusal> {
    let mut tokens: Vec<Token> = Vec::new();
    for t in theme.references("tokens")? {
        let t = token(ir, &ir.obj(t, "ui::Token")?)?;
        if tokens.iter().any(|o| o.name == t.name) {
            return Err(theme.invalid(format!("a second token `{}`", t.name)));
        }
        tokens.push(t);
    }
    Ok(Tokens {
        scheme: theme.member("scheme")?.unwrap_or("Light").to_lowercase(),
        tokens,
    })
}

/// The theme of the page and, when the model has one, the theme of the same
/// name for the other scheme, which names the same tokens and gives those
/// of the geometry, the type and the motion the same values.
pub(crate) fn themes(ir: &Ir, theme: &str) -> Result<Vec<Tokens>, Refusal> {
    let main = ir.obj(theme, "ui::Theme")?;
    let name = main.req_text("name")?;
    let scheme = main.member("scheme")?.unwrap_or("Light");
    let first = tokens(ir, &main)?;
    let mut out = Vec::new();
    for other in ir.of_type("ui::Theme") {
        if other.name() != main.name()
            && other.req_text("name")? == name
            && other.member("scheme")?.unwrap_or("Light") != scheme
        {
            let second = tokens(ir, &other)?;
            same_geometry(&first, &second, name, &other)?;
            out.push(second);
            break;
        }
    }
    out.insert(0, first);
    Ok(out)
}

/// The two modes of one theme name the same tokens, and those of every kind
/// but Color and Elevation hold one value in both.
fn same_geometry(a: &Tokens, b: &Tokens, name: &str, at: &Obj) -> Result<(), Refusal> {
    for t in &a.tokens {
        match b.tokens.iter().find(|o| o.name == t.name) {
            None => {
                return Err(at.invalid(format!(
                    "the {} mode of the theme `{name}` lacks the token `{}` of its {} mode",
                    b.scheme, t.name, a.scheme
                )));
            }
            Some(o) if o.kind != t.kind || (!t.per_mode() && o.css != t.css) => {
                return Err(at.invalid(format!(
                    "the token `{}` of the theme `{name}` is `{}` in its {} mode and `{}` in its \
                     {} mode: both modes share their geometry, type and motion",
                    t.name, t.css, a.scheme, o.css, b.scheme
                )));
            }
            Some(_) => {}
        }
    }
    if let Some(t) = b
        .tokens
        .iter()
        .find(|t| !a.tokens.iter().any(|o| o.name == t.name))
    {
        return Err(at.invalid(format!(
            "the {} mode of the theme `{name}` lacks the token `{}` of its {} mode",
            a.scheme, t.name, b.scheme
        )));
    }
    Ok(())
}

fn block<'t>(tokens: impl Iterator<Item = &'t Token>, indent: &str, out: &mut String) {
    for t in tokens {
        out.push_str(&format!("{indent}--ui-{}: {};\n", t.name, t.css));
    }
}

/// `app.css`: the tokens of `themes` (the first by default; of the second
/// for its scheme by `prefers-color-scheme`, those a mode may change), a
/// motion of 0 ms for a reader who prefers reduced motion, then `fixed`.
pub(crate) fn app_css(themes: &[Tokens], fixed: &str) -> String {
    let mut out = String::from(
        "/* Written by the writer ui-web from the tokens of the page's theme. */\n\n:root {\n",
    );
    let schemes: Vec<&str> = themes.iter().map(|t| t.scheme.as_str()).collect();
    out.push_str(&format!("  color-scheme: {};\n", schemes.join(" ")));
    block(themes[0].tokens.iter(), "  ", &mut out);
    out.push_str("}\n");
    for t in &themes[1..] {
        out.push_str(&format!(
            "\n@media (prefers-color-scheme: {}) {{\n  :root {{\n",
            t.scheme
        ));
        block(t.tokens.iter().filter(|t| t.per_mode()), "    ", &mut out);
        out.push_str("  }\n}\n");
    }
    let motions: Vec<&Token> = themes[0]
        .tokens
        .iter()
        .filter(|t| t.kind == "Motion")
        .collect();
    if !motions.is_empty() {
        out.push_str("\n@media (prefers-reduced-motion: reduce) {\n  :root {\n");
        for t in motions {
            out.push_str(&format!("    --ui-{}: 0ms;\n", t.name));
        }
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

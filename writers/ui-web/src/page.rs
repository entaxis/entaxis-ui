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

/// The longest measure of the layout (the least width of a column of
/// cards, the width of a description list's names), in logical pixels.
const MAX_MEASURE: u64 = 2048;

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
    /// A color's channels.
    pub(crate) rgb: Option<[u64; 3]>,
    /// The field of its value, of the forms of its kind (`units`, `face`).
    form: &'static str,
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

impl Tokens {
    /// The color scheme of the theme, `light` or `dark`.
    pub(crate) fn scheme(&self) -> &str {
        &self.scheme
    }

    /// Whether a face of the tokens names the family `family`.
    pub(crate) fn names_family(&self, family: &str) -> bool {
        let quoted = format!("\"{family}\"");
        self.tokens
            .iter()
            .filter(|t| t.form == "face")
            .any(|t| t.css.split(", ").any(|f| f == quoted))
    }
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
    let holds = |allowed: &[&[&str]]| allowed.contains(&given.as_slice());
    let form = match kind {
        "Color" => "a color (`color`)",
        "Spacing" | "Radius" | "Border" | "Measure" => "a length (`units`)",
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
        "Spacing" | "Radius" | "Border" | "Measure" => holds(&[&["units"]]),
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
        "Measure" => format!("{}px", units(MAX_MEASURE)?),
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
    let rgb = match kind {
        "Color" => Some(rgb(ir, t.req_reference("color")?)?),
        _ => None,
    };
    let form = match kind {
        "Elevation" => "units",
        _ => fields
            .iter()
            .copied()
            .find(|f| *f == given[0])
            .expect("a field of the token"),
    };
    Ok(Token {
        name: name.to_string(),
        kind: kind.to_string(),
        css,
        rgb,
        form,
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

/// Whether `family` names a font's family: letters, digits, spaces and `-`,
/// and no generic family.
pub(crate) fn family_name(family: &str) -> bool {
    !family.is_empty()
        && !GENERIC_FAMILIES.contains(&family)
        && !family.starts_with(' ')
        && !family.ends_with(' ')
        && family
            .bytes()
            .all(|b| b.is_ascii_alphanumeric() || b == b' ' || b == b'-')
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
        if !family_name(family) {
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

/// The theme of the other mode of `main`, whose name is `name` and whose scheme
/// is `scheme`: the one it names (`other`), else the one of its name among the
/// declarations of the model. A project on an installed package holds the
/// declarations its pages refer to alone, so there only the first way finds it.
fn other_mode<'m, 'i>(
    ir: &'i Ir<'m>,
    main: &Obj<'m, 'i>,
    name: &str,
    scheme: &str,
) -> Result<Option<Obj<'m, 'i>>, Refusal> {
    let scheme_of = |o: &Obj| Ok(o.member("scheme")?.unwrap_or("Light").to_string());
    if let Some(other) = main.reference("other")? {
        let o = ir.obj(other, "ui::Theme")?;
        let named = o.req_text("name")?;
        let why = if named != name {
            format!("has another name, `{named}`")
        } else if scheme_of(&o)? == scheme {
            format!("is of the {} mode too", scheme.to_lowercase())
        } else {
            return Ok(Some(o));
        };
        return Err(main.invalid(format!(
            "`{other}` is no other mode of the theme `{name}`: it {why}"
        )));
    }
    for o in ir.of_type("ui::Theme") {
        if o.name() != main.name() && o.req_text("name")? == name && scheme_of(&o)? != scheme {
            return Ok(Some(o));
        }
    }
    Ok(None)
}

/// The themes `app.css` writes for a page of the theme `theme` in the mode
/// `mode` (`ui::ThemeMode`, records/console-design.md D86): in the mode
/// System, the page's theme by default and the theme of its other mode, which
/// the reader's preferred color scheme selects; in the mode Light or Dark, the
/// theme of that scheme alone. A mode without a theme is refused by name. Each
/// theme holds every token `style` reads and meets the contrast floor; two modes
/// name the same tokens and give those of the geometry, the type and the motion
/// the same values.
pub(crate) fn themes(
    ir: &Ir,
    theme: &str,
    mode: &str,
    style: &str,
    overlay: Option<&Layer>,
) -> Result<Vec<Tokens>, Refusal> {
    let main = ir.obj(theme, "ui::Theme")?;
    let name = main.req_text("name")?;
    let scheme = main.member("scheme")?.unwrap_or("Light");
    let other = other_mode(ir, &main, name, scheme)?;
    let mut first = tokens(ir, &main)?;
    let mut second = match &other {
        Some(o) => {
            let second = tokens(ir, o)?;
            same_geometry(&first, &second, name, o)?;
            Some(second)
        }
        None => None,
    };
    let mode = match overlay {
        Some(layer) => {
            layer.lay(&mut first, name)?;
            if let Some(second) = &mut second {
                layer.lay(second, name)?;
            }
            layer.mode.as_deref().unwrap_or(mode)
        }
        None => mode,
    };
    let chosen: Vec<(Tokens, &Obj)> = match (mode, second) {
        ("System", Some(second)) => {
            vec![(first, &main), (second, other.as_ref().expect("its theme"))]
        }
        ("System", None) => {
            return Err(main.invalid(format!(
                "the mode System: the theme `{name}` names no theme of its {} mode (`other`), and \
                 a page of this mode shows both",
                if scheme == "Dark" { "light" } else { "dark" }
            )));
        }
        (m, _) if m == scheme => vec![(first, &main)],
        ("Light" | "Dark", Some(second)) => vec![(second, other.as_ref().expect("its theme"))],
        (m @ ("Light" | "Dark"), None) => {
            return Err(main.invalid(format!(
                "the mode {m}: the theme `{name}` has no {} mode",
                m.to_lowercase()
            )));
        }
        (m, _) => return Err(main.invalid(format!("the mode {m} is no ThemeMode"))),
    };
    let read = read_tokens(style);
    let mut out = Vec::new();
    for (t, at) in chosen {
        if let Some(missing) = read
            .iter()
            .find(|r| !t.tokens.iter().any(|o| o.name == **r))
        {
            return Err(at.invalid(format!(
                "the {} mode of the theme `{name}` lacks the token `{missing}`, which the style \
                 sheet reads",
                t.scheme
            )));
        }
        contrast(&t, name, at)?;
        out.push(t);
    }
    Ok(out)
}

/// The names of the tokens `style` reads, `var(--ui-<name>)`.
pub(crate) fn read_tokens(style: &str) -> Vec<&str> {
    let mut out: Vec<&str> = Vec::new();
    let mut rest = style;
    while let Some(at) = rest.find("var(--ui-") {
        rest = &rest[at + "var(--ui-".len()..];
        let end = rest
            .find(|c: char| !(c.is_ascii_alphanumeric() || c == '-'))
            .unwrap_or(rest.len());
        if !out.contains(&&rest[..end]) {
            out.push(&rest[..end]);
        }
    }
    out
}

/// The pairs of a foreground and a background color whose contrast the
/// writer holds to a floor: text on its ground at 4.5:1 (WCAG 2.2 1.4.3; the
/// first five are 0.6.x kit_palette's), and the focus ring and a control's
/// outline on their ground at 3:1 (1.4.11); a decorative line has no floor
/// (records/console-design.md D103); a code editor's line numbers and its
/// code on the grounds of its marked ranges at 4.5:1, and the tones of its
/// markers, graphics, on the grounds they are drawn on at 3:1, but the
/// warning's, the text of the note of a change under a draft, at 4.5:1 on
/// the canvas and the panel (D132, D136). The marks of a chart, its
/// parts by tone, are graphics too, at 3:1 on the panel (D181). The texts of a
/// figure, its number, unit and label and its trend in each tone, stand on the
/// line of its past at 4.5:1 (D219): the line itself has no floor, as its
/// text says what it shows. A pair is checked when the theme
/// holds both tokens. Each color of a highlight class, `syntax-<class>`, is
/// held as code's ink is ([`SYNTAX_GROUNDS`], D135).
const CONTRAST: [(&str, &str, f64); 52] = [
    ("ink", "background", 4.5),
    ("ink", "surface", 4.5),
    ("accent", "background", 4.5),
    ("accent", "surface", 4.5),
    ("on-accent", "accent", 4.5),
    ("on-accent", "accent-hover", 4.5),
    ("muted", "background", 4.5),
    ("muted", "surface", 4.5),
    ("ink", "control", 4.5),
    ("ink", "control-hover", 4.5),
    ("muted", "control", 4.5),
    ("link", "background", 4.5),
    ("link", "surface", 4.5),
    ("code-ink", "code-surface", 4.5),
    ("error", "background", 4.5),
    ("error", "surface", 4.5),
    ("ok", "ok-surface", 4.5),
    ("warn", "warn-surface", 4.5),
    ("info", "info-surface", 4.5),
    ("error", "error-surface", 4.5),
    ("ok", "surface", 4.5),
    ("warn", "surface", 4.5),
    ("info", "surface", 4.5),
    ("focus", "background", 3.0),
    ("focus", "surface", 3.0),
    ("control-line", "background", 3.0),
    ("control-line", "surface", 3.0),
    ("muted", "code-surface", 4.5),
    ("code-ink", "editor-error-ground", 4.5),
    ("code-ink", "editor-warning-ground", 4.5),
    ("code-ink", "editor-note-ground", 4.5),
    ("error", "code-surface", 3.0),
    ("error", "editor-error-ground", 3.0),
    ("editor-warning", "background", 4.5),
    ("editor-warning", "surface", 4.5),
    ("editor-warning", "code-surface", 3.0),
    ("editor-warning", "editor-warning-ground", 3.0),
    ("editor-note", "background", 3.0),
    ("editor-note", "surface", 3.0),
    ("editor-note", "code-surface", 3.0),
    ("editor-note", "editor-note-ground", 3.0),
    ("mark-ok", "surface", 3.0),
    ("mark-info", "surface", 3.0),
    ("mark-warn", "surface", 3.0),
    ("mark-error", "surface", 3.0),
    ("mark-neutral", "surface", 3.0),
    ("ink", "figure-line", 4.5),
    ("muted", "figure-line", 4.5),
    ("ok", "figure-line", 4.5),
    ("info", "figure-line", 4.5),
    ("warn", "figure-line", 4.5),
    ("error", "figure-line", 4.5),
];

/// The grounds of code, on which each color of a highlight class
/// (`syntax-<class>`) is text at 4.5:1 (records/console-design.md D135): the
/// code's own and those of its marked ranges.
const SYNTAX_GROUNDS: [&str; 4] = [
    "code-surface",
    "editor-error-ground",
    "editor-warning-ground",
    "editor-note-ground",
];

/// The relative luminance of an sRGB color (WCAG 2.2).
fn luminance([r, g, b]: [u64; 3]) -> f64 {
    let linear = |c: u64| {
        let c = c as f64 / 255.0;
        if c <= 0.04045 {
            c / 12.92
        } else {
            ((c + 0.055) / 1.055).powf(2.4)
        }
    };
    0.2126 * linear(r) + 0.7152 * linear(g) + 0.0722 * linear(b)
}

/// The contrast ratio of two colors, from 1 to 21.
pub(crate) fn ratio(a: [u64; 3], b: [u64; 3]) -> f64 {
    let (la, lb) = (luminance(a), luminance(b));
    (la.max(lb) + 0.05) / (la.min(lb) + 0.05)
}

/// Every pair of [`CONTRAST`] the theme holds meets its floor (the open rule
/// `contrastHolds` of `ui::Theme`, decided for the themes a page takes).
fn contrast(t: &Tokens, name: &str, at: &Obj) -> Result<(), Refusal> {
    let rgb_of = |token: &str| {
        t.tokens
            .iter()
            .find(|o| o.name == token)
            .and_then(|o| o.rgb)
    };
    let syntax = t
        .tokens
        .iter()
        .filter(|o| o.name.starts_with("syntax-"))
        .flat_map(|o| SYNTAX_GROUNDS.map(|g| (o.name.as_str(), g, 4.5)));
    for (fg, bg, floor) in CONTRAST.into_iter().chain(syntax) {
        if let (Some(f), Some(b)) = (rgb_of(fg), rgb_of(bg)) {
            let r = ratio(f, b);
            if r < floor {
                return Err(at.invalid(format!(
                    "the {} mode of the theme `{name}` sets `{fg}` on `{bg}` at a contrast of \
                     {:.2}:1, below {floor:.1}:1",
                    t.scheme,
                    (r * 100.0).floor() / 100.0
                )));
            }
        }
    }
    Ok(())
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

/// A branding overlay (`ui::Overlay`, records/console-design.md D99): the
/// tokens it lays over both modes of the page's theme and over each, and the
/// mode it sets.
pub(crate) struct Layer {
    tokens: Vec<Token>,
    light: Vec<Token>,
    dark: Vec<Token>,
    mode: Option<String>,
    /// A refusal at the overlay, whose message names it.
    at: Refusal,
}

/// What a token's form is, said in a refusal.
fn form_name(form: &str) -> &'static str {
    match form {
        "color" => "a color (`color`)",
        "units" => "a length (`units`)",
        "face" => "a face (`face`)",
        "weight" => "a weight (`weight`)",
        "leading" => "a line height (`leading`)",
        "tracking" => "letter spacing (`tracking`)",
        _ => "a duration (`duration`)",
    }
}

impl Layer {
    /// The overlay `o`: its tokens, each checked as a theme's is; a token
    /// `light` or `dark` lays over one mode is a color or an elevation, and
    /// none lies over both modes and over one too.
    pub(crate) fn read(ir: &Ir, o: &Obj) -> Result<Layer, Refusal> {
        let list = |field: &str| -> Result<Vec<Token>, Refusal> {
            o.references(field)?
                .into_iter()
                .map(|t| token(ir, &ir.obj(t, "ui::Token")?))
                .collect()
        };
        let (tokens, light, dark) = (list("tokens")?, list("light")?, list("dark")?);
        for (field, one) in [("light", &light), ("dark", &dark)] {
            for t in one {
                if !t.per_mode() {
                    return Err(o.invalid(format!(
                        "the token `{}` of kind {} lies over the {field} mode alone: the modes \
                         share their geometry, type and motion, so it lies in `tokens`",
                        t.name, t.kind
                    )));
                }
                if tokens.iter().any(|b| b.name == t.name) {
                    return Err(o.invalid(format!(
                        "the token `{}` lies over both modes (`tokens`) and over the {field} mode",
                        t.name
                    )));
                }
            }
        }
        Ok(Layer {
            tokens,
            light,
            dark,
            mode: o.member("mode")?.map(str::to_string),
            at: o.invalid(""),
        })
    }

    fn refuse(&self, what: String) -> Refusal {
        Refusal {
            message: format!("{}{what}", self.at.message),
            ..self.at.clone()
        }
    }

    /// The tokens of one mode of the theme `theme` with the overlay's laid
    /// over them: each names a token of the theme, of its kind and form.
    fn lay(&self, base: &mut Tokens, theme: &str) -> Result<(), Refusal> {
        let one = if base.scheme == "light" {
            &self.light
        } else {
            &self.dark
        };
        for t in self.tokens.iter().chain(one) {
            let Some(b) = base.tokens.iter_mut().find(|b| b.name == t.name) else {
                return Err(self.refuse(format!(
                    "the token `{}` is no token of the theme `{theme}`",
                    t.name
                )));
            };
            if b.kind != t.kind {
                return Err(self.refuse(format!(
                    "the token `{}` is a {} token of the theme `{theme}`; the overlay gives a {}",
                    t.name, b.kind, t.kind
                )));
            }
            if b.form != t.form {
                return Err(self.refuse(format!(
                    "the token `{}` of the theme `{theme}` holds {}; the overlay gives {}",
                    t.name,
                    form_name(b.form),
                    form_name(t.form)
                )));
            }
            *b = t.clone();
        }
        Ok(())
    }
}

fn block<'t>(tokens: impl Iterator<Item = &'t Token>, indent: &str, out: &mut String) {
    for t in tokens {
        out.push_str(&format!("{indent}--ui-{}: {};\n", t.name, t.css));
    }
}

/// `app.css`: the rules `fonts` of the overlay's font files
/// (records/console-design.md D194), the tokens of `themes` (the first by
/// default; of the second for its scheme by `prefers-color-scheme`, those a
/// mode may change), a motion of 0 ms for a reader who prefers reduced
/// motion, then `fixed`, its media queries with the values of the tokens
/// they read ([`media_values`]).
pub(crate) fn app_css(themes: &[Tokens], fonts: &str, fixed: &str) -> String {
    let mut out = format!(
        "/* Written by the writer ui-web from the tokens of the page's theme. */\n\n{fonts}:root \
         {{\n"
    );
    let schemes: Vec<&str> = themes.iter().map(|t| t.scheme.as_str()).collect();
    let first = themes[0].scheme.as_str();
    let toggle = themes.len() > 1;
    out.push_str(&format!("  color-scheme: {};\n", schemes.join(" ")));
    block(themes[0].tokens.iter(), "  ", &mut out);
    out.push_str("}\n");
    for t in &themes[1..] {
        let selector = if toggle {
            format!(":root:not([data-theme=\"{first}\"])")
        } else {
            ":root".to_string()
        };
        out.push_str(&format!(
            "\n@media (prefers-color-scheme: {}) {{\n  {selector} {{\n",
            t.scheme
        ));
        block(t.tokens.iter().filter(|t| t.per_mode()), "    ", &mut out);
        out.push_str("  }\n}\n");
    }
    if toggle {
        for t in themes {
            out.push_str(&format!(
                "\n:root[data-theme=\"{}\"] {{\n  color-scheme: {};\n",
                t.scheme, t.scheme
            ));
            block(t.tokens.iter().filter(|t| t.per_mode()), "  ", &mut out);
            out.push_str("}\n");
        }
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
    out.push_str(&media_values(fixed, &themes[0].tokens));
    out
}

/// `style` with the value of each token an `@media` query reads in the
/// query, which knows no custom property (Media Queries 5 §2.1, §3): the
/// measures and the other lengths, the same in every mode of a theme
/// (records/console-design.md D184).
fn media_values(style: &str, tokens: &[Token]) -> String {
    let mut out = String::with_capacity(style.len());
    let mut rest = style;
    while let Some(at) = rest.find("\n@media ") {
        let end = at + rest[at..].find('{').expect("the block of a media query");
        let mut query = rest[at..end].to_string();
        for name in read_tokens(&rest[at..end]) {
            let token = tokens
                .iter()
                .find(|t| t.name == name)
                .expect("a theme holds each token the style sheet reads");
            query = query.replace(&format!("var(--ui-{name})"), &token.css);
        }
        out.push_str(&rest[..at]);
        out.push_str(&query);
        rest = &rest[end..];
    }
    out.push_str(rest);
    out
}

/// Where a page takes its style sheet and its runtime from: `app.css` and
/// `app.js` in the site's root directory, `root` up from the page's
/// directory (`""` or `../` once per directory), or their texts inline in
/// the page, a single file (records/console-design.md D104).
pub(crate) enum Assets<'a> {
    Linked { root: &'a str },
    Inline { css: &'a str, js: &'a str },
}

/// Whether `text` may stand inside the raw text element `tag` (`style`,
/// `script`) of a page as it is: it holds neither the element's end tag nor,
/// in a script, the start of a comment or of another script, which would
/// change how the browser reads it (HTML, script data states).
pub(crate) fn inline_safe(text: &str, tag: &str) -> bool {
    let lower = text.to_ascii_lowercase();
    !lower.contains(&format!("</{tag}"))
        && (tag != "script" || !(lower.contains("<!--") || lower.contains("<script")))
}

/// What a page's head says of the page beside its style sheet and its
/// runtime: its title, its language, on the page's root element, and the
/// icon an overlay gives it (records/console-design.md D194).
pub(crate) struct Head<'a> {
    pub(crate) title: &'a str,
    pub(crate) language: Option<&'a str>,
    pub(crate) icon: Option<&'a Icon>,
    /// Whether the page holds a Stage, whose frame goes to no address
    /// (records/console-design.md D236).
    pub(crate) stage: bool,
}

/// `index.html`: the page's `about`, the style sheet, the runtime, the
/// page's HTML `body` in `<main>`, or in a `<div>` when it holds its own Main (`main`,
/// records/console-design.md D106), and the live program, whose JSON is kept
/// inert inside its script element. `assets` says whether the style sheet
/// and the runtime are linked or inline; the caller holds an inline text to
/// [`inline_safe`]. `brand`, of an overlay, puts its banner above the
/// page's content, outside the page's own landmarks; its logo lies in the
/// site's root directory, or a single file holds it as a data URL
/// (records/console-design.md D104, D161).
pub(crate) fn index_html(
    about: &Head,
    body: &str,
    main: bool,
    live: &str,
    assets: &Assets,
    brand: Option<&Brand>,
) -> String {
    let element = if main { "div" } else { "main" };
    let json = live.replace('<', "\\u003c");
    let (head, root) = match assets {
        Assets::Linked { root } => (
            format!(
                "<link rel=\"stylesheet\" href=\"{root}app.css\">\n<script type=\"module\" \
                 src=\"{root}app.js\"></script>"
            ),
            *root,
        ),
        Assets::Inline { css, js } => (
            format!("<style>\n{css}</style>\n<script type=\"module\">\n{js}</script>"),
            "",
        ),
    };
    let header = brand.map(|b| b.header(root)).unwrap_or_default();
    let lang = about
        .language
        .map(|s| format!(" lang=\"{}\"", escape(s)))
        .unwrap_or_default();
    let icon = about.icon.map(|i| i.link(root)).unwrap_or_default();
    let policy = if about.stage {
        format!(
            "<meta http-equiv=\"Content-Security-Policy\" content=\"{}\">\n",
            crate::stage::PAGE_POLICY
        )
    } else {
        String::new()
    };
    format!(
        "<!doctype html>\n<html{lang}>\n<head>\n<meta charset=\"utf-8\">\n{policy}<meta name=\"viewport\" \
         content=\"width=device-width, initial-scale=1\">\n<title>{}</title>\n{icon}{head}\n</head>\n\
         <body>\n{header}<{element} id=\"ui-root\">{body}</{element}>\n<script type=\"application/json\" \
         id=\"ui-live\">{json}</script>\n</body>\n</html>\n",
        escape(about.title)
    )
}

/// The brand an overlay names: its name and, when it has one, its logo.
pub(crate) struct Brand {
    pub(crate) name: String,
    pub(crate) logo: Option<Source>,
}

/// The icon an overlay gives a page: its media type and its picture.
pub(crate) struct Icon {
    pub(crate) media: &'static str,
    pub(crate) source: Source,
}

impl Icon {
    /// The link of a page's head to its icon.
    fn link(&self, root: &str) -> String {
        format!(
            "<link rel=\"icon\" href=\"{}\" type=\"{}\">\n",
            self.source.address(root),
            self.media
        )
    }
}

/// Where a picture of an overlay comes from (records/console-design.md
/// D161): its file beside the pages, by its path from the site's root
/// directory, or in a single file the data URL of its bytes.
pub(crate) enum Source {
    File(String),
    Data(String),
}

impl Source {
    /// Its address in a page whose way up to the site's root is `root`.
    fn address(&self, root: &str) -> String {
        match self {
            Source::File(file) => format!("{root}{}", escape(file)),
            Source::Data(url) => url.clone(),
        }
    }
}

impl Brand {
    /// The page's banner above its content: the logo, decorative beside the
    /// name it shows, and the name.
    fn header(&self, root: &str) -> String {
        let logo = match &self.logo {
            Some(l) => format!(
                "<img class=\"ui-brand-logo\" src=\"{}\" alt=\"\">",
                l.address(root)
            ),
            None => String::new(),
        };
        format!(
            "<header class=\"ui-brand\">{logo}<span class=\"ui-brand-name\">{}</span></header>\n",
            escape(&self.name)
        )
    }
}

#[cfg(test)]
mod tests {
    use super::inline_safe;

    #[test]
    fn inline_content_escapes_markup() {
        assert!(inline_safe(crate::RUNTIME, "script"));
        assert!(inline_safe(crate::STYLE, "style"));
        assert!(inline_safe("a < b && c > d; x = \"<div>\"", "script"));
        for (text, tag) in [
            ("x = \"</script>\"", "script"),
            ("x = \"</SCRIPT \"", "script"),
            ("// <!-- old", "script"),
            ("y = \"<Script>\"", "script"),
            ("a { } </style>", "style"),
            ("a { } </STYLE", "style"),
        ] {
            assert!(!inline_safe(text, tag), "{text}");
        }
    }
}

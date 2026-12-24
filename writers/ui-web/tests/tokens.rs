//! The tokens of the IR are the only source of a page's look
//! (records/console-design.md D85): the fixed style sheet
//! `runtime/app.css` and `runtime/site.css` holds no literal color, size,
//! radius, weight, line height, opacity or duration, only the custom
//! properties `--ui-<name>`
//! the writer writes from the page's theme, and each property it reads is a
//! token of the kit's theme; the written `app.css` holds literals only in
//! its token blocks, above the fixed style sheet. A token whose value does
//! not fit its kind is refused by name.

use std::collections::BTreeSet;
mod common;

use std::path::{Path, PathBuf};

use spec_check::{SourceFile, check_sources};
use spec_model::Model;
use spec_protocol::WrittenFile;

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

/// The checked model of the console over the synthetic service, each text
/// through `edit` (name, text), or the errors of its check.
fn console(edit: &dyn Fn(&str, String) -> String) -> Result<Model, Vec<String>> {
    let mut names = spec_files("writers/fixtures/model-01");
    names.extend(spec_files("writers/fixtures/console"));
    names.push("writers/fixtures/console-01/page.spec".into());
    names.push("writers/fixtures/console-01/console.spec".into());
    names.extend(spec_files("writers/fixtures/kit"));
    names.push("writers/fixtures/console-kinds/kinds.spec".into());
    let sources: Vec<SourceFile> = names
        .into_iter()
        .map(|name| SourceFile {
            text: edit(&name, text(&name)),
            name,
        })
        .collect();
    let checked = check_sources(&sources);
    let errors: Vec<String> = checked
        .diagnostics
        .iter()
        .filter(|d| d.is_error())
        .map(|d| format!("{}: {}", d.code, d.message))
        .collect();
    if errors.is_empty() {
        Ok(checked.model.expect("a model"))
    } else {
        Err(errors)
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

fn app_css() -> String {
    let m = console(&|_, t| t).unwrap_or_else(|e| panic!("{e:#?}"));
    let files = ui_web::render_with(&m, &on_kinds())
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    file(&files, "app.css").to_string()
}

/// `css` without its comments.
fn uncommented(css: &str) -> String {
    let mut out = String::new();
    let mut rest = css;
    while let Some(at) = rest.find("/*") {
        out.push_str(&rest[..at]);
        let end = rest[at..].find("*/").expect("a closed comment");
        rest = &rest[at + end + 2..];
    }
    out.push_str(rest);
    out
}

/// The declarations of the rules of `css`, those of an at-rule's block
/// among them, each its property and value.
fn declarations(css: &str) -> Vec<(String, String)> {
    let mut out = Vec::new();
    for rule in uncommented(css).split('}') {
        let Some((_, body)) = rule.rsplit_once('{') else {
            continue;
        };
        for d in body.split(';') {
            let d = d.trim();
            if d.is_empty() {
                continue;
            }
            let (p, v) = d
                .split_once(':')
                .unwrap_or_else(|| panic!("no declaration: {d}"));
            out.push((p.trim().to_string(), v.trim().to_string()));
        }
    }
    out
}

/// The CSS named colors (CSS Color 4 §6.1), `transparent` and
/// `currentcolor` aside, which name no color of their own.
const NAMED_COLORS: [&str; 148] = [
    "aliceblue",
    "antiquewhite",
    "aqua",
    "aquamarine",
    "azure",
    "beige",
    "bisque",
    "black",
    "blanchedalmond",
    "blue",
    "blueviolet",
    "brown",
    "burlywood",
    "cadetblue",
    "chartreuse",
    "chocolate",
    "coral",
    "cornflowerblue",
    "cornsilk",
    "crimson",
    "cyan",
    "darkblue",
    "darkcyan",
    "darkgoldenrod",
    "darkgray",
    "darkgreen",
    "darkgrey",
    "darkkhaki",
    "darkmagenta",
    "darkolivegreen",
    "darkorange",
    "darkorchid",
    "darkred",
    "darksalmon",
    "darkseagreen",
    "darkslateblue",
    "darkslategray",
    "darkslategrey",
    "darkturquoise",
    "darkviolet",
    "deeppink",
    "deepskyblue",
    "dimgray",
    "dimgrey",
    "dodgerblue",
    "firebrick",
    "floralwhite",
    "forestgreen",
    "fuchsia",
    "gainsboro",
    "ghostwhite",
    "gold",
    "goldenrod",
    "gray",
    "green",
    "greenyellow",
    "grey",
    "honeydew",
    "hotpink",
    "indianred",
    "indigo",
    "ivory",
    "khaki",
    "lavender",
    "lavenderblush",
    "lawngreen",
    "lemonchiffon",
    "lightblue",
    "lightcoral",
    "lightcyan",
    "lightgoldenrodyellow",
    "lightgray",
    "lightgreen",
    "lightgrey",
    "lightpink",
    "lightsalmon",
    "lightseagreen",
    "lightskyblue",
    "lightslategray",
    "lightslategrey",
    "lightsteelblue",
    "lightyellow",
    "lime",
    "limegreen",
    "linen",
    "magenta",
    "maroon",
    "mediumaquamarine",
    "mediumblue",
    "mediumorchid",
    "mediumpurple",
    "mediumseagreen",
    "mediumslateblue",
    "mediumspringgreen",
    "mediumturquoise",
    "mediumvioletred",
    "midnightblue",
    "mintcream",
    "mistyrose",
    "moccasin",
    "navajowhite",
    "navy",
    "oldlace",
    "olive",
    "olivedrab",
    "orange",
    "orangered",
    "orchid",
    "palegoldenrod",
    "palegreen",
    "paleturquoise",
    "palevioletred",
    "papayawhip",
    "peachpuff",
    "peru",
    "pink",
    "plum",
    "powderblue",
    "purple",
    "rebeccapurple",
    "red",
    "rosybrown",
    "royalblue",
    "saddlebrown",
    "salmon",
    "sandybrown",
    "seagreen",
    "seashell",
    "sienna",
    "silver",
    "skyblue",
    "slateblue",
    "slategray",
    "slategrey",
    "snow",
    "springgreen",
    "steelblue",
    "tan",
    "teal",
    "thistle",
    "tomato",
    "turquoise",
    "violet",
    "wheat",
    "white",
    "whitesmoke",
    "yellow",
    "yellowgreen",
];

/// The color functions of CSS: each takes literal channels.
const COLOR_FUNCTIONS: [&str; 13] = [
    "rgb(",
    "rgba(",
    "hsl(",
    "hsla(",
    "hwb(",
    "lab(",
    "lch(",
    "oklab(",
    "oklch(",
    "color(",
    "color-mix(",
    "light-dark(",
    "contrast-color(",
];

fn ident(c: char) -> bool {
    c.is_ascii_alphanumeric() || c == '-' || c == '_'
}

/// The numbers of `value` outside identifiers (`--ui-space-2xs` holds
/// none), each with its sign and unit as written (`-1px`, `100%`, `0`).
fn numbers(value: &str) -> Vec<String> {
    let chars: Vec<char> = value.chars().collect();
    let mut out = Vec::new();
    let mut i = 0;
    while i < chars.len() {
        let c = chars[i];
        let starts = c.is_ascii_digit()
            || (c == '.' && chars.get(i + 1).is_some_and(|d| d.is_ascii_digit()));
        let before = if i == 0 { None } else { Some(chars[i - 1]) };
        let signed = before == Some('-') && (i < 2 || !ident(chars[i - 2])) && starts;
        let free = before.is_none_or(|b| !ident(b) || b == '-' && signed);
        if starts && free {
            let start = if signed { i - 1 } else { i };
            let mut j = i;
            while j < chars.len()
                && (chars[j].is_ascii_alphanumeric() || chars[j] == '.' || chars[j] == '%')
            {
                j += 1;
            }
            out.push(chars[start..j].iter().collect());
            i = j;
        } else if c == '-'
            && chars
                .get(i + 1)
                .is_some_and(|d| d.is_ascii_digit() || *d == '.')
            && before.is_none_or(|b| !ident(b))
        {
            // A sign: the number follows.
            i += 1;
        } else if ident(c) {
            while i < chars.len() && ident(chars[i]) {
                i += 1;
            }
        } else {
            i += 1;
        }
    }
    out
}

/// Whether the number `n` is a zero, with or without a unit.
fn zero(n: &str) -> bool {
    let digits: String = n
        .chars()
        .take_while(|c| c.is_ascii_digit() || *c == '.' || *c == '-')
        .collect();
    digits
        .trim_start_matches('-')
        .chars()
        .all(|c| c == '0' || c == '.')
}

/// The declarations of the fixed style sheet that hold a number of the
/// layout's own, which is no size, no color and no radius of the look
/// (records/console-design.md D182 to D184): the columns and rows of a hub,
/// the halves of a node its lines join, the columns of a split and of the
/// key figures on a site's page, the centered column of a site, the layer
/// of an open menu above what it covers, and of a table (D193) the height
/// that fits the window, the room of its head row and the layer of its head
/// above its first column, and the line behind the number of a figure (D234), which comes before the
/// number and takes no place in its row.
const LAYOUT: [(&str, &str); 27] = [
    (
        "grid-template-columns",
        "minmax(0, 1fr) auto minmax(0, 1fr)",
    ),
    ("grid-template-columns", "minmax(0, 1fr) minmax(0, 1fr)"),
    ("grid-template-columns", "minmax(0, 1fr)"),
    ("grid-template-columns", "minmax(0, 2fr) minmax(0, 1fr)"),
    ("grid-template-columns", "auto minmax(0, 1fr) auto auto"),
    (
        "grid-template-columns",
        "repeat(auto-fit, minmax(min(var(--ui-measure-key), 100%), 1fr))",
    ),
    ("grid-template-rows", "auto 1fr"),
    ("grid-row", "1"),
    ("grid-row", "2"),
    ("grid-row", "1 / 3"),
    ("grid-column", "1"),
    ("grid-column", "2"),
    ("grid-column", "3"),
    ("inset-block-start", "50%"),
    ("inset-block", "0 50%"),
    ("inset-block", "50% 0"),
    (
        "padding-inline",
        "max(var(--ui-space-xl), calc(50% - var(--ui-measure-page) / 2))",
    ),
    ("grid-area", "1 / 1"),
    ("grid-area", "2 / 1"),
    ("transform", "rotate(45deg)"),
    ("transform", "rotate(225deg)"),
    ("z-index", "1"),
    ("z-index", "2"),
    ("max-block-size", "calc(100dvh - 2 * var(--ui-space-xl))"),
    (
        "scroll-padding-block-start",
        "calc(var(--ui-text-small) + 2 * var(--ui-space-md))",
    ),
    ("order", "-1"),
    ("margin-inline-end", "calc(-100% - var(--ui-space-xs))"),
];

/// The literals of the declaration `property: value` that are a look's
/// value: a hex color, a color function, a named color, and a number other
/// than 0, but for the layout's own numbers, the order `1` of a tab's panel
/// after its tab, the growth `1` of a key figure into its row's free
/// space, the whole line of a tab's panel and of a figure's label and
/// trend (`flex-basis: 100%`), the
/// clipping of a visually hidden legend (`inset(50%)`), the columns of a
/// bar list, its label, its track taking the free space and its value
/// (`auto 1fr auto`), which each bar spans (`grid-column: 1 / -1`), the
/// far side of a box its lines start at (`inset-inline-start: 100%`), and
/// the whole line that caps a column of cards narrower than its measure
/// (`min(var(--ui-measure-card), 100%)`), and the declarations of
/// [`LAYOUT`], none of which is a size, a color or a radius of the look.
fn literals(property: &str, value: &str) -> Vec<String> {
    let mut found = Vec::new();
    let lower = value.to_ascii_lowercase();
    if let Some(at) = lower.find('#') {
        found.push(format!("the hex color {}", &value[at..]));
    }
    for f in COLOR_FUNCTIONS {
        if lower.contains(f) {
            found.push(format!("the color function {f}"));
        }
    }
    for word in lower.split(|c: char| !ident(c)) {
        if NAMED_COLORS.contains(&word) {
            found.push(format!("the named color {word}"));
        }
    }
    for n in numbers(value) {
        let layout = LAYOUT.contains(&(property, value))
            || (property == "order" && n == "1")
            || (matches!(property, "inset-inline-start" | "inset-inline-end") && n == "100%")
            || (property == "flex-grow" && n == "1")
            || (property == "flex-basis" && n == "100%")
            || (property == "clip-path" && n == "50%" && value == "inset(50%)")
            || (property == "grid-template-columns" && n == "1fr" && value == "auto 1fr auto")
            || (property == "grid-column" && value == "1 / -1")
            || (property == "grid-template-columns"
                && n == "100%"
                && value.contains("min(var(--ui-measure-card), 100%)"));
        if !zero(&n) && !layout {
            found.push(format!("the number {n}"));
        }
    }
    found
}

#[test]
fn the_scan_finds_every_kind_of_literal() {
    for (p, v) in [
        ("color", "#fff"),
        ("color", "rgb(1 2 3)"),
        (
            "background",
            "color-mix(in srgb, var(--ui-ink) 24%, var(--ui-surface))",
        ),
        ("border-color", "white"),
        ("padding", "0 0.25rem"),
        ("margin", "-1px"),
        ("font-weight", "600"),
        ("line-height", "1.5"),
        ("opacity", "0.6"),
        ("gap", "calc(var(--ui-space-md) / 2)"),
        ("transition", "color 120ms"),
        ("flex-basis", "50%"),
        ("order", "2"),
        ("grid-template-columns", "auto 2fr auto"),
        ("grid-column", "1 / 3"),
        ("z-index", "3"),
        ("inset-block-start", "25%"),
        ("grid-template-columns", "minmax(0, 3fr) minmax(0, 1fr)"),
        (
            "padding-inline",
            "max(24px, calc(50% - var(--ui-measure-page) / 2))",
        ),
        (
            "grid-template-columns",
            "repeat(auto-fill, minmax(min(18rem, 100%), auto))",
        ),
    ] {
        assert!(!literals(p, v).is_empty(), "{p}: {v}");
    }
    for (p, v) in [
        ("padding", "var(--ui-space-2xs) var(--ui-space-lg)"),
        ("margin", "0"),
        ("border", "var(--ui-border) solid var(--ui-line)"),
        ("opacity", "0"),
        ("order", "1"),
        ("flex-basis", "100%"),
        ("clip-path", "inset(50%)"),
        ("grid-template-columns", "auto 1fr auto"),
        ("grid-column", "1 / -1"),
        (
            "grid-template-columns",
            "repeat(auto-fill, minmax(min(var(--ui-measure-card), 100%), auto))",
        ),
        ("background", "transparent"),
        ("color", "currentcolor"),
    ] {
        assert_eq!(literals(p, v), Vec::<String>::new(), "{p}: {v}");
    }
}

/// The names of the custom properties `--ui-<name>` that `css` reads.
fn read_properties(css: &str) -> BTreeSet<String> {
    let mut out = BTreeSet::new();
    let mut rest = css;
    while let Some(at) = rest.find("var(--ui-") {
        rest = &rest[at + "var(--ui-".len()..];
        let name: String = rest.chars().take_while(|c| ident(*c)).collect();
        out.insert(name);
    }
    out
}

/// The token blocks above the fixed style sheet: rules of `:root` that
/// declare `color-scheme` and the custom properties `--ui-<name>`, alone or
/// inside an `@media` rule of a preferred color scheme or of reduced
/// motion; the names each block declares.
fn token_blocks(head: &str) -> Vec<(String, BTreeSet<String>)> {
    let mut out = Vec::new();
    let mut rest = uncommented(head);
    loop {
        let r = rest.trim_start().to_string();
        if r.is_empty() {
            break;
        }
        let (media, body, tail) = if let Some(m) = r.strip_prefix("@media ") {
            let open = m.find('{').expect("a media block");
            let query = m[..open].trim().to_string();
            assert!(
                [
                    "(prefers-color-scheme: light)",
                    "(prefers-color-scheme: dark)",
                    "(prefers-reduced-motion: reduce)",
                ]
                .contains(&query.as_str()),
                "{query}"
            );
            let inner = m[open + 1..].trim_start();
            let inner = inner
                .strip_prefix(":root {")
                .expect(":root in the media block");
            let close = inner.find('}').expect("the end of :root");
            let after = inner[close + 1..].trim_start();
            let after = after.strip_prefix('}').expect("the end of the media block");
            (query, inner[..close].to_string(), after.to_string())
        } else {
            let inner = r.strip_prefix(":root {").expect("a :root block");
            let close = inner.find('}').expect("the end of :root");
            (
                String::new(),
                inner[..close].to_string(),
                inner[close + 1..].to_string(),
            )
        };
        let mut names = BTreeSet::new();
        for d in body.split(';').map(str::trim).filter(|d| !d.is_empty()) {
            let (p, _) = d.split_once(':').expect("a declaration");
            match p.trim().strip_prefix("--ui-") {
                Some(name) => {
                    names.insert(name.to_string());
                }
                None => assert_eq!(p.trim(), "color-scheme", "{d}"),
            }
        }
        out.push((media, names));
        rest = tail;
    }
    out
}

#[test]
fn the_fixed_style_sheet_holds_no_literal_outside_the_tokens() {
    let mut found = Vec::new();
    for (p, v) in declarations(ui_web::STYLE) {
        assert!(!p.starts_with("--"), "the fixed style sheet defines {p}");
        for l in literals(&p, &v) {
            found.push(format!("{p}: {v}: {l}"));
        }
    }
    assert_eq!(found, Vec::<String>::new());
}

/// A media query knows no custom property: the narrow measure, which only
/// the query of the narrow page reads, stands in it as its value
/// (records/console-design.md D184).
#[test]
fn a_media_query_holds_the_value_of_the_measure_it_reads() {
    assert_eq!(
        ui_web::STYLE.matches("var(--ui-measure-narrow)").count(),
        1,
        "read outside the query"
    );
    assert!(ui_web::STYLE.contains("\n@media (width < var(--ui-measure-narrow)) {\n"));
    let css = app_css();
    assert_eq!(css.matches("\n@media (width < 720px) {\n").count(), 1);
    for line in css.lines().filter(|l| l.contains("@media")) {
        assert!(!line.contains("var("), "{line}");
    }
}

#[test]
fn app_css_is_the_token_blocks_above_the_fixed_style_sheet_and_reads_only_tokens() {
    let css = app_css();
    let head = css
        .strip_suffix(&common::fixed_style())
        .expect("app.css ends with the fixed style sheet");
    let blocks = token_blocks(head);
    assert_eq!(blocks[0].0, "", "the first block is the page theme's");
    let declared = &blocks[0].1;
    for (media, names) in &blocks[1..] {
        assert!(
            names.is_subset(declared),
            "{media} declares more: {names:?}"
        );
    }
    let read = read_properties(ui_web::STYLE);
    let missing: Vec<&String> = read.difference(declared).collect();
    assert_eq!(missing, Vec::<&String>::new(), "read but no token");
    let unread: Vec<&String> = declared.difference(&read).collect();
    assert_eq!(unread, Vec::<&String>::new(), "a token no rule reads");
}

/// Each kind of token as its custom property: a color as `rgb()`, a length
/// in pixels, a font size in rem, a face's families, a weight, a line
/// height, letter spacing, a motion, an elevation of depth 0 as none; a
/// reader who prefers reduced motion gets a motion of 0 ms.
#[test]
fn each_kind_of_token_is_written_as_its_custom_property() {
    let css = app_css();
    for line in [
        "  --ui-ink: rgb(234 241 255);",
        "  --ui-space-sm: 6px;",
        "  --ui-radius-lg: 12px;",
        "  --ui-border: 1px;",
        "  --ui-text-small: 0.75rem;",
        "  --ui-text-body: 0.875rem;",
        "  --ui-text-control: 0.8125rem;",
        "  --ui-text-h1: 1.25rem;",
        "  --ui-font-body: system-ui, sans-serif;",
        "  --ui-weight-strong: 700;",
        "  --ui-leading-body: 1.45;",
        "  --ui-tracking-badge: 1.1px;",
        "  --ui-elevation-panel: none;",
        "  --ui-motion-fast: 120ms;",
        "    --ui-motion-fast: 0ms;",
    ] {
        assert!(css.lines().any(|l| l == line), "{line}\n{css}");
    }
}

/// `theme.spec` with the token `instance`'s body replaced by `body`.
fn retoken(name: &str, text: String, instance: &str, body: &str) -> String {
    if name != "writers/fixtures/model-01/theme.spec" {
        return text;
    }
    let open = format!("{instance} : Token {{\n");
    let at = text.find(&open).unwrap_or_else(|| panic!("no {instance}"));
    let end = at + text[at..].find("\n}\n").expect("the end of the token");
    format!("{}{open}{body}{}", &text[..at], &text[end..])
}

fn refusal_of(edit: &dyn Fn(&str, String) -> String) -> ui_web::Refusal {
    let m = console(edit).unwrap_or_else(|e| panic!("{e:#?}"));
    match ui_web::render_with(&m, &on_kinds()) {
        Ok(_) => panic!("written"),
        Err(r) => r,
    }
}

/// A token whose value does not fit its kind, out of its bounds or under a
/// name no custom property takes is refused, naming it; so is a font family
/// that is no name.
#[test]
fn a_token_whose_value_does_not_fit_its_kind_is_refused_by_name() {
    for (instance, body, why) in [
        (
            "nightSpaceSm",
            "    name = \"space-sm\"\n    kind = Spacing\n    face = \"serif\"",
            "the token `space-sm` of kind Spacing holds a length (`units`) and no other value; it \
             holds `face`",
        ),
        (
            "nightTextBody",
            "    name = \"text-body\"\n    kind = Typography\n    units = 16\n    weight = 400",
            "holds `units`, `weight`",
        ),
        (
            "nightBorder",
            "    name = \"border\"\n    kind = Border\n    units = 17",
            "the token `border` of kind Border is 17 units, above 16",
        ),
        (
            "nightMotionFast",
            "    name = \"motion-fast\"\n    kind = Motion\n    duration = 600ms",
            "the motion `motion-fast` is 600 ms, above 500 ms",
        ),
        (
            "nightFontBody",
            "    name = \"font-body\"\n    kind = Typography\n    face = \"x; } body { color: red\"",
            "the face `font-body` names the family `x; } body { color: red`",
        ),
        (
            "nightWeightStrong",
            "    name = \"weight-strong\"\n    kind = Typography\n    weight = 1200",
            "the weight `weight-strong` is 1200, outside 1 to 1000",
        ),
        (
            "nightElevationPanel",
            "    name = \"elevation-panel\"\n    kind = Elevation\n    units = 2",
            "the elevation `elevation-panel` of depth above 0 needs the color of its shadow",
        ),
    ] {
        let r = refusal_of(&|n, t| retoken(n, t, instance, body));
        assert_eq!(r.code, "ui-web-invalid", "{instance}: {}", r.message);
        assert!(r.message.contains(why), "{instance}: {}", r.message);
    }
}

/// The two modes of one theme share their geometry, type and motion: a
/// spacing of another value in one mode, and a token one mode lacks, are
/// refused by name.
#[test]
fn the_modes_of_a_theme_share_their_geometry() {
    let other_space = |n: &str, t: String| {
        // The light mode is checked where a page takes it (records/console-design.md D114).
        if n == "writers/fixtures/console-01/page.spec" {
            return page_with(n, t, "mode = Light");
        }
        if n != "writers/fixtures/model-01/theme.spec" {
            return t;
        }
        let at = t.find("nightLightTheme : Theme").expect("the light theme");
        let (head, tail) = t.split_at(at);
        format!(
            "{head}{}\nnightLightSpaceSm : Token {{\n    name = \"space-sm\"\n    kind = Spacing\n    \
             units = 10\n}}\n",
            tail.replacen(", nightSpaceSm,", ", nightLightSpaceSm,", 1)
        )
    };
    let r = refusal_of(&other_space);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message
            .contains("the token `space-sm` of the theme `night` is `6px` in its dark mode and `10px` in its light mode"),
        "{}",
        r.message
    );
    let lacking = |n: &str, t: String| {
        if n != "writers/fixtures/model-01/theme.spec" {
            return t;
        }
        let at = t.find("nightLightTheme : Theme").expect("the light theme");
        let (head, tail) = t.split_at(at);
        format!("{head}{}", tail.replacen(", nightMotionFast", "", 1))
    };
    let r = refusal_of(&lacking);
    assert!(
        r.message.contains(
            "the light mode of the theme `night` lacks the token `motion-fast` of its dark mode"
        ),
        "{}",
        r.message
    );
}

/// The contrast floor of the theme's color pairs (`contrastHolds`, 0.6.x
/// kit_palette), decided for the modes a page takes: muted ink on the
/// surface of the light mode below 4.5:1 is refused, naming the mode, the
/// pair and the ratio.
#[test]
fn a_color_pair_below_the_contrast_floor_is_refused_by_name() {
    let edit = |n: &str, t: String| {
        // The light mode is checked where a page takes it
        // (records/console-design.md D114).
        if n == "writers/fixtures/console-01/page.spec" {
            return page_with(n, t, "mode = Light");
        }
        if n != "writers/fixtures/model-01/theme.spec" {
            return t;
        }
        let at = t
            .find("nightLightMutedRgb : Color {")
            .expect("the light muted ink");
        let end = at + t[at..].find("\n}\n").expect("its end");
        format!(
            "{}nightLightMutedRgb : Color {{\n    red = 160\n    green = 170\n    blue = 180{}",
            &t[..at],
            &t[end..]
        )
    };
    let r = refusal_of(&edit);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "the light mode of the theme `night` sets `muted` on `background` at a contrast of 2."
        ),
        "{}",
        r.message
    );
    assert!(r.message.contains("below 4.5:1"), "{}", r.message);
}

/// `writers/fixtures/console-01/page.spec` with `line` added to its page.
fn page_with(name: &str, text: String, line: &str) -> String {
    if name != "writers/fixtures/console-01/page.spec" {
        return text;
    }
    text.replacen(
        "    entry = console\n",
        &format!("    entry = console\n    {line}\n"),
        1,
    )
}

/// A page shows the dark mode of its theme by default, whatever the
/// reader's system prefers (records/console-design.md D114). In the mode
/// Dark or Light it shows that mode alone, the page theme's or the other of
/// its name; in the mode System the dark tokens first and the light ones
/// under `prefers-color-scheme: light`.
#[test]
fn a_page_is_dark_by_default_and_keeps_the_mode_it_sets() {
    let css = app_css();
    assert!(
        css.contains("  color-scheme: dark;\n  --ui-background: rgb(9 15 26);"),
        "{css}"
    );
    assert!(!css.contains("prefers-color-scheme"), "{css}");
    let m = console(&|n, t| page_with(n, t, "mode = System")).unwrap_or_else(|e| panic!("{e:#?}"));
    let files = ui_web::render_with(&m, &on_kinds())
        .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let css = file(&files, "app.css");
    assert!(
        css.contains("  color-scheme: dark light;\n  --ui-background: rgb(9 15 26);"),
        "System: {css}"
    );
    assert!(css.contains("@media (prefers-color-scheme: light) {\n  :root {\n    --ui-background: rgb(243 246 250);"), "System: {css}");
    for (mode, scheme, background) in [
        ("Dark", "dark", "rgb(9 15 26)"),
        ("Light", "light", "rgb(243 246 250)"),
    ] {
        let m = console(&|n, t| page_with(n, t, &format!("mode = {mode}")))
            .unwrap_or_else(|e| panic!("{e:#?}"));
        let files = ui_web::render_with(&m, &on_kinds())
            .unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
        let css = file(&files, "app.css");
        assert!(
            css.contains(&format!(
                "  color-scheme: {scheme};\n  --ui-background: {background};"
            )),
            "{mode}: {css}"
        );
        assert!(!css.contains("prefers-color-scheme"), "{mode}: {css}");
    }
}

/// The theme of the other mode is the one the page's theme names (`other`), and
/// a theme that names none finds it by its own name, as a page of an older IR
/// does. A page of the mode System whose theme has one mode is refused by name,
/// and so is an `other` that is no other mode of the theme.
#[test]
fn a_page_of_both_modes_takes_the_theme_that_its_theme_names() {
    let frozen = "writers/fixtures/model-01/";
    let system = |edit: &dyn Fn(&str, String) -> String| {
        let m = console(&|n, t| edit(n, page_with(n, t, "mode = System")))
            .unwrap_or_else(|e| panic!("{e:#?}"));
        ui_web::render_with(&m, &on_kinds()).map(|files| file(&files, "app.css").to_string())
    };
    let css = system(&|_, t| t).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    let light = "@media (prefers-color-scheme: light)";
    assert!(css.contains(light), "{css}");
    let theme = |n: &str| n == format!("{frozen}theme.spec");
    let unpaired = |n: &str, t: String| {
        if theme(n) {
            t.replacen("\n    other = nightLightTheme", "", 1).replacen(
                "\n    other = nightTheme",
                "",
                1,
            )
        } else if n == format!("{frozen}appearance.spec") {
            t.replacen("\n    other : Option<Theme>", "", 1)
        } else {
            t
        }
    };
    let older = system(&unpaired).unwrap_or_else(|r| panic!("{}: {}", r.code, r.message));
    assert!(
        older == css,
        "an IR without the field gives another style sheet"
    );
    let single = system(&|n, t| {
        let t = unpaired(n, t);
        if theme(n) {
            let at = t.find("nightLightTheme : Theme").expect("the light theme");
            let (head, tail) = t.split_at(at);
            format!("{head}{}", tail.replacen("\"night\"", "\"day\"", 1))
        } else {
            t
        }
    })
    .expect_err("a theme of one mode");
    assert_eq!(single.code, "ui-web-invalid", "{}", single.message);
    assert!(
        single
            .message
            .contains("the mode System: the theme `night` names no theme of its light mode"),
        "{}",
        single.message
    );
    for (from, to, why) in [
        (
            "    other = nightLightTheme",
            "    other = nightTheme",
            "is of the dark mode too",
        ),
        (
            "name = \"night\"",
            "name = \"day\"",
            "has another name, `night`",
        ),
    ] {
        let wrong = system(&|n, t| {
            if theme(n) {
                assert!(t.contains(from), "{from}");
                t.replacen(from, to, 1)
            } else {
                t
            }
        })
        .expect_err("another theme");
        assert_eq!(wrong.code, "ui-web-invalid", "{}", wrong.message);
        assert!(wrong.message.contains(why), "{}", wrong.message);
    }
}

/// A theme that lacks a token the fixed style sheet reads is refused,
/// naming the token: the page would show without that value.
#[test]
fn a_theme_without_a_token_the_style_sheet_reads_is_refused_by_name() {
    let edit = |n: &str, t: String| {
        if n != "writers/fixtures/model-01/theme.spec" {
            return t;
        }
        t.replace(", nightRadiusMd", "")
    };
    let r = refusal_of(&edit);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains("the dark mode of the theme `night` lacks the token `radius-md`, which the style sheet reads"),
        "{}",
        r.message
    );
}

/// A control's outline keeps 3:1 against the canvas and the panel
/// (records/console-design.md D103): the light `control-line` set back to a
/// pale rule is refused, naming the pair and its ratio, on a page that
/// takes the light mode (`mode = Light`, D114); a decorative line has no
/// floor, so the reference's dark `line`, 1.4:1, is taken.
#[test]
fn a_control_outline_below_three_to_one_is_refused_and_a_decorative_line_is_not() {
    let edit = |n: &str, t: String| {
        let t = page_with(n, t, "mode = Light");
        if n != "writers/fixtures/model-01/theme.spec" {
            return t;
        }
        let at = t
            .find("nightLightControlLineRgb : Color {")
            .expect("the light outline");
        let end = at + t[at..].find("\n}\n").expect("its end");
        format!(
            "{}nightLightControlLineRgb : Color {{\n    red = 185\n    green = 197\n    blue = 212{}",
            &t[..at],
            &t[end..]
        )
    };
    let r = refusal_of(&edit);
    assert_eq!(r.code, "ui-web-invalid", "{}", r.message);
    assert!(
        r.message.contains(
            "the light mode of the theme `night` sets `control-line` on `background` at a contrast of 1.6"
        ) && r.message.contains("below 3.0:1"),
        "{}",
        r.message
    );
    let css = app_css();
    assert!(css.contains("  --ui-line: rgb(36 50 72);"), "{css}");
}

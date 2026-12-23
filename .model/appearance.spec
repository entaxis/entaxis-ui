spec 0.3

// Appearance (entaxis-ui.md §7): typed tokens, themes with named modes and
// the presentation variant of an element. A theme changes presentation only.
package ui;

// What a token's value is: a color; the length of a spacing, a corner radius
// or a border's width; a typographic value; the depth of an elevation; the
// duration of a motion; the length of a measure of the layout, such as the
// least width of a column of cards (records/console-design.md D112).
#[seq(2)]
enum TokenKind { Color, Spacing, Typography, Radius, Border, Elevation, Motion, Measure }

// A named token of a theme (`space-md`) and its value, one field per form as
// 0.6.x UiToken holds rgb, face and value. Lengths are logical pixels. A
// Color holds `color`; a Spacing, a Radius, a Border and a Measure hold
// `units`; an Elevation holds `units`, the depth of its shadow, and
// `color`, the shadow's color, when the depth is above 0; a Typography
// holds one of `face` (a font stack, families joined by `, `), `units` (a
// font size), `weight` (1 to 1000), `leading` (a line height, a multiple of
// the font size) and `tracking` (letter spacing); a Motion holds
// `duration`, at most 500 ms. The name is the token's custom property
// `--ui-<name>` on a page.
// Lowercase words joined by `-`, ^[a-z][a-z0-9]*(-[a-z0-9]+)*$, written
// without groups.
// Open: the token holds the value fields of its kind (above) and no
// other, within their bounds. Needs `present` at check time and paths
// through `Option`.
#[undeclared]
fn tokenValue(kind: TokenKind, color: Color?, units: Natural?, face: String?, weight: Natural?, leading: decimal?, tracking: decimal?, duration: Duration?) -> Bool;

#[seq(3)]
#[rules([
spec01::matches(self.name, "[a-z][a-z0-9-]*") && !spec01::endsWith(self.name, "-") && !spec01::contains(self.name, "--"),
tokenValue(self.kind, self.color, self.units, self.face, self.weight, self.leading, self.tracking, self.duration)
])]
struct Token {
    name: String;
    kind: TokenKind;
    color: Color?;
    units: Natural?;
    face: String?;
    weight: Natural?;
    leading: decimal?;
    tracking: decimal?;
    duration: Duration?;
}

// An opaque sRGB color.
#[seq(4)]
#[rules([
self.red <= spec01::natural(255),
self.green <= spec01::natural(255),
self.blue <= spec01::natural(255)
])]
struct Color {
    red: Natural;
    green: Natural;
    blue: Natural;
}

// The mode a theme supplies values for.
#[seq(5)]
enum ColorScheme { Light, Dark }

// Which mode of its theme a page shows (0.6.x ThemeMode bright, dark, sys):
// always the light or the dark one, or the one the reader's system prefers
// (`prefers-color-scheme`), the mode of the page's theme where it prefers
// neither.
#[seq(6)]
enum ThemeMode { Light, Dark, System }

// A theme for one mode (0.6.x KitTheme, entaxis-ui.md §7): its tokens, one
// per name. Two themes of one name are the two modes of one theme: they name
// the same tokens, and those of kind Spacing, Typography, Radius, Border,
// Motion and Measure hold the same values in both (one geometry in both
// modes, as 0.6.x ThemePair has). `other` names the theme of the other mode, so a
// page that takes one of them has both: a project that depends on this package
// gets the declarations its pages refer to and no other. Without it a page finds
// the other mode by the name of the theme alone.
// Open: the pairs of foreground and background colors meet the contrast
// floor (kit_palette: ink on background and surface, accent on
// background and surface, on-accent on accent). Relative luminance needs
// division and powers; spec 0.1 arithmetic has +, - and *.
#[undeclared]
fn contrastHolds(tokens: List<Token>) -> Bool;

#[seq(7)]
#[rules([
self.name != "",
spec01::unique(self.tokens),
spec01::unique(map(self.tokens, |item| item.name)),
contrastHolds(self.tokens)
])]
struct Theme {
    name: String;
    #[default(ColorScheme.Light)]
    scheme: ColorScheme;
    tokens: List<Token>;
    other: Theme?;
}

// A branding overlay (entaxis-ui.md §7: a layer over the theme): tokens laid
// over the page's theme by name, the brand's name and its logo, and the mode
// the pages show, laid over every page of a build without a change to its
// screens or components (records/console-design.md D99). The writer ui-web
// takes the overlay its option `overlay` names. `tokens` lie over both modes
// of the theme, `light` and `dark` over one: a color or an elevation, as the
// geometry, the type and the motion are one in both. Each names a token of
// the theme, of its kind and its form of value. `logo` is the picture shown
// beside `brand`, its text alternative: a `std::core::Resource` of placement
// Product the build ships, an SVG or a raster image, written beside the pages
// or into a single file as a data URL (records/console-design.md D161). `icon`
// is the picture a browser shows for the page, in its tab and its bookmarks,
// a resource as the logo is; it needs no name, as the page's title stands
// beside it. `fonts` are the font files the build ships for the faces of the
// tokens (records/console-design.md D194).
// Open: a logo needs the brand's name; the brand's name is no empty
// text; the logo is a Product resource of an SVG, PNG, JPEG, GIF, WebP
// or AVIF image (records/console-design.md D161). Needs `present` at
// check time and paths through `Option`.
// Open: the icon is a Product resource of an image as the logo's is.
// Needs paths through `Option`.
// Open: a face of the theme's tokens, the overlay's laid over them,
// names the family of each font file, and no two files hold one family
// in one weight and one style. Needs the texts of a list's instances
// split at `, `, and the theme of the page.
#[undeclared]
fn brandLogo(brand: String?, logo: std::core::Resource?) -> Bool;

#[undeclared]
fn brandIcon(icon: std::core::Resource?) -> Bool;

#[undeclared]
fn fontsNamed(fonts: List<FontFile>, tokens: List<Token>) -> Bool;

#[seq(8)]
#[rules([
spec01::unique(self.fonts),
spec01::unique(self.tokens),
spec01::unique(self.light),
spec01::unique(self.dark),
spec01::unique(map(self.tokens, |item| item.name)),
spec01::unique(map(self.light, |item| item.name)),
spec01::unique(map(self.dark, |item| item.name)),
brandLogo(self.brand, self.logo),
brandIcon(self.icon),
fontsNamed(self.fonts, self.tokens)
])]
struct Overlay {
    brand: String?;
    logo: std::core::Resource?;
    icon: std::core::Resource?;
    #[default([])]
    fonts: List<FontFile>;
    mode: ThemeMode?;
    #[default([])]
    tokens: List<Token>;
    #[default([])]
    light: List<Token>;
    #[default([])]
    dark: List<Token>;
}

// A font file the build ships for the family a token's face names, so that a
// page shows the face where it is not installed (records/console-design.md
// D194): `source` is a `std::core::Resource` of placement Product, a WOFF2,
// WOFF, TrueType or OpenType file, written beside the pages or into a single
// file as a data URL. `weight` is the weight its letters have; a variable
// font has each weight from `weight` to `heaviest`. A family of several
// weights or of an italic takes a file for each.
// The name of one family, of letters, digits, spaces and `-`, as a face
// writes it.
// Open: the source is a Product resource of a font; `heaviest` is above
// `weight` and at most 1000. Needs paths through a reference and
// `Option`.
#[undeclared]
fn fontSource(source: std::core::Resource, weight: Natural, heaviest: Natural?) -> Bool;

#[seq(9)]
#[rules([
spec01::matches(self.family, "[a-zA-Z0-9-][a-zA-Z0-9 -]*") && !spec01::endsWith(self.family, " "),
self.weight >= spec01::natural(1),
self.weight <= spec01::natural(1000),
fontSource(self.source, self.weight, self.heaviest)
])]
struct FontFile {
    family: String;
    source: std::core::Resource;
    #[default(400)]
    weight: Natural;
    heaviest: Natural?;
    #[default(false)]
    italic: Bool;
}

// The presentation of an element: the variant the theme binds, literal (a
// text role such as `label`, a kit variant such as `kit-card`) or bound (the
// language of a kit Code listing), and its tone, neutral, ok, info, warn or
// error, which colors a badge or a trend (records/console-design.md D100;
// info since D119). With `tones`, `tone` is a value and `tones` maps
// values to tones, `value=tone` entries joined by `,`, one of them
// `*=tone`, the tone of any other value: a value known only at run time
// takes its tone there (D101). `emphasis` is a button's: primary, on the
// accent, the default; secondary, on the control color; or quiet, without
// a ground (D142).
// Open: a tone is neutral, ok, info, warn or error; a mapping's entries
// name distinct values and tones and its default. Needs paths through
// `Option`, the value of a binding at check time and a rule over the
// parts of a text.
// Open: an emphasis is primary, secondary or quiet. Needs paths through
// `Option` and the value of a binding at check time.
#[undeclared]
fn toneName(tone: TextRuns?, tones: TextRuns?) -> Bool;

#[undeclared]
fn emphasisName(emphasis: TextRuns?) -> Bool;

#[seq(10)]
#[rules([
toneName(self.tone, self.tones),
emphasisName(self.emphasis)
])]
struct Appearance {
    variant: TextRuns?;
    tone: TextRuns?;
    tones: TextRuns?;
    emphasis: TextRuns?;
}

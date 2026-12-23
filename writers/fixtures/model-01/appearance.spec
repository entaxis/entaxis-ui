spec 0.1

# Appearance (entaxis-ui.md §7): typed tokens, themes with named modes and
# the presentation variant of an element. A theme changes presentation only.

package ui

# What a token's value is: a color; the length of a spacing, a corner radius
# or a border's width; a typographic value; the depth of an elevation; the
# duration of a motion; the length of a measure of the layout, such as the
# least width of a column of cards (records/console-design.md D112).
type TokenKind = Color | Spacing | Typography | Radius | Border | Elevation | Motion | Measure

# A named token of a theme (`space-md`) and its value, one field per form as
# 0.6.x UiToken holds rgb, face and value. Lengths are logical pixels. A
# Color holds `color`; a Spacing, a Radius, a Border and a Measure hold
# `units`; an Elevation holds `units`, the depth of its shadow, and
# `color`, the shadow's color, when the depth is above 0; a Typography
# holds one of `face` (a font stack, families joined by `, `), `units` (a
# font size), `weight` (1 to 1000), `leading` (a line height, a multiple of
# the font size) and `tracking` (letter spacing); a Motion holds
# `duration`, at most 500 ms. The name is the token's custom property
# `--ui-<name>` on a page.
type Token {
    name : Text
    kind : TokenKind
    color : Option<Color>
    units : Option<Natural>
    face : Option<Text>
    weight : Option<Natural>
    leading : Option<Decimal>
    tracking : Option<Decimal>
    duration : Option<Duration>

    # Lowercase words joined by `-`, ^[a-z][a-z0-9]*(-[a-z0-9]+)*$, written
    # without groups.
    check matches(name, "[a-z][a-z0-9-]*") and not endsWith(name, "-") and not contains(name, "--")
    # Open: the token holds the value fields of its kind (above) and no
    # other, within their bounds. Needs `present` at check time and paths
    # through `Option`.
    check tokenValue(kind, color, units, face, weight, leading, tracking, duration)
}

# An opaque sRGB color.
type Color {
    red : Natural
    green : Natural
    blue : Natural

    check red <= 255
    check green <= 255
    check blue <= 255
}

# The mode a theme supplies values for.
type ColorScheme = Light | Dark

# Which mode of its theme a page shows (0.6.x ThemeMode bright, dark, sys):
# always the light or the dark one, or the one the reader's system prefers
# (`prefers-color-scheme`), the mode of the page's theme where it prefers
# neither.
type ThemeMode = Light | Dark | System

# A theme for one mode (0.6.x KitTheme, entaxis-ui.md §7): its tokens, one
# per name. Two themes of one name are the two modes of one theme: they name
# the same tokens, and those of kind Spacing, Typography, Radius, Border,
# Motion and Measure hold the same values in both (one geometry in both
# modes, as 0.6.x ThemePair has). `other` names the theme of the other mode, so a
# page that takes one of them has both: a project that depends on this package
# gets the declarations its pages refer to and no other. Without it a page finds
# the other mode by the name of the theme alone.
type Theme {
    name : Text
    scheme : ColorScheme = Light
    tokens : List<Token>
    other : Option<Theme>

    check name != ""
    check unique(tokens)
    check unique(tokens.name)
    # Open: the pairs of foreground and background colors meet the contrast
    # floor (kit_palette: ink on background and surface, accent on
    # background and surface, on-accent on accent). Relative luminance needs
    # division and powers; spec 0.1 arithmetic has +, - and *.
    check contrastHolds(tokens)
}

# A branding overlay (entaxis-ui.md §7: a layer over the theme): tokens laid
# over the page's theme by name, the brand's name and its logo, and the mode
# the pages show, laid over every page of a build without a change to its
# screens or components (records/console-design.md D99). The writer ui-web
# takes the overlay its option `overlay` names. `tokens` lie over both modes
# of the theme, `light` and `dark` over one: a color or an elevation, as the
# geometry, the type and the motion are one in both. Each names a token of
# the theme, of its kind and its form of value. `logo` is the picture shown
# beside `brand`, its text alternative: a `std::core::Resource` of placement
# Product the build ships, an SVG or a raster image, written beside the pages
# or into a single file as a data URL (records/console-design.md D161). `icon`
# is the picture a browser shows for the page, in its tab and its bookmarks,
# a resource as the logo is; it needs no name, as the page's title stands
# beside it. `fonts` are the font files the build ships for the faces of the
# tokens (records/console-design.md D194).
type Overlay {
    brand : Option<Text>
    logo : Option<Resource>
    icon : Option<Resource>
    fonts : List<FontFile> = []
    mode : Option<ThemeMode>
    tokens : List<Token> = []
    light : List<Token> = []
    dark : List<Token> = []

    check unique(fonts)
    check unique(tokens)
    check unique(light)
    check unique(dark)
    check unique(tokens.name)
    check unique(light.name)
    check unique(dark.name)
    # Open: a logo needs the brand's name; the brand's name is no empty
    # text; the logo is a Product resource of an SVG, PNG, JPEG, GIF, WebP
    # or AVIF image (records/console-design.md D161). Needs `present` at
    # check time and paths through `Option`.
    check brandLogo(brand, logo)
    # Open: the icon is a Product resource of an image as the logo's is.
    # Needs paths through `Option`.
    check brandIcon(icon)
    # Open: a face of the theme's tokens, the overlay's laid over them,
    # names the family of each font file, and no two files hold one family
    # in one weight and one style. Needs the texts of a list's instances
    # split at `, `, and the theme of the page.
    check fontsNamed(fonts, tokens)
}

# A font file the build ships for the family a token's face names, so that a
# page shows the face where it is not installed (records/console-design.md
# D194): `source` is a `std::core::Resource` of placement Product, a WOFF2,
# WOFF, TrueType or OpenType file, written beside the pages or into a single
# file as a data URL. `weight` is the weight its letters have; a variable
# font has each weight from `weight` to `heaviest`. A family of several
# weights or of an italic takes a file for each.
type FontFile {
    family : Text
    source : Resource
    weight : Natural = 400
    heaviest : Option<Natural>
    italic : Bool = false

    # The name of one family, of letters, digits, spaces and `-`, as a face
    # writes it.
    check matches(family, "[a-zA-Z0-9-][a-zA-Z0-9 -]*") and not endsWith(family, " ")
    check weight >= 1
    check weight <= 1000
    # Open: the source is a Product resource of a font; `heaviest` is above
    # `weight` and at most 1000. Needs paths through a reference and
    # `Option`.
    check fontSource(source, weight, heaviest)
}

# The presentation of an element: the variant the theme binds, literal (a
# text role such as `label`, a kit variant such as `kit-card`) or bound (the
# language of a kit Code listing), and its tone, neutral, ok, info, warn or
# error, which colors a badge or a trend (records/console-design.md D100;
# info since D119). With `tones`, `tone` is a value and `tones` maps
# values to tones, `value=tone` entries joined by `,`, one of them
# `*=tone`, the tone of any other value: a value known only at run time
# takes its tone there (D101). `emphasis` is a button's: primary, on the
# accent, the default; secondary, on the control color; or quiet, without
# a ground (D142).
type Appearance {
    variant : Option<TextRuns>
    tone : Option<TextRuns>
    tones : Option<TextRuns>
    emphasis : Option<TextRuns>

    # Open: a tone is neutral, ok, info, warn or error; a mapping's entries
    # name distinct values and tones and its default. Needs paths through
    # `Option`, the value of a binding at check time and a rule over the
    # parts of a text.
    check toneName(tone, tones)
    # Open: an emphasis is primary, secondary or quiet. Needs paths through
    # `Option` and the value of a binding at check time.
    check emphasisName(emphasis)
}

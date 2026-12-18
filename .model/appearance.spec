spec 0.1

# Appearance (entaxis-ui.md §7): typed tokens, themes with named modes and
# the presentation variant of an element. A theme changes presentation only.

package ui

# What a token's value is: a color; the length of a spacing, a corner radius
# or a border's width; a typographic value; the depth of an elevation; the
# duration of a motion.
type TokenKind = Color | Spacing | Typography | Radius | Border | Elevation | Motion

# A named token of a theme (`space-md`) and its value, one field per form as
# 0.6.x UiToken holds rgb, face and value. Lengths are logical pixels. A
# Color holds `color`; a Spacing, a Radius and a Border hold `units`; an
# Elevation holds `units`, the depth of its shadow, and `color`, the
# shadow's color, when the depth is above 0; a Typography holds one of
# `face` (a font stack, families joined by `, `), `units` (a font size),
# `weight` (1 to 1000), `leading` (a line height, a multiple of the font
# size) and `tracking` (letter spacing); a Motion holds `duration`, at most
# 500 ms. The name is the token's custom property `--ui-<name>` on a page.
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
# the same tokens, and those of kind Spacing, Typography, Radius, Border and
# Motion hold the same values in both (one geometry in both modes, as 0.6.x
# ThemePair has).
type Theme {
    name : Text
    scheme : ColorScheme = Light
    tokens : List<Token>

    check name != ""
    check unique(tokens)
    check unique(tokens.name)
    # Open: the pairs of foreground and background colors meet the contrast
    # floor (kit_palette: ink on background and surface, accent on
    # background and surface, on-accent on accent). Relative luminance needs
    # division and powers; spec 0.1 arithmetic has +, - and *.
    check contrastHolds(tokens)
}

# The presentation of an element: the variant the theme binds, literal (a
# text role such as `label`, a kit variant such as `kit-card`) or bound (the
# language of a kit Code listing).
type Appearance {
    variant : Option<TextRuns>
}

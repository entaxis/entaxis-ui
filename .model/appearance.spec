spec 0.1

# Appearance (entaxis-ui.md §7): typed tokens, themes with named modes and
# the presentation variant of an element. A theme changes presentation only.

package ui

# What a token's value is.
type TokenKind = Color | Spacing | Typography | Radius | Elevation | Motion

# A named token of the theme (`space.sm`).
type Token {
    name : Text
    kind : TokenKind

    check name != ""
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

# A theme for one mode (0.6.x KitTheme): canvas, surface, ink, accent and the
# ink on the accent; the spacing unit and the corner radius in logical units.
type Theme {
    name : Text
    scheme : ColorScheme = Light
    background : Color
    surface : Color
    ink : Color
    accent : Color
    on_accent : Color
    space : Natural = 16
    radius : Natural = 14

    check name != ""
    check space <= 64
    check radius <= 64
    # Open: the five foreground and background pairs meet the contrast floor
    # (kit_palette: ink on background and surface, accent on background and
    # surface, on_accent on accent). Relative luminance needs division and
    # powers; spec 0.1 arithmetic has +, - and *.
    check contrastHolds(ink, background, surface, accent, on_accent)
}

# The presentation of an element: the variant the theme binds, literal (a
# text role such as `label`, a kit variant such as `kit-card`) or bound (the
# language of a kit Code listing).
type Appearance {
    variant : Option<TextRuns>
}

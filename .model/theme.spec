spec 0.1

# The default theme of the kit in its two modes (0.6.x kit_theme and
# kit_dark_theme): a light canvas with white cards, and a dark canvas with a
# lighter accent for links. A Page without a theme takes kitTheme. Every
# value a page's look takes is one of these tokens (records/console-design.md
# D85): the colors of each mode, and the type, spacing, radii, borders,
# elevation and motion both modes share.

package ui

kitTheme : Theme {
    name = "kit"
    scheme = Light
    tokens = [kitLightBackground, kitLightSurface, kitLightLine, kitLightInk, kitLightMuted, kitLightAccent, kitLightOnAccent, kitFontBody, kitFontCode, kitTextBody, kitTextSmall, kitTextH1, kitTextH2, kitTextH3, kitTextH4, kitTextH5, kitTextH6, kitLeadingBody, kitLeadingHeading, kitWeightStrong, kitSpace2xs, kitSpaceXs, kitSpaceSm, kitSpaceMd, kitSpaceLg, kitSpaceXl, kitRadiusSm, kitRadiusLg, kitBorder, kitBorderStrong, kitElevationPanel, kitMotionFast]
}

kitLightBackground : Token {
    name = "background"
    kind = Color
    color = kitLightBackgroundRgb
}

kitLightBackgroundRgb : Color {
    red = 245
    green = 250
    blue = 249
}

kitLightSurface : Token {
    name = "surface"
    kind = Color
    color = kitLightSurfaceRgb
}

kitLightSurfaceRgb : Color {
    red = 255
    green = 255
    blue = 255
}

kitLightLine : Token {
    name = "line"
    kind = Color
    color = kitLightLineRgb
}

kitLightLineRgb : Color {
    red = 196
    green = 201
    blue = 204
}

kitLightInk : Token {
    name = "ink"
    kind = Color
    color = kitLightInkRgb
}

kitLightInkRgb : Color {
    red = 11
    green = 31
    blue = 42
}

kitLightMuted : Token {
    name = "muted"
    kind = Color
    color = kitLightMutedRgb
}

kitLightMutedRgb : Color {
    red = 79
    green = 94
    blue = 102
}

kitLightAccent : Token {
    name = "accent"
    kind = Color
    color = kitLightAccentRgb
}

kitLightAccentRgb : Color {
    red = 0
    green = 95
    blue = 83
}

kitLightOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = kitLightOnAccentRgb
}

kitLightOnAccentRgb : Color {
    red = 255
    green = 255
    blue = 255
}

kitDarkTheme : Theme {
    name = "kit"
    scheme = Dark
    tokens = [kitDarkBackground, kitDarkSurface, kitDarkLine, kitDarkInk, kitDarkMuted, kitDarkAccent, kitDarkOnAccent, kitFontBody, kitFontCode, kitTextBody, kitTextSmall, kitTextH1, kitTextH2, kitTextH3, kitTextH4, kitTextH5, kitTextH6, kitLeadingBody, kitLeadingHeading, kitWeightStrong, kitSpace2xs, kitSpaceXs, kitSpaceSm, kitSpaceMd, kitSpaceLg, kitSpaceXl, kitRadiusSm, kitRadiusLg, kitBorder, kitBorderStrong, kitElevationPanel, kitMotionFast]
}

kitDarkBackground : Token {
    name = "background"
    kind = Color
    color = kitDarkBackgroundRgb
}

kitDarkBackgroundRgb : Color {
    red = 11
    green = 26
    blue = 35
}

kitDarkSurface : Token {
    name = "surface"
    kind = Color
    color = kitDarkSurfaceRgb
}

kitDarkSurfaceRgb : Color {
    red = 21
    green = 40
    blue = 52
}

kitDarkLine : Token {
    name = "line"
    kind = Color
    color = kitDarkLineRgb
}

kitDarkLineRgb : Color {
    red = 71
    green = 87
    blue = 98
}

kitDarkInk : Token {
    name = "ink"
    kind = Color
    color = kitDarkInkRgb
}

kitDarkInkRgb : Color {
    red = 230
    green = 237
    blue = 243
}

kitDarkMuted : Token {
    name = "muted"
    kind = Color
    color = kitDarkMutedRgb
}

kitDarkMutedRgb : Color {
    red = 171
    green = 182
    blue = 190
}

kitDarkAccent : Token {
    name = "accent"
    kind = Color
    color = kitDarkAccentRgb
}

kitDarkAccentRgb : Color {
    red = 104
    green = 229
    blue = 206
}

kitDarkOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = kitDarkOnAccentRgb
}

kitDarkOnAccentRgb : Color {
    red = 11
    green = 26
    blue = 35
}

kitFontBody : Token {
    name = "font-body"
    kind = Typography
    face = "system-ui, sans-serif"
}

kitFontCode : Token {
    name = "font-code"
    kind = Typography
    face = "ui-monospace, monospace"
}

kitTextBody : Token {
    name = "text-body"
    kind = Typography
    units = 16
}

kitTextSmall : Token {
    name = "text-small"
    kind = Typography
    units = 14
}

kitTextH1 : Token {
    name = "text-h1"
    kind = Typography
    units = 24
}

kitTextH2 : Token {
    name = "text-h2"
    kind = Typography
    units = 18
}

kitTextH3 : Token {
    name = "text-h3"
    kind = Typography
    units = 16
}

kitTextH4 : Token {
    name = "text-h4"
    kind = Typography
    units = 14
}

kitTextH5 : Token {
    name = "text-h5"
    kind = Typography
    units = 14
}

kitTextH6 : Token {
    name = "text-h6"
    kind = Typography
    units = 14
}

kitLeadingBody : Token {
    name = "leading-body"
    kind = Typography
    leading = 1.5
}

kitLeadingHeading : Token {
    name = "leading-heading"
    kind = Typography
    leading = 1.25
}

kitWeightStrong : Token {
    name = "weight-strong"
    kind = Typography
    weight = 600
}

kitSpace2xs : Token {
    name = "space-2xs"
    kind = Spacing
    units = 2
}

kitSpaceXs : Token {
    name = "space-xs"
    kind = Spacing
    units = 4
}

kitSpaceSm : Token {
    name = "space-sm"
    kind = Spacing
    units = 8
}

kitSpaceMd : Token {
    name = "space-md"
    kind = Spacing
    units = 12
}

kitSpaceLg : Token {
    name = "space-lg"
    kind = Spacing
    units = 16
}

kitSpaceXl : Token {
    name = "space-xl"
    kind = Spacing
    units = 24
}

kitRadiusSm : Token {
    name = "radius-sm"
    kind = Radius
    units = 7
}

kitRadiusLg : Token {
    name = "radius-lg"
    kind = Radius
    units = 14
}

kitBorder : Token {
    name = "border"
    kind = Border
    units = 1
}

kitBorderStrong : Token {
    name = "border-strong"
    kind = Border
    units = 2
}

kitElevationPanel : Token {
    name = "elevation-panel"
    kind = Elevation
    units = 0
}

kitMotionFast : Token {
    name = "motion-fast"
    kind = Motion
    duration = 120ms
}

spec 0.1

# The default theme of the kit in its two modes (0.6.x kit_theme and
# kit_dark_theme): a light canvas with white cards, and a dark canvas with a
# lighter accent for links. A Page without a theme takes kitTheme.

package ui

kitTheme : Theme {
    name = "kit"
    scheme = Light
    background = kitLightBackground
    surface = kitLightSurface
    ink = kitLightInk
    accent = kitLightAccent
    on_accent = kitLightOnAccent
    space = 16
    radius = 14
}

kitLightBackground : Color {
    red = 245
    green = 250
    blue = 249
}

kitLightSurface : Color {
    red = 255
    green = 255
    blue = 255
}

kitLightInk : Color {
    red = 11
    green = 31
    blue = 42
}

kitLightAccent : Color {
    red = 0
    green = 95
    blue = 83
}

kitLightOnAccent : Color {
    red = 255
    green = 255
    blue = 255
}

kitDarkTheme : Theme {
    name = "kit"
    scheme = Dark
    background = kitDarkBackground
    surface = kitDarkSurface
    ink = kitDarkInk
    accent = kitDarkAccent
    on_accent = kitDarkOnAccent
    space = 16
    radius = 14
}

kitDarkBackground : Color {
    red = 11
    green = 26
    blue = 35
}

kitDarkSurface : Color {
    red = 21
    green = 40
    blue = 52
}

kitDarkInk : Color {
    red = 230
    green = 237
    blue = 243
}

kitDarkAccent : Color {
    red = 104
    green = 229
    blue = 206
}

kitDarkOnAccent : Color {
    red = 11
    green = 26
    blue = 35
}

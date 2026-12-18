spec 0.1

# A synthetic branding overlay (records/console-design.md D99): the made-up
# brand Example Co, its orange accent in each mode, its face, its corners and
# its logo, laid over the kit's theme by the writer's option `overlay`
# without a change to a screen or a component. The logo is the resource
# `exampleLogo`, the file logo.svg beside this unit (records/console-design.md
# D111). Every value is invented for this fixture.

package brand

use ui::{Color, Overlay, Token}

exampleCo : Overlay {
    brand = "Example Co"
    logo = exampleLogo
    tokens = [exampleFace, exampleRadiusMd, exampleRadiusLg]
    dark = [exampleDarkAccent, exampleDarkOnAccent, exampleDarkAccentHover, exampleDarkFocus, exampleDarkLink]
    light = [exampleLightAccent, exampleLightOnAccent, exampleLightAccentHover, exampleLightFocus, exampleLightLink]
}

exampleLogo : Resource {
    path = "logo.svg"
    media = "image/svg+xml"
}

exampleFace : Token {
    name = "font-body"
    kind = Typography
    face = "Example Sans, system-ui, sans-serif"
}

exampleRadiusMd : Token {
    name = "radius-md"
    kind = Radius
    units = 4
}

exampleRadiusLg : Token {
    name = "radius-lg"
    kind = Radius
    units = 6
}

exampleDarkAccent : Token {
    name = "accent"
    kind = Color
    color = exampleOrange
}

exampleDarkOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = exampleDeepBrown
}

exampleDarkAccentHover : Token {
    name = "accent-hover"
    kind = Color
    color = exampleLightOrange
}

exampleDarkFocus : Token {
    name = "focus"
    kind = Color
    color = exampleOrange
}

exampleDarkLink : Token {
    name = "link"
    kind = Color
    color = examplePeach
}

exampleLightAccent : Token {
    name = "accent"
    kind = Color
    color = exampleBurnt
}

exampleLightOnAccent : Token {
    name = "on-accent"
    kind = Color
    color = exampleWhite
}

exampleLightAccentHover : Token {
    name = "accent-hover"
    kind = Color
    color = exampleDarkBurnt
}

exampleLightFocus : Token {
    name = "focus"
    kind = Color
    color = exampleBurnt
}

exampleLightLink : Token {
    name = "link"
    kind = Color
    color = exampleDarkBurnt
}

exampleOrange : Color {
    red = 246
    green = 160
    blue = 77
}

exampleLightOrange : Color {
    red = 255
    green = 189
    blue = 122
}

exampleDeepBrown : Color {
    red = 42
    green = 19
    blue = 0
}

examplePeach : Color {
    red = 255
    green = 197
    blue = 143
}

exampleBurnt : Color {
    red = 168
    green = 72
    blue = 10
}

exampleDarkBurnt : Color {
    red = 138
    green = 58
    blue = 6
}

exampleWhite : Color {
    red = 255
    green = 255
    blue = 255
}

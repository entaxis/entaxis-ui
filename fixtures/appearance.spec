/// Theme values from design.spec in the pinned tutorial. The page owns its CSS variables.
package appearance-fixtures;
use entaxis-ui-engine;

/// Typed observations of the tutorial assets for light and dark.
fn fixture_styles() -> entaxis-ui-engine::UiStyles {
    {
        platform: {
            title: {kind: "color", ref: "ink"},
            gap: {kind: "spacing", value: 2},
            radius: {kind: "radius", value: 14},
            type: {kind: "typography", face: "body"},
            shadow: {kind: "elevation", value: 0},
            transition: {kind: "motion", value: 200},
        },
        modes: {
            light: {
                ink: {kind: "color", rgb: [11, 31, 42]},
                muted: {kind: "color", rgb: [70, 86, 98]},
                accent: {kind: "color", rgb: [8, 108, 92]},
                surface: {kind: "color", rgb: [255, 255, 255]},
            },
            dark: {
                ink: {kind: "color", rgb: [230, 237, 243]},
                muted: {kind: "color", rgb: [156, 173, 186]},
                accent: {kind: "color", rgb: [56, 220, 200]},
                surface: {kind: "color", rgb: [11, 26, 35]},
            },
        },
        inherited: {
            type: {kind: "typography", face: "heading"},
            radius: {kind: "radius", value: 0},
        },
        component: {gap: {kind: "spacing", value: 4}},
        variant: {gap: {kind: "spacing", value: 6}},
        instance: {gap: {kind: "spacing", value: 8}},
    }
}

/// Check the final layers and reduced motion preference after resolving references.
fn fixture_palette(mode: String, reduced: Bool) -> List<Bool> {
    let p = eui_palette(fixture_styles(), mode, reduced);
    let t = p.tokens;
    [
        p.code == "",
        t.radius.value == 14 && t.type.face == "heading" && t.gap.value == 8,
        t.transition.value == (if reduced { 0 } else { 200 }),
        all(
            ["muted", "title", "accent"],
            |name| eui_contrast(p, name, "surface", true).ratio >= 4.5,
        ),
        eui_contrast(p, "ink", "surface", false).code == "UI205",
        eui_contrast(p, "ink", "ink", true).code == "UI206",
    ]
}

examples fixture_palette {
    case("light", true) => [true, true, true, true, true, true];
    case("dark", false) => [true, true, true, true, true, true];
}

/// A bad alias cannot silently inherit a platform color.
fn fixture_alias(mode: String, token: entaxis-ui-engine::UiToken) -> String {
    eui_palette(merge(fixture_styles(), {instance: {ink: token}}), mode, false).code
}

examples fixture_alias {
    case("light", {kind: "color", ref: "title"}) => "UI204";
    case("dark", {kind: "color", ref: "gap"}) => "UI203";
    case("dark", {kind: "color", ref: "absent"}) => "UI203";
    case("dark", {kind: "color", rgb: [0, 0, 256]}) => "UI203";
    case("light", {kind: "radius", value: 3}) => "UI203";
    case("unregistered", {kind: "color", ref: "muted"}) => "UI203";
    case("light", {kind: "color", ref: "muted"}) => "";
}

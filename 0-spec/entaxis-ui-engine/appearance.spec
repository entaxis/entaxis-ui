systems 2

part entaxis-ui-engine;

/// Only one of ref, rgb, face and value may be present. Lengths are logical units, motion is ms.
struct UiToken {
    kind: String,
    ref: String?,
    rgb: List<Int>?,
    face: String?,
    value: Number?,
}

/// Named mode and local layers. A parent can only supply inherited text styles.
struct UiStyles {
    platform: Map<String, UiToken>,
    modes: Map<String, Map<String, UiToken>>,
    inherited: Map<String, UiToken>?,
    component: Map<String, UiToken>?,
    variant: Map<String, UiToken>?,
    instance: Map<String, UiToken>?,
}

/// Resolve an entire layer or reject it. Invalid themes must never produce a partial style.
struct UiPalette {
    code: String,
    tokens: Map<String, UiToken>,
}

/// Ratio of resolved opaque colors. A ratio of zero indicates missing evidence.
struct UiContrast {
    code: String,
    ratio: Number,
}

/// Validate types before dereferencing chains. This profile admits opaque sRGB only.
fn eui_token_ok(t: UiToken) -> Bool {
    let count = len(filter([t.ref, t.rgb, t.face, t.value], |v| v != null));
    count == 1 && contains(
        ["color", "spacing", "typography", "radius", "elevation", "motion"],
        t.kind,
    )
        && (if t.ref != null {
            eui_field(t.ref)
        } else if t.kind == "color" {
            len(default(t.rgb, [])) == 3 && all(t.rgb, |v| v >= 0 && v <= 255)
        } else if t.kind == "typography" {
            trim(default(t.face, "")) != ""
        } else {
            default(t.value, -1) >= 0 && t.value <= 1000000
        })
}

/// Resolve references from the final cascade, independent of declaration order. A remaining
/// reference after visiting every key is necessarily cyclic.
fn eui_palette(style: UiStyles, mode: String, reduce: Bool) -> UiPalette {
    let inherited = from_entries(
        filter(entries(default(style.inherited, {})), |e| e.value.kind == "typography"),
    );
    let layers = [
        style.platform,
        default(style.modes[mode], {}),
        inherited,
        default(style.component, {}),
        default(style.variant, {}),
        default(style.instance, {}),
    ];
    let tokens = fold(layers, {}, |allTokens, layer| merge(allTokens, layer));
    let items = entries(tokens);
    if !has(style.modes, mode) || len(items) > 128 || any(
        flatten(map(layers, |layer| entries(layer))),
        |e| !eui_field(e.key) || !eui_token_ok(e.value) || tokens[e.key].kind != e.value.kind,
    ) {
        {code: "UI203", tokens: {}}
    } else if any(
        items,
        |e| default(e.value.ref, "") != ""
            && (!has(tokens, e.value.ref) || tokens[e.value.ref].kind != e.value.kind),
    ) {
        {code: "UI203", tokens: {}}
    } else {
        let flat = fold(
            range(len(items)),
            tokens,
            |prev, i| from_entries(
                map(
                    entries(prev),
                    |e| {
                        key: e.key,
                        value: if default(e.value.ref, "") == "" {
                            e.value
                        } else {
                            prev[e.value.ref]
                        },
                    },
                ),
            ),
        );
        if any(values(flat), |v| default(v.ref, "") != "") {
            {code: "UI204", tokens: {}}
        } else {
            {
                code: "",
                tokens: from_entries(
                    map(
                        entries(flat),
                        |e| {
                            key: e.key,
                            value: if reduce && e.value.kind == "motion" {
                                {kind: "motion", value: 0}
                            } else {
                                e.value
                            },
                        },
                    ),
                ),
            }
        }
    }
}

/// Convert the three channels to linear light before weighing them.
fn eui_luminance(rgb: List<Int>) -> Number {
    let light = map(
        rgb,
        |c| if c / 255 <= 0.04045 { c / 255 / 12.92 } else { pow((c / 255 + 0.055) / 1.055, 2.4) },
    );
    light[0] * 0.2126 + light[1] * 0.7152 + light[2] * 0.0722
}

/// Return an unresolved contrast finding for unknown or composited backgrounds.
fn eui_contrast(p: UiPalette, ink: String, surface: String, opaque: Bool) -> UiContrast {
    let a = p.tokens[ink];
    let b = p.tokens[surface];
    if !opaque || p.code != "" || a == null || b == null || a.kind != "color" || b.kind != "color"
        || !has(a, "rgb")
        || !has(b, "rgb")
        || !eui_token_ok(a)
        || !eui_token_ok(b) {
        {code: "UI205", ratio: 0}
    } else {
        let fg = eui_luminance(a.rgb);
        let bg = eui_luminance(b.rgb);
        let ratio = (max(fg, bg) + 0.05) / (min(fg, bg) + 0.05);
        {code: if ratio < 4.5 { "UI206" } else { "" }, ratio: ratio}
    }
}

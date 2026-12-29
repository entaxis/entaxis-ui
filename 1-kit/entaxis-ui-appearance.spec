systems 2

/// Generate paired appearance tokens and search a bounded design space for new families.
package entaxis-ui-appearance;
use entaxis-ui-kit, entaxis-ui-engine;

/// Portable choices, independent of any renderer or consumer.
domain appearance;

/// Organization assets are opaque references for the target to resolve. Colors are sRGB triples.
struct OrganizationIdentity {
    name: String,
    mark: String,
    body: String,
    ink: List<Int>,
    accent: List<Int>,
}

/// Product decisions shared by all profiles, in logical pixels, milliseconds and sRGB.
struct ProductIdentity {
    name: String,
    purpose: String,
    grid: Int,
    title: Int,
    motionMs: Int,
    danger: List<Int>,
}

/// A profile describes a task, never an authorization role. Preferences are open to every user.
struct AudienceProfile {
    id: String,
    label: String,
    audience: String,
    task: String,
    rhythm: Int,
    heading: String,
    panel: String,
    tint: List<Int>?,
}

/// Keep company, product and audience inputs together so a proposal has reproducible provenance.
struct DesignBrief {
    organization: OrganizationIdentity,
    product: ProductIdentity,
    profiles: List<AudienceProfile>,
}

/// A checked kit theme plus text and selection color roles, title treatment and row padding.
struct Look {
    key: String,
    kit: entaxis-ui-kit::KitTheme,
    muted: List<Int>,
    line: List<Int>,
    faint: List<Int>,
    danger: List<Int>,
    heading: String,
    weight: Int,
    title: Int,
    row: Int,
    panel: String,
}

/// One family keeps its shape when switching between light and dark.
struct ThemePair {
    id: String,
    label: String,
    bright: Look,
    dark: Look,
}

/// Keep every input and the first rejection reason. Only successful trials return tokens.
struct ThemeTrial {
    profile: String,
    rhythm: Int,
    wash: Int,
    reframe: Bool,
    reason: String,
    pair: ThemePair?,
}

/// A chosen alternative keeps its complete coordinates, independent of the label shown to users.
struct ThemeChoice {
    id: String?,
    profile: String,
    rhythm: Int,
    wash: Int,
    reframe: Bool,
    label: String,
}

/// A saved preference names a family and a mode, even when two modes currently look alike.
enum ThemeMode { bright, dark, sys }

/// Persistence belongs to the application. This record survives a recipe or device change.
struct ThemePreference {
    family: String,
    mode: ThemeMode,
}

/// Publication is atomic. A refusal exposes no partial collection.
struct ThemeCollection {
    code: String,
    current: ThemePair?,
    alternatives: List<ThemePair>,
}

/// Core supplies these domains to propose. Batch search reads the same declaration.
struct ThemeDomain {
    profile: List<Int>,
    rhythm: List<Int>,
    wash: List<Int>,
    reframe: List<Bool>,
}

/// Entaxis UI resolves reduced motion. A malformed or excessive duration suppresses animation.
fn theme_duration(ms: Int, reduce: Bool) -> Int {
    if !kit_unsigned(ms, 500) {
        0
    } else {
        let token = {kind: "motion", value: ms};
        let palette = eui_palette(
            {platform: {}, modes: {app: {transition: token}}},
            "app",
            reduce,
        );
        if palette.code == "" { palette.tokens.transition.value } else { 0 }
    }
}

examples theme_duration {
    case(-1, false) => 0;
    case(500, false) => 500;
    case(500, true) => 0;
    case(501, false) => 0;
}

/// All families share a single transition time so changing a mode cannot change the user policy.
fn theme_motion(brief: DesignBrief, reduce: Bool) -> Int {
    theme_duration(brief.product.motionMs, reduce)
}

/// Reject product settings that cannot be represented faithfully in both motion preferences.
fn theme_motion_valid(brief: DesignBrief) -> Bool {
    let ms = brief.product.motionMs;
    kit_unsigned(ms, 500) && ms > 0 && theme_motion(brief, false) == ms
        && theme_motion(brief, true) == 0
}

/// Linear interpolation of encoded color channels, rounded once at the output.
fn theme_mix(a: List<Int>, b: List<Int>, percent: Int) -> List<Int> {
    map(range(3), |i| round((a[i] * (100 - percent) + b[i] * percent) / 100))
}

/// Reject invalid data before color interpolation or string operations.
fn theme_rgb(rgb: List<Int>) -> Bool {
    type_of(rgb) == "list" && len(rgb) == 3 && all(rgb, |c| kit_unsigned(c, 255))
}

/// Require nonempty text. Asset resolution belongs to the target.
fn theme_text(text: String) -> Bool {
    type_of(text) == "string" && trim(text) != ""
}

/// Keep generated mode keys, family names and token identifiers in one portable vocabulary.
fn theme_id(id: String) -> Bool {
    type_of(id) == "string" && matches_regex(id, "^[a-z][a-z0-9-]*$")
}

/// The finite search explores at most three ordered audiences with different design goals.
fn theme_profile_valid(p: AudienceProfile) -> Bool {
    type_of(p) == "map" && theme_id(p.id) && len(p.id) <= 32 && theme_text(p.label)
        && theme_text(p.audience)
        && theme_text(p.task)
        && contains([2, 3, 4], p.rhythm)
        && contains(["sans", "mono", "serif"], p.heading)
        && contains(["ruled", "flat", "raised"], p.panel)
        && (p.tint == null || theme_rgb(p.tint))
}

/// Reject unbounded or ambiguous inputs before calculating any token.
fn theme_brief_valid(brief: DesignBrief) -> Bool {
    let org = brief.organization;
    let product = brief.product;
    let profiles = brief.profiles;
    type_of(org) == "map" && type_of(product) == "map" && type_of(profiles) == "list"
        && all([org.name, org.mark, org.body, product.name, product.purpose], |s| theme_text(s))
        && theme_rgb(org.ink)
        && theme_rgb(org.accent)
        && theme_rgb(product.danger)
        && contains([2, 4], product.grid)
        && kit_unsigned(product.title, 32)
        && product.title >= 22
        && theme_motion_valid(brief)
        && len(profiles) >= 1
        && len(profiles) <= len(theme_domain().profile)
        && all(profiles, |p| theme_profile_valid(p))
        && len(set(pluck(profiles, "id"))) == len(profiles)
        && len(set(pluck(profiles, "label"))) == len(profiles)
}

/// The first profile retains the short preference keys. Family identity never encodes a mode.
fn theme_key(brief: DesignBrief, id: String, dark: Bool) -> String {
    (if id == brief.profiles[0].id { "" } else { id + "-" })
        + (if dark { "dark" } else { "light" })
}

/// A system preference has a stable key even when the device changes its appearance.
fn theme_system_key(pair: ThemePair) -> String {
    if theme_id(pair.id) { pair.id + "-sys" } else { "" }
}

/// Resolve a family and mode to one concrete key. Unknown options never select another family.
fn theme_preference(pairs: List<ThemePair>, family: String, mode: String,
    systemDark: Bool) -> String {
    let matches = filter(pairs, |p| p.id == family);
    if len(matches) != 1 || !contains(["bright", "dark", "sys"], mode)
        || type_of(systemDark) != "bool" {
        ""
    } else if mode == "dark" || mode == "sys" && systemDark {
        matches[0].dark.key
    } else {
        matches[0].bright.key
    }
}

/// The task sets the rhythm in grid units. One pigment colors the page, dividers and selection.
fn theme_look(brief: DesignBrief, profile: AudienceProfile, dark: Bool, wash: Int) -> Look {
    let org = brief.organization;
    let product = brief.product;
    let white = [255, 255, 255];
    let pigment = theme_mix(org.accent, default(profile.tint, org.accent), 88);
    let shadow = theme_mix(org.ink, pigment, 10);
    let paper = theme_mix(white, pigment, 3);
    let night = theme_mix(shadow, [0, 0, 0], 38);
    let surface = if dark { shadow } else { white };
    let ink = if dark { paper } else { shadow };
    let accent = if dark {
        theme_mix(pigment, white, 64 - wash)
    } else {
        theme_mix(pigment, if wash < 0 { org.ink } else { white }, abs(wash))
    };
    let space = product.grid * profile.rhythm;
    {
        key: theme_key(brief, profile.id, dark),
        kit: {
            background: if dark { night } else { paper },
            surface: surface,
            ink: ink,
            accent: accent,
            on_accent: if dark { night } else { white },
            space: space,
            radius: if profile.panel == "ruled" { 3 } else { space - product.grid },
        },
        muted: theme_mix(ink, surface, 27),
        line: theme_mix(surface, ink, 19),
        faint: theme_mix(surface, accent, if dark { 13 } else { 8 }),
        danger: if dark { theme_mix(product.danger, white, 64) } else { product.danger },
        heading: profile.heading,
        weight: if profile.heading == "mono" { 650 } else { 700 },
        title: product.title + (profile.rhythm - 3) * 2,
        row: space / 2,
        panel: profile.panel,
    }
}

/// Both polarities come from the same profile.
fn derive_theme(brief: DesignBrief, profile: AudienceProfile, wash: Int) -> ThemePair {
    {
        id: profile.id,
        label: profile.label,
        bright: theme_look(brief, profile, false, wash),
        dark: theme_look(brief, profile, true, wash),
    }
}

/// Only a finite vocabulary can reach a target role, and both modes must have identical geometry.
fn theme_geometry(look: Look) -> Bool {
    contains(["sans", "mono", "serif"], look.heading)
        && contains(["ruled", "flat", "raised"], look.panel)
        && contains([650, 700], look.weight)
        && kit_unsigned(look.kit.space, 16)
        && look.kit.space >= 8
        && kit_unsigned(look.kit.radius, 12)
        && kit_unsigned(look.row, 8)
        && look.row * 2 == look.kit.space
        && kit_unsigned(look.title, 34)
        && look.title >= 20
}

/// The weakest SDK contrast ratio across twelve text pairs and the primary action. A malformed kit
/// or an invalid channel provides no evidence.
fn theme_min_contrast(look: Look) -> Number {
    let kit = kit_palette(look.kit);
    let extras = {muted: look.muted, line: look.line, faint: look.faint, danger: look.danger};
    let colors = from_entries(map(entries(extras), |e| [e.key, {kind: "color", rgb: e.value}]));
    let palette = {code: kit.code, tokens: merge(kit.tokens, colors)};
    if kit.code != "" || any(values(colors), |t| !theme_rgb(t.rgb) || !eui_token_ok(t)) {
        0
    } else {
        let text = map(
            ["muted", "danger", "ink", "accent"],
            |role| min(
                map(
                    ["surface", "background", "faint"],
                    |backdrop| eui_contrast(palette, role, backdrop, true).ratio,
                ),
            ),
        );
        min(min(text), eui_contrast(palette, "on_accent", "accent", true).ratio)
    }
}

/// Score a pair by its weakest text contrast in either mode, with no aesthetic weighting.
fn theme_score(pair: ThemePair) -> Number {
    min(theme_min_contrast(pair.bright), theme_min_contrast(pair.dark))
}

/// Check a candidate independently of whether it is one of the selected families.
fn valid_theme_pair(brief: DesignBrief, pair: ThemePair) -> Bool {
    let a = pair.bright;
    let b = pair.dark;
    theme_brief_valid(brief) && theme_id(pair.id) && theme_text(pair.label)
        && a.key == theme_key(brief, pair.id, false)
        && b.key == theme_key(brief, pair.id, true)
        && theme_geometry(a)
        && theme_geometry(b)
        && [a.heading, a.panel, a.title, a.row, a.weight, a.kit.space, a.kit.radius]
            == [b.heading, b.panel, b.title, b.row, b.weight, b.kit.space, b.kit.radius]
        && theme_score(pair) >= 4.5
        && eui_luminance(a.kit.ink) < eui_luminance(a.kit.background)
        && eui_luminance(b.kit.ink) > eui_luminance(b.kit.background)
}

/// Theme names and preference keys alone do not make a new visual design.
fn theme_signature(pair: ThemePair) -> List<Look> {
    [put(pair.bright, "key", ""), put(pair.dark, "key", "")]
}

/// Allow a subset for preview. Reject repeated designs even under different names.
fn valid_theme_pairs(brief: DesignBrief, pairs: List<ThemePair>) -> Bool {
    type_of(pairs) == "list" && len(pairs) > 0 && len(pairs) <= 75
        && all(pairs, |p| valid_theme_pair(brief, p))
        && len(set(pluck(pairs, "id"))) == len(pairs)
        && len(set(pluck(pairs, "label"))) == len(pairs)
        && len(set(map(pairs, |p| theme_signature(p)))) == len(pairs)
}

/// A structurally valid brief can be explored before any design is selected.
fn theme_seeds(brief: DesignBrief) -> List<ThemePair> {
    if !theme_brief_valid(brief) {
        []
    } else {
        map(brief.profiles, |profile| derive_theme(brief, profile, 0))
    }
}

/// The default set is published only when all designs are valid.
fn theme_defaults(brief: DesignBrief) -> List<ThemePair> {
    let seeds = theme_seeds(brief);
    if valid_theme_pairs(brief, seeds) { seeds } else { [] }
}

/// A selected set must match the complete, valid family definitions.
fn theme_defaults_valid(brief: DesignBrief, pairs: List<ThemePair>) -> Bool {
    type_of(pairs) == "list" && len(pairs) > 0 && pairs == theme_defaults(brief)
}

/// Synthetic catalogue. This consumer supplies one brief and no rendering code.
package books;
use entaxis-ui-appearance;

/// Two tasks share one catalogue accent.
fn books_seed(accent: List<Int>) -> entaxis-ui-appearance::DesignBrief {
    {
        organization: {
            name: "Paper Kite Library",
            mark: "kite",
            body: "book-face",
            ink: [36, 28, 44],
            accent: accent,
        },
        product: {
            name: "Books",
            purpose: "Browse and lend books",
            grid: 4,
            title: 26,
            motionMs: 180,
            danger: [142, 32, 28],
        },
        profiles: [
            {
                id: "shelf",
                label: "Shelf",
                audience: "Readers",
                task: "Browse new titles",
                rhythm: 4,
                heading: "serif",
                panel: "raised",
            },
            {
                id: "desk",
                label: "Desk",
                audience: "Librarians",
                task: "Check in returns",
                rhythm: 2,
                heading: "mono",
                panel: "ruled",
                tint: [58, 49, 126],
            },
        ],
    }
}

/// Changing the seed recolors both modes and leaves the task's layout intact.
fn books_seed_change() -> Bool {
    let b = books_seed([133, 66, 21]);
    let original = theme_defaults(b);
    let changed = theme_defaults(books_seed([73, 78, 35]));
    theme_defaults_valid(b, original) && len(changed) == 2
        && original[0].bright.kit.accent != changed[0].bright.kit.accent
        && original[0].dark.kit.accent != changed[0].dark.kit.accent
        && map(changed, |p| p.bright.row) == [8, 4]
        && theme_defaults(books_seed([255, 255, 255])) == []
        && theme_motion(b, true) == 0
}

examples books_seed_change {
    case() => true;
}

/// The device preference applies only in System mode.
fn books_selection() -> Bool {
    let pairs = theme_defaults(books_seed([133, 66, 21]));
    len(pairs) == 2 && all(
        pairs,
        |p| theme_system_key(p) == p.id + "-sys"
            && theme_preference(pairs, p.id, "bright", true) == p.bright.key
            && theme_preference(pairs, p.id, "dark", false) == p.dark.key
            && theme_preference(pairs, p.id, "sys", false) == p.bright.key
            && theme_preference(pairs, p.id, "sys", true) == p.dark.key,
    )
        && theme_preference(pairs, "missing", "dark", true) == ""
        && theme_preference(pairs, "desk", "missing", false) == ""
}

examples books_selection {
    case() => true;
}

/// Preserve row rhythm across modes. Damaging the dark mode invalidates the entire pair.
fn books_row_valid(brief: entaxis-ui-appearance::DesignBrief,
    p: entaxis-ui-appearance::ThemePair) -> Bool {
    let damaged = put(p.dark, "row", p.dark.row + 1);
    p.bright.row == p.dark.row && !valid_theme_pair(brief, put(p, "dark", damaged))
}

/// Count all, compact, then compact high-contrast alternatives. Preserve search order.
fn books_search() -> List<Int> {
    let b = books_seed([133, 66, 21]);
    let broad = theme_candidates(b, 16, 4.5);
    let narrow = theme_candidates(b, 12, 5.6);
    let compact = filter(broad, |p| p.bright.kit.space <= 12);
    if valid_theme_pairs(b, theme_defaults(b) + broad) && all(broad, |p| books_row_valid(b, p))
        && narrow == filter(compact, |p| theme_score(p) >= 5.6) {
        [len(broad), len(compact), len(narrow)]
    } else {
        []
    }
}

examples books_search {
    case() => [22, 15, 11];
}

/// A changed brand accent, product grid and audience heading must affect the final tokens.
fn identity_drives_theme() -> Bool {
    let brief = journal_brief();
    let audience = brief.profiles[0];
    let standard = derive_theme(brief, audience, 0);
    let brand = put(brief, "organization", put(brief.organization, "accent", [8, 77, 97]));
    let product = put(brief, "product", put(brief.product, "grid", 6));
    let restyled = derive_theme(brief, put(audience, "heading", "mono"), 0);
    standard.bright.kit.accent == brief.organization.accent
        && derive_theme(brand, audience, 0).dark.kit.accent != standard.dark.kit.accent
        && derive_theme(product, audience, 0).bright.kit.space == 18
        && restyled.bright.heading == "mono"
        && restyled.dark.weight == 650
        && restyled.bright.kit == standard.bright.kit
}

examples identity_drives_theme {
    case() => true;
}

/// Exercise palette failures separately from the publication list's identity check.
fn checked_theme_set() -> Bool {
    let themes = theme_defaults(journal_brief());
    let grove = themes[0];
    let dark = grove.dark;
    let unreadable = put(dark, "muted", dark.faint);
    let unsafe = put(grove.bright, "panel", "unknown");
    theme_defaults_valid(journal_brief(), themes)
        && !theme_defaults_valid(journal_brief(), [grove, grove, themes[2]])
        && !theme_defaults_valid(
            journal_brief(),
            [put(grove, "id", "other"), themes[1], themes[2]],
        )
        && !valid_theme_pair(journal_brief(), put(grove, "dark", unreadable))
        && !valid_theme_pair(journal_brief(), put(grove, "bright", unsafe))
        && !valid_theme_pair(journal_brief(), put(grove, "dark", put(dark, "row", 1)))
        && !valid_theme_pair(journal_brief(), put(grove, "dark", put(dark, "key", "light")))
        && !valid_theme_pair(journal_brief(), put(grove, "id", 42))
        && !valid_theme_pair(journal_brief(), put(grove, "label", false))
        && !valid_theme_pair(journal_brief(), put(grove, "bright", put(grove.bright, "row", "6")))
        && theme_min_contrast(put(grove.bright, "line", "abc")) == 0
        && theme_min_contrast(put(grove.bright, "line", ["1", "2", "3"])) == 0
        && theme_min_contrast(put(dark, "danger", [0, 0, 256])) == 0
        && theme_min_contrast(put(dark, "faint", [10, 20])) == 0
        && theme_min_contrast(put(dark, "muted", [0, false, 0])) == 0
}

examples checked_theme_set {
    case() => true;
}

/// Test stable choice keys, replacement, exact batch size, duplication and authority boundaries.
fn checked_theme_pool() -> Bool {
    let brief = journal_brief();
    let choice = {id: "fir", label: "Fir", profile: "grove", rhythm: 2, wash: -15, reframe: true};
    let pool = theme_pool(brief, [choice], 3, 16, 4.5);
    let next = theme_pool(brief, [put(choice, "rhythm", 4)], 3, 16, 4.5);
    let duplicate = merge(choice, {id: "cedar", label: "Cedar"});
    pluck(pool, "id") == ["lake", "dune", "fir"] && pool[2].bright.key == "fir-light"
        && next[2].bright.key == pool[2].bright.key
        && theme_signature(next[2]) != theme_signature(pool[2])
        && theme_pool(brief, [choice], 2, 16, 4.5) == []
        && theme_pool(brief, [choice, duplicate], 4, 16, 4.5) == []
        && theme_pool(brief, [put(choice, "id", "grove")], 3, 16, 4.5) == []
        && theme_pool(brief, [put(choice, "label", "Lake")], 3, 16, 4.5) == []
        && theme_pool(brief, [put(choice, "wash", 35)], 3, 16, 4.5) == []
        && theme_pool(brief, [put(choice, "id", "x$")], 3, 16, 4.5) == []
        && theme_pool(brief, [put(choice, "id", null)], 3, 16, 4.5) == []
}

examples checked_theme_pool {
    case() => true;
}

/// Bounds apply to every included family even when no alternative recipes are requested.
fn checked_pool_bounds() -> Bool {
    let b = journal_brief();
    len(theme_pool(b, [], 2, 16, 4.5)) == 2 && theme_pool(b, [], 2, 8, 4.5) == []
        && theme_pool(b, [], 2, 16, 18) == []
        && theme_pool(b, [], 2, 16, 3) == []
        && theme_pool(b, [], 2, 999, 4.5) == []
}

examples checked_pool_bounds {
    case() => true;
}

/// Check both explicit modes and a change of device appearance.
fn checked_theme_preferences() -> Bool {
    let pairs = theme_defaults(journal_brief());
    theme_preference(pairs, "grove", "bright", true) == "light"
        && theme_preference(pairs, "grove", "dark", false) == "dark"
        && theme_preference(pairs, "lake", "sys", false) == "lake-light"
        && theme_preference(pairs, "lake", "sys", true) == "lake-dark"
        && theme_system_key(pairs[1]) == "lake-sys"
        && theme_preference(pairs, "missing", "sys", false) == ""
        && theme_preference(pairs, "dune", "system", false) == ""
        && theme_preference(pairs, "lake", "bright", "false") == ""
}

examples checked_theme_preferences {
    case() => true;
}

/// Verify that malformed inputs never reach interpolation and lookup.
fn checked_theme_seeds() -> Bool {
    let b = journal_brief();
    let bad = put(b.organization, "ink", [9, "0", 27]);
    let invalid = put(b.product, "grid", 0);
    let profile = b.profiles[0];
    theme_defaults(put(b, "organization", bad)) == []
        && theme_defaults(put(b, "profiles", [])) == []
        && theme_defaults(put(b, "profiles", [profile, profile])) == []
        && theme_defaults(put(b, "profiles", [put(profile, "tint", "gray")])) == []
        && theme_defaults(put(b, "product", invalid)) == []
        && theme_defaults(put(b, "product", put(b.product, "motionMs", 501))) == []
        && len(theme_trials(b, 16, 4.5)) == 72
        && len(theme_candidates(b, 16, 4.5)) == 33
        && theme_candidates(b, 16, 21) == []
}

examples checked_theme_seeds {
    case() => true;
}

/// A broken default must block publication without hiding valid alternatives.
fn damaged_default() -> Bool {
    let source = books_seed([133, 66, 21]);
    let b = put(source, "product", put(source.product, "grid", 2));
    let trials = theme_trials(b, 16, 4.5);
    theme_defaults(b) == [] && len(trials) == 48 && len(theme_candidates(b, 16, 4.5)) == 7
        && all(trials, |t| t.pair == null || valid_theme_pair(b, t.pair))
        && theme_collection(b, [], 1, 16, 4.5).code == "invalid-defaults"
}

examples damaged_default {
    case() => true;
}

/// A generated identity already used by another family is reserved before aliasing.
fn reserved_family() -> Bool {
    let source = journal_brief();
    let p = source.profiles;
    let b = put(source, "profiles", [p[0], p[1], put(p[2], "id", "grove-2-deep-lake")]);
    let choice = {id: "fir", label: "Fir", profile: "grove", rhythm: 2, wash: -15, reframe: true};
    let trial = theme_probe(b, theme_seeds(b), "grove", 2, -15, true, 16, 4.5);
    trial.reason == "reserved-family" && trial.pair == null
        && theme_choices(b, [choice], 16, 4.5) == []
        && theme_collection(b, [choice], 3, 16, 4.5).code == "invalid-recipes"
}

examples reserved_family {
    case() => true;
}

/// Restore the selected family and its mode from data on a different device.
fn restore_family(c: entaxis-ui-appearance::ThemeCollection,
    p: entaxis-ui-appearance::ThemePair) -> Bool {
    let prefs = map(["bright", "dark", "sys"], |mode| {family: p.id, mode: mode});
    let saved = json_lines(to_json(prefs))[0];
    map(saved, |pref| theme_resolve(c, pref, false)) == [p.bright.key, p.dark.key, p.bright.key]
        && map(saved, |pref| theme_resolve(c, pref, true))
            == [p.bright.key, p.dark.key, p.dark.key]
}

/// Two additional profiles plus ten approved recipes. A revision changes one design while retaining
/// the ID used by an earlier selection.
fn evolving_collection() -> Bool {
    let brief = journal_brief();
    let offers = theme_recipes(brief, 16, 4.5);
    let choices = slice(offers, 0, 10);
    let original = theme_collection(brief, choices, 12, 16, 4.5);
    let replace = put(offers[10], "id", choices[0].id);
    let revised = theme_collection(brief, [replace] + slice(choices, 1, 10), 12, 16, 4.5);
    let families = [original.current] + original.alternatives;
    original.code == "" && revised.code == "" && len(families) == 13
        && all(families, |p| restore_family(revised, p))
        && pluck(original.alternatives, "id") == pluck(revised.alternatives, "id")
        && theme_signature(original.alternatives[2]) != theme_signature(revised.alternatives[2])
        && theme_collection(brief, choices, 11, 16, 4.5)
            == {code: "wrong-size", current: null, alternatives: []}
        && theme_resolve(revised, {family: "gone", mode: "sys"}, true) == ""
}

examples evolving_collection {
    case() => true;
}

/// Optional stricter limits apply to all alternatives and leave the default unchanged.
fn selection_bounds() -> Bool {
    let b = books_seed([133, 66, 21]);
    let c = theme_collection(b, [], 1, 8, 4.5);
    let reverse = put(b, "profiles", [b.profiles[1], b.profiles[0]]);
    let revised = theme_collection(reverse, [], 1, 16, 4.5);
    let saved = {family: "shelf", mode: "sys"};
    c.code == "" && c.current.bright.kit.space == 16 && c.alternatives[0].bright.kit.space == 8
        && theme_collection(reverse, [], 1, 8, 4.5).code == "max-spacing"
        && theme_resolve(c, saved, false) == "light"
        && theme_resolve(revised, saved, true) == "shelf-dark"
}

examples selection_bounds {
    case() => true;
}

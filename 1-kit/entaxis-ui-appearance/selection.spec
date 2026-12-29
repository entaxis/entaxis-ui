systems 2

part entaxis-ui-appearance;

/// Regenerate only the specified candidates. A rejected coordinate or duplicate invalidates the
/// batch.
fn theme_choices(brief: DesignBrief, choices: List<ThemeChoice>, maxSpace: Int,
    minContrast: Number) -> List<ThemePair> {
    let selected = theme_defaults(brief);
    if len(selected) == 0 || type_of(choices) != "list" || len(choices) > 72
        || any(
            choices,
            |c| type_of(c) != "map" || !theme_text(c.label) || c.id != null && !theme_id(c.id),
        ) {
        []
    } else {
        let pairs = map(
            choices,
            |c| {
                let trial = theme_probe(
                    brief,
                    selected,
                    c.profile,
                    c.rhythm,
                    c.wash,
                    c.reframe,
                    maxSpace,
                    minContrast,
                );
                if trial.pair == null {
                    null
                } else {
                    theme_alias(brief, trial.pair, default(c.id, trial.pair.id), c.label)
                }
            },
        );
        if contains(pairs, null) || !valid_theme_pairs(brief, selected + pairs) {
            []
        } else {
            pairs
        }
    }
}

/// Reject the whole publication if any identity, coordinate or bound is invalid.
fn theme_refusal(code: String) -> ThemeCollection {
    {code: code, current: null, alternatives: []}
}

/// The first seed is the current default. Each further seed occupies one alternative slot. Apply
/// optional stricter bounds only to alternatives. The current theme must always pass the kit
/// checks.
fn theme_collection(brief: DesignBrief, choices: List<ThemeChoice>, requiredSize: Int,
    maxSpace: Int, minContrast: Number) -> ThemeCollection {
    let seeds = theme_defaults(brief);
    if len(seeds) == 0 {
        theme_refusal("invalid-defaults")
    } else if !theme_bounds_valid(maxSpace, minContrast) {
        theme_refusal("invalid-bounds")
    } else if type_of(choices) != "list" || !kit_unsigned(requiredSize, 74) || requiredSize < 1
        || len(seeds) - 1 + len(choices) != requiredSize {
        theme_refusal("wrong-size")
    } else if any(choices, |c| type_of(c) != "map" || !theme_id(c.id)) {
        theme_refusal("invalid-id")
    } else {
        let reviewed = theme_choices(brief, choices, 16, 4.5);
        let pool = slice(seeds, 1, len(seeds)) + reviewed;
        if len(pool) != requiredSize {
            theme_refusal("invalid-recipes")
        } else if any(pool, |pair| pair.bright.kit.space > maxSpace) {
            theme_refusal("max-spacing")
        } else if any(pool, |pair| theme_score(pair) < minContrast) {
            theme_refusal("contrast-floor")
        } else {
            {code: "", current: first(seeds), alternatives: pool}
        }
    }
}

/// Read just the alternatives. Call theme_collection when a refusal needs a diagnostic.
fn theme_pool(brief: DesignBrief, choices: List<ThemeChoice>, requiredSize: Int, maxSpace: Int,
    minContrast: Number) -> List<ThemePair> {
    theme_collection(brief, choices, requiredSize, maxSpace, minContrast).alternatives
}

/// Resolve the saved preference against this revision. Unknown families must not silently acquire
/// the default appearance.
fn theme_resolve(collection: ThemeCollection, preference: ThemePreference,
    systemDark: Bool) -> String {
    if collection.code != "" || collection.current == null {
        ""
    } else {
        theme_preference(
            [collection.current] + collection.alternatives,
            preference.family,
            preference.mode,
            systemDark,
        )
    }
}

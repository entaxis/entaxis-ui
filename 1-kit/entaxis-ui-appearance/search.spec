part entaxis-ui-appearance;

/// Keep the profile's accent and optionally borrow another profile's heading and panel.
fn theme_proposal(brief: DesignBrief, base: AudienceProfile, rhythm: Int, wash: Int,
    reframe: Bool) -> ThemePair {
    let style = if reframe {
        let positions = range(len(brief.profiles));
        let i = find(positions, |pos| brief.profiles[pos].id == base.id);
        brief.profiles[mod(i + 1, len(positions))]
    } else {
        base
    };
    let tone = if wash == 0 { "natural" } else if wash < 0 { "deep" } else { "soft" };
    let suffix = str(rhythm) + "-" + tone + (if reframe { "-" + style.id } else { "" });
    let proposal = merge(
        base,
        {
            id: base.id + "-" + suffix,
            label: base.label + " " + suffix,
            rhythm: rhythm,
            heading: style.heading,
            panel: style.panel,
        },
    );
    derive_theme(brief, proposal, wash)
}

/// Score the proposed pair before offering it. User bounds can only narrow the safe result.
fn theme_decision(brief: DesignBrief, selected: List<ThemePair>, pair: ThemePair, maxSpace: Int,
    minContrast: Number) -> String {
    if any(selected, |p| theme_signature(p) == theme_signature(pair)) {
        "selected"
    } else if any(selected, |p| pair.id == p.id || pair.label == p.label) {
        "reserved-family"
    } else if !theme_geometry(pair.bright) {
        "spacing"
    } else if !valid_theme_pair(brief, pair) {
        "contrast"
    } else if pair.bright.kit.space > maxSpace {
        "max-spacing"
    } else if minContrast > 4.5 && theme_score(pair) < minContrast {
        "contrast-floor"
    } else {
        ""
    }
}

/// A search may raise the contrast floor but cannot weaken it.
fn theme_bounds_valid(maxSpace: Int, minContrast: Number) -> Bool {
    kit_unsigned(maxSpace, 64) && maxSpace >= 8 && type_of(minContrast) == "number"
        && minContrast >= 4.5
        && minContrast <= 21
}

/// Keep each rejection's coordinates while withholding its tokens.
fn theme_probe(brief: DesignBrief, selected: List<ThemePair>, profile: String, rhythm: Int,
    wash: Int, reframe: Bool, maxSpace: Int, minContrast: Number) -> ThemeTrial {
    let inputs = {profile: profile, rhythm: rhythm, wash: wash, reframe: reframe, pair: null};
    if len(selected) == 0 {
        put(inputs, "reason", "invalid-brief")
    } else if !theme_bounds_valid(maxSpace, minContrast) {
        put(inputs, "reason", "invalid-bounds")
    } else if !contains(pluck(brief.profiles, "id"), profile) {
        put(inputs, "reason", "unknown-profile")
    } else if rhythm < 2 || !contains(theme_domain().rhythm, rhythm) {
        put(inputs, "reason", "spacing")
    } else if !contains(theme_domain().wash, wash) {
        put(inputs, "reason", "unknown-wash")
    } else if type_of(reframe) != "bool" {
        put(inputs, "reason", "unknown-frame")
    } else {
        let base = find(brief.profiles, |p| p.id == profile);
        let pair = theme_proposal(brief, base, rhythm, wash, reframe);
        let rejection = theme_decision(brief, selected, pair, maxSpace, minContrast);
        if rejection == "" {
            merge(inputs, {reason: "", pair: pair})
        } else {
            put(inputs, "reason", rejection)
        }
    }
}

/// Enumerate the same input domains Core uses to explore the proposal operation.
fn theme_domain() -> ThemeDomain {
    decl("system:entaxis-ui-appearance/ThemeSearch").explore.inputs.propose
}

/// Enumerate two framing choices for each requested wash at this rhythm.
fn theme_variants(brief: DesignBrief, seeds: List<ThemePair>, profile: String, rhythm: Int,
    maxSpace: Int, minContrast: Number) -> List<ThemeTrial> {
    let inputs = theme_domain();
    flatten(
        map(
            inputs.wash,
            |w| map(
                inputs.reframe,
                |f| theme_probe(brief, seeds, profile, rhythm, w, f, maxSpace, minContrast),
            ),
        ),
    )
}

/// The domain includes rejected inputs. Return their diagnostics even if the seed designs cannot
/// yet be published.
fn theme_trials(brief: DesignBrief, maxSpace: Int, minContrast: Number) -> List<ThemeTrial> {
    let seeds = theme_seeds(brief);
    let inputs = theme_domain();
    flatten(
        map(
            seeds,
            |p| flatten(
                map(
                    inputs.rhythm,
                    |r| theme_variants(brief, seeds, p.id, r, maxSpace, minContrast),
                ),
            ),
        ),
    )
}

/// Keep one witness per distinct design. Preserve its coordinates so accepting a design never
/// requires reconstructing a recipe from generated tokens.
fn theme_offers(brief: DesignBrief, maxSpace: Int, minContrast: Number) -> List<ThemeTrial> {
    let trials = theme_trials(brief, maxSpace, minContrast);
    fold(
        trials,
        [],
        |kept, t| if t.pair == null || any(
            kept,
            |p| p.pair.id == t.pair.id || p.pair.label == t.pair.label
                || theme_signature(p.pair) == theme_signature(t.pair),
        ) {
            kept
        } else {
            append(kept, t)
        },
    )
}

/// Concrete proposals in the same order as their recipes.
fn theme_candidates(brief: DesignBrief, maxSpace: Int, minContrast: Number) -> List<ThemePair> {
    pluck(theme_offers(brief, maxSpace, minContrast), "pair")
}

/// A selected recipe may replace the generated ID and label with a stable preference.
fn theme_recipes(brief: DesignBrief, maxSpace: Int, minContrast: Number) -> List<ThemeChoice> {
    map(
        theme_offers(brief, maxSpace, minContrast),
        |t| {
            id: t.pair.id,
            label: t.pair.label,
            profile: t.profile,
            rhythm: t.rhythm,
            wash: t.wash,
            reframe: t.reframe,
        },
    )
}

/// Keep a reviewed family's preference keys stable when its recipe changes.
fn theme_alias(brief: DesignBrief, pair: ThemePair, id: String, label: String) -> ThemePair {
    {
        id: id,
        label: label,
        bright: put(pair.bright, "key", theme_key(brief, id, false)),
        dark: put(pair.dark, "key", theme_key(brief, id, true)),
    }
}

/// A synthetic field journal makes the search runnable without any product's assets or data.
fn journal_brief() -> DesignBrief {
    {
        organization: {
            name: "North Ridge",
            mark: "leaf.svg",
            body: "Atkinson",
            ink: [18, 30, 32],
            accent: [18, 94, 49],
        },
        product: {
            name: "Field journal",
            purpose: "Record wildlife observations and compare trails",
            grid: 4,
            title: 25,
            motionMs: 260,
            danger: [149, 38, 22],
        },
        profiles: [
            {
                id: "grove",
                label: "Grove",
                audience: "Naturalists",
                task: "Describe a sighting",
                rhythm: 3,
                heading: "serif",
                panel: "raised",
            },
            {
                id: "lake",
                label: "Lake",
                audience: "Rangers",
                task: "Compare trail conditions",
                rhythm: 2,
                heading: "mono",
                panel: "ruled",
                tint: [33, 72, 152],
            },
            {
                id: "dune",
                label: "Dune",
                audience: "Hikers",
                task: "Browse the latest observations",
                rhythm: 4,
                heading: "sans",
                panel: "flat",
                tint: [125, 62, 17],
            },
        ],
    }
}

/// Revisit a trial only after discarding its result. The graph retains every decision.
#[domain(appearance)]
system ThemeSearch {
    params {
        brief: DesignBrief = journal_brief();
        maxSpace: Int = 16;
        minContrast: Number = 4.5;
    }

    state {
        trial: ThemeTrial? = null;
    }

    invariant state.trial == null || (state.trial.reason == "") == (state.trial.pair != null);
    invariant state.trial == null || state.trial.pair == null
        || valid_theme_pair(params.brief, state.trial.pair);
    invariant state.trial == null || state.trial.pair == null
        || !any(
            theme_seeds(params.brief),
            |p| theme_signature(p) == theme_signature(state.trial.pair),
        );
    invariant state.trial == null || state.trial.pair == null
        || state.trial.pair.bright.kit.space <= params.maxSpace
            && theme_min_contrast(state.trial.pair.bright) >= params.minContrast
            && theme_min_contrast(state.trial.pair.dark) >= params.minContrast;

    measure eligible = if state.trial != null && state.trial.pair != null { 1 } else { 0 };

    operation propose(profile: Int, rhythm: Int, wash: Int, reframe: Bool) {
        let seeds = theme_seeds(params.brief);
        let id = if profile >= 0 && profile < len(seeds) { seeds[profile].id } else { "" };
        require state.trial == null else active-trial;
        update {
            trial: theme_probe(
                params.brief,
                seeds,
                id,
                rhythm,
                wash,
                reframe,
                params.maxSpace,
                params.minContrast,
            ),
        }
    }

    operation discard() {
        require state.trial != null else no-trial;
        update {
            trial: null,
        }
    }

    scenario alternative {
        step discard() refused(no-trial);
        step propose(profile: 0, rhythm: 2, wash: -15, reframe: true);
        step propose(profile: 1, rhythm: 3, wash: 0, reframe: false) refused(active-trial);
        expect {
            measures.eligible == 1;
            state.trial.pair.id == "grove-2-deep-lake";
            state.trial.pair.bright.kit.space == 8;
            state.trial.pair.dark.row == 4;
            state.trial.pair.bright.panel == "ruled";
            state.trial.pair.dark.heading == "mono";
            state.trial.pair.bright.kit.accent != params.brief.organization.accent;
        }
    }

    scenario release {
        step propose(profile: 0, rhythm: 2, wash: -15, reframe: false);
        step discard();
        expect {
            state.trial == null;
        }
    }

    scenario selected {
        step propose(profile: 2, rhythm: 4, wash: 0, reframe: false);
        expect {
            state.trial.reason == "selected";
        }
    }

    scenario too-tight {
        step propose(profile: 0, rhythm: 1, wash: 0, reframe: true);
        expect {
            state.trial.reason == "spacing";
        }
    }

    scenario faded {
        step propose(profile: 1, rhythm: 3, wash: 35, reframe: false);
        expect {
            state.trial.reason == "contrast";
            measures.eligible == 0;
        }
    }

    scenario unknown-profile {
        step propose(profile: 3, rhythm: 2, wash: 0, reframe: false);
        expect {
            state.trial.reason == "unknown-profile";
        }
    }

    scenario unknown-wash {
        step propose(profile: 0, rhythm: 3, wash: 101, reframe: false);
        expect {
            state.trial.reason == "unknown-wash";
        }
    }

    scenario compact-only {
        given { params: {maxSpace: 8} }
        step propose(profile: 0, rhythm: 4, wash: -15, reframe: true);
        expect {
            state.trial.reason == "max-spacing";
            state.trial.pair == null;
        }
    }

    scenario high-contrast-only {
        given { params: {minContrast: 7} }
        step propose(profile: 0, rhythm: 2, wash: -15, reframe: true);
        expect {
            state.trial.reason == "contrast-floor";
            state.trial.pair == null;
        }
    }

    property safe {
        formula: "AG invariants";
    }

    explore {
        depth: 2;
        inputs: {
            propose: {
                profile: [0, 1, 2],
                rhythm: [1, 2, 3, 4],
                wash: [-15, 0, 35],
                reframe: [false, true],
            },
        };
    }
}

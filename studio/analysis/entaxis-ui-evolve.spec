/// Choose a local spacing variant for every component in one simulation.
package entaxis-ui-evolve;
layer world;

/// Search across rendered pages and their components.
domain presentation;

/// Reductions in CSS pixels from the current spacing.
struct Choice {
    gap: Int,
    padding: Int,
}

/// Measured height and regressions relative to the same widths of the original. Full screen
/// captures also report the number of sites that failed the Inspector or regressed locally.
struct Sample {
    observations: Int,
    height: Int,
    overflow: Int,
    clipped: Int,
    small: Int,
    missing: Int,
    growth: Int,
    edits: Int,
    outside: Int,
    smaller: Int,
    farther: Int,
    offscreen: Int,
    scroll: Int,
    unsafe_sites: Int?,
}

/// One component's baseline followed by the trials in choice order.
struct Component {
    samples: List<Sample>,
}

/// Growth at one width cannot be paid for by a saving at another.
fn safe(s: Sample, count: Int) -> Bool {
    s.observations == count && count > 0 && s.height >= 0 && s.overflow == 0 && s.clipped == 0
        && s.small == 0
        && s.missing == 0
        && s.growth == 0
        && s.outside == 0
        && s.smaller == 0
        && s.farther == 0
        && (!has(s, "unsafe_sites") || s.unsafe_sites == 0)
}

/// Index zero is always the measured baseline. Studio and native reviews share these deltas.
fn component_choices() -> List<Choice> {
    [
        {gap: 0, padding: 0},
        {gap: 2, padding: 0},
        {gap: 0, padding: 2},
        {gap: 2, padding: 2},
        {gap: 4, padding: 2},
        {gap: 4, padding: 4},
    ]
}

/// A candidate must preserve control sizes and never make an action harder to reach.
fn preserves(a: Sample, b: Sample) -> Bool {
    has(a, "unsafe_sites") == has(b, "unsafe_sites") && safe(b, a.observations)
        && b.scroll <= a.scroll
        && b.offscreen <= a.offscreen
}

/// A tie keeps the earlier choice. Missing observations keep the baseline.
fn pick(xs: List<Sample>, size: Int) -> Int {
    if len(xs) != size || size == 0 {
        0
    } else {
        fold(
            range(size),
            0,
            |prior, i| if xs[i].edits > 0 && preserves(xs[0], xs[i])
                && xs[i].height < xs[prior].height {
                i
            } else {
                prior
            },
        )
    }
}

/// All components share the same passes through the browser. The combination needs its own
/// measurements because parents and children affect each other.
#[domain(presentation)]
system Search {
    params {
        components: List<Component> = [];
        pages: List<Sample> = [];
        improved: Int = 0;
    }

    state {
        choices: List<Choice> = component_choices();
        winners: List<Int> = [];
        passed: Bool = false;
    }

    let xs = params.pages;
    let valid = len(let.xs) == 2 && params.improved > 0 && preserves(let.xs[0], let.xs[1])
        && let.xs[1].height <= let.xs[0].height;

    invariant !state.passed || let.valid;
    invariant all(state.winners, |i| i >= 0 && i < len(state.choices));

    measure components = len(params.components);

    measure tuned = len(filter(state.winners, |i| i > 0));

    measure saved = if state.passed { let.xs[0].height - let.xs[1].height } else { 0 };

    measure scroll_saved = if state.passed { let.xs[0].scroll - let.xs[1].scroll } else { 0 };

    measure newly_in_view = if state.passed {
            let.xs[0].offscreen - let.xs[1].offscreen
        } else {
            0
        };

    measure improved = if state.passed { params.improved } else { 0 };

    operation compare() {
        let n = len(state.choices);
        update {
            winners: map(params.components, |c| pick(c.samples, n)),
            passed: let.valid,
        }
    }

    scenario run {
        step compare();
        expect {
            len(state.winners) == measures.components;
            measures.saved >= 0 && measures.scroll_saved >= 0 && measures.newly_in_view >= 0;
        }
    }

    scenario independent-choices {
        given {
            params: {
                components: [{samples: []}],
                pages: [
                    {
                        observations: 3,
                        height: 980,
                        overflow: 0,
                        clipped: 0,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 1,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 1,
                        scroll: 80,
                    },
                    {
                        observations: 3,
                        height: 960,
                        overflow: 0,
                        clipped: 0,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 1,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 1,
                        scroll: 80,
                    },
                ],
                improved: 2,
            },
        }
        step compare();
        expect {
            state.passed && measures.saved == 20 && measures.improved == 2;
            state.winners == [0];
            pick(params.pages, 2) == 1;
            pick(params.pages, 3) == 0;
            preserves(
                put(params.pages[0], "unsafe_sites", 0),
                put(params.pages[1], "unsafe_sites", 0),
            );
            !preserves(
                put(params.pages[0], "unsafe_sites", 0),
                put(params.pages[1], "unsafe_sites", 1),
            );
            pick([params.pages[0], params.pages[0], params.pages[1]], 3) == 2;
            all(
                [
                    {observations: 2},
                    {edits: 0},
                    {outside: 1},
                    {smaller: 1},
                    {farther: 1},
                    {offscreen: 2},
                    {scroll: 81},
                    {growth: 1},
                    {overflow: 1},
                    {clipped: 1},
                    {unsafe_sites: 1},
                    {small: 1},
                    {missing: 1},
                ],
                |fault| pick([params.pages[0], merge(params.pages[1], fault)], 2) == 0,
            );
        }
    }

    scenario reject-combination {
        given {
            params: {
                pages: [
                    {
                        observations: 3,
                        height: 980,
                        overflow: 0,
                        clipped: 0,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 1,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 1,
                        scroll: 80,
                    },
                    {
                        observations: 3,
                        height: 940,
                        overflow: 0,
                        clipped: 1,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 1,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 1,
                        scroll: 80,
                    },
                ],
                improved: 2,
            },
        }
        step compare();
        expect {
            !state.passed && measures.saved == 0;
        }
    }

    property safe-search {
        formula: "AG invariants";
    }

    explore {
        depth: 1;
        inputs: {compare: [{}]};
    }
}

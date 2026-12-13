/// Rank measured gap reductions by vertical scroll with the safety checks from component search.
package entaxis-ui-spacing;
layer world;
use entaxis-ui-evolve;

/// Compare one form rendered at the same set of viewport sizes.
domain spacing;

/// One control in stable form order. Its bounds can be fractional. Reach is scroll to its bottom.
struct FormTarget {
    width: Number,
    height: Number,
    missing: Bool,
    reach: Int,
    outside: Bool,
}

/// One rendering in its scrollport. The gap field is the reduction in logical pixels.
struct FormVariant {
    gap: Int,
    targets: List<FormTarget>,
    height: Int,
    scroll: Int,
    overflow: Int,
    clipped: Int,
}

/// One viewport containing the current form and its measured neighbors.
struct FormViewport {
    width: Int,
    height: Int,
    variants: List<FormVariant>,
}

/// The path starts at zero reduction. Only a feasible stopping point is a recommendation.
struct SpacingPath {
    path: List<Int>,
    best: Int?,
}

/// Measured reductions from the current gap, in ascending order.
fn spacing_gaps() -> List<Int> {
    [0, 4, 8, 12]
}

/// Reject incomplete geometry. Reach and the scrollport may round a pixel apart.
fn spacing_viewport(row: FormViewport) -> Bool {
    row.width > 0 && row.height > 0 && map(row.variants, |v| v.gap) == spacing_gaps()
        && len(row.variants[0].targets) > 0
        && all(
            row.variants,
            |v| v.height > 0 && v.scroll >= 0 && v.overflow >= 0 && contains([0, 1], v.clipped)
                && len(v.targets) == len(row.variants[0].targets)
                && all(
                    v.targets,
                    |t| t.width >= 0 && t.height >= 0 && t.reach >= 0
                        && (t.outside || t.reach <= v.scroll + 1)
                        && (t.missing || t.width > 0 && t.height > 0),
                ),
        )
}

/// Count a regression where it occurs. Improvements elsewhere cannot cancel it.
fn spacing_sample(rows: List<FormViewport>, i: Int) -> entaxis-ui-evolve::Sample {
    let trials = map(rows, |r| r.variants[i]);
    let base = flatten(map(rows, |r| r.variants[0].targets));
    let targets = flatten(map(trials, |v| v.targets));
    let indices = range(len(targets));
    {
        observations: len(rows),
        height: sum(map(trials, |v| v.height)),
        scroll: sum(map(trials, |v| v.scroll)),
        overflow: sum(map(trials, |v| v.overflow)),
        clipped: sum(map(trials, |v| v.clipped)),
        small: len(filter(targets, |t| min(t.width, t.height) < 44)),
        missing: len(filter(targets, |t| t.missing)),
        growth: len(
            filter(
                rows,
                |r| r.variants[i].height > r.variants[0].height
                    || r.variants[i].scroll > r.variants[0].scroll,
            ),
        ),
        edits: if i == 0 { 0 } else { 1 },
        outside: len(filter(targets, |t| t.outside)),
        smaller: len(
            filter(
                indices,
                |j| targets[j].width < base[j].width || targets[j].height < base[j].height,
            ),
        ),
        farther: len(filter(indices, |j| targets[j].reach > base[j].reach)),
        offscreen: len(filter(targets, |t| t.reach > 0)),
    }
}

/// Validate the full measurement matrix once. Repeated viewports cannot bias the objective.
fn spacing_samples(rows: List<FormViewport>) -> List<entaxis-ui-evolve::Sample> {
    if type_of(rows) != "list" || len(rows) == 0
        || !all(
            rows,
            |r| type_problems(r, "entaxis-ui-spacing/FormViewport") == [] && spacing_viewport(r),
        )
        || len(set(map(rows, |r| [r.width, r.height]))) != len(rows)
        || len(set(map(rows, |r| len(r.variants[0].targets)))) != 1 {
        []
    } else {
        map(range(len(spacing_gaps())), |i| spacing_sample(rows, i))
    }
}

/// Both searches need a baseline and the same ordered set of trial measurements.
fn spacing_ready(xs: List<entaxis-ui-evolve::Sample>) -> Bool {
    type_of(xs) == "list" && len(xs) == len(spacing_gaps())
        && all(
            xs,
            |s| type_problems(s, "entaxis-ui-evolve/Sample") == [] && all(values(s), |n| n >= 0),
        )
        && xs[0].edits == 0
}

/// Apply the existing component safety checks to a measured reduction.
fn spacing_allowed(xs: List<entaxis-ui-evolve::Sample>, i: Int) -> Bool {
    (i == 0 || xs[i].edits > 0) && xs[i].height > 0 && xs[i].height <= xs[0].height
        && preserves(xs[0], xs[i])
}

/// A local step must strictly reduce scrolling. Never cross an unsafe neighbor or a plateau.
fn spacing_climb(samples: List<entaxis-ui-evolve::Sample>) -> SpacingPath {
    let reductions = spacing_gaps();
    if !spacing_ready(samples) {
        {path: [], best: null}
    } else {
        let path = fold(
            range(len(reductions) - 1),
            [reductions[0]],
            |trace, i| if len(trace) == i + 1 && spacing_allowed(samples, i + 1)
                && samples[i + 1].scroll < samples[i].scroll {
                append(trace, reductions[i + 1])
            } else {
                trace
            },
        );
        {
            path: path,
            best: if spacing_allowed(samples, len(path) - 1) { last(path) } else { null },
        }
    }
}

/// Supply samples for reductions of 0, 4, 8 and 12 logical pixels. Zero is the current form. Sum
/// height and vertical scroll across viewports. Count regressions per viewport before summing.
#[domain(spacing)]
system Spacing {
    params {
        samples: List<entaxis-ui-evolve::Sample> = [];
        gap: Int = 0;
    }

    let reductions = spacing_gaps();
    let ready = spacing_ready(params.samples) && contains(let.reductions, params.gap);
    let index = index_of(let.reductions, params.gap);
    let trial = params.samples[let.index];
    let allowed = let.ready && spacing_allowed(params.samples, let.index);

    measure feasible = if let.allowed { 1 } else { 0 };

    measure reduction_px: px = params.gap;

    #[better(lower)]
    measure height_px: px = if let.ready { let.trial.height } else { 0 };

    #[better(lower)]
    measure scroll_px: px = if let.ready { let.trial.scroll } else { 0 };

    #[better(lower)]
    measure offscreen = if let.ready { let.trial.offscreen } else { 0 };

    scenario sample {
        expect {
            measures.feasible == 0 || measures.height_px > 0 && measures.scroll_px >= 0;
        }
    }

    /// A larger control fixes the small target. A plateau stops the climb before a better
    /// reduction.
    scenario adjacent {
        expect {
            {
                let t = {width: 80.5, height: 43.9, reach: 20, missing: false, outside: false};
                let start = {
                    gap: 0,
                    height: 520,
                    scroll: 40,
                    targets: [t],
                    overflow: 0,
                    clipped: 0,
                };
                let raised = merge(t, {height: 44, reach: 0});
                let next = merge(start, {gap: 4, height: 514, scroll: 30, targets: [raised]});
                let plateau = merge(next, {gap: 8, height: 502});
                let tight = merge(next, {gap: 12, height: 490, scroll: 0});
                let row = {width: 320, height: 480, variants: [start, next, plateau, tight]};
                let xs = spacing_samples([row]);
                xs[0].small == 1 && xs[0].offscreen == 1 && xs[1].small == 0
                    && xs[1].offscreen == 0
                    && xs[1].smaller == 0
                    && spacing_allowed(xs, 3)
                    && spacing_climb(xs) == {path: [0, 4], best: 4}
                    && spacing_climb([xs[0], merge(xs[1], {missing: 1}), xs[2], xs[3]])
                        == {path: [0], best: null}
                    && spacing_climb([xs[0], xs[1], merge(xs[2], {scroll: 15}), xs[3]])
                        == {path: [0, 4, 8, 12], best: 12}
            };
        }
    }

    /// A shorter page elsewhere cannot hide a local regression or lost control.
    scenario viewport-safety {
        expect {
            {
                let t = {width: 80, height: 44, reach: 10, missing: false, outside: false};
                let base = {
                    gap: 0,
                    height: 520,
                    scroll: 40,
                    targets: [t],
                    overflow: 0,
                    clipped: 0,
                };
                let variants = map(spacing_gaps(), |g| merge(base, {gap: g}));
                let short = merge(
                    base,
                    {gap: 4, height: 500, scroll: 20, targets: [merge(t, {reach: 0})]},
                );
                let lost = merge(t, {width: 79.9, missing: true, reach: 11, outside: true});
                let bad = merge(base, {gap: 4, height: 521, scroll: 41, targets: [lost]});
                let a = {
                    width: 320,
                    height: 480,
                    variants: [base, short, variants[2], variants[3]],
                };
                let b = {width: 390, height: 480, variants: [base, bad, variants[2], variants[3]]};
                let xs = spacing_samples([a, b]);
                xs[1].observations == 2 && xs[1].height == 1021 && xs[1].scroll == 61
                    && xs[1].growth == 1
                    && xs[1].outside == 1
                    && xs[1].missing == 1
                    && xs[1].smaller == 1
                    && xs[1].farther == 1
                    && xs[1].offscreen == 1
                    && spacing_climb(xs) == {path: [0], best: 0}
            };
        }
    }

    /// Partial captures, reordered reductions and duplicate viewport dimensions are unusable.
    scenario incomplete {
        expect {
            spacing_climb([]) == {path: [], best: null};
            spacing_samples([]) == [];
            {
                let t = {width: 80, height: 44, reach: 0, missing: false, outside: false};
                let v = {height: 480, scroll: 0, overflow: 0, clipped: 0, targets: [t]};
                let vs = map(spacing_gaps(), |g| merge(v, {gap: g}));
                let row = {width: 320, height: 480, variants: vs};
                spacing_samples([row, row]) == []
                    && spacing_samples([merge(row, {width: 0})]) == []
                    && all(
                        [[], reverse(vs), [vs[0], vs[1], vs[2]]],
                        |variants| spacing_samples([merge(row, {variants: variants})]) == [],
                    )
                    && all(
                        [
                            {targets: []},
                            {targets: [t, t]},
                            {targets: [remove(t, "reach")]},
                            {targets: [merge(t, {reach: 5})]},
                            {scroll: -1},
                            {clipped: 2},
                        ],
                        |fault| spacing_samples(
                            [merge(row, {variants: [vs[0], merge(vs[1], fault), vs[2], vs[3]]})],
                        )
                            == [],
                    )
            };
        }
    }

    /// The largest reduction clips a field. Both middle reductions save the same scroll.
    #[runs({
        empty: {objective: "compact"},
        search: {
            objective: "compact",
            params: {
                samples: [
                    {
                        observations: 3,
                        height: 1400,
                        overflow: 0,
                        clipped: 0,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 0,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 1,
                        scroll: 40,
                    },
                    {
                        observations: 3,
                        height: 1352,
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
                        scroll: 8,
                    },
                    {
                        observations: 3,
                        height: 1304,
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
                        scroll: 8,
                    },
                    {
                        observations: 3,
                        height: 1256,
                        overflow: 0,
                        clipped: 1,
                        small: 0,
                        missing: 0,
                        growth: 0,
                        edits: 1,
                        outside: 0,
                        smaller: 0,
                        farther: 0,
                        offscreen: 0,
                        scroll: 0,
                    },
                ],
            },
        },
    })]
    scenario reject-clipping {
        expect {
            runs.empty.feasible == 0 && runs.empty.best == null;
            runs.search.candidates == 4;
            runs.search.feasible == 3;
            runs.search.best.params.gap == 4;
            runs.search.best.measures.reduction_px == 4;
            runs.search.best.measures.scroll_px == 8;
        }
    }

    /// One pixel of scroll outweighs all three steps. Prefer the least reduction on a tie.
    objective compact {
        scenario: "sample";
        minimize: measures.scroll_px * 4 + idiv(measures.reduction_px, 4);
        subject_to: measures.feasible == 1;
        vary: {gap: [0, 4, 8, 12]};
    }
}

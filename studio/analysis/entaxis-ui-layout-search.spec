/// Turn paired screen observations into the same inputs for the spacing grid and neighbor climb.
package entaxis-ui-layout-search;
layer world;
use entaxis-ui-observations, entaxis-ui-spacing, entaxis-ui-evolve;

/// One screen at a time, retaining local failures across viewport sizes.
domain layouts;

/// The reduction is measured from the original layout in logical pixels.
struct LayoutVariant {
    gap: Int,
    gutter: Int,
    nodes: List<entaxis-ui-observations::Observation>,
}

/// Each viewport supplies the baseline and every declared reduction in order.
struct LayoutViewport {
    width: Int,
    height: Int,
    variants: List<LayoutVariant>,
}

/// Compare identities within the viewport. A different size may have a different control set. The
/// root reports the content width after any reserved scrollbar gutter.
fn layout_paired(row: LayoutViewport) -> Bool {
    let base = row.variants[0].nodes;
    all(
        row.variants,
        |v| {
            let root = v.nodes[0].measures;
            root.width > 0 && v.gutter >= 0 && root.width + v.gutter == row.width
                && root.height == row.height + root.scroll
                && root.visible == 1
                && has(root, "object_text")
                && len(v.nodes) == len(base)
                && all(
                    range(len(base)),
                    |i| {
                        let a = base[i];
                        let b = v.nodes[i];
                        a.key == b.key && a.parent == b.parent && a.tag == b.tag
                            && a.measures.controls == b.measures.controls
                            && b.measures.controls <= 1
                    },
                )
        },
    )
}

/// Count a page's height once. Nested scrollports add to the distance a reader must travel.
fn layout_geometry(v: LayoutVariant) -> entaxis-ui-spacing::FormVariant {
    let ms = pluck(v.nodes, "measures");
    let scroll = sum(pluck(ms, "scroll"));
    {
        gap: v.gap,
        height: ms[0].height,
        scroll: scroll,
        overflow: sum(pluck(ms, "overflow")),
        clipped: sum(pluck(ms, "clipped")),
        targets: map(
            filter(ms, |m| m.controls == 1),
            |m| {
                width: m.width,
                height: m.height,
                reach: m.reach,
                missing: m.visible == 0 || m.width == 0 || m.height == 0,
                outside: m.reach > scroll + 1,
            },
        ),
    }
}

/// A gain in one subtree cannot offset clipping, occlusion, bad text or worse reach elsewhere.
fn layout_unsafe(row: LayoutViewport, checks: List<List<entaxis-ui-observations::Result>>,
    i: Int) -> Int {
    let failed = pluck(filter(checks[i], |r| len(r.violations) > 0), "key");
    let regressed = regressed_components(
        row.variants[0].nodes,
        row.variants[i].nodes,
        checks[0],
        checks[i],
    );
    len(set(failed + regressed))
}

/// Incomplete or unpaired measurements invalidate the search. An unsafe reading disqualifies only
/// its reduction. Use the observed hit area, which includes labels and exempts inline links.
fn layout_samples(rows: List<LayoutViewport>) -> List<entaxis-ui-evolve::Sample> {
    if type_of(rows) != "list" || len(rows) == 0
        || !all(
            rows,
            |r| type_problems(r, "entaxis-ui-layout-search/LayoutViewport") == [] && r.width > 0
                && r.height > 0
                && pluck(r.variants, "gap") == spacing_gaps(),
        )
        || len(set(map(rows, |r| [r.width, r.height]))) != len(rows) {
        []
    } else {
        let checks = map(rows, |r| map(r.variants, |v| inspect_components(v.nodes, [])));
        if any(checks, |row| any(row, |results| len(results) == 0))
            || !all(rows, |row| layout_paired(row)) {
            []
        } else {
            let views = map(
                rows,
                |r| {
                    width: r.width,
                    height: r.height,
                    variants: map(r.variants, |v| layout_geometry(v)),
                },
            );
            map(
                range(len(spacing_gaps())),
                |i| {
                    let totals = map(checks, |row| row[i][0].kpis);
                    merge(
                        spacing_sample(views, i),
                        {
                            small: sum(pluck(totals, "subtree_small")),
                            offscreen: sum(pluck(totals, "subtree_offscreen")),
                            unsafe_sites: sum(
                                map(range(len(rows)), |j| layout_unsafe(rows[j], checks[j], i)),
                            ),
                        },
                    )
                },
            )
        }
    }
}

/// A synthetic page scrolls both its root and a panel containing one button.
fn layout_fixture(width: Int) -> LayoutViewport {
    let zero = from_entries(map(intrinsic_measures(), |k| [k, 0]));
    let visible = merge(zero, {visible: 1, object_text: 0, width: width - 15});
    let variants = map(
        spacing_gaps(),
        |g| {
            let root = merge(visible, {height: 540 - 2 * g, scroll: 60 - 2 * g});
            let panel = merge(visible, {height: 190, scroll: 24 - g, scrolling: 1});
            let button = merge(
                visible,
                {width: 84, height: 44, controls: 1, reach: 30 - g, offscreen: 1},
            );
            {
                gap: g,
                gutter: 15,
                nodes: [
                    {key: "$", parent: "", tag: "html", measures: root},
                    {key: "panel", parent: "$", tag: "section", measures: panel},
                    {key: "save", parent: "panel", tag: "button", measures: button},
                ],
            }
        },
    );
    {width: width, height: 480, variants: variants}
}

/// Replace just the third capture, leaving a feasible neighbor on each side.
fn layout_trial(row: LayoutViewport,
    nodes: List<entaxis-ui-observations::Observation>) -> LayoutViewport {
    let vs = row.variants;
    put(row, "variants", [vs[0], vs[1], put(vs[2], "nodes", nodes), vs[3]])
}

/// Exercise both the integrity boundary and the distinction between local and global search.
#[domain(layouts)]
system LayoutChecks {
    let phone = layout_fixture(390);
    let wide = layout_fixture(1280);
    let nodes = let.phone.variants[2].nodes;

    scenario paired {
        expect {
            {
                let xs = layout_samples([let.phone, let.wide]);
                pluck(xs, "height") == [1080, 1064, 1048, 1032]
                    && pluck(xs, "scroll") == [168, 144, 120, 96]
                    && all(xs, |s| s.observations == 2 && s.unsafe_sites == 0)
                    && spacing_climb(xs) == {path: spacing_gaps(), best: 12}
            };
        }
    }

    scenario blocked-neighbor {
        expect {
            {
                let ns = let.nodes;
                let faults = [
                    {width: 83},
                    {height: 43},
                    {clipped: 1},
                    {hidden: 1},
                    {occluded: 1},
                    {object_text: 1},
                    {small: 1},
                    {reach: 31},
                    {overflow: 2},
                    {visible: 0},
                ];
                all(
                    faults,
                    |fault| {
                        let button = put(ns[2], "measures", merge(ns[2].measures, fault));
                        let xs = layout_samples([layout_trial(let.phone, [ns[0], ns[1], button])]);
                        !spacing_allowed(xs, 2) && spacing_allowed(xs, 3)
                            && spacing_climb(xs) == {path: [0, 4], best: 4}
                    },
                )
            };
            {
                let ns = let.nodes;
                let panel = put(ns[1], "measures", put(ns[1].measures, "scroll", 25));
                let xs = layout_samples(
                    [let.wide, layout_trial(let.phone, [ns[0], panel, ns[2]])],
                );
                xs[2].scroll < xs[1].scroll && xs[2].unsafe_sites == 1 && !spacing_allowed(xs, 2)
                    && !preserves(xs[0], remove(xs[2], "unsafe_sites"))
            };
        }
    }

    scenario incomplete {
        expect {
            layout_samples([]) == [];
            layout_samples([let.phone, let.phone]) == [];
            layout_samples([put(let.phone, "width", 320)]) == [];
            layout_samples([let.phone, put(let.phone, "width", 1280)]) == [];
            {
                let vs = let.phone.variants;
                all(
                    [[vs[0]], [vs[0], vs[1], vs[1], vs[3]], reverse(vs)],
                    |trials| layout_samples([put(let.phone, "variants", trials)]) == [],
                )
            };
            {
                let ns = let.nodes;
                let bad = [
                    [],
                    [ns[0], ns[1]],
                    [ns[0], ns[2], ns[1]],
                    [ns[0], ns[1], ns[1]],
                    [ns[0], ns[1], put(ns[2], "parent", "$")],
                    [ns[0], ns[1], put(ns[2], "tag", "input")],
                    [ns[0], ns[1], put(ns[2], "key", "changed")],
                    [ns[0], ns[1], put(ns[2], "measures", remove(ns[2].measures, "reach"))],
                ];
                all(bad, |tree| layout_samples([layout_trial(let.phone, tree)]) == [])
            };
        }
    }
}

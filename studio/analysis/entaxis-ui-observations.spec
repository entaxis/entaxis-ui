/// Evaluate one measured component tree independently of the rendering target.
package entaxis-ui-observations;
layer world;

/// Browser and native targets provide their own measurements in logical pixels and counts.
domain observations;

/// Each key occurs once, after its parent. The root is "$" and has no parent.
struct Observation {
    key: String,
    parent: String,
    tag: String,
    measures: Map<String, Int>,
}

/// A subtree includes the selected component itself.
enum Aggregate { self, sum, max }

/// A smaller or larger observation respectively meets an inclusive limit.
enum Direction { lower, higher }

/// An exact component key or "*" names where to report this KPI. Omit limit to measure only.
struct Rule {
    key: String,
    name: String,
    measure: String,
    aggregate: Aggregate,
    better: Direction,
    limit: Int?,
}

/// Checks count local limits. A failure below the component counts once in descendants.
struct Result {
    key: String,
    kpis: Map<String, Int>,
    passed: Int,
    tested: Int,
    violations: List<String>,
    excess: Map<String, Int>,
    descendants: Int,
}

/// Child totals waiting for their parent. Only requested measures need propagation.
struct Totals {
    sums: Map<String, Int>,
    peaks: Map<String, Int>,
    failures: Int,
}

/// A review pairs like-for-like readings from the two trees used for the veto. A component's height
/// and scroll are local. Violations and the subtree KPIs include all descendants.
struct Comparison {
    current: Map<String, Int>,
    proposed: Map<String, Int>,
}

/// The target must distinguish a measured zero from a missing observation.
fn intrinsic_measures() -> List<String> {
    [
        "width",
        "height",
        "controls",
        "visible",
        "inactive",
        "hidden",
        "clipped",
        "offscreen",
        "overflow",
        "scroll",
        "small",
        "occluded",
        "reach",
        "scrolling",
    ]
}

/// Older captures have geometry alone. The root declares which columns every node reports. Never
/// count an unavailable text check as passed.
fn observed_columns(root: Observation) -> List<String> {
    let geometry = intrinsic_measures();
    if has(root.measures, "object_text") { append(geometry, "object_text") } else { geometry }
}

/// Never accept missing measurements, a second root, a cycle, or an unknown parent. Keep subtree
/// sums within the exact integer range of the JSON consumer.
fn valid_tree(nodes: List<Observation>, positions: Map<String, Int>) -> Bool {
    let required = observed_columns(nodes[0]);
    let largest = idiv(9007199254740991, max(1, len(nodes)));
    len(positions) == len(nodes) && nodes[0].key == "$" && nodes[0].parent == ""
        && all(
            range(len(nodes)),
            |i| {
                let n = nodes[i];
                n.key != "" && n.key != "*" && n.tag != ""
                    && (i == 0 || default(positions[n.parent], i) < i)
                    && all(required, |m| has(n.measures, m))
                    && has(n.measures, "object_text") == has(nodes[0].measures, "object_text")
                    && n.measures.visible <= 1
                    && n.measures.inactive <= 1
                    && n.measures.visible + n.measures.inactive <= 1
                    && all(values(n.measures), |v| v >= 0 && v <= largest)
            },
        )
}

/// Common and key-specific rules share one namespace at the selected component.
fn valid_rules(rules: List<Rule>, positions: Map<String, Int>, nodes: List<Observation>) -> Bool {
    let measures = observed_columns(nodes[0]);
    let common = pluck(filter(rules, |r| r.key == "*"), "name");
    all(
        rules,
        |r| (r.key == "*" || has(positions, r.key)) && trim(r.name) != ""
            && (contains(measures, r.measure)
                || r.key != "*" && r.aggregate == "self"
                    && has(nodes[positions[r.key]].measures, r.measure))
            && !startswith(r.name, "subtree_")
            && !contains(
                [
                    "hidden",
                    "clipped",
                    "occluded",
                    "overflow",
                    "object_text",
                    "violations",
                    "screen_ready_ms",
                    "load_ms",
                    "first_paint_ms",
                    "projection_ms",
                ],
                r.name,
            )
            && (r.key == "*" || !contains(common, r.name))
            && (!contains(measures, r.name) || r.name == r.measure && r.aggregate == "self"),
    )
        && len(set(map(rules, |r| [r.key, r.name]))) == len(rules)
}

/// Carry just the requested column totals up each edge.
fn combine(sums: List<String>, peaks: List<String>, m: Map<String, Int>,
    children: Totals) -> Totals {
    {
        sums: from_entries(map(sums, |k| [k, m[k] + default(children.sums[k], 0)])),
        peaks: from_entries(map(peaks, |k| [k, max(m[k], default(children.peaks[k], 0))])),
        failures: children.failures,
    }
}

/// Offscreen, reach, small targets and scrolling are optimization goals until given a limit.
fn assess(n: Observation, rules: List<Rule>, tree: Totals) -> Result {
    let m = n.measures;
    let base = {
        offscreen: m.offscreen,
        reach: m.reach,
        scroll: m.scroll,
        small: m.small,
        scrolling: m.scrolling,
        visible: m.visible,
        subtree_controls: tree.sums.controls,
        subtree_small: tree.sums.small,
        subtree_offscreen: tree.sums.offscreen,
        subtree_hidden: tree.sums.hidden,
        subtree_reach: tree.peaks.reach,
    };
    let text = has(m, "object_text");
    let kpis = merge(
        if text { put(base, "subtree_object_text", tree.sums.object_text) } else { base },
        from_entries(
            map(
                rules,
                |r| [
                    r.name,
                    if r.aggregate == "sum" {
                        tree.sums[r.measure]
                    } else if r.aggregate == "max" {
                        tree.peaks[r.measure]
                    } else {
                        m[r.measure]
                    },
                ],
            ),
        ),
    );
    let geometry = ["hidden", "clipped", "occluded", "overflow"];
    let automatic = if text { append(geometry, "object_text") } else { geometry };
    let fixed = filter(automatic, |k| m[k] > (if k == "overflow" { 1 } else { 0 }));
    let checks = filter(rules, |r| r.limit != null);
    let broken = filter(
        checks,
        |r| if r.better == "lower" { kpis[r.name] > r.limit } else { kpis[r.name] < r.limit },
    );
    let failures = flatten([fixed, pluck(broken, "name")]);
    let tested = len(automatic) + len(checks);
    {
        key: n.key,
        kpis: kpis,
        passed: tested - len(failures),
        tested: tested,
        violations: failures,
        excess: from_entries(
            flatten(
                [
                    map(fixed, |k| [k, m[k] - (if k == "overflow" { 1 } else { 0 })]),
                    map(broken, |r| [r.name, abs(kpis[r.name] - default(r.limit, 0))]),
                ],
            ),
        ),
        descendants: tree.failures,
    }
}

/// Only sum intrinsic measures collected in this capture and columns requested by rules.
fn subtotal_columns(root: Observation, rules: List<Rule>) -> List<String> {
    let common = ["controls", "small", "offscreen", "hidden"];
    let columns = if has(root.measures, "object_text") {
        append(common, "object_text")
    } else {
        common
    };
    let requested = pluck(filter(rules, |r| r.aggregate == "sum"), "measure");
    set(flatten([columns, requested]))
}

/// A reverse pass works for preorder and breadth-first input alike. Each child contributes once to
/// its direct parent. A child limit stays local even if an ancestor meets its own.
fn inspect_components(nodes: List<Observation>, rules: List<Rule>) -> List<Result> {
    let shape = type_of(nodes) == "list" && len(nodes) > 0 && type_of(rules) == "list"
        && all(nodes, |n| type_problems(n, "entaxis-ui-observations/Observation") == [])
        && all(rules, |r| type_problems(r, "entaxis-ui-observations/Rule") == []);
    let positions = if shape {
        from_entries(map(range(len(nodes)), |i| [nodes[i].key, i]))
    } else {
        {}
    };
    if !shape || !valid_tree(nodes, positions) || !valid_rules(rules, positions, nodes) {
        []
    } else {
        let groups = from_entries(map(group_by(rules, |r| r.key), |g| [g.key, g.rows]));
        let every = default(groups["*"], []);
        let sums = subtotal_columns(nodes[0], rules);
        let peaks = set(
            append(pluck(filter(rules, |r| r.aggregate == "max"), "measure"), "reach"),
        );
        let empty = {sums: {}, peaks: {}, failures: 0};
        let done = fold(
            reverse(nodes),
            {pending: {}, results: []},
            |a, n| {
                let children = default(a.pending[n.key], empty);
                let tree = combine(sums, peaks, n.measures, children);
                let local = flatten([every, default(groups[n.key], [])]);
                let result = assess(n, local, tree);
                let prior = default(a.pending[n.parent], empty);
                let total = {
                    sums: from_entries(
                        map(sums, |k| [k, tree.sums[k] + default(prior.sums[k], 0)]),
                    ),
                    peaks: from_entries(
                        map(peaks, |k| [k, max(tree.peaks[k], default(prior.peaks[k], 0))]),
                    ),
                    failures: prior.failures + children.failures + len(result.violations),
                };
                {
                    pending: put(remove(a.pending, n.key), n.parent, total),
                    results: append(a.results, result),
                }
            },
        );
        reverse(done.results)
    }
}

/// Compare the same component keys at one viewport. New violations cannot be paid for by
/// improvements elsewhere. Dropping a visible control is a regression even if no remaining control
/// violates a rule. As in the layout search, compare reach and scrolling at each site. A smaller
/// total can still conceal a new small target or an action that moved farther away.
fn regressed_components(before: List<Observation>, after: List<Observation>, base: List<Result>,
    now: List<Result>) -> List<String> {
    let previous = from_entries(map(base, |r| [r.key, r.excess]));
    let next = from_entries(map(after, |n| [n.key, n.measures]));
    let costs = ["small", "offscreen", "reach", "scroll", "scrolling"];
    let impaired = filter(
        before,
        |n| {
            let m = default(next[n.key], null);
            let active = n.measures.visible == 1 && n.measures.controls > 0;
            if m == null {
                active
            } else {
                active && (m.visible == 0 || m.inactive == 1 || m.controls < n.measures.controls)
                    || any(costs, |k| m[k] > n.measures[k])
            }
        },
    );
    let broken = filter(
        now,
        |r| {
            let prior = default(previous[r.key], {});
            any(r.violations, |k| r.excess[k] > default(prior[k], 0))
        },
    );
    set(flatten([pluck(impaired, "key"), pluck(broken, "key")]))
}

/// Add geometry and failure totals to the same component KPIs that the inspector checked.
fn review_readings(nodes: List<Observation>,
    results: List<Result>) -> Map<String, Map<String, Int>> {
    from_entries(
        map(
            range(len(nodes)),
            |i| {
                let r = results[i];
                let m = nodes[i].measures;
                [
                    r.key,
                    merge(
                        r.kpis,
                        {
                            height: m.height,
                            overflow: m.overflow,
                            violations: r.descendants + len(r.violations),
                        },
                    ),
                ]
            },
        ),
    )
}

/// Never pair siblings by position or substitute a zero for a missing reading.
fn pair_readings(before: Map<String, Map<String, Int>>,
    after: Map<String, Map<String, Int>>) -> Map<String, Comparison> {
    let shared = filter(keys(before), |key| has(after, key));
    from_entries(map(shared, |k| [k, {current: before[k], proposed: after[k]}]))
}

/// Index captures by one dimension. Keep input order to replay an identical seeded walk.
fn capture_groups(labels: List<String>) -> Map<String, List<Int>> {
    from_entries(map(group_by(range(len(labels)), |i| labels[i]), |g| [g.key, g.rows]))
}

/// For each capture in a group, record its slot once. A draw can skip that slot without copying or
/// scanning the whole group for every possible transition.
fn capture_slots(groups: Map<String, List<Int>>) -> Map<String, Int> {
    from_entries(
        flatten(map(values(groups), |members| map(range(len(members)), |i| [str(members[i]), i]))),
    )
}

/// Draw one of the group's other members.
fn other_capture(members: List<Int>, own: Int, draw: Int) -> Int {
    members[if draw < own { draw } else { draw + 1 }]
}

/// Give each adjacent destination equal probability. Skip this cell in both lists.
fn next_capture(i: Int, resize: List<Int>, navigate: List<Int>, page_slot: Int, size_slot: Int,
    sample: Number) -> Int {
    let count = len(resize) + len(navigate) - 2;
    let draw = floor(sample * count);
    if count == 0 {
        i
    } else if draw < len(resize) - 1 {
        other_capture(resize, page_slot, draw)
    } else {
        other_capture(navigate, size_slot, draw - len(resize) + 1)
    }
}

/// Draw a path over captured pages, never inventing a missing viewport. A step changes either the
/// page or the viewport. An isolated capture repeats itself. Duplicate captures at one page and
/// viewport represent a single destination.
fn capture_walk(pages: List<String>, viewports: List<String>, seed: Int, depth: Int) -> List<Int> {
    if len(pages) == 0 || len(pages) != len(viewports) || depth < 1 || depth > 10000 || seed < 0
        || !all(pages, |p| trim(p) != "")
        || !all(viewports, |v| trim(v) != "") {
        []
    } else {
        let cells = group_by(range(len(pages)), |i| [pages[i], viewports[i]]);
        let page = map(cells, |c| c.key[0]);
        let size = map(cells, |c| c.key[1]);
        let by_page = capture_groups(page);
        let by_size = capture_groups(size);
        let page_slots = capture_slots(by_page);
        let size_slots = capture_slots(by_size);
        let start = {index: floor(uniform(seed, 0) * len(cells)), step: 0};
        let visits = iterate(
            start,
            depth - 1,
            |v| {
                let i = v.index;
                let next = next_capture(
                    i,
                    by_page[page[i]],
                    by_size[size[i]],
                    page_slots[str(i)],
                    size_slots[str(i)],
                    uniform(seed, v.step + 1),
                );
                {index: next, step: v.step + 1}
            },
        );
        map(
            visits,
            |v| {
                let rows = cells[v.index].rows;
                if len(rows) == 1 {
                    rows[0]
                } else {
                    rows[floor(uniform(seed, 10000 + v.step) * len(rows))]
                }
            },
        )
    }
}

/// One operation evaluates the complete observation, without reading a platform or a file.
#[domain(observations)]
system Inspector {
    params {
        nodes: List<Observation> = [
            {
                key: "$",
                parent: "",
                tag: "page",
                measures: {
                    width: 320,
                    height: 480,
                    controls: 1,
                    visible: 1,
                    inactive: 0,
                    hidden: 0,
                    clipped: 0,
                    offscreen: 0,
                    overflow: 0,
                    scroll: 0,
                    small: 0,
                    occluded: 0,
                    object_text: 0,
                    reach: 0,
                    scrolling: 0,
                },
            },
        ];
        rules: List<Rule> = [];
        baseline: List<Observation> = [];
        compare: Bool = false;
    }

    state {
        results: List<Result> = [];
        regressions: List<String> = [];
        comparisons: Map<String, Comparison> = {};
    }

    invariant len(state.results) == 0 || len(state.results) == len(params.nodes);

    measure tested = sum(pluck(state.results, "tested"));

    measure passed = sum(pluck(state.results, "passed"));

    #[better(lower)]
    measure failures = sum(map(state.results, |r| len(r.violations)));

    #[better(lower)]
    measure regressions = len(state.regressions);

    /// The caller can replay the same measurements with another set of limits.
    operation simulate(rules: List<Rule>?) {
        let limits = default(rules, params.rules);
        let xs = inspect_components(params.nodes, limits);
        let base = inspect_components(params.baseline, limits);
        require !params.compare || len(base) > 0 else invalid;
        require len(xs) > 0
                    && (len(params.baseline) == 0
                        || len(base) > 0
                            && observed_columns(params.nodes[0])
                                == observed_columns(params.baseline[0])) else invalid;
        update {
            results: xs,
            comparisons: if params.compare {
                pair_readings(
                    review_readings(params.baseline, base),
                    review_readings(params.nodes, xs),
                )
            } else {
                {}
            },
            regressions: if len(base) == 0 {
                []
            } else {
                regressed_components(params.baseline, params.nodes, base, xs)
            },
        }
    }

    scenario run {
        step simulate();
        expect {
            len(state.results) == len(params.nodes);
            measures.tested == measures.passed + measures.failures;
            state.results[0].descendants + len(state.results[0].violations) == measures.failures;
        }
    }

    /// Interleaved branches stop a failure or a measurement leaking across siblings.
    scenario nested {
        given {
            params: {
                nodes: [
                    {
                        key: "$",
                        parent: "",
                        tag: "page",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 0,
                            visible: 0,
                            inactive: 0,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 1,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "left",
                        parent: "$",
                        tag: "form",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 1,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 8,
                            small: 0,
                            occluded: 0,
                            reach: 7,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "right",
                        parent: "$",
                        tag: "group",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 2,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 2,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 60,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "leaf",
                        parent: "left",
                        tag: "input",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 1,
                            visible: 0,
                            inactive: 0,
                            hidden: 1,
                            clipped: 1,
                            offscreen: 1,
                            overflow: 0,
                            scroll: 0,
                            small: 1,
                            occluded: 1,
                            reach: 20,
                            scrolling: 0,
                        },
                    },
                ],
                rules: [
                    {
                        key: "*",
                        name: "total",
                        measure: "controls",
                        aggregate: "sum",
                        better: "higher",
                        limit: 1,
                    },
                    {
                        key: "left",
                        name: "peak",
                        measure: "reach",
                        aggregate: "max",
                        better: "lower",
                        limit: 20,
                    },
                    {
                        key: "left",
                        name: "noScroll",
                        measure: "scroll",
                        aggregate: "self",
                        better: "lower",
                        limit: 0,
                    },
                    {
                        key: "$",
                        name: "reachable",
                        measure: "offscreen",
                        aggregate: "sum",
                        better: "lower",
                        limit: 0,
                    },
                    {
                        key: "$",
                        name: "distance",
                        measure: "reach",
                        aggregate: "max",
                        better: "lower",
                    },
                    {
                        key: "leaf",
                        name: "shown",
                        measure: "visible",
                        aggregate: "self",
                        better: "higher",
                        limit: 1,
                    },
                ],
            },
        }
        step simulate() expect {
            pluck(state.results, "key") == ["$", "left", "right", "leaf"];
            pluck(state.results, "descendants") == [6, 4, 0, 0];
            pluck(state.results, "violations") == [
                ["reachable"],
                ["noScroll"],
                ["overflow"],
                ["hidden", "clipped", "occluded", "shown"],
            ];
            state.results[0].kpis.total == 4 && state.results[0].kpis.distance == 60;
            state.results[0].kpis.subtree_controls == 4;
            state.results[0].kpis.subtree_reach == 60;
            state.results[0].excess.reachable > 0;
            state.results[1].kpis.total == 2 && state.results[1].kpis.peak == 20;
            state.results[3].kpis.small == 1 && state.results[3].kpis.visible == 0;
            measures.failures == 7 && measures.tested == 24 && measures.passed == 17;
            measures.regressions == 0;
        };
        step simulate(rules: []) expect {
            measures.tested == 16 && measures.failures == 4;
            state.results[0].descendants == 4;
        };
    }

    /// A sibling's lower failure count cannot hide the loss of a visible control.
    scenario preservation {
        given {
            params: {
                compare: true,
                baseline: [
                    {
                        key: "$",
                        parent: "",
                        tag: "page",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 0,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 1,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "send",
                        parent: "$",
                        tag: "button",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 1,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "edit",
                        parent: "$",
                        tag: "input",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 1,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                ],
                nodes: [
                    {
                        key: "$",
                        parent: "",
                        tag: "page",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 0,
                            visible: 1,
                            inactive: 0,
                            hidden: 0,
                            clipped: 1,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "edit",
                        parent: "$",
                        tag: "input",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 0,
                            visible: 0,
                            inactive: 1,
                            hidden: 0,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                    {
                        key: "add",
                        parent: "$",
                        tag: "button",
                        measures: {
                            width: 320,
                            height: 480,
                            controls: 1,
                            visible: 1,
                            inactive: 0,
                            hidden: 1,
                            clipped: 0,
                            offscreen: 0,
                            overflow: 0,
                            scroll: 0,
                            small: 0,
                            occluded: 0,
                            reach: 0,
                            scrolling: 0,
                        },
                    },
                ],
            },
        }
        step simulate();
        expect {
            state.regressions == ["add", "edit", "send"];
            len(state.comparisons) == 2 && has(state.comparisons, "edit");
            state.comparisons.edit.current.visible == 1;
            state.comparisons.edit.proposed.visible == 0;
            state.comparisons["$"].current.subtree_controls == 2;
            state.comparisons["$"].proposed.violations == measures.failures;
            measures.regressions == 3 && measures.failures == 2;
            regressed_components(params.nodes, params.nodes, state.results, state.results) == [];
        }
    }

    /// One limit per component. Preserve the count so a second defect is a regression.
    scenario exposed-text {
        expect {
            {
                let root = params.nodes[0];
                let label = merge(root, {key: "label", parent: "$"});
                let broken = merge(label, {measures: put(label.measures, "object_text", 2)});
                let legacy = merge(root, {measures: remove(root.measures, "object_text")});
                let clean = inspect_components([root, label], []);
                let bad = inspect_components([root, broken], []);
                let old = inspect_components([legacy], []);
                clean[1].passed == 5 && clean[1].tested == 5
                    && bad[0].kpis.subtree_object_text == 2
                    && bad[0].descendants == 1
                    && bad[1].violations == ["object_text"]
                    && bad[1].excess.object_text == 2
                    && regressed_components([root, label], [root, broken], clean, bad)
                        == ["label"]
                    && regressed_components([root, broken], [root, label], bad, clean) == []
                    && old[0].tested == 4
                    && !has(old[0].kpis, "subtree_object_text")
                    && inspect_components([legacy, label], []) == []
                    && inspect_components([root, merge(legacy, {key: "label", parent: "$"})], [])
                        == []
            };
        }
    }

    /// A target-size win cannot offset a regression on another component.
    scenario tradeoffs {
        expect {
            {
                let root = params.nodes[0];
                let small = merge(root, {measures: put(root.measures, "small", 1)});
                let child = merge(root, {key: "action", parent: "$"});
                all(
                    ["small", "offscreen", "reach", "scroll", "scrolling"],
                    |k| {
                        let worse = merge(child, {measures: put(child.measures, k, 1)});
                        regressed_components([small, child], [root, worse], [], []) == ["action"]
                            && regressed_components([small, worse], [root, child], [], []) == []
                    },
                )
            };
        }
    }

    /// Missing columns and conflicting names must never silently pass a screen.
    scenario malformed {
        expect {
            {
                let root = params.nodes[0];
                let child = merge(root, {key: "a", parent: "$"});
                let orphans = [root, merge(child, {parent: "b"}), merge(child, {key: "b"})];
                inspect_components(orphans, []) == []
                    && inspect_components([root, child, child], []) == []
                    && inspect_components([merge(root, {key: "another"})], []) == []
                    && inspect_components(
                        [merge(root, {measures: remove(root.measures, "hidden")})],
                        [],
                    )
                        == []
                    && all(
                        [{visible: 2}, {inactive: 1}, {height: 1.2}, {controls: -1}],
                        |fault| inspect_components(
                            [merge(root, {measures: merge(root.measures, fault)})],
                            [],
                        )
                            == [],
                    )
            };
            {
                let r = {
                    key: "$",
                    name: "limit",
                    measure: "reach",
                    aggregate: "max",
                    better: "lower",
                    limit: 0,
                };
                inspect_components(params.nodes, [r, r]) == []
                    && inspect_components(params.nodes, [r, merge(r, {key: "*"})]) == []
                    && all(
                        [
                            {name: "hidden"},
                            {name: "object_text"},
                            {measure: "unknown"},
                            {aggregate: "foo"},
                            {better: "foo"},
                        ],
                        |fault| inspect_components(params.nodes, [merge(r, fault)]) == [],
                    )
            };
        }
    }

    scenario invalid-observation {
        given { params: {nodes: []} }
        step simulate() refused(invalid);
    }

    scenario invalid-rule {
        given {
            params: {
                rules: [
                    {
                        key: "missing",
                        name: "peak",
                        measure: "width",
                        aggregate: "max",
                        better: "lower",
                    },
                ],
            },
        }
        step simulate() refused(invalid);
    }

    explore {
        depth: 1;
        inputs: {
            simulate: [
                {},
                {
                    rules: [
                        {
                            key: "missing",
                            name: "shown",
                            measure: "visible",
                            aggregate: "sum",
                            better: "higher",
                            limit: 1,
                        },
                    ],
                },
            ],
        };
    }
}

/// A seeded walk over existing observations performs no input or network operations.
#[domain(observations)]
system Walk {
    params {
        pages: List<String> = ["overview", "overview", "detail", "detail"];
        viewports: List<String> = ["mobile", "wide", "mobile", "wide"];
        seed: Int = 1;
        depth: Int = 8;
    }

    state {
        indices: List<Int> = [];
    }

    invariant len(state.indices) == 0 || len(state.indices) == params.depth;
    invariant all(state.indices, |i| i >= 0 && i < len(params.pages));

    measure visited = len(set(state.indices));

    /// Select another seeded path without reloading the observation catalog.
    operation simulate(seed: Int?) {
        let visits = capture_walk(
            params.pages,
            params.viewports,
            default(seed, params.seed),
            params.depth,
        );
        require len(visits) > 0 else invalid;
        update {
            indices: visits,
        }
    }

    scenario run {
        step simulate();
        expect {
            len(state.indices) == params.depth;
        }
    }

    scenario reproducible {
        step simulate() expect {
            state.indices == [1, 3, 2, 0, 2, 0, 2, 3];
            measures.visited == 4;
            capture_walk(params.pages, params.viewports, 2, 8) != state.indices;
            capture_walk(params.pages, params.viewports, 1, 1) == [1];
            capture_walk(params.pages, params.viewports, 1, 0) == [];
            capture_walk(params.pages, params.viewports, 1, 10001) == [];
            capture_walk(params.pages, params.viewports, -1, 8) == [];
        };
        step simulate(seed: 2) expect {
            state.indices == capture_walk(params.pages, params.viewports, 2, params.depth);
        };
    }

    scenario invalid-dimensions {
        given { params: {viewports: []} }
        step simulate() refused(invalid);
    }

    scenario isolated {
        given { params: {pages: ["single"], viewports: ["mobile"], depth: 3} }
        step simulate();
        expect {
            state.indices == [0, 0, 0];
            measures.visited == 1;
        }
    }

    /// Two captures at one location do not create a spurious navigation.
    scenario repeated-cells {
        given {
            params: {pages: ["one", "one", "two"], viewports: ["wide", "wide", "wide"], depth: 9},
        }
        step simulate();
        expect {
            all(
                range(params.depth - 1),
                |i| params.pages[state.indices[i]] != params.pages[state.indices[i + 1]],
            );
        }
    }

    explore {
        depth: 1;
        inputs: {simulate: {seed: [-1, 1, 2]}};
    }
}

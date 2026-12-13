/// Compare a measured KPI with an explicit reference observation.
package entaxis-ui-history;
layer world;

/// The host keeps the samples and supplies the comparison scope for each one.
domain history;

/// A command site counts structural change sets once, even across many viewports.
struct SiteCount {
    page: String,
    path: String,
    count: Int,
    parent: String?,
}

/// The verified review supplies an entry for each site with untested combinations.
struct Gap {
    path: String,
    remaining: Int,
}

/// Matched denominators keep partial and complete coverage distinct.
struct Counts {
    total: Int,
    pending: Int,
}

/// Time is in milliseconds. An omitted or null value means no measurement was available.
struct Point {
    at: Int,
    value: Int?,
    scope: String,
}

/// A neutral measure reports movement without assigning a preference.
enum Direction { lower, higher, neutral }

/// Only comparisons with two distinct, present and compatible endpoints have a delta.
enum Change { initial, missing, incompatible, unchanged, increased, decreased, improved, regressed }

/// A flag marks a present observation in the same scope as the last point.
struct Comparison {
    delta: Int?,
    change: Change,
    comparable: List<Bool>,
}

/// Sum the selected sites without multiplying them by page visits.
fn counts(sites: List<SiteCount>, gaps: Map<String, Int>) -> Counts {
    {total: sum(pluck(sites, "count")), pending: sum(map(sites, |s| default(gaps[s.path], 0)))}
}

/// Keep both the timestamps and the largest possible signed difference exact in JSON.
fn valid_history(points: List<Point>) -> Bool {
    type_of(points) == "list" && len(points) > 0 && all(
        range(len(points)),
        |i| {
            let p = points[i];
            type_problems(p, "entaxis-ui-history/Point") == [] && p.at >= 0
                && p.at <= 9007199254740991
                && (i == 0 || p.at > points[i - 1].at)
                && trim(p.scope) != ""
                && (default(p.value, null) == null
                    || p.value >= -4503599627370495 && p.value <= 4503599627370495)
        },
    )
}

/// Interpret the signed difference with the preference of this KPI.
fn movement(delta: Int, direction: Direction) -> Change {
    if delta == 0 {
        "unchanged"
    } else if direction == "neutral" {
        if delta > 0 { "increased" } else { "decreased" }
    } else if (direction == "higher") == (delta > 0) {
        "improved"
    } else {
        "regressed"
    }
}

examples movement {
    case(-3, "lower") => "improved";
    case(3, "lower") => "regressed";
    case(-3, "higher") => "regressed";
    case(3, "higher") => "improved";
    case(3, "neutral") => "increased";
    case(-3, "neutral") => "decreased";
    case(0, "neutral") => "unchanged";
}

/// Compare exactly the requested endpoints. No earlier sample substitutes for a missing value.
fn compare_history(points: List<Point>, direction: String, baseline: Int) -> Comparison? {
    if !valid_history(points) || type_problems(direction, "entaxis-ui-history/Direction") != []
        || type_of(baseline) != "number"
        || floor(baseline) != baseline
        || baseline < 0
        || baseline >= len(points) {
        null
    } else {
        let latest = last(points);
        let reference = points[baseline];
        let flags = map(points, |p| p.scope == latest.scope && default(p.value, null) != null);
        let absent = default(latest.value, null) == null || default(reference.value, null) == null;
        let different = latest.scope != reference.scope;
        let initial = baseline == len(points) - 1;
        let delta = if absent || different || initial {
            null
        } else {
            latest.value - reference.value
        };
        {
            delta: delta,
            change: if absent {
                "missing"
            } else if different {
                "incompatible"
            } else if initial {
                "initial"
            } else {
                movement(delta, direction)
            },
            comparable: flags,
        }
    }
}

/// Validate the inventory and the review totals before assigning page and component KPIs.
#[domain(history)]
system Coverage {
    params {
        sites: List<SiteCount> = [
            {page: "one", path: "a", count: 4},
            {page: "one", path: "b", count: 2},
            {page: "two", path: "c", count: 1},
        ];
        gaps: List<Gap> = [{path: "a", remaining: 3}, {path: "c", remaining: 1}];
        total: Int = 7;
        remaining: Int = 4;
    }

    state {
        site: Counts = {total: 0, pending: 0};
        pages: Map<String, Counts> = {};
        components: Map<String, Counts> = {};
    }

    operation inspect() {
        let limits = from_entries(map(params.sites, |s| [s.path, s.count]));
        let gaps = from_entries(map(params.gaps, |g| [g.path, g.remaining]));
        let parents = group_by(filter(params.sites, |s| has(s, "parent")), |s| s.parent);
        let site = counts(params.sites, gaps);
        require len(keys(limits)) == len(params.sites) && len(params.sites) > 0
                    && all(
                        params.sites,
                        |s| s.page != "" && s.path != "" && s.count > 0,
                    ) else inventory;
        require all(
                    parents,
                    |g| g.key != "" && !has(limits, g.key) && len(set(pluck(g.rows, "page"))) == 1,
                ) else ambiguous-parent;
        require len(keys(gaps)) == len(params.gaps)
                    && all(
                        params.gaps,
                        |g| g.remaining > 0 && g.remaining <= default(limits[g.path], 0),
                    ) else unknown-gap;
        require site.total == params.total && site.pending == params.remaining else inconsistent;
        update {
            site: site,
            pages: from_entries(
                map(group_by(params.sites, |s| s.page), |g| [g.key, counts(g.rows, gaps)]),
            ),
            components: from_entries(
                map(params.sites, |s| [s.path, counts([s], gaps)])
                    + map(parents, |g| [g.key, counts(g.rows, gaps)]),
            ),
        }
    }

    scenario run {
        step inspect() expect {
            state.site.total == params.total && state.site.pending == params.remaining;
        };
    }

    scenario group {
        step inspect() expect {
            state.pages.one == {total: 6, pending: 3};
            state.components.b == {total: 2, pending: 0};
        };
    }

    /// A parent aggregates its controls without counting their transitions twice.
    scenario controls {
        given {
            params: {
                sites: [
                    {page: "one", path: "a", count: 4, parent: "form"},
                    {page: "one", path: "b", count: 4, parent: "form"},
                    {page: "two", path: "c", count: 2, parent: "other"},
                ],
                total: 10,
            },
        }
        step inspect() expect {
            state.site == {total: 10, pending: 4};
            state.pages.one == state.components.form;
            state.components.form == {total: 8, pending: 3};
            state.components.a == {total: 4, pending: 3};
        };
    }

    scenario ambiguous {
        given { params: {sites: [{page: "one", path: "a", count: 2, parent: "a"}]} }
        step inspect() refused(ambiguous-parent);
    }

    scenario unknown {
        given { params: {gaps: [{path: "other", remaining: 4}]} }
        step inspect() refused(unknown-gap);
    }

    scenario repeated {
        given { params: {gaps: [{path: "a", remaining: 2}, {path: "a", remaining: 2}]} }
        step inspect() refused(unknown-gap);
    }

    scenario duplicate-site {
        given {
            params: {
                sites: [{page: "one", path: "a", count: 4}, {page: "one", path: "a", count: 2}],
            },
        }
        step inspect() refused(inventory);
    }

    scenario too-many {
        given { params: {gaps: [{path: "b", remaining: 4}]} }
        step inspect() refused(unknown-gap);
    }

    scenario missing {
        given { params: {gaps: []} }
        step inspect() refused(inconsistent);
    }
}

/// Evaluate a chronological history. A caller can select another reference in the same series.
#[domain(history)]
system Trend {
    params {
        points: List<Point> = [
            {at: 0, value: 42, scope: "mobile"},
            {at: 1, value: 0, scope: "wide"},
            {at: 2, value: null, scope: "mobile"},
            {at: 3, value: 40, scope: "mobile"},
        ];
        direction: String = "lower";
        baseline: Int = 0;
    }

    state {
        delta: Int? = null;
        change: Change = "initial";
        comparable: List<Bool> = [];
    }

    invariant len(state.comparable) == 0 || len(state.comparable) == len(params.points);
    invariant (state.delta == null) == contains(
        ["initial", "missing", "incompatible"],
        state.change,
    );
    invariant state.change != "unchanged" || state.delta == 0;

    operation compare(baseline: Int?) {
        let result = compare_history(
            params.points,
            params.direction,
            default(baseline, params.baseline),
        );
        require result != null else invalid;
        update {
            delta: result.delta,
            change: result.change,
            comparable: result.comparable,
        }
    }

    scenario run {
        step compare();
        expect {
            len(state.comparable) == len(params.points);
        }
    }

    /// Reselecting a reference must clear the previous difference if comparison becomes impossible.
    scenario select {
        step compare() expect {
            state.delta == -2 && state.change == "improved";
            state.comparable == [true, false, false, true];
        };
        step compare(baseline: 1) expect { state.change == "incompatible" && state.delta == null; };
        step compare(baseline: 2) expect { state.change == "missing" && state.delta == null; };
        step compare(baseline: 3) expect { state.change == "initial" && state.delta == null; };
        step compare(baseline: 4) refused(invalid);
        step compare(baseline: -1) refused(invalid);
    }

    /// Mark historical values that can be plotted even when the most recent attempt failed.
    scenario no-latest {
        given {
            params: {
                points: [
                    {at: 1, value: 0, scope: "wide"},
                    {at: 2, value: 12, scope: "mobile"},
                    {at: 3, scope: "wide"},
                ],
            },
        }
        step compare() expect {
            state.delta == null && state.change == "missing";
            state.comparable == [true, false, false];
        };
    }

    scenario signed {
        given {
            params: {
                direction: "higher",
                points: [
                    {at: 0, value: -4503599627370495, scope: "wide"},
                    {at: 1, value: 4503599627370495, scope: "wide"},
                    {at: 9007199254740991, value: 4503599627370495, scope: "wide"},
                ],
            },
        }
        step compare() expect {
            state.delta == 9007199254740990 && state.change == "improved";
            state.comparable == [true, true, true];
        };
        step compare(baseline: 1) expect { state.delta == 0 && state.change == "unchanged"; };
    }

    scenario malformed {
        expect {
            compare_history([], "lower", 0) == null;
            compare_history(params.points, "other", 0) == null;
            compare_history(reverse(params.points), "lower", 0) == null;
            compare_history([params.points[0], params.points[0]], "lower", 0) == null;
            all(
                [
                    {at: -1},
                    {at: 1.5},
                    {at: 9007199254740992},
                    {scope: " "},
                    {value: 1.5},
                    {value: 4503599627370496},
                    {value: -4503599627370496},
                ],
                |fault| compare_history([merge(params.points[0], fault)], "higher", 0) == null,
            );
        }
    }

    explore {
        depth: 1;
        inputs: {compare: {baseline: [0, 1, 2, 3, 4]}};
    }
}

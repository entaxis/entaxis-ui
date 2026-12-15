/// Join a portable screen to declaration locations, model coverage and actual target observations.
package entaxis-ui-screen-tools;
layer world;
use entaxis-ui-compose, entaxis-ui-author, entaxis-ui-tools, entaxis-ui-engine,
    entaxis-ui-observations, entaxis-ui-evolve;

/// A declaration may be in a package part. Never put source text or machine paths into a preview.
struct Definition {
    name: String,
    file: String,
    span: entaxis-ui-engine::UiSpan,
}

/// Intrinsic measurements of a single declared site, independent of target geometry. Native options
/// are selectable even where their operating system exposes no separate layout box.
struct SiteCoverage {
    path: List<String>,
    control: String,
    definition: String,
    enabled_states: Int,
    transitions: Int,
    values: Int,
}

/// Existing screen clients use the same byte ranges as checked JSX owners.
fn component_span(tokens: List<entaxis-ui-tools::Token>,
    name: String) -> entaxis-ui-engine::UiSpan? {
    jsx_component_span(tokens, name)
}

/// A checked instance points to its original declaration, including across nested layouts.
fn screen_definitions(screen: entaxis-ui-compose::Screen) -> List<Definition> {
    map(
        jsx_sources(pluck(screen.sites, "definition")),
        |s| {name: s.name, file: s.file, span: s.span},
    )
}

/// The native form owns submission. Option transitions live on the owning choice.
fn site_coverage(site: entaxis-ui-compose::Site,
    model: entaxis-ui-compose::Playback) -> SiteCoverage {
    let sites = model.screen.sites;
    let path = site.path;
    let id = site.key;
    let form = find(sites, |s| s.control == "Form" && slice(path, 0, len(s.path)) == s.path);
    let option = site.control == "Option";
    let owner = if option {
        path[len(path) - 2]
    } else if site.control == "SubmitButton" && form != null {
        last(form.path)
    } else {
        id
    };
    let actions = map(
        model.frames,
        |frame| count(frame.moves, |m| m.id == owner && (!option || m.value == id)),
    );
    let readings = map(model.frames, |f| default(f.values[owner], null));
    {
        path: path,
        control: site.control,
        definition: site.definition,
        enabled_states: count(actions, |n| n > 0),
        transitions: sum(actions),
        values: len(set(filter(readings, |v| v != null))),
    }
}

/// Controls inherit the Inspector's geometry and scalar text invariants. Also require an active
/// action to meet the 44 pixel target and expose subtree reach as a directed KPI.
fn screen_rules(sites: List<entaxis-ui-compose::Site>) -> List<entaxis-ui-observations::Rule> {
    let controls = filter(
        sites,
        |s| contains(["Choice", "ActionButton", "SubmitButton"], s.control),
    );
    [{key: "*", name: "maximum_reach", measure: "reach", aggregate: "max", better: "lower"}]
        + map(
            controls,
            |s| {
                key: "#" + s.key,
                name: "undersized_target",
                measure: "small",
                aggregate: "self",
                better: "lower",
                limit: 0,
            },
        )
}

/// A missing instance is a failed observation, never a zero. Native options have no DOM box.
fn screen_inspect(screen: entaxis-ui-compose::Screen,
    nodes: List<entaxis-ui-observations::Observation>,
    extra: List<entaxis-ui-observations::Rule>) -> List<entaxis-ui-observations::Result> {
    let parents = from_entries(map(nodes, |n| [n.key, n.parent]));
    let controls = filter(screen.sites, |s| s.control != "Option");
    if screen.code != "" || any(
        controls,
        |s| default(parents["#" + s.key], "")
            != (if s.parent == "" { "$" } else { "#" + s.parent }),
    ) {
        []
    } else {
        inspect_components(nodes, screen_rules(controls) + extra)
    }
}

/// The same component constraints apply at each reachable state. A missing measurement fails
/// closed, even on an initial view with no previous run for comparison.
fn screen_readings(screen: entaxis-ui-compose::Screen,
    views: List<List<entaxis-ui-observations::Observation>>,
    baseline: List<List<entaxis-ui-observations::Observation>>) -> List<json> {
    if len(baseline) != 0 && len(baseline) != len(views) {
        []
    } else {
        map(
            range(len(views)),
            |i| {
                let v = views[i];
                let results = screen_inspect(screen, v, []);
                let failed = filter(results, |r| r.tested < 5 || len(r.violations) > 0);
                let before = if len(baseline) > 0 { baseline[i] } else { [] };
                let base = if len(baseline) > 0 { screen_inspect(screen, before, []) } else { [] };
                let lost = if len(base) > 0 {
                    regressed_components(before, v, base, results)
                } else {
                    []
                };
                {
                    passed: len(results) > 0 && len(failed) == 0 && len(lost) == 0
                        && (len(baseline) == 0 || len(base) > 0),
                    tested: sum(pluck(results, "tested")),
                    failed: pluck(failed, "key"),
                    violations: from_entries(map(failed, |r| [r.key, r.violations])),
                    regressions: lost,
                    reach: if len(results) > 0 { results[0].kpis.maximum_reach } else { null },
                }
            },
        )
    }
}

/// An incomplete series cannot establish a peak, even if its other visits passed.
fn visit_peak(readings: List<json>) -> json {
    if len(readings) == 0 || any(readings, |r| r.reach == null) {
        null
    } else {
        max(pluck(readings, "reach"))
    }
}

examples visit_peak {
    case([]) => null;
    case([{reach: 30}, {reach: null}]) => null;
    case([{reach: 0}]) => 0;
}

/// Every occurrence counts. In particular a clean arrival must not hide a failure on return. The
/// two runs share a trace. Compare only observations at the same step and size.
fn visit_summary(states: List<Int>, readings: List<json>, baseline: List<json>) -> json {
    let n = len(states);
    if n == 0 || len(readings) != n || len(baseline) != 0 && len(baseline) != n {
        {}
    } else {
        let failed = filter(range(n), |i| !readings[i].passed);
        {
            passed: len(failed) == 0,
            failed: failed,
            steps: n,
            states: len(set(states)),
            tested: sum(pluck(readings, "tested")),
            reach: visit_peak(readings),
            before: visit_peak(baseline),
            regressions: sum(map(readings, |row| len(row.regressions))),
        }
    }
}

examples visit_summary {
    case([], [], []) => {};
    case([1], [], []) => {};
    case([1], [{passed: true}], [{}, {}]) => {};
    case(
        [1, 0, 1],
        [
            {passed: true, reach: 30, tested: 6, regressions: []},
            {passed: true, reach: 20, tested: 5, regressions: []},
            {passed: false, reach: 40, tested: 6, regressions: ["#title"]},
        ],
        [{reach: 30}, {reach: 20}, {reach: 30}],
    ) => {
             passed: false,
             failed: [2],
             steps: 3,
             states: 2,
             tested: 17,
             reach: 40,
             before: 30,
             regressions: 1,
         };
}

/// Reuse measurements for identical snapshots without collapsing their positions in the walk. Each
/// group holds indexes into paired observations for a single viewport.
fn screen_visits(screen: entaxis-ui-compose::Screen,
    views: List<List<entaxis-ui-observations::Observation>>,
    baseline: List<List<entaxis-ui-observations::Observation>>, groups: List<json>) -> json {
    let before = if len(baseline) == 0 { [] } else { screen_readings(screen, baseline, []) };
    let readings = screen_readings(screen, views, baseline);
    if len(readings) == 0 || any(
        groups,
        |g| len(g.states) != len(g.rows) || any(g.rows, |i| i < 0 || i >= len(readings)),
    ) {
        {}
    } else {
        {
            readings: readings,
            summaries: map(
                groups,
                |g| visit_summary(
                    g.states,
                    map(g.rows, |i| readings[i]),
                    if len(before) > 0 { map(g.rows, |i| before[i]) } else { [] },
                ),
            ),
        }
    }
}

/// Components expose eligible reductions only. The target measures feasible changes and Search
/// checks their consequences together before any layout can be accepted.
fn screen_tuning(screen: entaxis-ui-compose::Screen) -> Map<String, List<entaxis-ui-evolve::Choice>> {
    let groups = ["Row", "Grid", "Column", "Collection", "Form", "Tabs", "Tab"];
    let sizes = ["TextField", "Checkbox", "Choice", "ActionButton", "SubmitButton", "Dialog"];
    let variants = component_choices();
    from_entries(
        map(
            screen.sites,
            |site| {
                let group = contains(groups, site.control);
                let candidates = if group {
                    variants
                } else if contains(sizes, site.control) {
                    filter(variants, |c| c.gap == 0)
                } else {
                    []
                };
                [site.key, candidates]
            },
        ),
    )
}

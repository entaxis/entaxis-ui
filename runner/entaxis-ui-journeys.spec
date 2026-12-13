/// Compile route checks through the catalog journey dialect. A host supplies public path parameters
/// and a session for each shell, never credentials in the plan.
package entaxis-ui-journeys;
use ui-journey;

/// One browser arrival. The same journey may run in several viewport cells.
struct Arrival {
    page: String,
    path: String,
    width: Int,
    height: Int,
    steps: List<Any>,
}

/// Every element of a served browser-app remains visible in the inventory. Only explicitly sampled
/// operations can issue a write. No second declaration of a screen or its fields.
struct BrowserSite {
    screen: String,
    element: String,
    kind: String,
    component: String,
    operation: String,
    input: Any,
    expected: Any,
    steps: List<Any>,
    gap: String,
}

/// Use every route at the first viewport and every canonical page at each additional viewport.
fn route_journeys(app: Any, viewports: List<String>) -> List<Arrival> {
    let cells = uj_cells({viewports: viewports});
    flatten(
        map(
            range(len(cells)),
            |i| {
                let v = cells[i];
                let routes = filter(app.routes, |r| i == 0 || app.pages[r.page].path == r.path);
                map(
                    routes,
                    |r| {
                        page: r.page,
                        path: r.path,
                        width: v.width,
                        height: v.height,
                        steps: [
                            uj_step({open: r.path}, 0),
                            uj_step({expect: {screen: r.page}}, 1),
                        ],
                    },
                )
            },
        ),
    )
}

/// Aliases are navigations too. Every canonical page is tested on mobile.
fn route_widths() -> List<Int> {
    let app = {
        pages: {home: {path: "/"}},
        routes: [{path: "/", page: "home"}, {path: "/home", page: "home"}],
    };
    pluck(route_journeys(app, ["1280x720", "390x844"]), "width")
}

examples route_widths {
    case() => [1280, 1280, 390];
}

/// Entry examples belong to the owner. Row, context and generated arguments require their own
/// fixtures. A missing or ambiguous binding stays in the inventory as a gap.
fn browser_site(screen: String, e: Any, policies: Any) -> BrowserSite {
    let name = default(e.name, "");
    let args = default(e.input, {});
    let entries = filter(keys(args), |k| args[k].from == "entry");
    let policy = default(policies[name], {});
    let fields = default(policy.fields, {});
    let complete = len(entries) > 0 && len(entries) == len(keys(fields))
        && all(
            entries,
            |k| {
                let rule = default(fields[k], {});
                let samples = default(rule.samples, {});
                contains(["String", "string"], default(args[k].type, ""))
                    && type_of(default(samples.change, null)) == "string"
                    && type_of(default(samples.canonical, null)) == "string"
            },
        );
    let gap = if e.kind != "operation" {
        "No inline submission"
    } else if default(e.per, null) != null || any(
        keys(args),
        |k| !contains(["entry", "literal"], args[k].from),
    ) {
        "Needs a bound fixture"
    } else if default(policy.partial, false) || !complete {
        "Needs a complete entry policy"
    } else {
        ""
    };
    let actions = if gap == "" {
        [{open: screen}, {expect: {screen: screen}}]
            + map(entries, |k| {act: {role: "textbox", name: k, enter: fields[k].samples.change}})
            + [
                {act: {role: "button", name: e.id, press: true}},
                {expect: {ran: {operation: name, times: 1}}},
            ]
    } else {
        []
    };
    {
        screen: screen,
        element: e.id,
        kind: e.kind,
        component: default(e.component, ""),
        operation: name,
        input: args,
        expected: if gap == "" {
            from_entries(map(entries, |k| [k, fields[k].samples.canonical]))
        } else {
            {}
        },
        steps: map(range(len(actions)), |i| uj_step(actions[i], i)),
        gap: gap,
    }
}

/// Project the resolved catalog model directly. Never execute arbitrary external links.
fn browser_journeys(model: Any, policies: Any) -> List<BrowserSite> {
    flatten(map(model.screens, |s| map(s.elements, |e| browser_site(s.id, e, policies))))
}

/// Only a fully classified submission receives executable steps.
fn inline_steps(valid: Bool) -> List<String> {
    let field = {samples: {change: "New", canonical: "New"}};
    let form = {
        id: "save",
        kind: "operation",
        name: "save",
        input: {title: {from: "entry", type: "string"}},
    };
    let policies = if valid { {save: {fields: {title: field}}} } else { {} };
    let model = {screens: [{id: "home", elements: [form]}]};
    pluck(browser_journeys(model, policies)[0].steps, "verb")
}

examples inline_steps {
    case(true) => ["open", "expect", "act", "act", "expect"];
    case(false) => [];
}

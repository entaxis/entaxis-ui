systems 2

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
    row: String?,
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

/// A choice must select one declared wire value. Typed Int, Bool, Number, and String entries are
/// validated strictly against their declared type.
fn inline_sample(arg: Any, rule: Any) -> Bool {
    let samples = default(rule.samples, {});
    let change = default(samples.change, null);
    let canonical = default(samples.canonical, null);
    let choices = default(arg.values, []);
    let raw_t = lower(replace(str(default(arg.type, "")), "?", ""));
    if arg.from == "choice" {
        type_of(change) == "string" && type_of(canonical) == "string"
            && type_of(choices) == "list" && all(choices, |v| type_of(v) == "string")
            && len(set(choices)) == len(choices)
            && contains(choices, change)
            && canonical == change
    } else if raw_t == "bool" {
        type_of(change) == "bool" && type_of(canonical) == "bool"
    } else if raw_t == "int" {
        type_of(change) == "int" && type_of(canonical) == "int"
    } else if raw_t == "number" {
        contains(["int", "number"], type_of(change))
            && contains(["int", "number"], type_of(canonical))
    } else {
        type_of(change) == "string" && type_of(canonical) == "string"
            && contains(["string", ""], raw_t)
    }
}

/// Entry examples belong to the owner. A button without controls needs explicit consent in an
/// empty, complete policy. Row/pin arguments require an explicit `row` key on the policy (never
/// falling back to the first row).
fn browser_site(screen: String, e: Any, policies: Any) -> BrowserSite {
    let name = default(e.name, "");
    let args = default(e.input, {});
    let entries = filter(keys(args), |k| contains(["entry", "choice"], args[k].from));
    let policy = default(policies[name], {});
    let fields = default(policy.fields, {});
    let row_key = if has(policy, "row") && policy.row != null && trim(str(policy.row)) != "" {
        str(policy.row)
    } else {
        null
    };
    let uses_row = default(e.per_query, null) != null
        || any(keys(args), |k| contains(["row", "row-key", "pin"], args[k].from));
    let has_unsupported_arg = any(
        keys(args),
        |k| !contains(["entry", "choice", "literal", "row", "row-key", "pin"], args[k].from),
    );
    let complete = type_of(default(policy.fields, null)) == "map"
        && (len(entries) > 0 || default(policy.partial, null) == false)
        && len(entries) == len(keys(fields))
        && all(entries, |k| inline_sample(args[k], default(fields[k], {})));
    let gap = if e.kind != "operation" {
        "No inline submission"
    } else if default(e.per, null) != null || has_unsupported_arg || (uses_row && row_key == null) {
        "Needs a bound fixture"
    } else if default(policy.partial, false) || !complete {
        "Needs a complete entry policy"
    } else {
        ""
    };
    let actions = if gap == "" {
        [{open: screen}, {expect: {screen: screen}}]
            + map(
                entries,
                |k| if args[k].from == "choice" {
                    {act: {role: "combobox", name: k, choose: fields[k].samples.change}}
                } else if lower(replace(str(default(args[k].type, "")), "?", "")) == "bool" {
                    {act: {role: "checkbox", name: k, toggle: fields[k].samples.change}}
                } else {
                    {act: {role: "textbox", name: k, enter: str(fields[k].samples.change)}}
                },
            )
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
        row: row_key,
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

/// No control can opt itself in. Unknown choices and incomplete bindings stay pending.
fn inline_controls(args: Any, policy: Any) -> List<String> {
    let form = {id: "save", kind: "operation", name: "save", input: args};
    pluck(browser_site("home", form, {save: policy}).steps, "how")
}

examples inline_controls {
    case(
        {x: {from: "literal", value: "yes"}},
        {partial: false, fields: {}},
    ) => ["", "screen", "press", "ran"];
    case({}, {}) => [];
    case({}, {fields: {}}) => [];
    case({}, {partial: true, fields: {}}) => [];
    case({}, {partial: false}) => [];
    case({x: {from: "context"}}, {partial: false, fields: {}}) => [];
    case(
        {x: {from: "entry", type: "string?"}},
        {fields: {x: {samples: {change: "x", canonical: "X"}}}},
    ) => ["", "screen", "enter", "press", "ran"];
    case(
        {x: {from: "choice", values: ["a", "b"]}},
        {fields: {x: {samples: {change: "b", canonical: "b"}}}},
    ) => ["", "screen", "choose", "press", "ran"];
    case(
        {x: {from: "choice", values: ["a", "b"]}},
        {fields: {x: {samples: {change: "c", canonical: "c"}}}},
    ) => [];
    case(
        {x: {from: "choice", values: ["a", "b"]}},
        {fields: {x: {samples: {change: "b", canonical: "a"}}}},
    ) => [];
    case(
        {x: {from: "choice", values: ["a", "a"]}},
        {fields: {x: {samples: {change: "a", canonical: "a"}}}},
    ) => [];
}

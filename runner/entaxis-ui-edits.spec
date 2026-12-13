/// Compile interaction obligations from checked pages. No browser, data store or credentials.
package entaxis-ui-edits;
use entaxis-ui-surface;

/// One field declared by the component. A bound identity is route data.
struct Control {
    key: String,
    path: String,
    label: String,
    hidden: Bool,
    bound: Bool,
    conditional: Bool,
    kind: String,
}

/// A command is identified by its declaring site, even when two pages call the same endpoint.
struct Site {
    area: String,
    page: String,
    component: String,
    term: Int,
    path: String,
    command: String,
    form: Bool,
    loads: String,
    fields: List<Control>,
}

/// Test values come from the contract owner, independently of the input normalizer. Omit invalid or
/// conflict when no such partition is declared.
struct Example {
    key: String,
    initial: String,
    change: String,
    canonical: String,
    required: Bool,
    invalid: String?,
    conflict: String?,
}

/// Read an optional member in a partially static control record.
fn pick(item: Any, k: String) -> Any {
    if contains(["record", "map"], type_of(item)) && has(item, k) { item[k] } else { null }
}

/// A property can be dynamic. Never mistake a missing list for a control.
fn many(item: Any, k: String) -> List<Any> {
    let v = pick(item, k);
    if type_of(v) == "list" { v } else { [] }
}

/// Resolve only literals and structural constructors. Dynamic references stay unknown. Terms have
/// already been checked for backwards references by the surface owner.
fn structure(c: entaxis-ui-surface::Component) -> List<Any> {
    fold(
        c.terms,
        [],
        |seen, t| {
            let v = if t.op == "literal" {
                t.value
            } else if t.op == "list" {
                map(t.args, |i| seen[i])
            } else if t.op == "control" || t.op == "record" {
                fold(
                    range(len(t.keys)),
                    {},
                    |props, i| {
                        let key = t.keys[i];
                        let value = seen[t.args[i]];
                        if key != "" {
                            put(props, key, value)
                        } else if contains(["map", "record"], type_of(value)) {
                            merge(props, value)
                        } else {
                            props
                        }
                    },
                )
            } else {
                null
            };
            append(seen, v)
        },
    )
}

/// Propagate declared paths from each owning control to its arguments.
fn scopes(c: entaxis-ui-surface::Component, values: List<Any>) -> Map<String, String> {
    fold(
        reverse(range(len(c.terms))),
        {},
        |paths, i| {
            let here = default(pick(values[i], "data-ui-path"), default(pick(paths, str(i)), ""));
            fold(c.terms[i].args, put(paths, str(i), here), |result, j| put(result, str(j), here))
        },
    )
}

/// Collect plain fields, grouped fields, tab fields and tab groups.
fn controls(v: Any) -> List<Control> {
    let tabs = many(v, "tabs");
    let owners = [v] + tabs + flatten(map([v] + tabs, |tab| many(tab, "groups")));
    flatten(
        map(
            owners,
            |owner| map(
                many(owner, "fields"),
                |f| {
                    let visible = pick(f, "visible");
                    let parent = pick(owner, "visible");
                    let name = default(pick(f, "field"), default(pick(f, "name"), ""));
                    {
                        key: name,
                        path: default(pick(f, "data-ui-path"), ""),
                        label: default(pick(f, "label"), name),
                        hidden: visible == false || visible == "false" || parent == false
                            || parent == "false",
                        bound: startswith(default(pick(f, "binds"), ""), "params."),
                        conditional: visible != null && !contains(["false", "true"], str(visible))
                            || parent != null && !contains(["false", "true"], str(parent)),
                        kind: default(
                            pick(f, "as"),
                            if pick(f, "choice") == null { "text" } else { "choice" },
                        ),
                    }
                },
            ),
        ),
    )
}

/// The compiler lifts every command to a named argument. Include forms without submit bindings too.
fn sites_in(area: String, page: String, c: entaxis-ui-surface::Component) -> List<Site> {
    let selected = filter(
        range(len(c.terms)),
        |i| c.terms[i].symbol == "Form" || contains(c.terms[i].keys, "does"),
    );
    if len(selected) == 0 {
        []
    } else {
        let values = structure(c);
        let paths = scopes(c, values);
        map(
            selected,
            |i| {
                let item = values[i];
                {
                    area: area,
                    page: page,
                    component: c.name,
                    term: i,
                    path: paths[str(i)],
                    command: default(pick(item, "does"), ""),
                    form: c.terms[i].symbol == "Form",
                    loads: default(pick(pick(item, "loads"), "view"), ""),
                    fields: controls(item),
                }
            },
        )
    }
}

/// Derive the inventory from the same declarations that produced the browser files.
fn discover(units: List<entaxis-ui-surface::Surface>) -> List<Site> {
    flatten(map(units, |u| flatten(map(u.views, |c| sites_in(u.area, u.id, c)))))
}

/// Fields that accept input, including conditional fields. Missing prerequisites are reported.
fn editable(site: Site) -> List<Control> {
    filter(site.fields, |f| !f.hidden && !f.bound)
}

/// Common text, tag and email fixtures. A field may supply an explicit example record instead. Keep
/// expected storage separate from the production formatter.
fn edit_example(key: String, rule: Any) -> Example {
    let custom = pick(rule, "samples");
    let login = pick(rule, "mode") == "email";
    let tags = pick(rule, "limit") != null;
    let change = if login {
        "edited@example.invalid"
    } else if tags {
        "sales, support"
    } else {
        "Sam Sample Jr"
    };
    let max = default(pick(rule, "max"), 0);
    let required = default(pick(rule, "required"), false);
    if custom != null {
        merge(custom, {key: key, required: required})
    } else {
        {
            key: key,
            required: required,
            initial: if login {
                "initial@example.invalid"
            } else if tags {
                "initial"
            } else {
                "Sample"
            },
            change: change,
            canonical: change,
            invalid: if login {
                "missing-address"
            } else if required {
                "  "
            } else if max > 0 {
                join_with(map(range(max + 1), |i| "x"), "")
            } else {
                null
            },
            conflict: if pick(rule, "duplicate") == null {
                null
            } else if login {
                "TAKEN@example.invalid"
            } else {
                "Reserved"
            },
        }
    }
}

/// A missing owner or unavailable field stays visible in the denominator. The kernel explores each
/// selected profile. The inventory needs only the number of possible change sets.
fn edit_inventory(units: List<entaxis-ui-surface::Surface>, commands: List<String>,
    policies: Any) -> Any {
    let sites = discover(units);
    let covered = pluck(sites, "command");
    let selected = filter(
        sites,
        |s| s.form && default(pick(pick(policies, s.command), "partial"), false),
    );
    {
        missing: filter(commands, |command| !contains(covered, command)),
        contracts: map(sites, |s| {site: s, count: fold(editable(s), 1, |n, f| n * 2)}),
        profiles: map(
            selected,
            |s| {
                let rules = policies[s.command].fields;
                let fields = editable(s);
                let valid = s.loads != "" && len(fields) > 0 && len(fields) == len(keys(rules))
                    && len(set(pluck(fields, "key"))) == len(fields)
                    && len(set(pluck(fields, "path"))) == len(fields)
                    && all(fields, |f| f.key != "" && f.path != "" && has(rules, f.key));
                {
                    path: s.path,
                    fields: if valid {
                        map(fields, |f| edit_example(f.key, rules[f.key]))
                    } else {
                        []
                    },
                }
            },
        ),
    }
}

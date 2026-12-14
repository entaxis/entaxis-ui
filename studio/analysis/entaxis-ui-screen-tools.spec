/// Join a portable screen to declaration locations, model coverage and actual target observations.
package entaxis-ui-screen-tools;
layer world;
use entaxis-ui-compose, entaxis-ui-tools, entaxis-ui-engine, entaxis-ui-observations,
    entaxis-ui-evolve;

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

/// Use Core's byte positions, including in files containing non-ASCII text. The component body
/// itself is one opaque region in the token stream.
fn component_span(tokens: List<entaxis-ui-tools::Token>,
    name: String) -> entaxis-ui-engine::UiSpan? {
    let heads = filter(
        range(len(tokens)),
        |i| i > 0 && tokens[i - 1].text == "component" && tokens[i - 1].class == "ident"
            && tokens[i].depth == 0
            && tokens[i].text == name,
    );
    if len(heads) != 1 {
        null
    } else {
        let start = tokens[heads[0] - 1];
        let body = find(tokens, |t| t.start > start.start && t.depth == 0 && t.text == "{");
        if body == null || !has(body, "close") {
            null
        } else {
            {line: start.line, column: start.col, start: start.start, end: body.close + 1}
        }
    }
}

/// Tokenize a file once, regardless of how many instances bind to each component.
fn screen_definitions(screen: entaxis-ui-compose::Screen) -> List<Definition> {
    let names = set(pluck(screen.sites, "definition"));
    let packages = group_by(filter(names, |n| contains(n, "/")), |n| first(split(n, "/")));
    flatten(
        map(
            packages,
            |group| {
                let root = spec_source(group.key);
                let files = if root == null { [] } else { [root] + default(root.parts, []) };
                flatten(
                    map(
                        files,
                        |file| {
                            let tokens = spec_tokens(file.text);
                            let uses = filter(
                                group.rows,
                                |id| default(decl("component:" + id).file, root.file) == file.file,
                            );
                            let spans = map(
                                uses,
                                |id| {
                                    name: id,
                                    file: file.file,
                                    span: if has(tokens, "error") {
                                        null
                                    } else {
                                        component_span(tokens, last(split(id, "/")))
                                    },
                                },
                            );
                            filter(spans, |s| s.span != null)
                        },
                    ),
                )
            },
        ),
    )
}

/// The native form owns submission. Option transitions live on the owning choice.
fn site_coverage(site: entaxis-ui-compose::Site, sites: List<entaxis-ui-compose::Site>,
    model: entaxis-ui-compose::Playback) -> SiteCoverage {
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

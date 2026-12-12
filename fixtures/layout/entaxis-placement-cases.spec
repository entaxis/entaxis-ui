/// End-to-end placement checks project typed inputs before asking for geometry.
package entaxis-placement-cases;
use entaxis-ui, entaxis-ui-engine, entaxis-ui-placement;

/// The actual chapter definition, based on a permitted snapshot of its four public text fields.
fn placement_chapter() -> entaxis-ui-engine::UiTree {
    let p = eui_compile(eui_chapter_definition(), "web-static/1");
    let s = {
        revision: 1,
        text: {
            "c.id": "state",
            "c.title": "The state space",
            "c.number": "04",
            "c.lead": "Explore.",
            "c.minutes": "6 min",
        },
        routes: {state: "state.html"},
    };
    eui_project(p, s, eui_empty()).tree
}

/// Use a named ancestor, choose the first matching declaration, and keep every child path.
fn placement_chapter_case(width: Number) -> List<Number> {
    let tree = placement_chapter();
    let body = find(tree.nodes, |n| n.id == "body");
    let kids = filter(tree.nodes, |n| n.kind == "Text");
    let pref = from_entries(map(kids, |c| [c.path, {width: 64, height: 20}]));
    let env = {
        width: width,
        offers: {pane: width, viewport: 1200},
        preferred: pref,
        tokens: {"space.sm": 8, "space.lg": 24},
        variants: [
            {when: {name: "wide", ancestor: "pane", min_width: 480}, layout: {kind: "row"}},
            {when: {name: "compact"}, layout: {}},
        ],
    };
    let placement = eui_place_group(tree, body.path, env);
    let r = placement.result;
    if r.findings != [] || pluck(r.frames, "id") != pluck(kids, "path")
        || placement.variant != (if width >= 480 { "wide" } else { "compact" }) {
        []
    } else {
        [r.width, r.height] + pluck(r.frames, "x") + pluck(r.frames, "y")
    }
}

examples placement_chapter_case {
    case(479) => [479, 152, 24, 24, 24, 24, 24, 52, 80, 108];
    case(480) => [480, 68, 24, 96, 168, 240, 24, 24, 24, 24];
    case(481) => [481, 68, 24, 96, 168, 240, 24, 24, 24, 24];
}

/// An omitted branch takes no space. Numeric and text keys stay distinct through placement.
fn placement_list_case(show: Bool) -> List<Number> {
    let p = eui_compile(
        {
            schema: "entaxis:ui/1",
            symbol: "Rail",
            root: "rail",
            nodes: [
                {id: "rail", kind: "Row", children: ["choice", "repeat"], layout: {gap: "10"}},
                {id: "choice", kind: "Choose", test: "show", children: ["marker"]},
                {id: "marker", kind: "Text", text: "marker", layout: {width: "20", height: "14"}},
                {id: "repeat", kind: "Repeat", key: "id", source: "items", children: ["item"]},
                {id: "item", kind: "Text", text: "name", layout: {width: "fill", height: "16"}},
            ],
        },
        "headless/1",
    );
    let s = {
        revision: 1,
        text: {marker: "+"},
        flags: {show: show},
        collections: {
            items: [{text: {id: "1", name: "Red"}}, {numbers: {id: 1}, text: {name: "Blue"}}],
        },
    };
    let update = eui_project(p, s, eui_empty());
    let place = eui_place_group(update.tree, update.tree.nodes[0].path, {width: 200});
    pluck(place.result.frames, "width")
}

examples placement_list_case {
    case(true) => [20, 80, 80];
    case(false) => [95, 95];
}

/// A changed offer neither creates a new generation nor hides invalid sizes.
fn placement_bad_case(env: entaxis-ui-placement::Placement) -> List<String> {
    let tree = placement_chapter();
    let parent = find(tree.nodes, |n| n.id == "body");
    pluck(eui_place_group(tree, parent.path, env).result.findings, "code")
}

examples placement_bad_case {
    case(
        {width: 320, tokens: {"space.sm": 8, "space.lg": 16}},
    ) => ["UI105", "UI105", "UI105", "UI105"];
    case({width: 320}) => ["UI100"];
    case({tokens: {"space.sm": 8, "space.lg": 16}}) => ["UI101"];
    case(
        {
            width: 320,
            offers: {body: 320},
            variants: [
                {when: {name: "wide", ancestor: "body", min_width: 300}, layout: {}},
                {when: {name: "small"}, layout: {}},
            ],
        },
    ) => ["UI103"];
    case(
        {width: 320, variants: [{when: {name: "plain"}, layout: {unknown_scale: "blue"}}]},
    ) => ["UI401"];
}

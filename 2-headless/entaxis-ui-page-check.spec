systems 2

/// Independent observations of full page projections. The walkers in the browser and the Linux host
/// never read these expectations.
package entaxis-ui-page-check;
use entaxis-ui, entaxis-ui-engine;

/// Only the application's route is needed to join a projection to a rendered frame.
#[open(true)]
struct PageRoute {
    path: String,
}

/// A portable tree with its host-owned content.
struct BoundPage {
    page: PageRoute,
    root: entaxis-ui::PageNode,
}

/// The exact data exported by the checked tutorial production.
struct PageEdition {
    schema: String,
    layouts: List<entaxis-ui::PageLayout>,
    pages: List<BoundPage>,
}

/// A widget trace made by walking the live window.
#[open(true)]
struct ObservedItem {
    id: String,
    kind: String,
    role: String,
    layout: String,
    href: String,
    x: Int,
    y: Int,
    width: Int,
    height: Int,
}

/// One visible tree at a particular viewport width.
struct ObservedPage {
    width: Int,
    path: String,
    nodes: List<ObservedItem>,
}

/// Keep a separate path for reading order. IDs survive a reorder.
struct Region {
    node: entaxis-ui::PageNode,
    order: String,
}

/// Which children are exposed by this frame. A grid repeats its track sequence.
fn exposed_children(region: Region, frames: Map<String, entaxis-ui::PageVariant>) -> List<Region> {
    let n = region.node;
    let kids = default(n.children, []);
    let tracks = default(frames[n.layout].tracks, [0]);
    let indexes = filter(
        range(len(kids)),
        |i| tracks[mod(i, len(tracks))] != -1
            && default(frames[kids[i].layout].tracks, [0]) != [-1],
    );
    map(indexes, |i| {node: kids[i], order: eui_order(region.order, i)})
}

/// Read in document order without relying on the order in a native widget collection.
fn expected_nodes(root: entaxis-ui::PageNode,
    frames: Map<String, entaxis-ui::PageVariant>) -> List<entaxis-ui::PageNode> {
    let walk = fold(
        range(16),
        {seen: [], level: [{node: root, order: ""}]},
        |a, i| {
            seen: a.seen + a.level,
            level: flatten(map(a.level, |r| exposed_children(r, frames))),
        },
    );
    pluck(sort_by(walk.seen, |r| r.order), "node")
}

examples expected_nodes {
    case(
        {
            id: "row",
            kind: "Row",
            layout: "pair",
            children: [
                {id: "rail", kind: "Text", text: "A"},
                {id: "center", kind: "Text", text: "B"},
            ],
        },
        {pair: {max: 600, gap: 12, inset: 10, limit: 0, tracks: [-1, 0]}},
    ) => [
             {
                 id: "row",
                 kind: "Row",
                 layout: "pair",
                 children: [
                     {id: "rail", kind: "Text", text: "A"},
                     {id: "center", kind: "Text", text: "B"},
                 ],
             },
             {id: "center", kind: "Text", text: "B"},
         ];
}

/// Check the region hierarchy's order, roles, routes, visibility and layout choices.
fn same_page(tree: BoundPage, layouts: List<entaxis-ui::PageLayout>, actual: ObservedPage) -> Bool {
    let frames = from_entries(
        map(layouts, |rule| {key: rule.name, value: page_frame(rule, actual.width)}),
    );
    let expected = expected_nodes(tree.root, frames);
    tree.page.path == actual.path && len(expected) == len(actual.nodes)
        && all(
            range(len(expected)),
            |i| expected[i].id == actual.nodes[i].id && expected[i].kind == actual.nodes[i].kind
                && default(if(i < len(expected), expected[i], null).layout, "") == actual.nodes[i].layout
                && default(if(i < len(expected), expected[i], null).role, "") == actual.nodes[i].role
                && default(if(i < len(expected), expected[i], null).href, default(if(i < len(expected), expected[i], null).card.href, ""))
                    == actual.nodes[i].href
                && actual.nodes[i].width > 0
                && actual.nodes[i].height > 0,
        )
}

/// Every viewport must contain each projected page exactly once in publication order.
fn verified_pages(edition: PageEdition, observed: List<ObservedPage>) -> Bool {
    let routes = pluck(pluck(edition.pages, "page"), "path");
    edition.schema == "entaxis:pages/1" && len(routes) > 0 && len(set(routes)) == len(routes)
        && len(observed) == 2 * len(routes)
        && all([375, 1280], |w| pluck(filter(observed, |item| item.width == w), "path") == routes)
        && all(
            observed,
            |actual| same_page(
                find(edition.pages, |tree| tree.page.path == actual.path),
                edition.layouts,
                actual,
            ),
        )
}

examples verified_pages {
    case({schema: "entaxis:pages/1", layouts: [], pages: []}, []) => false;
}

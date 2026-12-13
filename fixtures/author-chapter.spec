/// Independent target checks for the chapter component authored in JSX.
package author-chapter;
use entaxis-ui, entaxis-ui-engine, entaxis-ui-chapter-jsx, entaxis-ui-jsx, entaxis-ui-web,
    entaxis-ui-headless;

/// The same page and bindings are supplied to each profile, including hostile text.
fn author_chapter_snapshot() -> entaxis-ui-engine::UiSnapshot {
    {
        revision: 1,
        text: {
            "c.id": "intro",
            "c.number": "01",
            "c.title": "An <example> & a name",
            "c.lead": "Start here",
            "c.minutes": "4 min read",
        },
        routes: {intro: "intro.html"},
    }
}

/// A portable projection must reach both target APIs through its materialized fields.
fn author_chapter_view(d: entaxis-ui::UiDefinition, target: String) -> entaxis-ui::ChapterView? {
    let update = eui_project(eui_compile(d, target), author_chapter_snapshot(), eui_empty());
    let nodes = update.tree.nodes;
    if len(update.findings) > 0 || len(nodes) != 6 {
        null
    } else {
        let link = nodes[0];
        let text = filter(nodes, |n| n.kind == "Text");
        let chapter = {
            instance: ["chapters", link.argument, link.id],
            role: link.role,
            name: link.name,
            content: map(text, |n| {id: n.id, role: n.role, text: n.text}),
            destination: {route: eui_node(d, d.root).route, id: link.argument},
            href: link.destination,
            available: link.enabled,
        };
        if eui_valid_chapter(chapter) { chapter } else { null }
    }
}

/// The hand-authored definition remains an independent comparison.
fn author_chapter_parity(target: String) -> Bool {
    let d = eui_jsx_chapter_definition();
    let expected = eui_chapter(
        "intro",
        "01",
        "An <example> & a name",
        "Start here",
        "4 min read",
        "intro.html",
    );
    let actual = author_chapter_view(d, target);
    d == eui_chapter_definition() && actual == expected
        && eui_observe_chapter(actual) == eui_observe_chapter(expected)
        && PortableChapter(actual) == PortableChapter(expected)
        && contains(PortableChapter(actual), "An &lt;example&gt; &amp; a name")
}

examples author_chapter_parity {
    case("web-static/1") => true;
    case("headless/1") => true;
}

/// Replace a whole template leaf. The rest of the component stays unchanged.
fn author_chapter_substitute(replacement: entaxis-ui-chapter-jsx::ChapterJsxElement) -> entaxis-ui::UiDefinition? {
    let link = decl("component:entaxis-ui-chapter-jsx/ChapterLink").template[0].Link;
    let column = link.children[0].Column;
    let runs = map(column.children, |r| if r.Text.id == "lead" { replacement } else { r });
    eui_jsx_lower_chapter(
        "ChapterLink",
        [{Link: put(link, "children", [{Column: put(column, "children", runs)}])}],
    )
}

/// A changed binding updates the materialized text and digest on both targets.
fn author_chapter_changed(target: String) -> Bool {
    let leaf = decl("component:author-chapter/TimeLead").template[0];
    let d = author_chapter_substitute(leaf);
    let chapter = author_chapter_view(d, target);
    eui_digest(d) != eui_digest(eui_jsx_chapter_definition()) && chapter.content[2].id == "lead"
        && chapter.content[2].text == "4 min read"
        && eui_observe_chapter(chapter).content[2] == "4 min read"
        && contains(PortableChapter(chapter), "<span class=\"card-lead\">4 min read</span>")
        && !contains(PortableChapter(chapter), "Start here")
}

examples author_chapter_changed {
    case("headless/1") => true;
    case("web-static/1") => true;
}

/// Malformed roots, unknown attributes, unsupported tags, layout tokens, bindings outside the input
/// and nested activation all fail before target dispatch.
fn author_chapter_refusals() -> List<Bool> {
    let root = decl("component:entaxis-ui-chapter-jsx/ChapterLink").template[0];
    let leaf = decl("component:author-chapter/TimeLead").template[0].Text;
    let column = root.Link.children[0].Column;
    let inner = merge(root.Link, {id: "nested", children: [{Text: leaf}]});
    [
        eui_jsx_lower_chapter("Example", []) == null,
        eui_jsx_lower_chapter("Example", [root, root]) == null,
        eui_jsx_lower_chapter("Example", [{Row: column}]) == null,
        eui_jsx_lower_chapter("Example", [{Column: merge(column, {gap: "other"})}]) == null,
        eui_jsx_lower_chapter("Example", [{Column: merge(column, {children: []})}]) == null,
        author_chapter_substitute({Link: inner}) == null,
        author_chapter_substitute({Text: merge(leaf, {id: "number"})}) == null,
        author_chapter_substitute({Text: merge(leaf, {extra: "unsupported"})}) == null,
        author_chapter_substitute({Text: merge(leaf, {children: ["{c.secret}"]})}) == null,
        author_chapter_substitute({Text: merge(leaf, {children: ["{trim(c.lead)}"]})}) == null,
        author_chapter_substitute({Text: merge(leaf, {children: ["{{c.lead}}"]})}) == null,
        author_chapter_substitute({Text: merge(leaf, {children: ["{c.lead}", "{c.id}"]})}) == null,
    ]
}

examples author_chapter_refusals {
    case() => [true, true, true, true, true, true, true, true, true, true, true, true];
}

/// The root counts as the first of sixteen levels. A standalone bound leaf is also valid.
fn author_chapter_depth(levels: Int) -> Bool {
    let leaf = decl("component:author-chapter/TimeLead").template[0];
    let root = fold(
        range(levels - 1),
        leaf,
        |child, i| {Column: {id: "pair" + str(i), children: [child]}},
    );
    eui_jsx_lower_chapter("Example", [root]) != null
}

examples author_chapter_depth {
    case(1) => true;
    case(16) => true;
    case(17) => false;
}

/// Both the node IDs and their order come from the supplied JSX.
fn author_chapter_order() -> List<String> {
    let leaf = decl("component:author-chapter/TimeLead").template[0].Text;
    let runs = map(["z", "a", "b"], |id| {Text: merge(leaf, {id: id})});
    let d = eui_jsx_lower_chapter("Alternative", [{Column: {id: "lines", children: runs}}]);
    let u = eui_project(eui_compile(d, "headless/1"), author_chapter_snapshot(), eui_empty());
    pluck(u.tree.nodes, "id")
}

examples author_chapter_order {
    case() => ["lines", "z", "a", "b"];
}

/// A different source binding for the same node. The JSX reader checks the field access.
component TimeLead(c: entaxis-ui-chapter-jsx::ChapterCard) {
    <Text id="lead" variant="body">{c.minutes}</Text>
}

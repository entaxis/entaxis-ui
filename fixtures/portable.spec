/// Independent expectations for the portable profiles. Keep them separate from target code.
package portable-fixtures;
use entaxis-ui, entaxis-ui-engine, entaxis-ui-web, entaxis-ui-headless;

/// The four strings of the first real chapter at tutorial 8228cd1.
fn fixture_card() -> entaxis-ui::ChapterView {
    eui_chapter(
        "what-is-entaxis",
        "01",
        "What entaxis is",
        "Entaxis is a language for describing systems so that the description can be checked, \
            run and realized.",
        "4 min read",
        "what-is-entaxis.html",
    )
}

/// Expand a reusable text component twice while preserving two identities and caller bindings.
fn fixture_calls(site: String) -> List<String> {
    let caption = {
        schema: "entaxis:ui/1",
        symbol: "Caption",
        root: "caption",
        nodes: [{id: "caption", kind: "Text", text: "value"}],
    };
    let a = eui_call(caption, "first", {value: "author"});
    let b = eui_call(caption, site, {value: "title"});
    let d = {
        schema: caption.schema,
        symbol: "Article",
        root: "page",
        nodes: [{id: "page", kind: "Row", children: [a.root, b.root]}] + a.nodes + b.nodes,
    };
    let u = eui_project(
        eui_compile(d, "headless/1"),
        {revision: 1, text: {author: "Ada", title: "Notes"}},
        eui_empty(),
    );
    if len(u.findings) > 0 {
        pluck(u.findings, "code")
    } else {
        map(filter(u.tree.nodes, |n| n.kind == "Text"), |n| n.id + "=" + n.text)
    }
}

examples fixture_calls {
    case("second") => ["first.caption=Ada", "second.caption=Notes"];
    case("first") => ["UI002"];
}

/// The Arabic words are literal, names remain data, and each argument has a declared type.
fn fixture_translation(kind: String) -> List<String> {
    let m = eui_message(
        [
            {name: "title", kind: "text"},
            {literal: "  — "},
            {name: "duration", kind: kind},
            {literal: " دقائق\r\n"},
        ],
        {title: "<a>{duration}"},
        {duration: 4},
    );
    [m.code, m.text]
}

examples fixture_translation {
    case("integer") => ["", "<a>{duration}  — 4 دقائق\n"];
    case("text") => ["UI004", ""];
}

/// C01. The semantic route is not a URL.
fn fixture_read() -> entaxis-ui-headless::ChapterObservation {
    eui_observe_chapter(fixture_card())
}

examples fixture_read {
    case() => {
        instance: ["chapters", "what-is-entaxis", "open"],
        role: "link",
        name: "What entaxis is",
        content: [
            "01",
            "What entaxis is",
            "Entaxis is a language for describing systems so that the description can be \
                checked, run and realized.",
            "4 min read",
        ],
        destination: {route: "chapter", id: "what-is-entaxis"},
        available: true,
    };
}

/// C01 and C02. Byte expectations cover both attribute and text contexts.
fn fixture_markup(title: String) -> String {
    PortableChapter(
        eui_chapter("state", "04", title, "Explore reachable states.", "6 min", "state.html"),
    )
}

examples fixture_markup {
    case(
        "The state space",
    ) => "<div class=\"eui-card\" data-eui=\"chapter\"><span class=\"card-no\">04</span><a \
             class=\"card\" href=\"state.html\" aria-label=\"The state space\"><span \
             class=\"card-title\">The state space</span></a><span class=\"card-lead\">Explore \
             reachable states.</span><span class=\"card-meta\">6 min</span></div>";
    case(
        "\"><b>&",
    ) => "<div class=\"eui-card\" data-eui=\"chapter\"><span class=\"card-no\">04</span><a \
             class=\"card\" href=\"state.html\" aria-label=\"&quot;&gt;&lt;b&gt;&amp;\"><span \
             class=\"card-title\">&quot;&gt;&lt;b&gt;&amp;</span></a><span \
             class=\"card-lead\">Explore reachable states.</span><span class=\"card-meta\">6 \
             min</span></div>";
    case(" ") => "";
}

/// C03. The host map, supplied independently from the chapter records, must agree.
fn fixture_projection(routes: Map<String, String>) -> List<String> {
    let p = eui_compile(eui_chapter_definition(), "headless/1");
    let s = {
        revision: 1,
        text: {
            "c.id": "state",
            "c.number": "04",
            "c.title": "The state space",
            "c.lead": "Explore reachable states.",
            "c.minutes": "6 min",
        },
        routes: routes,
    };
    let u = eui_project(p, s, eui_empty());
    if len(u.findings) > 0 {
        pluck(u.findings, "code")
    } else {
        [u.tree.nodes[0].destination] + pluck(filter(u.tree.nodes, |n| n.kind == "Text"), "text")
    }
}

examples fixture_projection {
    case({}) => ["UI202"];
    case(
        {state: "state.html"},
    ) => ["state.html", "04", "The state space", "Explore reachable states.", "6 min"];
    case({state: "//elsewhere"}) => ["UI202"];
}

/// Three chapters and a hidden branch that would require unavailable data.
fn fixture_list() -> entaxis-ui-engine::UiProgram {
    eui_compile(
        {
            schema: "entaxis:ui/1",
            symbol: "Shelf",
            root: "chapters",
            nodes: [
                {id: "chapters", kind: "Repeat", source: "items", key: "id", children: ["open"]},
                {
                    id: "open",
                    kind: "Link",
                    argument: "id",
                    route: "chapter",
                    label: "title",
                    children: ["show"],
                },
                {id: "show", kind: "Choose", test: "show", children: ["title", "hidden"]},
                {id: "title", kind: "Text", text: "title"},
                {id: "hidden", kind: "Text", text: "missing"},
            ],
        },
        "headless/1",
    )
}

/// The route registry does not change on reorder.
fn fixture_page(ids: List<String>, rev: Int) -> entaxis-ui-engine::UiSnapshot {
    {
        revision: rev,
        text: {},
        flags: {show: true},
        routes: {a: "a.html", b: "b.html", c: "c.html"},
        collections: {items: map(ids, |id| {text: {id: id, title: upper(id)}})},
    }
}

/// C04, C05. Keep focus and a draft with b. Reject an invalid update as a unit.
fn fixture_reorder() -> List<Bool> {
    let p = fixture_list();
    let first = eui_project(p, fixture_page(["a", "b", "c"], 1), eui_empty()).tree;
    let active = first.nodes[2].path;
    let edits = map(
        first.nodes,
        |n| if n.path == active { merge(n, {draft: "local"}) } else { n },
    );
    let focused = merge(first, {focus: active, nodes: edits});
    let next = eui_project(p, fixture_page(["b", "a", "c"], 2), focused);
    let bad = eui_project(p, fixture_page(["a", "c", "a"], 3), next.tree);
    let gone = eui_project(
        p,
        merge(fixture_page(["a", "c"], 3), {fallback: first.nodes[0].path}),
        next.tree,
    );
    let restored = eui_project(p, fixture_page(["a", "b", "c"], 4), gone.tree);
    [
        len(next.findings) == 0,
        next.tree.focus == active,
        next.tree.nodes[0].draft == "local",
        next.tree.nodes[0].name == "B",
        next.tree.nodes[0].generation == 1,
        bad.findings[0].code == "UI012",
        bad.tree == next.tree,
        gone.tree.focus == first.nodes[0].path,
        !eui_accepts(restored.tree, active, 1),
        eui_accepts(restored.tree, active, 4),
        restored.tree.nodes[2].draft == "",
        eui_project(p, fixture_page(["b"], 1), restored.tree).tree == restored.tree,
    ]
}

examples fixture_reorder {
    case() => [true, true, true, true, true, true, true, true, true, true, true, true];
}

/// Integer and string keys, including punctuation, must survive serialization.
fn fixture_keys() -> List<String> {
    map(
        [
            {text: {id: "1"}},
            {text: {}, numbers: {id: 1}},
            {text: {id: "a/b"}},
            {text: {id: "1"}, numbers: {id: 1}},
        ],
        |r| eui_key(r, "id"),
    )
}

examples fixture_keys {
    case() => ["s:1", "i:1", "s:a/b", ""];
}

/// T01. No inert controls. The same definition is accepted by the live profiles.
fn fixture_target(t: String) -> List<String> {
    pluck(eui_compile(eui_borrow_definition(), t).findings, "code")
}

examples fixture_target {
    case("web-static/1") => ["UI401"];
    case("unknown/1") => ["UI401"];
    case("web-interactive/1") => [];
    case("headless/1") => [];
    case("swiftui/1") => [];
}

/// Named slots and inline text are resolved in caller scope and order.
fn fixture_slot(slot: String) -> List<String> {
    let d = {
        schema: "entaxis:ui/1",
        symbol: "Greeting",
        root: "greeting",
        nodes: [
            {id: "greeting", kind: "Group", children: ["body"]},
            {id: "body", kind: "Slot", slot: slot, children: ["text"]},
            {id: "text", kind: "Text", children: ["before", "word", "after"]},
            {id: "before", kind: "Run", source: "Hello, "},
            {id: "word", kind: "Run", text: "who"},
            {id: "after", kind: "Run", source: "!"},
        ],
    };
    let u = eui_project(
        eui_compile(d, "headless/1"),
        {text: {who: "Ada"}, revision: 0},
        eui_empty(),
    );
    if len(u.findings) > 0 {
        pluck(u.findings, "code")
    } else {
        pluck(filter(u.tree.nodes, |n| n.kind == "Run"), "text")
    }
}

examples fixture_slot {
    case("body") => ["Hello, ", "Ada", "!"];
    case("unknown") => ["UI001", "UI001"];
    case("actions") => ["UI001"];
}

/// A caller cannot remove capability findings or assert a stale program digest.
fn fixture_recheck() -> List<String> {
    let static = eui_compile(eui_borrow_definition(), "web-static/1");
    let empty = {revision: 0, text: {}};
    let ok = eui_compile(eui_borrow_definition(), "headless/1");
    let layout = {
        schema: "entaxis:ui/1",
        symbol: "Bad",
        root: "x",
        nodes: [{id: "x", kind: "Column", layout: {width: "Fraction(-1)", gap: "space.missing"}}],
    };
    [
        eui_project(merge(static, {findings: []}), empty, eui_empty()).findings[0].code,
        eui_project(merge(ok, {digest: "mutated"}), empty, eui_empty()).findings[0].code,
        eui_compile(layout, "web-static/1").findings[0].code,
        eui_project(ok, {revision: 1, text: {"": "Unbound"}}, eui_empty()).findings[0].code,
    ]
}

examples fixture_recheck {
    case() => ["UI401", "UI401", "UI401", "UI004"];
}

/// A changed action argument cannot receive the old instance's draft or late responses.
fn fixture_rebind() -> List<Bool> {
    let p = eui_compile(eui_borrow_definition(), "headless/1");
    let x = {
        revision: 1,
        text: {"book.id": "x", "messages.borrow": "Borrow", "offer.publicMessage": "Available"},
        flags: {"offer.available": true},
    };
    let y = merge(x, {revision: 2, text: put(x.text, "book.id", "y")});
    let prior = eui_project(p, x, eui_empty()).tree;
    let with_draft = merge(prior, {nodes: map(prior.nodes, |n| merge(n, {draft: "x"}))});
    let next = eui_project(p, y, with_draft).tree;
    let button = prior.nodes[1];
    [
        eui_accepts(next, button.path, button.generation),
        next.nodes[1].draft == "",
        eui_accepts(next, button.path, 2),
    ]
}

examples fixture_rebind {
    case() => [false, true, true];
}

/// Negative definitions, including a branch the snapshot would not select.
fn fixture_bad(nodes: List<entaxis-ui::UiNode>) -> List<String> {
    pluck(
        eui_compile(
            {schema: "entaxis:ui/1", symbol: "Invalid", root: "x", nodes: nodes},
            "headless/1",
        ).findings,
        "code",
    )
}

examples fixture_bad {
    case([{id: "x", kind: "Text", text: "title", role: "checkbox"}]) => ["UI001"];
    case([{id: "x", kind: "Text", text: "title", role: "button"}]) => ["UI001"];
    case([{id: "x", kind: "Row", role: "link"}]) => ["UI001"];
    case(
        [
            {
                id: "x",
                kind: "Link",
                argument: "id",
                route: "chapter",
                label: "name",
                decorative: true,
            },
        ],
    ) => ["UI201"];
    case(
        [
            {
                id: "x",
                kind: "Link",
                argument: "id",
                route: "chapter",
                label: "name",
                enabled: "allowed",
            },
        ],
    ) => ["UI301"];
    case(
        [{id: "x", kind: "Link", argument: "id", route: "chapter", label: "name", role: "button"}],
    ) => ["UI001"];
    case([{id: "x", kind: "Column", route: "script"}]) => ["UI001"];
    case(
        [
            {id: "x", kind: "Column", children: ["s"]},
            {id: "s", kind: "Slot", slot: "body", children: ["t"]},
            {id: "t", kind: "Text", text: "body"},
        ],
    ) => ["UI001"];
    case([{id: "x", kind: "Link", argument: "id", route: "chapter"}]) => ["UI201"];
    case([{id: "x", kind: "Button", label: "label", action: "borrow"}]) => ["UI301"];
    case([{id: "x", kind: "Column", text: "hello"}]) => ["UI001"];
    case(
        [{id: "x", kind: "Repeat", source: "list", children: ["a"]}, {id: "a", kind: "Column"}],
    ) => ["UI012"];
    case(
        [
            {id: "x", kind: "Choose", test: "now", children: ["a", "b"]},
            {id: "a", kind: "Column"},
            {id: "b", kind: "Script"},
        ],
    ) => ["UI401"];
    case([{id: "x", kind: "Text", text: "random()"}]) => ["UI004"];
    case(
        [
            {id: "x", kind: "Group", children: ["a", "b"]},
            {id: "a", kind: "Slot", slot: "body", children: ["t"]},
            {id: "b", kind: "Slot", slot: "body", children: ["u"]},
            {id: "t", kind: "Text", text: "t"},
            {id: "u", kind: "Text", text: "u"},
        ],
    ) => ["UI001"];
    case(
        [
            {
                id: "x",
                kind: "Link",
                label: "title",
                route: "chapter",
                argument: "x",
                children: ["child"],
            },
            {id: "child", kind: "Link", label: "title", route: "chapter", argument: "y"},
        ],
    ) => ["UI001"];
    case([{id: "x", kind: "Column"}, {id: "c", kind: "Row", children: ["c"]}]) => ["UI003"];
}

/// Empty asset keys cannot stand in for absent bindings.
fn fixture_asset() -> List<String> {
    let image = {
        schema: "entaxis:ui/1",
        symbol: "Cover",
        root: "cover",
        nodes: [{id: "cover", kind: "Image", argument: "asset", decorative: true}],
    };
    let update = eui_project(
        eui_compile(image, "headless/1"),
        {revision: 0, text: {}, assets: {"": "a.png"}},
        eui_empty(),
    );
    pluck(update.findings, "code")
}

examples fixture_asset {
    case() => ["UI202"];
}

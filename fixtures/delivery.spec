/// Reproducible profile builds over one real chapter and the lending control.
package entaxis-ui-delivery;
use entaxis-ui, entaxis-ui-engine, entaxis-ui-tools, entaxis-ui-swiftui, entaxis-ui-web,
    entaxis-ui-headless, portable-fixtures, appearance-fixtures;

/// Logical source links, kept separate from content and semantic hashes.
struct ArtifactOrigin {
    artifact: String,
    path: List<String>,
    symbols: List<String>,
}

/// Reproducible parts of a build. Record actual driver, machine and timestamps separately.
struct Manifest {
    schema: String,
    evidence: String,
    compiler: String,
    dependencies: Map<String, String>,
    profiles: List<entaxis-ui-engine::UiProfile>,
    definitions: Map<String, String>,
    origins: List<ArtifactOrigin>,
    assets: Map<String, String>,
    build: String,
}

/// Corrupt projections cannot generate a native package or an anchor.
fn fixture_malformed() -> List<Bool> {
    let c = fixture_card();
    let items = [
        merge(c, {href: "invalid:chapter"}),
        merge(c, {content: []}),
        merge(c, {name: ""}),
    ];
    map(
        items,
        |bad| !eui_observe_chapter(bad).available && PortableChapter(bad) == ""
            && len(keys(eui_swift_files(bad, {"what-is-entaxis": "ok"}))) == 0,
    )
}

examples fixture_malformed {
    case() => [true, true, true];
}

/// The pinned native tutorial takes the original chapter and the library example it quotes.
fn fixture_swift(input: List<String>) -> Map<String, String> {
    let source = join_with(input, "\n");
    let pair = split(source, "\n--library-source--\n");
    if len(pair) != 2 || !startswith(pair[0], "# What entaxis is")
        || !contains(pair[1], "// excerpt lend\n")
        || !contains(pair[1], "// end lend\n") {
        {}
    } else {
        let excerpt = split(split(pair[1], "// excerpt lend\n")[1], "// end lend\n")[0];
        let chapter = replace(pair[0], "excerpt=library#lend", "\n" + trim(excerpt));
        eui_swift_files(fixture_card(), {"what-is-entaxis": chapter})
    }
}

/// A missing native route is a build error with no emitted program.
fn fixture_native_check() -> List<String> {
    let c = fixture_card();
    [
        eui_swift_problem(c, {}),
        str(len(keys(eui_swift_files(c, {})))),
        eui_swift_problem(c, {"what-is-entaxis": "Registered"}),
    ]
}

examples fixture_native_check {
    case() => ["UI202", "0", ""];
}

/// Bind a reproducible manifest to the exact source, feature, theme and compiler inputs.
fn fixture_manifest(chapter: List<String>) -> Manifest {
    let c = fixture_card();
    let defs = {
        ChapterLink: eui_digest(eui_chapter_definition()),
        BorrowControl: eui_digest(eui_borrow_definition()),
    };
    let targets = map(
        ["web-static/1", "headless/1", "web-interactive/1", "swiftui/1"],
        |name| eui_profile(name),
    );
    let deps = {
        theme: sha256(
            to_json(map(["light", "dark"], |mode| eui_palette(fixture_styles(), mode, false))),
        ),
        core: "deb06b0c99d20b867dcd755718854c1b371f309c",
        realize: "31137c16cd82429bc76ccd834f0bda68386b875f",
        systems: "52ace167a72c78342847400aedd2edc65ef59ea3",
        tutorial: "8228cd133f7d1648acb6614101492634c59996da",
    };
    let assets = merge(
        {
            "chapter.html": sha256(PortableChapter(c) + "\n"),
            "chapter.css": sha256(eui_chapter_style() + "\n"),
            "observation.json": sha256(to_json(eui_observe_chapter(c)) + "\n"),
            "chapter.json": sha256(to_json(eui_chapter_definition()) + "\n"),
        },
        from_entries(
            map(
                entries(fixture_swift(chapter)),
                |e| {key: "swift/" + e.key, value: sha256(e.value + "\n")},
            ),
        ),
    );
    let ids = pluck(eui_chapter_definition().nodes, "id");
    {
        schema: "entaxis:ui/1",
        evidence: "ui-evidence/1",
        compiler: "entaxis-systems 0.7.3",
        dependencies: deps,
        profiles: targets,
        definitions: defs,
        assets: assets,
        origins: [
            {artifact: "chapter.html", path: c.instance, symbols: ids},
            {artifact: "observation.json", path: c.instance, symbols: ids},
            {
                artifact: "swift/Sources/EntaxisUI/TutorialView.swift",
                path: c.instance,
                symbols: ids,
            },
            {
                artifact: "swift/Sources/EntaxisUI/TutorialView.swift",
                path: ["library", "state", "borrow"],
                symbols: pluck(eui_borrow_definition().nodes, "id"),
            },
        ],
        build: sha256(
            to_json({definitions: defs, profiles: targets, dependencies: deps, assets: assets}),
        ),
    }
}

/// Validate the host's structured JSX bindings without reading back a rendered tag.
fn fixture_jsx() -> Bool {
    let gate = decl("component:entaxis-ui-web/PortableChapter").template[0];
    let loop = gate.then[0].div.children[0];
    let branch = loop.children[0];
    let link = branch.then[0].a;
    gate["if"] == "eui_valid_chapter(tree)" && loop.each == "tree.content"
        && link.href == "{tree.href}"
        && link["aria-label"] == "{tree.name}"
        && link.children[0].span.children == ["{r.text}"]
        && branch["else"][0].span.children == ["{r.text}"]
}

examples fixture_jsx {
    case() => true;
}

/// The general engine and the typed tutorial adapter must agree on every observable field.
fn fixture_shared(target: String) -> Bool {
    let c = fixture_read();
    let source = {
        revision: 0,
        text: {
            "c.id": "what-is-entaxis",
            "c.title": c.content[1],
            "c.number": c.content[0],
            "c.lead": c.content[2],
            "c.minutes": c.content[3],
        },
        routes: {"what-is-entaxis": "what-is-entaxis.html"},
    };
    let u = eui_project(eui_compile(eui_chapter_definition(), target), source, eui_empty());
    let link = u.tree.nodes[0];
    len(u.findings) == 0 && link.role == c.role && link.name == c.name
        && link.enabled == c.available
        && link.argument == c.destination.id
        && link.destination == fixture_card().href
        && pluck(filter(u.tree.nodes, |node| node.kind == "Text"), "text") == c.content
}

examples fixture_shared {
    case("headless/1") => true;
    case("web-static/1") => true;
    case("swiftui/1") => true;
}

/// Check the model before writing any artifact.
fn fixture_ready() -> Bool {
    all(
        ["headless/1", "web-static/1", "swiftui/1"],
        |p| len(eui_compile(eui_chapter_definition(), p).findings) == 0,
    )
        && all(
            ["headless/1", "web-interactive/1", "swiftui/1"],
            |p| len(eui_compile(eui_borrow_definition(), p).findings) == 0,
        )
        && len(eui_inspect()) == 9
}

examples fixture_ready {
    case() => true;
}

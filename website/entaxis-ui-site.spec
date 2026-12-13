/// Static publication of the Entaxis UI site, from the library's portable JSX projection.
package entaxis-ui-site;
use entaxis-ui, entaxis-ui-author, entaxis-ui-landing, entaxis-ui-samples, entaxis-ui-gallery,
    entaxis-ui-kit, entaxis-ui-kit-web, entaxis-ui-code-web, entaxis-ui-document, html;

/// Publication of the static UI reference.
domain ui-guide;

/// One component instance, with the original authored source for the code panel.
struct Sample {
    name: String,
    title: String,
    source: String,
    props: String,
    root: entaxis-ui::PageNode,
}

/// Supply precisely the components available in this page family.
fn site_view(home: Bool, guide: Bool, library: Bool) -> entaxis-ui-author::JsxResult {
    let components = map(
        ["Site", "Overview", "Guide", "SourcePage", "Library"],
        |c| decl("component:entaxis-ui-landing/" + c),
    );
    jsx_project(
        components + kit_components() + [decl("component:entaxis-ui-gallery/Gallery")],
        "Site",
        {home: home, guide: guide, library: library, listings: guide_listings()},
        {
            layouts: [],
            hosts: ["layers", "playground", "example", "binding", "listing"],
            includes: {},
        },
    )
}

/// Resolve one of the playground components, using the same interpreter as the page itself.
fn sample_view(name: String, data: Any) -> entaxis-ui-author::JsxResult {
    jsx_project(
        [decl("component:entaxis-ui-samples/" + name)],
        name,
        data,
        {layouts: [], hosts: [], includes: {}},
    )
}

/// The playground shows the same declaration it runs.
fn site_source(source: String, name: String) -> String {
    let head = "component " + name + "(";
    let parts = split(source, head);
    if len(parts) != 2 { "" } else { head + split(parts[1], "\n}")[0] + "\n}" }
}

/// Produce no samples unless the declaration, source and rendered node all agree.
fn site_samples() -> List<Sample> {
    let source = spec_source("entaxis-ui-samples").text;
    let data = [
        {name: "Welcome", title: "Greeting", data: {name: "world"}},
        {name: "Lessons", title: "Keyed list", data: {topics: ["Views", "Bindings", "Layouts"]}},
        {name: "Progress", title: "Condition", data: {done: true}},
    ];
    let evaluated = map(
        data,
        |s| {
            name: s.name,
            title: s.title,
            source: site_source(source, s.name),
            props: str(s.data),
            view: sample_view(s.name, s.data),
        },
    );
    if all(evaluated, |s| s.view.code == "" && len(s.source) > 0) {
        map(
            evaluated,
            |s| {
                name: s.name,
                title: s.title,
                props: s.props,
                source: s.source,
                root: s.view.root,
            },
        )
    } else {
        []
    }
}

/// This adapter only emits roles it can represent without dropping children.
fn site_supported(n: entaxis-ui::PageNode) -> Bool {
    if n.kind == "Text" {
        contains(
            ["heading", "subheading", "title", "paragraph", "code"],
            default(n.role, "paragraph"),
        )
    } else if contains(["Column", "Row", "Grid"], n.kind) {
        contains(
            ["document", "header", "navigation", "main", "group", "section", "footer"],
            default(n.role, "group"),
        )
    } else if n.kind == "Link" {
        len(default(n.children, [])) == 0
    } else {
        n.kind == "Slot" && contains(
            ["layers", "playground", "example", "binding", "listing"],
            n.slot,
        )
    }
}

examples site_supported {
    case({kind: "Column", id: "a", role: "secton"}) => false;
    case({kind: "Text", id: "a", role: "annotation"}) => false;
    case({kind: "Text", id: "a", role: "heading"}) => true;
}

/// Check every region before invoking any component of the web target.
fn site_complete(root: entaxis-ui::PageNode) -> Bool {
    all(page_walk(root).nodes, |n| site_supported(n))
}

/// The publisher only hands complete pages and examples to the site renderer.
#[domain(ui-guide)]
system Site {
    state {
        files: Map<String, String> = {};
        trees: Map<String, entaxis-ui::PageNode> = {};
    }

    /// The browser receives the rendered documents, without a compiler or application state.
    operation build() {
        let home = site_view(true, false, false);
        let guide = site_view(false, true, false);
        let listing = site_view(false, false, false);
        let library = site_view(false, false, true);
        let samples = site_samples();
        let source = spec_source("entaxis-ui-landing").text;
        require home.code == "" && guide.code == "" && listing.code == ""
                    && library.code == "" else invalid-page;
        require len(samples) == 3 && len(source) > 0 else missing-example;
        require len(gallery_examples()) == 8 && len(gallery_css()) > 0 else invalid-kit;
        require all([home, guide, listing, library], |p| site_complete(p.root))
                    && all(samples, |s| site_complete(s.root)) else unsupported-web-role;
        update {
            trees: {
                "index.html": home.root,
                "guide.html": guide.root,
                "source.html": listing.root,
                "components.html": library.root,
            },
            files: {
                "index.html": SiteDocument(
                    "Entaxis UI · One view for web and native",
                    home.root,
                    samples,
                    "",
                ),
                "guide.html": SiteDocument(
                    "Authoring guide · Entaxis UI",
                    guide.root,
                    samples,
                    "",
                ),
                "code.css": code_styles(),
                "components.css": gallery_css(),
                "components.html": SiteDocument(
                    "Component library · Entaxis UI",
                    library.root,
                    [],
                    "",
                ),
                "source.html": SiteDocument("Site source · Entaxis UI", listing.root, [], source),
            },
        }
    }

    /// Publish the complete linked set as one static tree.
    scenario publish {
        step build();
        expect {
            len(keys(state.files)) == 6;
            contains(state.files["index.html"], "Hello, world.");
            contains(state.files["index.html"], "Reading list");
            contains(state.files["index.html"], "Ready to publish");
            contains(state.files["guide.html"], "Welcome")
                && contains(state.files["guide.html"], "jsx_project");
            contains(state.files["source.html"], "Overview");
            contains(state.files["components.html"], "InfoCard");
            all(entries(state.files), |e| !contains(e.value, "<script"));
        }
    }
}

/// The two native HTML elements group mutually exclusive example choices.
element fieldset {
    extends: "global";
}

/// A fieldset's accessible name.
element legend {
    extends: "global";
}

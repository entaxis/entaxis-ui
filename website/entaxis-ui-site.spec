/// Static publication of the Entaxis UI site, from the library's portable JSX projection.
package entaxis-ui-site;
use app, app-theme, entaxis-ui, entaxis-ui-author, entaxis-ui-landing, entaxis-ui-samples,
    entaxis-ui-gallery, entaxis-ui-kit, entaxis-ui-kit-web, entaxis-ui-code-web,
    entaxis-ui-document, entaxis-ui-styles, entaxis-ui-fitting, entaxis-ui-climb, html;

/// Publication of the static UI reference.
domain ui-guide;

/// Web-only leaves, including the approved links outside the offline site.
fn site_hosts() -> List<String> {
    [
        "layers",
        "editor",
        "example",
        "theme",
        "listing",
        "climb",
        "installation",
        "studio",
        "study",
    ]
}

/// The shared layout receives one set of booleans per route.
fn site_view(page: String) -> entaxis-ui-author::JsxResult {
    let components = jsx_components("entaxis-ui-landing");
    jsx_project(
        components + kit_components() + jsx_components("entaxis-ui-gallery"),
        "Site",
        {
            home: page == "index.html",
            guide: page == "guide.html",
            library: page == "components.html",
            reference: page == "reference.html",
            playground: page == "playground.html",
            climb: page == "climb.html",
            listings: guide_listings(),
        },
        {layouts: [], hosts: site_hosts(), includes: {}},
    )
}

/// Extract a component declaration for the listing and the editable examples.
fn site_source(source: String, name: String) -> String {
    let head = "component " + name + "(";
    let parts = split(source, head);
    if len(parts) != 2 { "" } else { head + split(parts[1], "\n}")[0] + "\n}" }
}

/// This adapter only emits roles it can represent without dropping children.
fn site_supported(n: entaxis-ui::PageNode) -> Bool {
    if has(n, "control") {
        true
    } else if n.kind == "Text" {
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
        n.kind == "Slot" && contains(site_hosts(), n.slot)
    }
}

examples site_supported {
    case({kind: "Column", id: "a", role: "secton"}) => false;
    case({kind: "Text", id: "a", role: "annotation"}) => false;
    case({kind: "Text", id: "a", role: "heading"}) => true;
}

/// Check every region before invoking any component of the web target.
fn site_complete(root: entaxis-ui::PageNode) -> Bool {
    let nodes = page_walk(root).nodes;
    valid_form_controls(nodes) && all(nodes, |n| site_supported(n))
}

/// The publisher produces the seven pages together. Only the playgrounds load the browser runtime.
#[domain(ui-guide)]
system Site {
    state {
        files: Map<String, String> = {};
        trees: Map<String, entaxis-ui::PageNode> = {};
        definitions: Map<String, Map<String, String>> = {};
    }

    /// Check every projected page before rendering any of them.
    operation build() {
        let pages = [
            {path: "index.html", title: "Entaxis UI · Build an app. Evolve its UI."},
            {path: "guide.html", title: "Get started · Entaxis UI"},
            {path: "reference.html", title: "Reference · Entaxis UI"},
            {path: "playground.html", title: "Playground · Entaxis UI"},
            {path: "climb.html", title: "Grid hill climb · Entaxis UI"},
            {path: "components.html", title: "Component library · Entaxis UI"},
            {path: "source.html", title: "Site source · Entaxis UI"},
        ];
        let views = map(pages, |p| put(p, "view", site_view(p.path)));
        require all(views, |p| p.view.code == "") else invalid-page;
        require gallery_complete() && len(gallery_css()) > 0 else invalid-kit;
        require all(views, |p| site_complete(p.view.root)) else unsupported-web-role;
        update {
            trees: from_entries(map(views, |p| {key: p.path, value: p.view.root})),
            definitions: from_entries(map(views, |p| [p.path, p.view.definitions])),
            files: from_entries(
                map(views, |p| {key: p.path, value: SiteDocument(p.title, p.view.root, p.path)})
                    + [
                        {key: "code.css", value: code_styles()},
                        {key: "controls.css", value: tab_styles() + form_styles()},
                        {key: "components.css", value: gallery_css()},
                    ],
            ),
        }
    }

    /// Build all seven documentation pages and check their links, components and runtime assets.
    scenario publish {
        step build();
        expect {
            len(keys(state.files)) == 10;
            len(keys(state.trees)) == 7;
            state.definitions["index.html"]["read"] == "entaxis-ui-landing/Site";
            contains(state.files["index.html"], "Get started");
            all(
                ["ui", "kit", "web", "studio", "sdk"],
                |id| contains(state.files["index.html"], "href=\"#" + id + "\"")
                    && contains(state.files["index.html"], "id=\"" + id + "\""),
            );
            state.definitions["index.html"]["watch"] == "entaxis-ui-landing/Overview";
            state.definitions["index.html"]["open-studio"] == "entaxis-ui-landing/StudioGuide";
            contains(state.files["index.html"], "href=\"climb.html\"")
                && contains(state.files["index.html"], "Open this site in Studio")
                && contains(state.files["index.html"], "records/website-study.md")
                && contains(state.files["index.html"], "href=\"playground.html\"");
            all(
                keys(state.trees),
                |name| contains(
                    state.files[name],
                    "https://entaxis.github.io/entaxis-ui/try.html",
                ),
            );
            contains(state.files["guide.html"], "Welcome")
                && contains(
                    state.files["guide.html"],
                    "https://github.com/entaxis/entaxis-ui#build-a-page",
                )
                && contains(state.files["guide.html"], "hello/index.spec")
                && contains(state.files["guide.html"], "id=\"open-books\"")
                && !contains(state.files["guide.html"], "jsx_project");
            any(
                page_walk(state.trees["guide.html"]).nodes,
                |n| n.id == "open-books" && n.text == guide_listings().books,
            );
            contains(state.files["reference.html"], "Tooling")
                && contains(state.files["reference.html"], "id=\"runner-stateful\"")
                && contains(state.files["reference.html"], "Run Books locally")
                && contains(state.files["reference.html"], "href=\"climb.html\"");
            contains(state.files["source.html"], "Overview");
            contains(state.files["components.html"], "InfoCard");
            contains(state.files["playground.html"], "playground-runtime.js")
                && contains(state.files["playground.html"], "interpreter.js")
                && contains(state.files["playground.html"], "playground.js")
                && contains(state.files["playground.html"], "href=\"climb.html\"");
            contains(state.files["climb.html"], "Grid hill climb")
                && contains(state.files["climb.html"], "playground-runtime.js")
                && contains(state.files["climb.html"], "interpreter.js")
                && contains(state.files["climb.html"], "climb.js")
                && contains(state.files["climb.html"], "climb.css");
            all(
                entries(state.files),
                |e| contains(e.value, "<script") == contains(
                    ["playground.html", "climb.html"],
                    e.key,
                ),
            );
        }
    }
}
